from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.schemas.user import *
from app.api.deps import get_db
import app.services.user as crud

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.post("/create_user", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    print("RAW PASSWORD:", user.password, len(user.password))
    return crud.create_user(db, user.name, user.email, user.password, user.role)

@router.get("/get_users", response_model=list[UserResponse])
def get_users(db: Session = Depends(get_db)):
    return crud.get_users(db)

@router.delete("/delete_user",response_model=UserDeleteResponse)
def delete_user(user: UserDelete, db: Session = Depends(get_db)):
    return UserDeleteResponse(success=crud.delete_user(db, user.id))

@router.post("/update_user", response_model=UserResponse)
def update_user(user: UserUpdate, db: Session = Depends(get_db)):
    return crud.update_user(db, user.id, user.name, user.email, None, user.role)

@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = crud.authenticate_user(db, user.email, user.password)

    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    return UserResponse.model_validate(db_user)
