"""Run on a test desktop with a configured vision endpoint. No clicks."""

import asyncio, os, statistics, time
import httpx
from agent import Agent, capture


async def main():
    async with httpx.AsyncClient(
        base_url=os.environ["VISION_BASE_URL"].rstrip("/"),
        headers={"Authorization": "Bearer " + os.environ.get("VISION_API_KEY", "")},
        timeout=300,
    ) as client:
        a = Agent(client)
        intent = os.environ.get("AGENT_INTENT", "Locate the blue button")
        await a.predict(await asyncio.to_thread(capture), intent)
        observer = asyncio.create_task(a.observe())
        try:
            for mode in ("sequential", "latest-frame"):
                values = []
                for _ in range(10):
                    a.cache.clear()
                    start = time.perf_counter()
                    if mode == "sequential":
                        frame = await asyncio.to_thread(capture)
                    else:
                        while a.latest is None:
                            await asyncio.sleep(0.01)
                        frame = a.latest
                    await a.predict(frame, intent)
                    values.append((time.perf_counter() - start) * 1000)
                print(
                    mode,
                    "n=10",
                    "median_ms",
                    round(statistics.median(values), 1),
                    "max_ms",
                    round(max(values), 1),
                    "under_1s",
                    sum(v < 1000 for v in values),
                )
        finally:
            observer.cancel()
            await asyncio.gather(observer, return_exceptions=True)


if __name__ == "__main__":
    asyncio.run(main())
