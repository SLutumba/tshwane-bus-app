from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.schemas.user import UserCreate, UserResponse, UserDelete, UserDeleteResponse, UserUpdate
from app.api.deps import get_db
import app.services.user as crud

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.post("/create_user", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    return crud.create_user(db, user.name, user.email, None, user.role)

@router.get("/get_users", response_model=list[UserResponse])
def get_users(db: Session = Depends(get_db)):
    return crud.get_users(db)

@router.delete("/delete_user",response_model=UserDeleteResponse)
def delete_user(user: UserDelete, db: Session = Depends(get_db)):
    return UserDeleteResponse(success=crud.delete_user(db, user.id))

@router.update("/update_user", response_model=UserResponse)
def update_user(user: UserUpdate, db: Session = Depends(get_db)):
    return crud.update_user(db, user.id, user.name, user.email, None, user.role)