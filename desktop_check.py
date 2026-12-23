"""Integration fixture. Only run on a disposable GitHub Actions Xvfb display."""

import os, sys, asyncio, subprocess, time
from unittest.mock import patch


def window():
    import tkinter as tk

    root = tk.Tk()
    root.overrideredirect(True)
    root.geometry("960x640+0+0")
    root.configure(bg="white")
    for i, label in enumerate(("Search", "Settings", "Next")):
        button = tk.Button(
            root,
            text=label,
            font=("DejaVu Sans", 25, "bold"),
            fg="black",
            bg="white",
            activebackground="white",
            relief="flat",
            bd=0,
            highlightthickness=0,
            command=lambda value=label: print(value.lower(), flush=True),
        )
        button.place(x=90 + i * 210, y=70 + i * 180, width=300, height=100)
    root.update()
    print("ready", flush=True)
    root.mainloop()


async def run():
    if os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("SIGNAL_XVFB") != "1":
        raise RuntimeError("Only run under CI in an isolated Xvfb session.")
    from agent import Agent, gui
    from audio_test import pcm, blocks
    from speech import Listener
    from labels import VOICE_LABELS, command
    from PIL import ImageGrab

    app = await asyncio.create_subprocess_exec(
        "/usr/bin/python3", __file__, "window", stdout=asyncio.subprocess.PIPE
    )
    jobs = []
    try:
        assert await asyncio.wait_for(app.stdout.readline(), 8) == b"ready\n"
        assert gui.size() == (960, 640)
        a = Agent(None)
        decoder = Listener(VOICE_LABELS)
        # Real X11 capture and OS mouse events. Only the consent prompt is stubbed.
        with patch.object(gui, "screenshot", ImageGrab.grab), patch.object(
            gui, "confirm", return_value="y"
        ):
            jobs = [asyncio.create_task(f()) for f in (a.observe, a.infer, a.execute)]
            for label in ("search", "settings", "next"):
                audio = pcm("click " + label + " button")
                start = time.perf_counter()
                for i, b in enumerate(blocks(audio + bytes(32000))):
                    await asyncio.sleep(
                        max(0, start + (i + 1) * 0.03 - time.perf_counter())
                    )
                    for text in decoder.feed(b):
                        if text:
                            assert command(text) == label, (text, label)
                        a.submit(text)
                    if a.intent:
                        break
                assert a.intent
                event = (
                    (await asyncio.wait_for(app.stdout.readline(), 8)).decode().strip()
                )
                assert event == label, (event, label)
                print(
                    "Desktop received",
                    event,
                    "after audio ms",
                    round(
                        (time.perf_counter() - start - 0.3 - len(audio) / 32000) * 1000
                    ),
                    flush=True,
                )
                a.submit("")
                await asyncio.sleep(0.15)
    finally:
        for job in jobs:
            job.cancel()
        await asyncio.gather(*jobs, return_exceptions=True)
        if app.returncode is None:
            app.terminate()
        await app.wait()


if __name__ == "__main__":
    if sys.argv[1:] == ["window"]:
        window()
    else:
        asyncio.run(run())
