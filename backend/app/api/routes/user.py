from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from redis.exceptions import RedisError

from jose import jwt, JWTError
from app.core.security import SECRET_KEY, ALGORITHM

from app.schemas.user import (RefreshTokenRequest, UserCreate, UserDelete,
                              UserDeleteResponse, UserLogin, UserResponse, UserUpdate)
from app.api.deps import get_db, get_current_user, get_admin_user
from app.core.security import create_access_token, create_refresh_token
from app.core.redis import redis_client
import app.services.user as user_service

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.post("/create_user", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    return user_service.create_user(db, user.name, user.email, user.password, "user")

@router.get("/get_users", response_model=list[UserResponse])
def get_users(
    db: Session = Depends(get_db),
    admin = Depends(get_admin_user)):
    return user_service.get_users(db)

@router.delete("/delete_user",response_model=UserDeleteResponse)
def delete_user(user: UserDelete,
                db: Session = Depends(get_db),
                admin = Depends(get_admin_user)
                ):
    return UserDeleteResponse(success=user_service.delete_user(db, user.id))

@router.post("/update_user", response_model=UserResponse)
def update_user(user: UserUpdate, db: Session = Depends(get_db),
                admin = Depends(get_admin_user)):
    updated = user_service.update_user(db, user.id, user.name, user.email, None, user.role)
    if updated is None:
        raise HTTPException(404, "User not found")
    return updated

@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = user_service.authenticate_user(db, user.email, user.password)

    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token({
        "sub": str(db_user.id)
    })
    refresh_token = create_refresh_token({
        "sub": str(db_user.id)
    })

    return {"access_token": access_token,
            "refresh_token": refresh_token, 
            "token_type": "bearer"
            }

@router.get("/me", response_model=UserResponse)
def get_me(current_user: Session = Depends(get_current_user)):
    return current_user

@router.post("/refresh")
def refresh_token(request: RefreshTokenRequest, db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(
            request.refresh_token, SECRET_KEY, algorithms=[ALGORITHM],
            options={"require_exp": True, "require_sub": True, "require_jti": True},
        )
        if payload.get("type") != "refresh":
            raise HTTPException(401, "Invalid refresh token")
        user_id = int(payload["sub"])
    except (JWTError, ValueError):
        raise HTTPException(401, "Invalid refresh token") from None

    if not user_service.get_user(db, user_id):
        raise HTTPException(401, "Invalid refresh token")
    try:
        accepted = redis_client.set(f"refresh:used:{payload['jti']}", "1", ex=7 * 86400, nx=True)
    except RedisError:
        raise HTTPException(503, "Token refresh unavailable") from None
    if not accepted:
        raise HTTPException(401, "Token has been used")

    subject = {"sub": str(user_id)}
    return {
        "access_token": create_access_token(subject),
        "refresh_token": create_refresh_token(subject),
        "token_type": "bearer",
    }
