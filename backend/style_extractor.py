"""Measure a board's colours from its pixels."""

from style_spec import Colour
from io import BytesIO
from PIL import Image
from sklearn.cluster import KMeans
import numpy as np


def extract_palette(images: list[bytes], k: int = 8) -> list[Colour]:
    """Find the k main colours across all the images.

    images: each one is the contents of an image file (the shrunk JPEGs
            stored in a session).
    k:      how many colours to group the pixels into.

    Returns a list of Colour(hex="#RRGGBB", weight=0 to 1), biggest weight
    first. A colour's weight is the share of all pixels in its group.
    """

    all_pixels = []

    for data in images:
        img = Image.open(BytesIO(data))
        rgb = img.convert("RGB")
        rgb.thumbnail((200, 200))
        array = np.asarray(rgb) 
        pixels = array.reshape(-1, 3)
        all_pixels.append(pixels)

    table = np.concatenate(all_pixels)
    print(table.shape)
    model = KMeans(n_clusters=k, random_state=0)
    model.fit(table)
    counts = np.bincount(model.labels_)
    shares = counts / len(model.labels_)
    
    colours = []
    for centre, share in zip(model.cluster_centers_, shares):
        hex_colour = "#{:02x}{:02x}{:02x}".format(int(centre[0]), int(centre[1]), int(centre[2]))
        colours.append(Colour(hex=hex_colour, weight=share))

    colours.sort(key=lambda c: c.weight, reverse=True)

    return colours
