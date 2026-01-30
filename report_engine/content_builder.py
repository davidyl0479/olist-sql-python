import os
import json
import openai
import base64
import mimetypes
from dotenv import load_dotenv
from PIL import Image

# Load environment variables from .env file (if it exists)
load_dotenv()

# --- CONFIGURATION ---
# Best Practice: Load from environment variable
client = openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Robust Path Handling
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

ASSETS_FOLDER = os.path.join(PROJECT_ROOT, "output")
REPORT_FILE = os.path.join(PROJECT_ROOT, "draft_report.md")
LOG_FILE = os.path.join(PROJECT_ROOT, "construction_log.txt")
STYLE_GUIDE_PATH = os.path.join(PROJECT_ROOT, "templates", "dummy_report.md")


def encode_image(image_path):
    """Encodes an image to base64."""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def main():
    # --- STEP 1: SCAN FOLDER ---
    print(f"1. Scanning '{ASSETS_FOLDER}'...")
    json_data = {}
    image_files = []

    if not os.path.exists(ASSETS_FOLDER):
        print(f"Error: Assets folder {ASSETS_FOLDER} does not exist.")
        return

    for filename in os.listdir(ASSETS_FOLDER):
        path = os.path.join(ASSETS_FOLDER, filename)
        if filename.endswith(".json"):
            with open(path, "r", encoding="utf-8") as f:
                json_data[filename] = json.load(f)
        elif filename.endswith((".png", ".jpg")):
            image_files.append(path)

    # --- STEP 2: BUILD PROMPT ---
    data_str = json.dumps(json_data, indent=2)

    # Convert absolute paths to relative 'output/filename.png' for the prompt
    img_filenames = [os.path.basename(p) for p in image_files]
    img_str = "\n".join([f"output/{f}" for f in img_filenames])

    if os.path.exists(STYLE_GUIDE_PATH):
        with open(STYLE_GUIDE_PATH, "r", encoding="utf-8") as f:
            style_guide = f.read()
    else:
        style_guide = "No style guide found."

    system_prompt = """
    You are an intelligent Reporting Engine. 
    You do not output plain text. You output a JSON object containing the report and your internal reasoning.
    """

    user_prompt = f"""
    TASK:
    Analyze the provided INTERNAL DATA and generate a strategic report.

    WRITING GUIDELINES:
    1. Write as an internal strategist. Do NOT mention "the files", "the JSON", "the dataset", or "provided metrics".
    2. Treat the data as established facts about the business.
    3. Instead of "The provided metrics indicate...", say "The business metrics indicate..." or simply "Growth has been strong...".
    4. **Currency Formatting**: Use "BRL" or escape the dollar sign (`R\\$`) to avoid Markdown math conflicts.
    5. **Data Interpretation**: Do NOT explain data encoding issues in the text (e.g., do not say "Note: retention is 0.28%"). Just interpret the value correctly.
    6. **No Chatbot Behavior**: Do NOT offer follow-up tasks (e.g., "I can create slides..."). End the report with the Conclusion or Recommendations.

    RULES FOR IMAGES:
    1. You MUST insert the provided images into the report where relevant to support your analysis.
    2. Use standard Markdown image syntax: `!Description`.
    3. The available images are listed in the 'IMAGES' section below. Use the exact paths provided (e.g. `output/filename.png`).

    RULES FOR "NEW DATA":
    1. The STYLE GUIDE provided is for TONE, HEADERS, and FORMATTING.
    2. **Dynamic Expansion**: If the data contains topics (e.g., "social_media.json" or "competitor_analysis.json") that are NOT in the Style Guide, you MUST create new sections for them. 
    3. Do not ignore any data file in the FILE DUMP.

    OUTPUT FORMAT (JSON ONLY):
    Return a single Valid JSON object with these 3 keys:
    {{
      "build_logic": ["Step 1...", "Step 2..."],
      "uncertainty_flags": ["Flag 1...", "Flag 2..."],
      "report_markdown": "The full, professional Markdown report content."
    }}

    ---
    STYLE GUIDE (Format Reference):
    {style_guide}

    ---
    FILE DUMP (The Actual Content):
    IMAGES: {img_str}
    DATA: {data_str}
    """

    # Prepare the message content (Text + Images)
    user_message_content = [{"type": "input_text", "text": user_prompt}]

    for img_path in image_files:
        try:
            base64_image = encode_image(img_path)
            mime_type, _ = mimetypes.guess_type(img_path)
            if not mime_type:
                # Fallback if mimetype is not detected
                if img_path.lower().endswith((".jpg", ".jpeg")):
                    mime_type = "image/jpeg"
                else:
                    mime_type = "image/png"

            # Label the image so the model knows which file it is looking at
            filename = os.path.basename(img_path)

            # Extract metadata (Title/Description) from PNG chunks
            meta_info = []
            try:
                with Image.open(img_path) as img:
                    if "Title" in img.info:
                        meta_info.append(f"Title: {img.info['Title']}")
                    if "Description" in img.info:
                        meta_info.append(f"Description: {img.info['Description']}")
            except Exception as e:
                print(f"Warning: Could not read metadata from {filename}: {e}")

            meta_text = f" | Metadata: {', '.join(meta_info)}" if meta_info else ""
            user_message_content.append(
                {
                    "type": "input_text",
                    "text": f"Image Reference: {filename}{meta_text}",
                }
            )

            user_message_content.append(
                {
                    "type": "input_image",
                    "image_url": f"data:{mime_type};base64,{base64_image}",
                }
            )
        except Exception as e:
            print(f"Warning: Could not encode image {img_path}: {e}")

    # Add a final reminder to ensure the model follows formatting instructions after processing images
    user_message_content.append(
        {
            "type": "input_text",
            "text": "\nREMINDER: Analyze the data and images above. Output ONLY a valid JSON object with keys: 'build_logic', 'uncertainty_flags', 'report_markdown'.",
        }
    )

    # --- STEP 2b: DEFINE STRUCTURED OUTPUT SCHEMA ---
    # Using OpenAI's Structured Outputs (JSON Schema) to enforce the response format
    report_schema = {
        "name": "strategic_report",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "build_logic": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of steps explaining how you grouped the files and created the structure.",
                },
                "uncertainty_flags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of specific items (images/data) you were unsure about.",
                },
                "report_markdown": {
                    "type": "string",
                    "description": "The full, professional Markdown report content.",
                },
            },
            "required": ["build_logic", "uncertainty_flags", "report_markdown"],
            "additionalProperties": False,
        },
    }

    # --- STEP 3: CALL MODEL (JSON MODE) ---
    print("2. GPT-5-mini is thinking and writing (with vision)...")

    try:
        response = client.responses.create(
            model="gpt-5-mini",
            instructions=system_prompt,
            input=[{"role": "user", "content": user_message_content}],
            text={"format": {"type": "json_schema", **report_schema}},
        )

        # Parse the response
        content = json.loads(response.output_text)

        # --- STEP 4: SAVE THE REPORT ---
        with open(REPORT_FILE, "w", encoding="utf-8") as f:
            f.write(content["report_markdown"])
        print(f"   - Report saved to: {REPORT_FILE}")

        # --- STEP 5: SAVE THE LOGS ---
        def format_log_list(items):
            if isinstance(items, list):
                return "\n".join([f"{i + 1}) {item}" for i, item in enumerate(items)])
            return str(items)

        log_content = f"""
========================================
CONSTRUCTION LOG FOR {REPORT_FILE}
========================================

--- HOW THE REPORT WAS BUILT ---
{format_log_list(content["build_logic"])}

--- UNCERTAINTY FLAGS (REQUIRES REVIEW) ---
{format_log_list(content["uncertainty_flags"])}
        """

        with open(LOG_FILE, "w", encoding="utf-8") as f:
            f.write(log_content)
        print(f"   - Logic Log saved to: {LOG_FILE}")
        print("\nCheck 'construction_log.txt' to see what the AI did!")

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
