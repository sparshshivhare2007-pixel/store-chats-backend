import asyncio
from telethon import TelegramClient, events
from pymongo import MongoClient
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

# ---------- CONFIGURATION ----------
API_ID = int(os.getenv('API_ID'))        # 1234567
API_HASH = os.getenv('API_HASH')         # 'a1b2c3d4...'
STRING_SESSION = os.getenv('STRING_SESSION')  # '1BQANV...'

# MongoDB Connection
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
client = MongoClient(MONGO_URI)
db = client['telegram_chat_bot']
messages_collection = db['messages']
replies_collection = db['replies']   # Alag se replies store karega

# Telethon Client
client_telethon = TelegramClient(STRING_SESSION, API_ID, API_HASH)

# ---------- MESSAGE HANDLER ----------
@client_telethon.on(events.NewMessage)
async def handle_new_message(event):
    """Har naye message ko process karega"""
    
    # Sirf apne messages capture karega (tu khud type kare toh)
    if event.sender_id == (await client_telethon.get_me()).id:
        message_data = {
            "user_id": event.sender_id,
            "chat_id": event.chat_id,
            "message": event.raw_text,
            "timestamp": datetime.now(),
            "is_reply": bool(event.is_reply),
            "reply_to_msg_id": event.reply_to_msg_id if event.is_reply else None,
            "chat_type": "group" if event.is_group else "private"
        }
        
        # Database mein store karega
        result = messages_collection.insert_one(message_data)
        
        # Debug Print - Console mein dikhayega
        print("\n" + "="*50)
        print("📝 NEW MESSAGE CAPTURED!")
        print("="*50)
        print(f"Chat ID: {event.chat_id}")
        print(f"Message: {event.raw_text}")
        print(f"Is Reply: {event.is_reply}")
        if event.is_reply:
            print(f"Reply to ID: {event.reply_to_msg_id}")
        print(f"Timestamp: {datetime.now()}")
        print(f"DB ID: {result.inserted_id}")
        print("="*50 + "\n")
        
        return
    
    # ---------- JAB KOI TERA REPLY KARE ----------
    if event.is_reply:
        # Check karega ki reply kiska kiya gaya hai
        replied_msg = await event.get_reply_message()
        if replied_msg.sender_id == (await client_telethon.get_me()).id:
            # Kisine tera reply kiya hai!
            reply_data = {
                "my_original_msg": replied_msg.raw_text,
                "my_msg_id": replied_msg.id,
                "other_user_msg": event.raw_text,
                "other_user_id": event.sender_id,
                "chat_id": event.chat_id,
                "timestamp": datetime.now()
            }
            
            # Database mein store karega
            result = replies_collection.insert_one(reply_data)
            
            # Debug Print - Console mein dikhayega
            print("\n" + "💬"*25)
            print("🔔 SOMEONE REPLIED TO YOUR MESSAGE!")
            print("💬"*25)
            print(f"Your Msg: {replied_msg.raw_text}")
            print(f"Reply by: {event.sender_id}")
            print(f"Reply Msg: {event.raw_text}")
            print(f"Chat ID: {event.chat_id}")
            print(f"DB ID: {result.inserted_id}")
            print("💬"*25 + "\n")
            
            # Aur agar tu chahe toh auto-reply bhi de sakta hai!
            # await event.reply("Thanks for replying! 😊")

# ---------- MAIN FUNCTION ----------
async def main():
    print("🤖 Bot Starting...")
    print("📡 Connected to Telegram")
    print("💾 MongoDB Connected")
    print("👀 Listening for messages...\n")
    
    await client_telethon.start()
    await client_telethon.run_until_disconnected()

if __name__ == "__main__":
    asyncio.run(main())
