import asyncio, os, sys, types, unittest
from unittest.mock import AsyncMock, Mock
sys.modules["pyautogui"]=types.ModuleType("pyautogui")
from agent import Agent, Frame

class AgentTests(unittest.IsolatedAsyncioTestCase):
    async def test_cancel(self):
        a=Agent(None)
        a.task=asyncio.create_task(asyncio.sleep(10))
        a.submit("new")
        with self.assertRaises(asyncio.CancelledError):
            await a.task
        self.assertEqual(a.rev,1)
        self.assertEqual(a.intent,"new")
    async def test_cache(self):
        os.environ["VISION_MODEL"]="test"
        response=Mock()
        response.json.return_value={"choices":[{"message":{"content":'{"action":"noop"}'}}]}
        client=Mock()
        client.post=AsyncMock(return_value=response)
        a=Agent(client)
        f=Frame("image","digest",100,100)
        self.assertEqual(await a.predict(f,"test"),{"action":"noop"})
        await a.predict(f,"test")
        self.assertEqual(client.post.await_count,1)
    async def test_stale_action(self):
        a=Agent(None)
        a.submit("new")
        a.actions.put_nowait((Frame("","",100,100),0,{"action":"click","x":.5,"y":.5},0))
        task=asyncio.create_task(a.execute())
        await asyncio.sleep(.01)
        self.assertFalse(task.done())
        self.assertTrue(a.actions.empty())
        task.cancel()
        await asyncio.gather(task,return_exceptions=True)

if __name__=="__main__":unittest.main()
