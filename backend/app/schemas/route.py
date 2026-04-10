from pydantic import BaseModel
from typing import List
from app.schemas.stop import StopResponse

class RouteCreate(BaseModel):
    name: str
    stop_ids: List[int]

class RouteResponse(BaseModel):
    id: int
    name: str
    stops: List[StopResponse]

    class Config:
        from_attributes = True # what is this?
        