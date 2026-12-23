"""Loop generated speech through PulseAudio, PortAudio, speech decoding and X11."""

import asyncio, os, sys, time
from unittest.mock import patch


def editor():
    import tkinter as tk

    root = tk.Tk()
    root.geometry("960x640+0+0")
    root.overrideredirect(True)
    text = tk.Text(root, font=("DejaVu Sans", 20), wrap="none")
    text.pack(expand=True, fill="both")
    text.insert("1.0", "\n".join("Project notes " + str(i) for i in range(100)))
    text.mark_set("insert", "1.0")
    text.focus_force()

    def change(e):
        root.after_idle(
            lambda: print(
                "received",
                str(e.keysym),
                text.index("insert"),
                text.yview()[0],
                flush=True,
            )
        )

    text.bind("<KeyRelease>", change)
    text.bind("<Button-5>", change)
    root.update()
    print("ready", flush=True)
    root.mainloop()


async def run():
    if os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("SIGNAL_XVFB") != "1":
        raise RuntimeError("Use the isolated CI display only.")
    from agent import Agent, gui
    from PIL import ImageGrab
    from audio_test import pcm
    import sounddevice as sd

    print(sd.query_devices())
    app = await asyncio.create_subprocess_exec(
        "/usr/bin/python3", __file__, "editor", stdout=asyncio.subprocess.PIPE
    )
    jobs = []
    try:
        assert await asyncio.wait_for(app.stdout.readline(), 8) == b"ready\n"
        assert gui.size() == (960, 640)
        a = Agent(None)
        # The test runs in a private virtual display and only approves known navigation.
        allowed = ["move right", "move down", "page down", "page up"]

        def approve(text, buttons):
            return "y" if text == f"Approve {expected} in the current window?" else "n"

        with patch.object(gui, "screenshot", ImageGrab.grab), patch.object(
            gui, "confirm", side_effect=approve
        ):
            jobs = [
                asyncio.create_task(f())
                for f in (a.observe, a.infer, a.execute, a.listen)
            ]
            await asyncio.wait_for(a.audio_ready.wait(), 8)
            await asyncio.sleep(1)
            previous = 0
            for expected, key in zip(allowed, ["Right", "Down", "Next", "Prior"]):
                samples = pcm(expected)
                proc = await asyncio.create_subprocess_exec(
                    "pacat",
                    "--playback",
                    "--raw",
                    "--format=s16le",
                    "--rate=16000",
                    "--channels=1",
                    "--latency-msec=40",
                    "--device=signal",
                    stdin=asyncio.subprocess.PIPE,
                )
                start = time.perf_counter()
                await proc.communicate(samples)
                assert proc.returncode == 0
                response = (
                    (await asyncio.wait_for(app.stdout.readline(), 7)).decode().split()
                )
                delay = round(
                    (time.perf_counter() - start - len(samples) / 32000) * 1000
                )
                print(
                    "Editor event",
                    expected,
                    response,
                    "ms after nominal audio",
                    delay,
                    flush=True,
                )
                assert response[:2] == ["received", key] and a.intent == expected
                if key == "Right":
                    assert response[2] == "1.1"
                if key == "Down":
                    assert response[2] == "2.1"
                if key == "Next":
                    assert float(response[3]) > previous
                if key == "Prior":
                    assert float(response[3]) < previous
                previous = float(response[3])
                await asyncio.sleep(0.6)
    finally:
        for task in jobs:
            task.cancel()
        for result in await asyncio.gather(*jobs, return_exceptions=True):
            if isinstance(result, Exception):
                print("Worker failure", repr(result))
        if app.returncode is None:
            app.terminate()
        await app.wait()


if __name__ == "__main__":
    if sys.argv[1:] == ["editor"]:
        editor()
    else:
        asyncio.run(run())
