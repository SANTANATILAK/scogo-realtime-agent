"""Text grounding from pixels. A target must be unique and match a complete OCR line."""

import base64, csv, io, os, re, subprocess, threading
from PIL import Image

VOICE_LABELS = (
    "search",
    "settings",
    "help",
    "home",
    "back",
    "next",
    "open",
    "save",
    "close",
    "refresh",
    "profile",
    "reports",
    "calendar",
    "download",
    "new project",
    "go back",
)
_lock = threading.Lock()


def command(text):
    m = re.fullmatch(
        r"click (?:the )?([a-z][a-z0-9]*(?: [a-z0-9]+){0,4}?)(?: button)?[.!]?",
        text.lower().strip(),
    )
    if not m or any(
        x in m[1].split()
        for x in ("then", "and", "or", "stop", "cancel", "click", "not", "instead")
    ):
        return None
    return m[1]


def read_lines(im):
    buf = io.BytesIO()
    im.convert("L").save(buf, format="PNG")
    # One OCR subprocess at a time even when a previous request was cancelled.
    with _lock:
        result = subprocess.run(
            ["tesseract", "stdin", "stdout", "-l", "eng", "--psm", "11", "tsv"],
            input=buf.getvalue(),
            capture_output=True,
            check=True,
            timeout=4,
            env={**os.environ, "OMP_THREAD_LIMIT": "1"},
        )
    lines = {}
    for row in csv.DictReader(
        io.StringIO(result.stdout.decode()), delimiter="\t", quoting=csv.QUOTE_NONE
    ):
        if row["level"] != "5" or not row["text"]:
            continue
        key = tuple(row[k] for k in ("block_num", "par_num", "line_num"))
        x, y, w, h = map(int, [row[k] for k in ("left", "top", "width", "height")])
        lines.setdefault(key, []).append(
            (row["text"].lower(), float(row["conf"]), x, y, x + w, y + h)
        )
    return lines.values()


def find(lines, label, size):
    matches = []
    for words in lines:
        if " ".join(w[0] for w in words) != label:
            continue
        if min(w[1] for w in words) < 65:
            return None
        x = (min(w[2] for w in words) + max(w[4] for w in words)) / 2
        y = (min(w[3] for w in words) + max(w[5] for w in words)) / 2
        matches.append((x / size[0], y / size[1]))
    return matches[0] if len(matches) == 1 else None


def ground_label(encoded, label):
    with Image.open(io.BytesIO(base64.b64decode(encoded))) as im:
        xy = find(read_lines(im), label, im.size)
    return dict(action="click", x=xy[0], y=xy[1]) if xy else {"action": "noop"}
