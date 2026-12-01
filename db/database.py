"""Local SQLite database for vault items, audit log, and app config."""
import os
import sqlite3
import base64
from core.crypto import encrypt, decrypt, new_salt, derive_key

APP_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "PrivacyGuardian")
VAULT_DIR = os.path.join(APP_DIR, ".vault")
DB_PATH = os.path.join(APP_DIR, "config.enc")  # stored encrypted container; we use a plain sqlite for metadata + encrypted blobs
SQLITE_PATH = os.path.join(APP_DIR, "vault.db")


def ensure_dirs():
    os.makedirs(APP_DIR, exist_ok=True)
    os.makedirs(VAULT_DIR, exist_ok=True)
    # Hide the vault folder on Windows
    try:
        import ctypes
        ctypes.windll.kernel32.SetFileAttributesW(VAULT_DIR, 0x02 | 0x04)  # hidden + system
    except Exception:
        pass


def get_conn():
    ensure_dirs()
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS vault_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_type TEXT NOT NULL,
        title_enc BLOB NOT NULL,
        username_enc BLOB,
        secret_enc BLOB NOT NULL,
        url_enc BLOB,
        category TEXT,
        created_at TEXT,
        updated_at TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS audit_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        action TEXT NOT NULL,
        details TEXT,
        timestamp TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT
    )""")
    conn.commit()
    conn.close()


def log_action(action: str, details: str = ""):
    import datetime
    conn = get_conn()
    conn.execute("INSERT INTO audit_log (action, details, timestamp) VALUES (?,?,?)",
                 (action, details, datetime.datetime.now().isoformat()))
    conn.commit()
    conn.close()
