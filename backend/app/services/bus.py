from sqlalchemy.orm import Session
from app.models.bus import Bus
from app.schemas.bus import BusCreate
from app.models.stop import Stop
from app.utils.distance import haversine

def create_bus(db: Session, bus: BusCreate):
    db_bus = Bus(**bus.model_dump())
    db.add(db_bus)
    db.commit()
    db.refresh(db_bus)
    return db_bus

def get_buses(db: Session):
    return db.query(Bus).all()

def get_bus(db: Session, bus_id: int):
    return db.query(Bus).filter(Bus.id == bus_id).first()

def get_nearest_bus_to_stop(db: Session, stop_id: int):
    stop = db.query(Stop).filter(Stop.id == stop_id).first()

    if not stop:
        return None
    
    buses = db.query(Bus).all()

    closest_bus = None
    min_distance = float("inf")

    for bus in buses:
        if bus.latitude is None or bus.longitude is None:
            continue

        distance = haversine(
            bus.latitude,
            bus.longitude,
            stop.latitude,
            stop.longitude
        )

        if distance < min_distance:
            min_distance = distance
            closest_bus = bus

    if not closest_bus:
        return None
    
    eta = (min_distance / 40) * 60 # km/h -> minutes

    return {
        "bus": {
            "id": closest_bus.id,
            "latitude": closest_bus.latitude,
            "longitude": closest_bus.longitude,
            "plate_number": closest_bus.plate_number,
            "route_id": closest_bus.route_id
        },
        "distance_km": min_distance,
        "eta_minutes": eta
    } # to be changed to a Pydantic model in future



def update_location(db: Session, bus_id: int, latitude: float, longitude: float) -> bool:
    bus = db.get(Bus, bus_id)
    if bus is None:
        return False
    bus.latitude = latitude
    bus.longitude = longitude
    db.commit()
    return True
