from pathlib import Path

APP_NAME = "TraceBox OSINT"
VERSION = "0.1.0"
HOST = "127.0.0.1"
PORT = 8000

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "tracebox.db"
WEB_DIR = BASE_DIR / "web"

DEFAULT_TIMEOUT = 10
USER_AGENT = "TraceBox-OSINT/0.1 (Authorized Open-Source Research)"