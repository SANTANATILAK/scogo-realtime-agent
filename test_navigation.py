"""Keep navigation bounded to the user's current explicit instruction."""

import asyncio, unittest
from unittest.mock import patch, Mock
from test_agent import Agent, Frame
import agent
from navigation import ACTIONS, navigate


class Navigation(unittest.IsolatedAsyncioTestCase):
    async def test_actions(self):
        a = Agent(None)
        frame = Frame("", "original", 300, 200)
        for phrase in ACTIONS:
            self.assertEqual(
                await a.predict(frame, phrase), {"action": "navigate", "phrase": phrase}
            )
        for bad in (
            "press enter",
            "run shell",
            "scroll down then save",
            "press control v",
        ):
            self.assertEqual(await a.predict(frame, bad), {"action": "noop"})
        gui = Mock()
        navigate(gui, "scroll down")
        gui.scroll.assert_called_once_with(-3)
        navigate(gui, "previous field")
        gui.hotkey.assert_called_once_with("shift", "tab")

    async def attempt(self, consent="y", changed=False, interrupt=False, forged=False):
        a = Agent(None)
        a.submit("move right")
        f = Frame("", "stable", 300, 200)
        a.actions.put_nowait(
            (
                f,
                a.rev,
                {"action": "navigate", "phrase": "move down" if forged else a.intent},
                0,
            )
        )
        rechecks = []

        def grab():
            rechecks.append(1)
            if interrupt:
                a.submit("")
            if changed or len(rechecks) == 1:
                return Frame("", "other", 300, 200)
            return f

        with patch.object(
            agent.gui, "confirm", return_value=consent, create=True
        ), patch.object(agent, "capture", side_effect=grab), patch.object(
            agent, "navigate"
        ) as send:
            task = asyncio.create_task(a.execute())
            await asyncio.sleep(1.1 if changed else 0.3)
            self.assertFalse(task.done())
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
            return send.call_count

    async def test_transient_caret(self):
        self.assertEqual(await self.attempt(), 1)

    async def test_changed_frame(self):
        self.assertEqual(await self.attempt(changed=True), 0)

    async def test_replaced_speech(self):
        self.assertEqual(await self.attempt(interrupt=True), 0)

    async def test_denied(self):
        self.assertEqual(await self.attempt(consent="n"), 0)

    async def test_wrong_instruction(self):
        self.assertEqual(await self.attempt(forged=True), 0)
