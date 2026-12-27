"""The text we send to Gemini to design a screen."""

from style_spec import StyleSpec

DESIGN_TEMPLATE = """You are a UI designer. Design one app screen as HTML and CSS.

WHAT TO DESIGN
{request}

STYLE TO FOLLOW (taken from the user's mood board)
Colours, with the share of the board each one had:
{palette}
Mood: {mood}
Typography: {typography}
Spacing and density: {density}
Details: {notes}

RULES
- Reply with one complete HTML document and nothing else.
- It must start with <!DOCTYPE html> and end with </html>.
- Put all CSS in a <style> tag in the document.
- No JavaScript: no <script> tags and no onclick-style attributes.
- The only outside files allowed are Google Fonts, loaded with a <link> to
  https://fonts.googleapis.com. Choose fonts that match the typography above,
  and give each a built-in fallback font.
- No other external files: no links to images or other stylesheets. Draw
  decorations with CSS, inline SVG or emoji.
- It must look good on both a phone and a laptop.
- Use realistic example content, not "lorem ipsum".
"""


def build_design_prompt(style: StyleSpec, request: str) -> str:
    palette = "\n".join(
        f"- {colour.hex} ({colour.weight:.0%})" for colour in style.palette
    )
    return DESIGN_TEMPLATE.format(
        request=request,
        palette=palette,
        mood=", ".join(style.mood_words),
        typography=style.typography,
        density=style.density,
        notes=style.notes,
    )
