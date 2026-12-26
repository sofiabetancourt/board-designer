"""The only file in the project that talks to Gemini."""

import base64
import mimetypes
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from style_spec import StyleSpec

# Read GEMINI_API_KEY from backend/.env into an environment variable.
load_dotenv(Path(__file__).parent / ".env", encoding="utf-8-sig")

# The model the app uses, picked in Phase 0. Change it here to switch.
MODEL = "gemini-helium"

STYLE_PROMPT = (
    "These images are a mood board. Describe the shared visual style so a "
    "designer could use it for an app screen. Focus on style, not on who is "
    "pictured. Keep each text field under 60 words."
)


def _image_part(data: bytes, mime_type: str) -> dict:
    # Images are bytes, but the request is text, so encode them.
    encoded = base64.b64encode(data).decode("utf-8")
    return {"type": "image", "data": encoded, "mime_type": mime_type}


def analyze_style(images: list[bytes]) -> StyleSpec:
    """Ask Gemini for a StyleSpec describing these JPEG images."""
    client = genai.Client()
    parts = [{"type": "text", "text": STYLE_PROMPT}]
    parts += [_image_part(data, "image/jpeg") for data in images]

    reply = client.interactions.create(
        model=MODEL,
        input=parts,
        # Tells Gemini to answer with JSON of exactly this shape.
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": StyleSpec.model_json_schema(),
        },
    )
    # Check the reply anyway: this raises an error if it doesn't fit.
    return StyleSpec.model_validate_json(reply.output_text)


def describe_images(image_paths: list[Path], prompt: str, model: str = MODEL):
    """Send a prompt and some images to Gemini. Returns the whole reply."""
    client = genai.Client()  # picks up GEMINI_API_KEY by itself

    parts = [{"type": "text", "text": prompt}]
    for path in image_paths:
        mime_type = mimetypes.guess_type(path.name)[0]
        parts.append(_image_part(path.read_bytes(), mime_type))

    return client.interactions.create(model=model, input=parts)
