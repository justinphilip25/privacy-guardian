"""Encrypted vault logic (zero-knowledge credential storage)."""
import os
import json
import base64
import datetime
import sqlite3
from core.crypto import encrypt, decrypt, secure_clear
from db.database import get_conn, log_action, VAULT_DIR

ITEM_TYPES = ["password", "note", "apikey", "file"]


def _enc(s: str, key: bytes) -> bytes:
    return encrypt(s.encode("utf-8"), key) if s else b""


def _dec(b: bytes, key: bytes) -> str:
    if not b:
        return ""
    try:
        return decrypt(b, key).decode("utf-8")
    except Exception:
        return "[decryption failed]"


def add_item(key, item_type, title, secret, username="", url="", category="General"):
    conn = get_conn()
    conn.execute(
        "INSERT INTO vault_items (item_type, title_enc, username_enc, secret_enc, url_enc, category, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?)",
        (item_type, _enc(title, key), _enc(username, key), _enc(secret, key), _enc(url, key), category,
         datetime.datetime.now().isoformat(), datetime.datetime.now().isoformat())
    )
    conn.commit()
    conn.close()
    log_action("vault_add", f"Added {item_type}: {title}")
    return True


def list_items(key, category=None):
    conn = get_conn()
    if category and category != "All":
        rows = conn.execute("SELECT * FROM vault_items WHERE category=?", (category,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM vault_items").fetchall()
    conn.close()
    out = []
    for r in rows:
        out.append({
            "id": r["id"],
            "type": r["item_type"],
            "title": _dec(r["title_enc"], key),
            "username": _dec(r["username_enc"], key),
            "secret": _dec(r["secret_enc"], key),
            "url": _dec(r["url_enc"], key),
            "category": r["category"],
            "created": r["created_at"],
        })
    return out


def get_item(key, item_id):
    conn = get_conn()
    r = conn.execute("SELECT * FROM vault_items WHERE id=?", (item_id,)).fetchone()
    conn.close()
    if not r:
        return None
    return {
        "id": r["id"],
        "type": r["item_type"],
        "title": _dec(r["title_enc"], key),
        "username": _dec(r["username_enc"], key),
        "secret": _dec(r["secret_enc"], key),
        "url": _dec(r["url_enc"], key),
        "category": r["category"],
    }


def update_item(key, item_id, title=None, secret=None, username=None, url=None, category=None):
    item = get_item(key, item_id)
    if not item:
        return False
    title = title if title is not None else item["title"]
    secret = secret if secret is not None else item["secret"]
    username = username if username is not None else item["username"]
    url = url if url is not None else item["url"]
    category = category if category is not None else item["category"]
    conn = get_conn()
    conn.execute(
        "UPDATE vault_items SET title_enc=?, username_enc=?, secret_enc=?, url_enc=?, category=?, updated_at=? WHERE id=?",
        (_enc(title, key), _enc(username, key), _enc(secret, key), _enc(url, key), category,
         __import__("datetime").datetime.now().isoformat(), item_id)
    )
    conn.commit()
    conn.close()
    log_action("vault_update", f"Updated item {item_id}")
    return True


def delete_item(item_id):
    conn = get_conn()
    conn.execute("DELETE FROM vault_items WHERE id=?", (item_id,))
    conn.commit()
    conn.close()
    log_action("vault_delete", f"Deleted item {item_id}")
    return True


def search_items(key, query):
    items = list_items(key)
    q = query.lower()
    return [i for i in items if q in i["title"].lower() or q in i["username"].lower() or q in i["category"].lower()]


def add_file(key, file_path, title=None, category="Files"):
    """Encrypt a file and store it in the vault folder."""
    if not os.path.exists(file_path):
        return False
    with open(file_path, "rb") as f:
        data = f.read()
    enc = encrypt(data, key)
    fname = base64.urlsafe_b64encode(os.urandom(12)).decode() + ".enc"
    out_path = os.path.join(VAULT_DIR, fname)
    with open(out_path, "wb") as f:
        f.write(enc)
    # secure delete original
    _secure_delete(file_path)
    title = title or os.path.basename(file_path)
    add_item(key, "file", title, f"[file:{fname}]", category=category)
    log_action("vault_file", f"Encrypted file: {title}")
    return True


def _secure_delete(path):
    """Overwrite file with zeros then delete."""
    try:
        size = os.path.getsize(path)
        with open(path, "wb") as f:
            f.write(b"\x00" * size)
            f.flush()
            os.fsync(f.fileno())
        os.remove(path)
    except Exception:
        try:
            os.remove(path)
        except Exception:
            pass


def export_vault(key, out_path):
    """Export all items as encrypted JSON backup."""
    items = list_items(key)
    payload = json.dumps(items, indent=2).encode()
    enc = encrypt(payload, key)
    with open(out_path, "wb") as f:
        f.write(enc)
    log_action("vault_export", f"Exported to {out_path}")
    return True


def import_vault(key, in_path):
    """Import items from encrypted backup."""
    with open(in_path, "rb") as f:
        enc = f.read()
    data = json.loads(decrypt(enc, key).decode())
    for item in data:
        add_item(key, item.get("type", "note"), item["title"], item.get("secret", ""),
                 item.get("username", ""), item.get("url", ""), item.get("category", "General"))
    log_action("vault_import", f"Imported from {in_path}")
    return len(data)
