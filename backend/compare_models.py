"""Phase 0 test: how well do different models describe the style of 3 images?"""

import sys
import time
from pathlib import Path

from gemini_client import describe_images

MODELS = ["gemini-3.8-flash", "gemini-helium"]

PROMPT = (
    "These images are a mood board. Describe the shared visual style so a "
    "designer could use it for an app screen: colour palette with hex codes, "
    "mood words, typography, spacing and density, and decorative details. "
    "Focus on style, not on who is pictured. Keep it under 250 words."
)

# Windows terminals can fail on emoji and non-English text without this.
sys.stdout.reconfigure(encoding="utf-8")

images = sorted((Path(__file__).parent / "test_images").iterdir())
print("Images:", [p.name for p in images])

for model in MODELS:
    print(f"\n===== {model} =====")
    start = time.time()
    try:
        reply = describe_images(images, PROMPT, model)
    except Exception as error:  # keep going so the other model still runs
        print("Failed:", error)
        continue
    print(reply.output_text)
    print(f"\nTime: {time.time() - start:.1f}s")
    print("Tokens:", reply.usage.model_dump(exclude_none=True))
