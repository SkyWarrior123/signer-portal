import os, shutil
from datetime import datetime, timedelta
from app.config import settings

def cleanup_old():
    cutoff = datetime.utcnow() - timedelta(days=settings.RETENTION_DAYS)
    base = "/app/storage"
    removed = 0
    for sub in ("final", "audit", "working"):
        p = os.path.join(base, sub)
        if not os.path.isdir(p):
            continue
        for name in os.listdir(p):
            fp = os.path.join(p, name)
            try:
                if datetime.utcfromtimestamp(os.path.getmtime(fp)) < cutoff:
                    if os.path.isfile(fp):
                        os.remove(fp)
                    else:
                        shutil.rmtree(fp, ignore_errors=True)
                    removed += 1
            except:
                pass
    if removed:
        print(f"[cleanup] removed {removed} old files")
