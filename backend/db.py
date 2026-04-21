import sqlite3
import os
from dotenv import load_dotenv

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(dotenv_path=os.path.join(_ROOT, ".env"))

_DEFAULT_DB = os.path.join(_ROOT, "data.db")
DATA_DB = os.path.abspath(os.getenv("DATA_DB_PATH", _DEFAULT_DB))


def get_conn() -> sqlite3.Connection:
    """Read-only connection to compensation data."""
    return sqlite3.connect(f"file:{DATA_DB}?mode=ro", uri=True, check_same_thread=False)


def query(sql: str, params: tuple = ()) -> list[dict]:
    with get_conn() as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.execute(sql, params)
        return [dict(r) for r in cur.fetchall()]
