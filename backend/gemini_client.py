"""The only file in the project that talks to Gemini."""

import base64
import mimetypes
import re
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from prompts import build_design_prompt, build_iterate_prompt
from style_spec import StyleSpec

# Read GEMINI_API_KEY from backend/.env into an environment variable.
load_dotenv(Path(__file__).parent / ".env", encoding="utf-8-sig")

# Change these to switch models.
MODEL = "gemini-helium"  # analyzes the board and designs the first screen
ITERATE_MODEL = "gemini-3.5-flash-lite"  # applies feedback, much faster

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


class IncompleteHtml(Exception):
    """Gemini's reply didn't contain a whole HTML document."""


def extract_html(reply: str) -> str | None:
    """Return the HTML document inside a reply, or None if it isn't whole."""
    # From the opening tag to the closing one. This drops any chat or
    # ``` fences the model puts around the document.
    match = re.search(
        r"(<!DOCTYPE html|<html).*</html>", reply, re.IGNORECASE | re.DOTALL
    )
    return match.group(0) if match else None


# A rule inside the page that tells the browser to run no scripts at all.
# It stays in the downloaded file, where there is no sandbox.
NO_SCRIPTS = (
    '<meta http-equiv="Content-Security-Policy" '
    "content=\"script-src 'none'; object-src 'none'\">"
)


def block_scripts(html: str) -> str:
    """Remove <script> tags and forbid any other way of running code."""
    html = html.replace(NO_SCRIPTS, "")  # never add the rule twice
    html = re.sub(
        r"<script\b.*?</script\s*>", "", html, flags=re.IGNORECASE | re.DOTALL
    )
    # Goes right after the first tag, so it applies to everything below.
    return html.replace(">", ">" + NO_SCRIPTS, 1)


def generate_screen(style: StyleSpec, request: str) -> str:
    """Ask Gemini to design a new screen."""
    return _ask_for_html(build_design_prompt(style, request), MODEL)


def iterate_screen(style: StyleSpec, html: str, feedback: str) -> str:
    """Ask Gemini to change a screen. The images are not sent again."""
    html = html.replace(NO_SCRIPTS, "")  # our own rule, not part of the design
    return _ask_for_html(build_iterate_prompt(style, html, feedback), ITERATE_MODEL)


def _ask_for_html(prompt: str, model: str) -> str:
    """Send a prompt and return the HTML. Tries twice before giving up."""
    client = genai.Client()
    for _attempt in range(2):
        reply = client.interactions.create(model=model, input=prompt)
        html = extract_html(reply.output_text or "")
        if html:
            return block_scripts(html)
    raise IncompleteHtml


def describe_images(image_paths: list[Path], prompt: str, model: str = MODEL):
    """Send a prompt and some images to Gemini. Returns the whole reply."""
    client = genai.Client()  # picks up GEMINI_API_KEY by itself

    parts = [{"type": "text", "text": prompt}]
    for path in image_paths:
        mime_type = mimetypes.guess_type(path.name)[0]
        parts.append(_image_part(path.read_bytes(), mime_type))

    return client.interactions.create(model=model, input=parts)
