from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from jose import jwt, JWTError
from app.core.security import SECRET_KEY, ALGORITHM, create_access_token

from app.schemas.user import *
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
    return user_service.create_user(db, user.name, user.email, user.password, user.role)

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
def update_user(user: UserUpdate, db: Session = Depends(get_current_user)):
    return user_service.update_user(db, user.id, user.name, user.email, None, user.role)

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

@router.get("/me")
def get_me(current_user: Session = Depends(get_current_user)):
    return current_user

@router.post("/refresh")
def refresh_token(request: RefreshTokenRequest):

    # Check if the token has been used before decoding
    if redis_client.get(request.refresh_token):
        raise HTTPException(status_code=401, detail="Token has been used")

    try:
        payload = jwt.decode(request.refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")

        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid refresh token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    
    # Invalidate old refresh token
    redis_client.set(request.refresh_token, "used",ex=7*24*60*60)
    
    # Issue new tokens
    new_access_token = create_access_token({"sub": user_id})
    new_refresh_token = create_refresh_token({"sub": user_id})

    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }