import os
import json
import re
import base64
import mimetypes
import openai
from dotenv import load_dotenv
from PIL import Image
import io

# Load environment variables
load_dotenv()

# Configuration
client = openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Robust Path Handling
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

INPUT_FILE = os.path.join(PROJECT_ROOT, "draft_report.md")
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "dashboard_report.html")


def encode_image(image_path):
    """Encodes an image to base64 with resizing for performance."""
    try:
        with Image.open(image_path) as img:
            # Resize to max width 800px to reduce file size significantly
            max_width = 800
            if img.width > max_width:
                ratio = max_width / img.width
                new_height = int(img.height * ratio)
                img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)

            buffer = io.BytesIO()
            # Save as PNG to keep quality for charts, but optimize
            img.save(buffer, format="PNG", optimize=True)
            return base64.b64encode(buffer.getvalue()).decode("utf-8")
    except Exception as e:
        print(f"Error encoding image {image_path}: {e}")
        return ""


def main():
    # 1. Read the Markdown Report
    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found. Please run content_builder.py first.")
        return

    print(f"1. Reading {INPUT_FILE}...")
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        markdown_content = f.read()

    # 2. Ask AI to Convert to HTML Dashboard
    print("2. Asking AI to design the Dashboard layout (this may take a moment)...")

    system_prompt = """
    You are a world-class Frontend Developer and UI/UX Designer.
    Your task is to convert a Markdown business report into a stunning, single-file HTML5 Dashboard.
    """

    user_prompt = f"""
    Transform the following Markdown report into a **Modern Business Intelligence Dashboard** (Single HTML file).

    LAYOUT STRATEGY:
    1. **Container**: Use a standard responsive CSS Grid: `display: grid; grid-template-columns: repeat(auto-fit, minmax(450px, 1fr)); gap: 24px; align-items: start;`.
       - **IMPORTANT**: Do NOT use absolute positioning or complex masonry scripts. Let the grid flow naturally to avoid overlapping.
    2. **KPI Hero**: Extract the metrics from "Executive Overview" (e.g. GMV, Orders, Growth) and render them as a top row of high-contrast "Stat Cards" with icons.
       - This section should span the full width (`grid-column: 1 / -1`).
    3. **Content Cards**: Every major section (H2) must be its own white "Card" with a shadow, floating on a light gray background.
    4. **Adaptive Layouts**:
       - **Split View**: If a section has long text, put text on the Left and Visuals on the Right.
       - **Stacked View**: If text is short, put text on Top and Visuals below to maximize width.
    5. **Navigation**: Keep a sticky sidebar on the left for quick jumping between cards.

    VISUALS & CAROUSELS (HTML Structure):
    - **Single Image**: `<img class="zoomable" src="...">`
    - **Multiple Images**: Generate this EXACT structure for carousels:
      ```html
      <div class="carousel">
        <div class="slides">
           <img class="slide active zoomable" src="...">
           <img class="slide zoomable" src="...">
        </div>
        <div class="controls">
            <button class="prev">&#10094;</button>
            <button class="next">&#10095;</button>
        </div>
      </div>
      ```

    CSS & JS REQUIREMENTS:
    - **CSS**: 
      - `.carousel .slide {{display: none; }}` 
      - `.carousel .slide.active {{display: block; width: 100%; }}`
      - `.lightbox {{position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.9); z-index: 9999; display: none; justify-content: center; align-items: center; }}`
    - **JS**: 
      - Write vanilla JS to handle the `.prev` and `.next` buttons toggling the `.active` class on slides.
      - Write vanilla JS to handle clicking `.zoomable` images to open them in the `.lightbox`.

    IMAGES:
    - **CRITICAL**: Do NOT replace the image paths. Keep the `src` attributes pointing to the local files (e.g., `src="output/filename.png"`). I will embed them programmatically later.
    - Images should be responsive (max-width: 100%).

    OUTPUT FORMAT:
    Return a valid JSON object with a single key: "html_code".

    MARKDOWN CONTENT:
    {markdown_content}
    """

    try:
        response = client.responses.create(
            model="gpt-5.2",
            instructions=system_prompt,
            input=user_prompt,
            text={
                "format": {
                    "type": "json_schema",
                    "name": "dashboard_report",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "properties": {
                            "html_code": {
                                "type": "string",
                                "description": "The complete HTML5 dashboard code.",
                            }
                        },
                        "required": ["html_code"],
                        "additionalProperties": False,
                    },
                }
            },
        )

        content = json.loads(response.output_text)
        html_code = content["html_code"]

    except Exception as e:
        print(f"Error calling AI: {e}")
        return

    # 3. Embed Images (Base64)
    print("3. Embedding images into HTML...")

    def replace_image_src(match):
        src_path = match.group(1)
        # src_path is like "output/filename.png"
        # We need to resolve this relative to PROJECT_ROOT
        abs_path = os.path.join(PROJECT_ROOT, src_path)

        if os.path.exists(abs_path):
            print(f"   - Embedding {src_path}...")
            b64_data = encode_image(abs_path)
            mime_type, _ = mimetypes.guess_type(abs_path)
            if not mime_type:
                mime_type = "image/png"
            return f'src="data:{mime_type};base64,{b64_data}"'
        else:
            print(f"   - Warning: Image {src_path} not found at {abs_path}.")
            return match.group(0)

    # Regex to find src="output/..." and replace it
    html_code = re.sub(r'src=["\'](output/[^"\']+)["\']', replace_image_src, html_code)

    # 4. Save Final Report
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(html_code)

    print(f"\nSuccess! Open '{OUTPUT_FILE}' in your browser to see the dashboard.")


if __name__ == "__main__":
    main()
