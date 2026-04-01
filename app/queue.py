import asyncio


class Queue:
    """
    Async in-memory queue abstraction.
    """

    def __init__(self):
        self._queue = asyncio.Queue()

    async def publish(self, message: dict):
        await self._queue.put(message)

    async def consume(self):
        while True:
            msg = await self._queue.get()
            yield msg