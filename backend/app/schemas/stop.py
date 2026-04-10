from pydantic import BaseModel

class StopBase(BaseModel):
    name: str
    latitude: float
    longitude: float

class StopCreate(StopBase):
    pass

class StopResponse(StopBase):
    id: int

    class Config:
        from_attributes = True