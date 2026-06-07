from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent


def load_local_env():
    for name in ('.env', '.env.local'):
        path = BASE_DIR / name
        if path.exists():
            load_dotenv(path, override=True)
