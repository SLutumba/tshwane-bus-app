from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_admin_user
from app.schemas.bus import BusCreate, BusResponse
from app.models.bus import Bus

import app.services.bus as bus_service

router = APIRouter(
    prefix="/buses",
    tags=["Buses"]
)

@router.post("/create_bus", dependencies=[Depends(get_admin_user)])
def create_bus(route: BusCreate, db: Session = Depends(get_db)):
    return bus_service.create_bus(db, route)

@router.get("/buses", response_model=list[BusResponse])
def get_buses(db: Session = Depends(get_db)):
    return bus_service.get_buses(db)

@router.get("/{bus_id}", response_model=BusResponse)
def get_bus(bus_id: int, db: Session = Depends(get_db)):
    return bus_service.get_bus(db,  bus_id)

@router.put("/{bus_id}/location")
def update_bus_location(bus_id: int, lat: float, lon: float, db: Session = Depends(get_db)):
    bus = db.query(Bus).filter(Bus.id == bus_id).first()

    bus.latitude = lat
    bus.longitude = lon
    print(bus.latitude, bus.longitude)
    db.commit()
    return {"msg": "updated"}