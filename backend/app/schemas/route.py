from pydantic import BaseModel, ConfigDict
from typing import List
from app.schemas.stop import StopResponse

class RouteCreate(BaseModel):
    name: str
    stop_ids: List[int]

class RouteResponse(BaseModel):
    id: int
    name: str
    stops: List[StopResponse]

    model_config = ConfigDict(from_attributes=True)
