from fastapi import Header, HTTPException

from billingapi import db


def get_current_user(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="missing auth")
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="bad auth header")
    token = authorization.removeprefix("Bearer ")
    user_id = db.sessions.get(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="invalid token")
    return db.users[user_id]
