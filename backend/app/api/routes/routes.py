from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_admin_user
from app.schemas.route import RouteCreate, RouteResponse

import app.services.route as route_service

router = APIRouter(
    prefix="/routes",
    tags=["Routes"]
)

@router.post("/create_route", dependencies=[Depends(get_admin_user)])
def create_route(route: RouteCreate, db: Session = Depends(get_db)):
    return route_service.create_route(db, route)

@router.get("/routes", response_model=list[RouteResponse])
def get_routes(db: Session = Depends(get_db)):
    return route_service.get_routes(db)

@router.get("/routes/{route_id}", response_model=RouteResponse)
def get_route(route_id: int, db: Session = Depends(get_db)):
    return route_service.get_route(db, route_id)
    