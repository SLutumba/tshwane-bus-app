from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_admin_user
from app.schemas.stop import StopCreate, StopResponse

import app.services.stop as stop_service

router = APIRouter(
    prefix="/stops",
    tags=["Stops"]
)

@router.post("/stops", dependencies=[Depends(get_admin_user)])
def create_stop(stop: StopCreate, db: Session = Depends(get_db)):
    return stop_service.create_stop(db, stop)
