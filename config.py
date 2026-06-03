import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
MAX_TEXT_LENGTH = 1000
TEMP_DIR = "temp_audio"