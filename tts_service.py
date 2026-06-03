import edge_tts
import os
import uuid
from config import TEMP_DIR

# Голоса для разных языков
VOICES = {
    "ru": "ru-RU-SvetlanaNeural",
    "en": "en-US-JennyNeural",
}

async def text_to_speech(text: str, lang: str = "ru") -> str:
    """
    Принимает текст и язык, возвращает путь к аудиофайлу.
    """
    voice = VOICES.get(lang, VOICES["ru"])
    
    # Создаём уникальное имя файла
    filename = f"{uuid.uuid4()}.mp3"
    filepath = os.path.join(TEMP_DIR, filename)
    
    # Синтез речи
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(filepath)
    
    return filepath

def delete_file(filepath: str):
    """
    Удаляет временный файл после отправки.
    """
    if os.path.exists(filepath):
        os.remove(filepath)