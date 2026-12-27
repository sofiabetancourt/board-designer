"""The backend server. Run from the backend folder:

    .venv\\Scripts\\python -m uvicorn main:app --reload
"""

import logging
from io import BytesIO
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, UploadFile
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps
from pydantic import BaseModel, Field, ValidationError

import gemini_client
import sessions
from rate_limiter import (
    DAILY_ANALYSES,
    VISITOR_ANALYSES,
    LimitReached,
    RateLimiter,
)
from style_spec import StyleSpec

MAX_IMAGES = 20
MAX_BYTES = 10 * 1024 * 1024  # 10 MB per image
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_SIDE = 1024  # longest side, in pixels, after shrinking
# Where "npm run build" puts the finished frontend.
FRONTEND_DIR = Path(__file__).parent.parent / "frontend" / "dist"

app = FastAPI()
logger = logging.getLogger(__name__)
design_limiter = RateLimiter()
analysis_limiter = RateLimiter(DAILY_ANALYSES, VISITOR_ANALYSES, "board analyses")


@app.get("/api/health")
def health():
    """Lets the page check that the server is awake. Costs no Gemini quota."""
    return {"status": "ok"}


def count_use(limiter: RateLimiter, request: Request) -> str:
    """Count one Gemini request against a limit. Returns who made it."""
    # Visitors are told apart by their network (IP) address.
    visitor = request.client.host
    try:
        limiter.use(visitor)
    except LimitReached as reached:
        raise HTTPException(429, str(reached))  # 429: too many requests
    return visitor


def read_image(file: UploadFile) -> bytes:
    """Return the file's bytes, or reject it with an error message."""
    # Read one byte past the limit: enough to know it's too big.
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, f"{file.filename} is larger than 10 MB")

    # Look at the contents, because a file name can lie.
    try:
        with Image.open(BytesIO(data)) as image:
            image_format = image.format
            image.verify()  # fails if the file is damaged
    except Exception:
        raise HTTPException(400, f"{file.filename} is not a readable image")

    if image_format not in ALLOWED_FORMATS:
        raise HTTPException(400, f"{file.filename} must be JPEG, PNG or WebP")

    try:
        return shrink_image(data)
    except Exception:  # e.g. a file that is cut off halfway
        raise HTTPException(400, f"{file.filename} is not a readable image")


def shrink_image(data: bytes) -> bytes:
    """Return a smaller JPEG copy of an image."""
    with Image.open(BytesIO(data)) as original:
        # Phone photos are often stored sideways with a "rotate me" note.
        image = ImageOps.exif_transpose(original).convert("RGBA")

    # Keeps the proportions, and never makes a small image bigger.
    image.thumbnail((MAX_SIDE, MAX_SIDE))

    # JPEG has no transparency, so put see-through areas on white.
    background = Image.new("RGB", image.size, "white")
    background.paste(image, mask=image)

    output = BytesIO()
    background.save(output, format="JPEG", quality=85)
    return output.getvalue()


@app.post("/api/sessions")
def create_session(files: list[UploadFile]):
    if len(files) > MAX_IMAGES:
        raise HTTPException(400, f"Upload at most {MAX_IMAGES} images")

    images = [read_image(file) for file in files]
    session = sessions.create(images)
    return {"session_id": session.id, "count": len(images)}


@app.post("/api/sessions/{session_id}/analyze")
def analyze(session_id: str, request: Request) -> StyleSpec:
    session = sessions.get(session_id)
    if session is None:
        raise HTTPException(404, "Session not found. Please upload again.")

    visitor = count_use(analysis_limiter, request)
    try:
        session.style_spec = gemini_client.analyze_style(session.images)
    except ValidationError:
        raise HTTPException(502, "Gemini's answer was incomplete. Try again.")
    except Exception as error:
        logger.warning("Gemini call failed: %s", error)
        analysis_limiter.refund(visitor)
        raise HTTPException(503, "Gemini is unavailable right now. Try again.")
    return session.style_spec


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=1000)


class IterateRequest(BaseModel):
    feedback: str = Field(min_length=1, max_length=1000)
    version: int  # which version to change


def find_analyzed_session(session_id: str) -> sessions.Session:
    session = sessions.get(session_id)
    if session is None:
        raise HTTPException(404, "Session not found. Please upload again.")
    if session.style_spec is None:
        raise HTTPException(400, "Analyze your board first.")
    return session


def design(
    request: Request, session: sessions.Session, prompt: str, make_html, *args
) -> dict:
    """Get HTML from Gemini and save it as the session's next version."""
    visitor = count_use(design_limiter, request)
    try:
        html = make_html(session.style_spec, *args)
    except gemini_client.IncompleteHtml:
        raise HTTPException(502, "The design came out incomplete. Try again.")
    except Exception as error:
        logger.warning("Gemini call failed: %s", error)
        design_limiter.refund(visitor)
        raise HTTPException(503, "Gemini is unavailable right now. Try again.")
    version = sessions.add_version(session, html, prompt)
    return {"version": version.number, "html": version.html}


@app.post("/api/sessions/{session_id}/generate")
def generate(session_id: str, body: GenerateRequest, request: Request):
    session = find_analyzed_session(session_id)
    return design(
        request, session, body.prompt, gemini_client.generate_screen, body.prompt
    )


@app.post("/api/sessions/{session_id}/iterate")
def iterate(session_id: str, body: IterateRequest, request: Request):
    session = find_analyzed_session(session_id)
    if not 1 <= body.version <= len(session.versions):
        raise HTTPException(404, "That version doesn't exist.")
    previous = session.versions[body.version - 1].html
    return design(
        request,
        session,
        body.feedback,
        gemini_client.iterate_screen,
        previous,
        body.feedback,
    )


# Serve the built frontend. This goes last, so the /api addresses above are
# matched first. While developing there may be no build, and Vite serves the
# page instead.
if FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True))
