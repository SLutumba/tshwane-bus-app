from sqlalchemy.orm import Session
from app.models.route import Route
from app.models.stop import Stop
from app.schemas.route import RouteCreate

def create_route(db: Session, route: RouteCreate):
    stops = db.query(Stop).filter(Stop.id.in_(route.stop_ids)).all()

    db_route = Route(name=route.name, stops=stops)

    db.add(db_route)
    db.commit()
    db.refresh(db_route)

    return db_route

def get_routes(db: Session):
    return db.query(Route).all()

def get_route(db: Session, route_id: int):
    return db.query(Route).filter(Route.id == route_id).first()