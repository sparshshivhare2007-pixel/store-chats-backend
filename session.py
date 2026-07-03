from telethon import TelegramClient
import asyncio

async def generate_session():
    client = TelegramClient('session_name', API_ID, API_HASH)
    await client.start()
    string_session = client.session.save()
    print(f"YOUR STRING SESSION: {string_session}")
    await client.disconnect()

asyncio.run(generate_session())
