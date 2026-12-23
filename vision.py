"""Locate a unique saturated rectangular control in actual screenshot pixels."""

import re, base64, io
from PIL import Image, ImageDraw, ImageChops

COLORS = ("blue", "red", "green")


def requested(text):
    match = re.fullmatch(
        r"click (?:the )?(?:center of the )?(blue|red|green)(?: button| rectangle)?[.!]?",
        text.strip().lower(),
    )
    return match[1] if match else None


def locate(image, color):
    if color not in COLORS:
        return None
    im = image.convert("RGB")
    im.thumbnail((480, 320))
    r, g, b = im.split()
    primary, other, last = {"blue": (b, r, g), "red": (r, b, g), "green": (g, r, b)}[
        color
    ]
    mask = ImageChops.subtract(primary, ImageChops.lighter(other, last)).point(
        lambda x: 255 if x > 62 else 0
    )
    # Flood fill connected regions. Ignore noise and reject ambiguous targets.
    mask = mask.convert("L")
    centers = []
    px = mask.load()
    for y in range(mask.height):
        for x in range(mask.width):
            if px[x, y] != 255:
                continue
            stack = [(x, y)]
            px[x, y] = 0
            l = t = 10000
            right = bottom = count = 0
            while stack:
                i, j = stack.pop()
                count += 1
                l, t, right, bottom = (
                    min(l, i),
                    min(t, j),
                    max(right, i),
                    max(bottom, j),
                )
                for u, v in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if 0 <= u < mask.width and 0 <= v < mask.height and px[u, v]:
                        px[u, v] = 0
                        stack.append((u, v))
            w, h = right - l + 1, bottom - t + 1
            if (
                w >= 12
                and h >= 7
                and count >= 0.65 * w * h
                and w * h < 0.6 * mask.width * mask.height
            ):
                centers.append(
                    (
                        (l + right + 1) / (2 * mask.width),
                        (t + bottom + 1) / (2 * mask.height),
                    )
                )
                if len(centers) > 1:
                    return None
    return centers[0] if centers else None


def ground(encoded, color):
    with Image.open(io.BytesIO(base64.b64decode(encoded))) as im:
        point = locate(im, color)
    return dict(action="click", x=point[0], y=point[1]) if point else {"action": "noop"}
