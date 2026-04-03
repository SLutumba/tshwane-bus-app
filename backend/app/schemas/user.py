from pydantic import BaseModel

class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    role: str

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str

    class Config:
        from_attributes = True

class UserDelete(BaseModel):
    id: int

class UserDeleteResponse(BaseModel):
    success: bool

class UserUpdate(BaseModel):
    id: int
    name: str | None = None
    email: str | None = None
    password: str | None = None
    role: str | None = None

class UserLogin(BaseModel):
    email: str
    password: str

class RefreshTokenRequest(BaseModel):
    refresh_token: str
