import asyncio
import logging


class Worker:
    """
    Consumes messages from queue and sends notifications.
    """

    def __init__(self, queue, notifier):
        self.queue = queue
        self.notifier = notifier

    async def run(self):
        logging.info("Worker started")

        try:
            async for message in self.queue.consume():
                try:
                    await self.notifier.send(message)
                    logging.info(f"Sent: {message.get('title')}")

                except Exception as e:
                    logging.exception(f"Failed to send message: {e}")

        except asyncio.CancelledError:
            logging.info("Worker stopped")
            raise
