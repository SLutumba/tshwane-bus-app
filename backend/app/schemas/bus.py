from pydantic import BaseModel
from app.schemas.route import RouteResponse

class BusCreate(BaseModel):
    plate_number: str
    route_id: int

class BusResponse(BaseModel):
    id: int
    plate_number: str
    latitude: float | None
    longitude: float | None
    route: RouteResponse

    class Config:
        from_attributes = True