"""Exercise the expanded vocabulary with a new decoder per utterance."""

from audio_test import pcm, blocks
from labels import VOICE_LABELS, command
from speech import Listener
from vision import COLORS
from navigation import ACTIONS


def run():
    for target in (*VOICE_LABELS, *COLORS,*ACTIONS):
        decoder = Listener(VOICE_LABELS)
        data = pcm(target if target in ACTIONS else "click " + target + " button") + bytes(32000)
        heard = [
            (text if text in ACTIONS else command(text)) for b in blocks(data) for text in decoder.feed(b) if text
        ]
        print(target, heard, flush=True)
        if heard != [target]:
            raise AssertionError((target, heard))


if __name__ == "__main__":
    run()
