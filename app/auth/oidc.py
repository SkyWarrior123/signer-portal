from fastapi import Header, HTTPException
from jose import jwt
import httpx
from functools import lru_cache
from app.config import settings

@lru_cache
def _jwks():
    url = f"{settings.OIDC_ISSUER_URL}/protocol/openid-connect/certs"
    r = httpx.get(url, timeout=10)
    r.raise_for_status()
    return r.json()

def get_current_user(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="Invalid Authorization scheme")
    try:
        payload = jwt.decode(
            token,
            _jwks(),
            algorithms=["RS256"],
            audience=settings.OIDC_CLIENT_ID,
        )
        return payload
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {e}")
