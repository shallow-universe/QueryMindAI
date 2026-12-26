from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_PATH = BASE_DIR / "data" / "amazon.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

DEFAULT_MODEL = "qwen3:1.7b"
MODEL_TEMPERATURE = 0