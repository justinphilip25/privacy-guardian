"""File protection - shredder and encryption."""
import os
import shutil
from core.crypto import encrypt, decrypt, new_salt, derive_key
from db.database import log_action


def shred_file(path, passes=3):
    """Securely delete a file by overwriting then removing."""
    if not os.path.exists(path):
        return False, "File not found"
    try:
        size = os.path.getsize(path)
        with open(path, "wb") as f:
            for _ in range(passes):
                f.seek(0)
                f.write(os.urandom(size))
                f.flush()
                os.fsync(f.fileno())
        os.remove(path)
        log_action("file_shredded", path)
        return True, "File securely deleted"
    except Exception as e:
        try:
            os.remove(path)
        except Exception:
            pass
        log_action("shred_failed", str(e))
        return False, str(e)


def shred_folder(path, passes=3):
    """Shred all files in a folder then remove folder."""
    count = 0
    for root, dirs, files in os.walk(path):
        for f in files:
            ok, _ = shred_file(os.path.join(root, f), passes)
            if ok:
                count += 1
    try:
        shutil.rmtree(path)
    except Exception:
        pass
    log_action("folder_shredded", f"{path} ({count} files)")
    return count


def encrypt_file(path, password, out_path=None):
    if not os.path.exists(path):
        return False, "File not found"
    salt = new_salt()
    key = derive_key(password, salt)
    with open(path, "rb") as f:
        data = f.read()
    enc = encrypt(data, key)
    out = out_path or (path + ".enc")
    with open(out, "wb") as f:
        f.write(salt + enc)
    log_action("file_encrypted", path)
    return True, out


def decrypt_file(path, password, out_path=None):
    if not os.path.exists(path):
        return False, "File not found"
    with open(path, "rb") as f:
        raw = f.read()
    salt, enc = raw[:16], raw[16:]
    key = derive_key(password, salt)
    try:
        data = decrypt(enc, key)
    except Exception:
        return False, "Wrong password or corrupted file"
    out = out_path or path.replace(".enc", "")
    with open(out, "wb") as f:
        f.write(data)
    log_action("file_decrypted", path)
    return True, out
