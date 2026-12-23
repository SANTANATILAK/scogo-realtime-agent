"""Exercise the expanded vocabulary with a new decoder per utterance."""

from audio_test import pcm, blocks
from labels import VOICE_LABELS, command
from speech import Listener
from vision import COLORS


def run():
    for target in (*VOICE_LABELS, *COLORS):
        decoder = Listener(VOICE_LABELS)
        data = pcm("click " + target + " button") + bytes(32000)
        heard = [
            command(text) for b in blocks(data) for text in decoder.feed(b) if text
        ]
        print(target, heard, flush=True)
        if heard != [target]:
            raise AssertionError((target, heard))


if __name__ == "__main__":
    run()
