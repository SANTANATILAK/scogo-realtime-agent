"""Offline streaming recognizer with a deliberately small action vocabulary."""

from navigation import ACTIONS
from pocketsphinx import Decoder, Endpointer


class Listener:
    def __init__(self, labels=()):
        self.ep = Endpointer(
            window=0.18, ratio=0.65, sample_rate=16000, frame_length=0.03
        )
        self.decoder = Decoder(lm=None, loglevel="ERROR")
        grammar = """#JSGF V1.0;
grammar controls;
public <command> = (click [the] (red | green | blue) [button]) | cancel | stop;
"""
        if labels:
            grammar = grammar.replace(
                " | cancel", " | " + " | ".join(ACTIONS) + " | cancel"
            )
            grammar = grammar.replace("blue)", "blue | " + " | ".join(labels) + ")")
        self.decoder.add_jsgf_string("controls", grammar)
        self.decoder.activate_search("controls")
        self.partial = ""

    def feed(self, block):
        before = self.ep.in_speech
        data = self.ep.process(block)
        if data is None:
            return
        if not before:
            yield ""
            self.decoder.start_utt()
            self.partial = ""
        self.decoder.process_raw(data, False, False)
        hyp = self.decoder.hyp()
        self.partial = hyp.hypstr if hyp else ""
        if not self.ep.in_speech:
            self.decoder.end_utt()
            hyp = self.decoder.hyp()
            if hyp and (hyp.hypstr.startswith("click ") or hyp.hypstr in ACTIONS):
                yield hyp.hypstr
