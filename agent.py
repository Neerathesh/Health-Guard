"""AI agent (Google Gemini) with safety rules first and the offline bot as backup."""
import os
import re
from pathlib import Path

import bot

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
LATEST = {}  # filled by website.py
SYSTEM = (
    "You are the HealthGuard assistant. Answer any question briefly in plain text, "
    "without markdown, in the user's language. For health questions give general "
    "information and safe home care, never a diagnosis, prescription or dose. "
    "Say when to see a doctor, and tell the user to call 112 for emergencies. "
    "Be extra careful about children and pregnancy. The watch readings are simulated."
)
chat = None


def get_latest_readings() -> dict:
    """Return the latest (simulated) watch readings and their safety level."""
    return LATEST or {"note": "No readings yet"}


def api_key():
    path = Path(__file__).with_name("key.txt")
    if path.exists():
        return path.read_text(encoding="utf-8-sig").strip()
    return os.getenv("GEMINI_API_KEY")


def reply(message):
    global chat
    text = message.lower().replace("’", "'")
    if re.search(bot.SELF_HARM, text) or re.search(bot.EMERGENCY, text):
        return bot.reply(message)
    try:
        if chat is None:
            from google import genai
            from google.genai import types
            client = genai.Client(api_key=api_key())
            chat = client.chats.create(model=MODEL, config=types.GenerateContentConfig(
                system_instruction=SYSTEM, tools=[get_latest_readings]))
            reply.client = client  # keep the connection open
        return chat.send_message(message).text or bot.reply(message)
    except Exception as e:
        print("AI agent unavailable:", e)
        return "(Offline mode) " + bot.reply(message)
