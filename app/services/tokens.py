from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from app.config import settings
from hashlib import sha256
from datetime import datetime, timedelta

# Demo in-memory storage; replace with DB Invite table for production
serializer = URLSafeTimedSerializer(secret_key=settings.TOKEN_SECRET, salt="invite")
_invites = {}

def generate_invite_token(task_id: int, signer_order: int, hours: int = 48) -> str:
    token = serializer.dumps({"task": task_id, "signer": signer_order})
    _invites[sha256(token.encode()).hexdigest()] = {
        "expires": datetime.utcnow() + timedelta(hours=hours),
        "used": False,
    }
    return token

def validate_invite_token(token: str) -> dict:
    try:
        data = serializer.loads(token, max_age=48 * 3600)
    except SignatureExpired:
        raise ValueError("expired")
    except BadSignature:
        raise ValueError("invalid")
    h = sha256(token.encode()).hexdigest()
    meta = _invites.get(h)
    if not meta or meta["used"] or meta["expires"] < datetime.utcnow():
        raise ValueError("used or invalid")
    # do NOT mark used here; mark on successful POST submit to allow page load
    return data

def consume_token(token: str) -> None:
    h = sha256(token.encode()).hexdigest()
    meta = _invites.get(h)
    if not meta or meta["used"]:
        raise ValueError("already used")
    meta["used"] = True
