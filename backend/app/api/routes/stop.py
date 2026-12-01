from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_admin_user
from app.schemas.stop import StopCreate, StopResponse

import app.services.stop as stop_service
import app.services.bus as bus_service

router = APIRouter(
    prefix="/stops",
    tags=["Stops"]
)

@router.post("/create_stop", dependencies=[Depends(get_admin_user)])
def create_stop(stop: StopCreate, db: Session = Depends(get_db)):
    return stop_service.create_stop(db, stop)

@router.get("/nearest")
def get_nearest_stop(lat: float = Query(ge=-90, le=90),
                     lon: float = Query(ge=-180, le=180),
                     db: Session = Depends(get_db)):
    result = stop_service.get_nearest_stop(db, lat, lon)
    if result is None:
        raise HTTPException(404, "No stops found")
    return result

@router.get("/{stop_id}/next-bus")
def get_next_bus(stop_id: int, db: Session = Depends(get_db)):
    return bus_service.get_nearest_bus_to_stop(db, stop_id)