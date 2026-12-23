"""Real audio -> offline decoder -> screenshot pixels -> isolated Chromium mouse."""

import asyncio, io, os, time, statistics, json, argparse
from pathlib import Path
from playwright.async_api import async_playwright
from PIL import Image
from audio_test import pcm, blocks
from speech import Listener
from vision import requested, locate

clock = time.perf_counter
width, height = 1080, 720


async def trial(page, listener, audio, color, mode, record=None):
    if record:
        await page.click("#move")
        await page.evaluate(
            """document.getElementById('readout').textContent='Offline decoder listening · generated voice sample'"""
        )
    await page.mouse.move(5, 5)
    await page.evaluate("document.activeElement.blur()")
    previous = await page.locator("#recent").inner_text()
    if record:
        await page.screenshot(path=f"{record}-before.png")
    slot = None

    async def look():
        nonlocal slot
        while True:
            start = clock()
            shot = await page.screenshot(caret="initial")
            if slot and slot[0] == shot:
                await asyncio.sleep(0.01)
                continue
            positions = await asyncio.to_thread(analyze, shot)
            slot = (shot, positions)
            await asyncio.sleep(max(0, 1 / 30 - clock() + start))

    task = asyncio.create_task(look()) if mode == "overlap" else None
    try:
        t0 = clock()
        # 300ms silence prefix, then 30ms chunks delivered at real-time cadence
        endpoint = t0 + 0.30 + len(audio) / 32000
        text = ""
        for i, block in enumerate(blocks(audio)):
            await asyncio.sleep(max(0, t0 + (i + 1) * 0.03 - clock()))
            for msg in listener.feed(block):
                text = msg
            if text:
                break
        final = clock()
        if requested(text) != color:
            raise AssertionError((text, color))
        if task:
            while slot is None:
                if task.done():
                    await task
                await asyncio.sleep(0.005)
            # Freeze the last complete observation. Avoid another background
            # screenshot contending with the final freshness capture.
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
            shot, positions = slot
        else:
            shot = await page.screenshot(caret="initial")
            positions = await asyncio.to_thread(analyze, shot)
        point = positions[requested(text)]
        if not point:
            raise AssertionError("Missing or ambiguous target")
        fresh = await page.screenshot(caret="initial")
        if fresh != shot:
            raise AssertionError("Stale screen")
        await page.mouse.click(point[0] * width, point[1] * height)
        done = clock()
        result = await page.locator("#recent").inner_text()
        if result == previous or "· " + color + " " not in result:
            raise AssertionError(result)
        if record:
            await page.evaluate(
                "(phrase)=>document.getElementById('phrase').value=phrase", text
            )
            await page.screenshot(path=f"{record}-after.png")
            Path(f"{record}.pcm").write_bytes(audio)
        return dict(
            mode=mode,
            phrase=text,
            expected=color,
            x=round(point[0] * width),
            y=round(point[1] * height),
            audio_ms=round(len(audio) / 32),
            after_audio_ms=round((done - endpoint) * 1000, 1),
            after_decode_ms=round((done - final) * 1000, 1),
            from_start_ms=round((done - t0 - 0.30) * 1000, 1),
        )
    finally:
        if task:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)


def analyze(shot):
    im = Image.open(io.BytesIO(shot))
    return {c: locate(im, c) for c in ("blue", "red", "green")}


async def run(n, record):
    listener = Listener()
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=os.getenv("CHROME_BIN"))
        print(browser.version, flush=True)
        page = await browser.new_page(viewport=dict(width=width, height=height))
        await page.goto(Path(__file__).with_name("index.html").as_uri())
        results = []
        for i in range(n):
            if not record:
                await page.click("#move")
            color = ["blue", "green", "red"][i % 3]
            voice = ["slt", "kal", "rms"][i // 3 % 3]
            audio = pcm("click the " + color + " button", voice)
            for mode in (
                ["overlap"]
                if record
                else (
                    ["sequential", "overlap"]
                    if i % 2 == 0
                    else ["overlap", "sequential"]
                )
            ):
                if not record:
                    await page.evaluate("active=''; draw(); cancel('Listening')")
                row = await asyncio.wait_for(
                    trial(
                        page,
                        listener,
                        audio,
                        color,
                        mode,
                        f"take{i}" if record else None,
                    ),
                    12,
                )
                row["voice"] = voice
                results.append(row)
                print(row, flush=True)
        await browser.close()
    Path("takes.json" if record else "results.json").write_text(
        json.dumps(results, indent=2) + "\n"
    )
    for m in ("sequential", "overlap"):
        for field in ("after_audio_ms", "after_decode_ms", "from_start_ms"):
            v = [r[field] for r in results if r["mode"] == m]
            if v:
                print(m, field, statistics.median(v), max(v))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=9)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    asyncio.run(run(args.n, args.record))
