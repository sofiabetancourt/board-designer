"""The text we send to Gemini to design a screen."""

from style_spec import StyleSpec

STYLE_BLOCK = """STYLE TO FOLLOW (taken from the user's mood board)
Colours, with the share of the board each one had:
{palette}
Mood: {mood}
Typography: {typography}
Spacing and density: {density}
Details: {notes}"""

# Added when the palette was measured from the pixels and must be obeyed.
COLOUR_RULE = """COLOUR RULE: use only the colours listed above, for every
background, text, border, shadow, gradient and icon. You may make them
see-through, but add no other colours, not even plain white or black. Pick pairs
that keep text easy to read."""

RULES = """RULES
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

DESIGN_TEMPLATE = """You are a UI designer. Design one app screen as HTML and CSS.

WHAT TO DESIGN
{request}

{style}

{rules}
"""

ITERATE_TEMPLATE = """You are a UI designer. Change an app screen you made earlier.

THE USER'S FEEDBACK
{feedback}

Apply the feedback and keep everything else as it is. Reply with the whole
updated document, not only the parts you changed.

{style}

If the feedback disagrees with the style, follow the feedback.

{rules}

CURRENT SCREEN
{html}
"""


def _style_block(style: StyleSpec, only_these_colours: bool = False) -> str:
    palette = "\n".join(
        f"- {colour.hex} ({colour.weight:.0%})" for colour in style.palette
    )
    block = STYLE_BLOCK.format(
        palette=palette,
        mood=", ".join(style.mood_words),
        typography=style.typography,
        density=style.density,
        notes=style.notes,
    )
    if only_these_colours:
        block += "\n" + COLOUR_RULE
    return block


def build_design_prompt(
    style: StyleSpec, request: str, only_these_colours: bool = False
) -> str:
    return DESIGN_TEMPLATE.format(
        request=request,
        style=_style_block(style, only_these_colours),
        rules=RULES,
    )


def build_iterate_prompt(style: StyleSpec, html: str, feedback: str) -> str:
    return ITERATE_TEMPLATE.format(
        feedback=feedback, style=_style_block(style), rules=RULES, html=html
    )
