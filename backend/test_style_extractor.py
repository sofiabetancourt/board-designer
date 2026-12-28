from io import BytesIO

from PIL import Image

from style_extractor import extract_palette

RED = (255, 0, 0)
BLUE = (0, 0, 255)


def make_image(*stripes):
    """A PNG made of vertical stripes, given as (colour, width) pairs.

    PNG keeps colours exact. JPEG would change them slightly.
    """
    image = Image.new("RGB", (sum(width for _, width in stripes), 10))
    left = 0
    for colour, width in stripes:
        image.paste(colour, (left, 0, left + width, 10))
        left += width

    output = BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def as_dict(palette):
    return {colour.hex.upper(): colour.weight for colour in palette}


def test_half_red_half_blue_returns_red_and_blue():
    palette = extract_palette([make_image((RED, 10), (BLUE, 10))], k=2)

    assert as_dict(palette) == {"#FF0000": 0.5, "#0000FF": 0.5}


def test_biggest_colour_comes_first():
    palette = extract_palette([make_image((RED, 5), (BLUE, 15))], k=2)

    assert [colour.hex.upper() for colour in palette] == ["#0000FF", "#FF0000"]
    assert [colour.weight for colour in palette] == [0.75, 0.25]


def test_pixels_from_all_images_are_counted_together():
    small_red = make_image((RED, 10))
    big_blue = make_image((BLUE, 30))

    palette = extract_palette([small_red, big_blue], k=2)

    assert as_dict(palette) == {"#0000FF": 0.75, "#FF0000": 0.25}
