"""The only file in the project that talks to Gemini."""

import base64
import mimetypes
from pathlib import Path

from dotenv import load_dotenv
from google import genai

# Read GEMINI_API_KEY from backend/.env into an environment variable.
load_dotenv(Path(__file__).parent / ".env", encoding="utf-8-sig")

# The model the app uses, picked in Phase 0. Change it here to switch.
MODEL = "gemini-helium"


def describe_images(image_paths: list[Path], prompt: str, model: str = MODEL):
    """Send a prompt and some images to Gemini. Returns the whole reply."""
    client = genai.Client()  # picks up GEMINI_API_KEY by itself

    parts = [{"type": "text", "text": prompt}]
    for path in image_paths:
        parts.append(
            {
                "type": "image",
                # Images are bytes, but the request is text, so encode them.
                "data": base64.b64encode(path.read_bytes()).decode("utf-8"),
                "mime_type": mimetypes.guess_type(path.name)[0],
            }
        )

    return client.interactions.create(model=model, input=parts)
