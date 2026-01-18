import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY not found in .env file")

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")
HISTORY_LIMIT = int(os.getenv("HISTORY_LIMIT", "30"))
TMP_DIR = os.path.join(os.path.dirname(__file__), "tmp")

# Создаём tmp директорию если её нет
os.makedirs(TMP_DIR, exist_ok=True)
