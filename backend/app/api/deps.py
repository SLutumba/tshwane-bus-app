from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.security import SECRET_KEY, ALGORITHM
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="users/login")


def get_db():
    with SessionLocal() as db:
        yield db


def access_user(db: Session, token: str) -> User:
    invalid = HTTPException(401, "Invalid access token", {"WWW-Authenticate": "Bearer"})
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM],
                             options={"require_exp": True, "require_sub": True})
        if payload.get("type") != "access":
            raise invalid
        user_id = int(payload["sub"])
    except (JWTError, ValueError):
        raise invalid from None
    user = db.get(User, user_id)
    if user is None:
        raise invalid
    return user


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    return access_user(db, token)


def get_admin_user(current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(403, "Not authorized")
    return current_user
