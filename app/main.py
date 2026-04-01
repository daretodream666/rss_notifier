import asyncio
import contextlib
import logging

from app.config import settings
from app.notifier import Notifier
from app.parser import RSSParser
from app.queue import Queue
from app.storage import Storage
from app.worker import Worker

logging.basicConfig(level=logging.INFO)


async def main():
    parser = RSSParser(settings.RSS_URL)
    storage = Storage()
    queue = Queue()
    notifier = Notifier(settings.TELEGRAM_TOKEN, settings.TELEGRAM_CHAT_ID)

    worker = Worker(queue, notifier)

    worker_task = asyncio.create_task(worker.run())

    try:
        while True:
            logging.info("Fetching RSS feed")
            posts = await parser.fetch()

            logging.info(f"Fetched {len(posts)} posts")

            for post in posts:
                try:
                    is_new = await storage.save_post(post)

                    if is_new:
                        await queue.publish(post)
                        logging.info(f"Published: {post.get('title')}")

                except Exception as e:
                    logging.exception(f"Error processing post: {e}")

            await asyncio.sleep(300)

    except asyncio.CancelledError:
        logging.info("Shutting down...")

    finally:
        worker_task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await worker_task


if __name__ == "__main__":
    asyncio.run(main())
