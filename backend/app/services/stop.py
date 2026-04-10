from sqlalchemy.orm import Session
from app.models.stop import Stop
from app.schemas.stop import StopCreate

def create_stop(db: Session, stop: StopCreate):
    db_stop = Stop(**stop.dict())
    db.add(db_stop)
    db.commit()
    db.refresh(db_stop)
    return db_stop