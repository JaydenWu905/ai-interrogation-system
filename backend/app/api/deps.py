import secrets
import time
from fastapi import Header, HTTPException

# One worker per SQLite deployment. Restarting invalidates active sessions.
_sessions = {}

def issue_session(owner, ttl):
    now = time.time()
    for key in list(_sessions):
        if _sessions[key][1] <= now:
            del _sessions[key]
    key = secrets.token_urlsafe(32)
    _sessions[key] = (owner, now + ttl)
    return key

async def verify_token(x_token: str = Header(default="")):
    owner, expires = _sessions.get(x_token, (None, 0))
    if expires <= time.time():
        raise HTTPException(401, "请重新登录")
    return owner

def revoke_session(key):
    _sessions.pop(key, None)

