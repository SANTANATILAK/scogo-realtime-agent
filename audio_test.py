import subprocess
from speech import Listener


def pcm(text, voice="slt"):
    return subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            f"flite=text={text}:voice={voice}",
            "-ar",
            "16000",
            "-ac",
            "1",
            "-f",
            "s16le",
            "-",
        ]
    )


def blocks(audio):
    data = bytes(960 * 10) + audio + bytes(960 * 16)
    for i in range(0, len(data) - 959, 960):
        yield data[i : i + 960]


if __name__ == "__main__":
    listener = Listener()
    for voice in ["slt", "kal", "rms"]:
        for c in ["blue", "green", "red"]:
            a = pcm("click the " + c + " button", voice)
            print(
                voice,
                c,
                len(a) / 32000,
                [v for b in blocks(a) for v in listener.feed(b)],
            )
