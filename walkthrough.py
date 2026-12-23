"""Build a captioned walkthrough from real before/after screenshots and trial audio."""

from PIL import Image, ImageDraw, ImageFont
import json, subprocess
from pathlib import Path

rows = json.loads(Path("takes.json").read_text())
fps = 10
font = "/usr/share/fonts/truetype/dejavu/DejaVuSans"


def label(d, x, y, text, size, color="#f3f7f1", bold=False):
    d.text(
        (x, y),
        text,
        fill=color,
        font=ImageFont.truetype(font + ("-Bold" if bold else "") + ".ttf", size),
    )


def frame(title, subtitle, shot=None, lines=()):
    im = Image.new("RGB", (1280, 880), "#112f29")
    d = ImageDraw.Draw(im)
    label(
        d,
        60,
        32,
        "SIGNAL    /    SCOGO AI                                     SANTANA TILAK    •    COMPUTER USE",
        18,
        "#94e4bb",
        True,
    )
    if shot:
        label(d, 60, 76, title, 34, bold=True)
        label(d, 60, 130, subtitle, 22)
        im.paste(Image.open(shot).resize((990, 660)), (145, 190))
    else:
        label(d, 60, 215, title, 53, bold=True)
        label(d, 60, 308, subtitle, 28, "#94e4bb")
        for i, s in enumerate(lines):
            label(d, 60, 425 + 75 * i, s, 27)
    return im


segments = []
segments.append(
    (
        frame(
            "From voice to a browser click",
            "A walkthrough using recorded before and after frames",
            lines=[
                "01   Three generated voice commands enter an offline recognizer.",
                "02   The agent finds colored controls in Chromium screenshots.",
                "03   A fresh frame check precedes each browser mouse click.",
                "Watch the buttons move between commands.",
            ],
        ),
        65,
        b"",
    )
)
for i, r in enumerate(rows):
    c = r["expected"]
    audio = Path(f"take{i}.pcm").read_bytes()
    segments.append(
        (
            frame(
                f"0{i+1}   /   Listen for {c}",
                "The control positions come from the screenshot pixels.",
                f"take{i}-before.png",
            ),
            round(10 + r["from_start_ms"] / 100),
            bytes(32000) + audio,
        )
    )
    segments.append(
        (
            frame(
                f"Clicked {c}   ·   {r['after_audio_ms']} ms after audio",
                f"Decoded “{r['phrase']}”    /    Browser click at ({r['x']}, {r['y']})    /    Page confirmed",
                f"take{i}-after.png",
            ),
            34,
            b"",
        )
    )
segments.append(
    (
        frame(
            "What the timing covers",
            "Three recorded trials with generated speech in a controlled browser",
            lines=[
                "Each command took about 1.4–1.5 seconds to speak.",
                "The timer starts at the end of that audio and stops at the click.",
                "Desktop approval and the optional vision model are separate.",
                "See BENCHMARKS.md for the paired comparison.",
            ],
        ),
        70,
        b"",
    )
)
Path("sound.pcm").write_bytes(
    b"".join(a.ljust(n * 3200, b"\0") for _, n, a in segments)
)
proc = subprocess.Popen(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1280x880",
        "-r",
        "10",
        "-i",
        "-",
        "-f",
        "s16le",
        "-ar",
        "16000",
        "-ac",
        "1",
        "-i",
        "sound.pcm",
        "-c:v",
        "libx264",
        "-threads",
        "2",
        "-preset",
        "fast",
        "-crf",
        "23",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-movflags",
        "+faststart",
        "Scogo-Walkthrough.mp4",
    ],
    stdin=subprocess.PIPE,
)
for im, n, _ in segments:
    buf = im.tobytes()
    for _ in range(n):
        proc.stdin.write(buf)
proc.stdin.close()
assert proc.wait() == 0
Path("sound.pcm").unlink()
