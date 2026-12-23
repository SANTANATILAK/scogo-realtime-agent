import asyncio, os, sys, types, unittest
from unittest.mock import AsyncMock, Mock

sys.modules["pyautogui"] = types.ModuleType("pyautogui")
from agent import Agent, Frame


class AgentTests(unittest.IsolatedAsyncioTestCase):
    async def test_cancel(self):
        a = Agent(None)
        a.task = asyncio.create_task(asyncio.sleep(10))
        a.submit("new")
        with self.assertRaises(asyncio.CancelledError):
            await a.task
        self.assertEqual(a.rev, 1)
        self.assertEqual(a.intent, "new")

    async def test_cache(self):
        os.environ["VISION_MODEL"] = "test"
        response = Mock()
        response.json.return_value = {
            "choices": [{"message": {"content": '{"action":"noop"}'}}]
        }
        client = Mock()
        client.post = AsyncMock(return_value=response)
        a = Agent(client)
        f = Frame("image", "digest", 100, 100)
        self.assertEqual(await a.predict(f, "test"), {"action": "noop"})
        await a.predict(f, "test")
        self.assertEqual(client.post.await_count, 1)

    async def test_stale_action(self):
        a = Agent(None)
        a.submit("new")
        a.actions.put_nowait(
            (Frame("", "", 100, 100), 0, {"action": "click", "x": 0.5, "y": 0.5}, 0)
        )
        task = asyncio.create_task(a.execute())
        await asyncio.sleep(0.01)
        self.assertFalse(task.done())
        self.assertTrue(a.actions.empty())
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)


from PIL import Image, ImageDraw
from vision import locate, requested


class Geometry(unittest.TestCase):
    def test_ambiguous(self):
        image = Image.new("RGB", (500, 300), "white")
        d = ImageDraw.Draw(image)
        self.assertIsNone(locate(image, "red"))
        d.rectangle((20, 10, 120, 80), fill="red")
        x, y = locate(image, "red")
        self.assertAlmostEqual(x, 0.14, delta=0.01)
        self.assertAlmostEqual(y, 0.15, delta=0.01)
        d.rectangle((280, 110, 380, 180), fill="red")
        self.assertIsNone(locate(image, "red"))

    def test_unsafe_intents(self):
        for text in (
            "click green then red",
            "do not click blue",
            "cancel",
            "click [42,20]",
        ):
            self.assertIsNone(requested(text))

    def test_regression_position(self):
        im = Image.new("RGB", (640, 480), "white")
        ImageDraw.Draw(im).rectangle((100, 100, 300, 220), fill="blue")
        x, y = locate(im, "blue")
        self.assertTrue(0.15 <= x <= 0.47 and 0.20 <= y <= 0.46)


class Safety(unittest.IsolatedAsyncioTestCase):
    async def test_invalid_coordinates(self):
        a = Agent(None)
        a.actions.put_nowait(
            (
                Frame("", "", 100, 100),
                0,
                {"action": "click", "x": [322, 279], "y": [322, 279]},
                0,
            )
        )
        task = asyncio.create_task(a.execute())
        await asyncio.sleep(0.01)
        self.assertFalse(task.done())
        self.assertTrue(a.actions.empty())
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)

    async def test_changed_frame_after_confirmation(self):
        from unittest.mock import patch
        import agent

        a = Agent(None)
        f = Frame("", "v1", 100, 100)
        a.actions.put_nowait((f, 0, {"action": "click", "x": 0.4, "y": 0.3}, 0))
        with patch.object(
            agent.gui, "confirm", return_value="y", create=True
        ), patch.object(
            agent, "capture", return_value=Frame("", "v2", 100, 100)
        ) as cap, patch.object(
            agent.gui, "click", create=True
        ) as click:
            task = asyncio.create_task(a.execute())
            for _ in range(100):
                await asyncio.sleep(0.01)
                if cap.called:
                    break
            cap.assert_called_once()
            await asyncio.sleep(0.02)
            self.assertFalse(task.done())
            click.assert_not_called()
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
