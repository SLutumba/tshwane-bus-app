from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_admin_user
from app.schemas.bus import BusCreate, BusResponse

import app.services.bus as bus_service

router = APIRouter(
    prefix="/buses",
    tags=["Buses"]
)

@router.post("/create_bus", dependencies=[Depends(get_admin_user)])
def create_bus(route: BusCreate, db: Session = Depends(get_db)):
    return bus_service.create_bus(db, route)

@router.get("/", response_model=list[BusResponse])
def get_buses(db: Session = Depends(get_db)):
    return bus_service.get_buses(db)

@router.get("/{bus_id}", response_model=BusResponse)
def get_bus(bus_id: int, db: Session = Depends(get_db)):
    bus = bus_service.get_bus(db, bus_id)
    if bus is None:
        raise HTTPException(404, "Bus not found")
    return bus


@router.put("/{bus_id}/location", dependencies=[Depends(get_admin_user)])
def update_bus_location(bus_id: int, lat: float = Query(ge=-90, le=90),
                        lon: float = Query(ge=-180, le=180),
                        db: Session = Depends(get_db)):
    if not bus_service.update_location(db, bus_id, lat, lon):
        raise HTTPException(404, "Bus not found")
    return {"msg": "updated"}
