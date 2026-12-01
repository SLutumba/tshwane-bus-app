from pydantic import BaseModel, ConfigDict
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

    model_config = ConfigDict(from_attributes=True)
