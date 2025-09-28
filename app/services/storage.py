from pathlib import Path
from werkzeug.utils import secure_filename
import hashlib

BASE = Path("/app/storage")

def safe_path(sub: str, name: str) -> str:
    p = BASE / sub / secure_filename(name)
    p.parent.mkdir(parents=True, exist_ok=True)
    return str(p)

def save_upload(upload_file) -> tuple[str, str]:
    name = secure_filename(upload_file.filename or "upload.pdf")
    path = safe_path("uploads", name)
    data = upload_file.file.read()
    with open(path, "wb") as f:
        f.write(data)
    h = hashlib.sha256(data).hexdigest()
    return path, h
