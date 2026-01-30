import os
import json
import re
import base64
import mimetypes
import openai
from dotenv import load_dotenv
from PIL import Image
import io

load_dotenv()

client = openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

INPUT_FILE = os.path.join(PROJECT_ROOT, "draft_report.md")
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "final_report.html")


def encode_image(image_path):
    """Encodes an image to base64 with resizing for performance."""
    try:
        with Image.open(image_path) as img:
            max_width = 800
            if img.width > max_width:
                ratio = max_width / img.width
                new_height = int(img.height * ratio)
                img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)

            buffer = io.BytesIO()
            img.save(buffer, format="PNG", optimize=True)
            return base64.b64encode(buffer.getvalue()).decode("utf-8")
    except Exception as e:
        print(f"Error encoding image {image_path}: {e}")
        return ""


def main():
    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found.")
        return

    print(f"1. Reading {INPUT_FILE}...")
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        markdown_content = f.read()

    print("2. Asking AI to design HTML...")
    system_prompt = "You are a world-class Frontend Developer..."
    user_prompt = f"Convert the following Markdown... \n\n{markdown_content}"

    try:
        response = client.responses.create(
            model="gpt-5-mini",
            instructions=system_prompt,
            input=user_prompt,
            text={
                "format": {
                    "type": "json_schema",
                    "name": "html_report",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "properties": {"html_code": {"type": "string"}},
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

    print("3. Embedding images...")

    def replace_image_src(match):
        # match.group(1) is like "output/filename.png"
        # We need to resolve this relative to PROJECT_ROOT
        rel_path = match.group(1)
        abs_path = os.path.join(PROJECT_ROOT, rel_path)

        if os.path.exists(abs_path):
            b64_data = encode_image(abs_path)
            mime_type, _ = mimetypes.guess_type(abs_path)
            return f'src="data:{mime_type or "image/png"};base64,{b64_data}"'
        return match.group(0)

    html_code = re.sub(r'src=["\'](output/[^"\']+)["\']', replace_image_src, html_code)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(html_code)
    print(f"Success! Saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
