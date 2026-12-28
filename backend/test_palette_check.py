from palette_check import check_palette, find_colours
from style_spec import Colour

PINK_AND_BLACK = [Colour(hex="#FF88CC", weight=0.5), Colour(hex="#000000", weight=0.5)]


def page(css, body=""):
    return f"<!DOCTYPE html><html><style>{css}</style><body>{body}</body></html>"


def test_reports_the_share_of_colours_in_the_palette():
    html = page("body { color: #000; background: #ff88cc; border-color: white }"
                "a { color: #00ff00 }")

    percent, outside = check_palette(html, PINK_AND_BLACK)

    assert percent == 50
    assert outside == ["#00ff00", "#ffffff"]


def test_the_same_colour_written_differently_counts_once():
    html = page("a { color: black; background: rgba(0, 0, 0, 0.2); fill: #000000 }")

    assert find_colours(html) == {(0, 0, 0)}


def test_reads_inline_styles_and_svg_drawings():
    html = page("", '<p style="color: hsl(0, 100%, 50%)">x</p><svg fill="blue"></svg>')

    assert find_colours(html) == {(255, 0, 0), (0, 0, 255)}


def test_ignores_text_that_only_looks_like_a_colour():
    css = (".red { white-space: nowrap; font-family: 'Arial Black';"
           " color: var(--soft-pink); background: transparent }")

    assert find_colours(page(css, "<p>Order #123456 is green</p>")) == set()


def test_a_page_with_no_colours_has_no_score():
    assert check_palette(page("p { margin: 0 }"), PINK_AND_BLACK) == (None, [])
