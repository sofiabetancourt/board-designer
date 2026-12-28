"""Check how closely a design sticks to a palette."""

import colorsys
import re
from html.parser import HTMLParser

from PIL import ImageColor

from style_spec import Colour

# How far each of red, green and blue may be off and still count as a match.
TOLERANCE = 3

# CSS properties whose values can hold a colour. "--..." are CSS variables.
COLOUR_PROPERTY = re.compile(
    r"^(--.*|.*color|background.*|border.*|outline.*|.*shadow|fill|stroke|filter)$"
)
# Attributes that colour inline SVG drawings.
SVG_ATTRIBUTES = {"fill", "stroke", "stop-color", "flood-color"}

# A colour written as #abc / #aabbcc, rgb(...), hsl(...) or a name like "white".
COLOUR = re.compile(
    r"#(?:[0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4})(?![\w-])"
    r"|(?:rgb|hsl)a?\([^()]*\)"
    r"|(?<![\w#.-])(?:" + "|".join(ImageColor.colormap) + r")(?![\w(-])"
)

RGB = tuple[int, int, int]


class _CssCollector(HTMLParser):
    """Gathers the styling from a page, leaving out the visible text."""

    def __init__(self):
        super().__init__()
        self.css: list[str] = []
        self.in_style = False

    def handle_starttag(self, tag, attrs):
        self.in_style = tag == "style"
        for name, value in attrs:
            if name == "style" and value:
                self.css.append(value)
            elif name in SVG_ATTRIBUTES and value:
                self.css.append(f"{name}: {value}")

    def handle_endtag(self, tag):
        self.in_style = False

    def handle_data(self, data):
        if self.in_style:
            self.css.append(data)


def _to_rgb(text: str) -> RGB | None:
    """Turn one written colour into numbers. None if it is invisible or odd."""
    if text.startswith("#"):
        digits = text[1:]
        if len(digits) <= 4:  # short form: #abc means #aabbcc
            digits = "".join(d * 2 for d in digits)
        if len(digits) == 8 and digits[6:] == "00":  # fully see-through
            return None
        return ImageColor.getrgb("#" + digits[:6])

    if "(" not in text:  # a name such as "white"
        return ImageColor.getrgb(text)[:3]

    parts = re.findall(r"[\d.]+%?", text)
    if len(parts) < 3 or (len(parts) > 3 and float(parts[3].rstrip("%")) == 0):
        return None
    numbers = [float(part.rstrip("%")) for part in parts[:3]]
    if text.startswith("hsl"):
        hue, saturation, lightness = numbers
        rgb = colorsys.hls_to_rgb(hue / 360, lightness / 100, saturation / 100)
        return tuple(round(value * 255) for value in rgb)
    return tuple(
        round(number * 2.55) if part.endswith("%") else round(number)
        for number, part in zip(numbers, parts)
    )


def find_colours(html: str) -> set[RGB]:
    """Every different colour used in the page's styling."""
    collector = _CssCollector()
    collector.feed(html)
    css = ";".join(collector.css).lower()
    css = re.sub(r"/\*.*?\*/", " ", css, flags=re.DOTALL)  # comments

    found = set()
    for name, value in re.findall(r"([-\w]+)\s*:\s*([^;{}]+)", css):
        if not COLOUR_PROPERTY.match(name):
            continue
        # A variable's name, such as var(--soft-pink), is not itself a colour.
        value = re.sub(r"--[-\w]+|url\([^)]*\)", " ", value)
        for text in COLOUR.findall(value):
            rgb = _to_rgb(text)
            if rgb is not None:
                found.add(rgb)
    return found


def check_palette(html: str, palette: list[Colour]) -> tuple[float | None, list[str]]:
    """Return (percent of the page's colours in the palette, the ones outside).

    The percent is None if the page sets no colours at all.
    """
    allowed = [ImageColor.getrgb(colour.hex) for colour in palette]
    used = find_colours(html)
    outside = [
        "#{:02x}{:02x}{:02x}".format(*rgb)
        for rgb in used
        if not any(
            all(abs(a - b) <= TOLERANCE for a, b in zip(rgb, other))
            for other in allowed
        )
    ]
    if not used:
        return None, []
    return 100 * (len(used) - len(outside)) / len(used), sorted(outside)
