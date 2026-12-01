from pydantic import BaseModel, ConfigDict

class StopBase(BaseModel):
    name: str
    latitude: float
    longitude: float

class StopCreate(StopBase):
    pass

class StopResponse(StopBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
