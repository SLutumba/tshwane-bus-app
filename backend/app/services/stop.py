from sqlalchemy.orm import Session
from app.models.stop import Stop
from app.schemas.stop import StopCreate
from app.utils.distance import haversine

def create_stop(db: Session, stop: StopCreate):
    db_stop = Stop(**stop.dict())
    db.add(db_stop)
    db.commit()
    db.refresh(db_stop)
    return db_stop

def estimate_eta(distance_km):
    avg_speed_kmh = 40
    return (distance_km / avg_speed_kmh) * 60 #minutes

def get_nearest_stop(db: Session, lat: float, lon: float):
    stops = db.query(Stop).all()

    closest_stop = None
    min_distance = float("inf")

    for stop in stops:
        print("User", lat, lon)
        print("Stop", stop.latitude, stop.longitude)
        distance = haversine(lat, lon, stop.latitude, stop.longitude)
        print("distance", distance)
        eta = estimate_eta(distance)
        if distance < min_distance:
            min_distance = distance
            closest_stop = stop

    return { "stop": closest_stop,
             "distance_km": distance,  
             "eta_minutes": eta
            }