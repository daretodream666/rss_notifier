import httpx


class Notifier:
    def __init__(self, token, chat_id):
        self.url = f"https://api.telegram.org/bot{token}/sendMessage"
        self.chat_id = chat_id

    async def send(self, post):
        text = f"{post['title']}\n{post['link']}"

        async with httpx.AsyncClient(timeout=10) as client:
            await client.post(self.url, json={"chat_id": self.chat_id, "text": text})
