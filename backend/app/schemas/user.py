from typing import Literal
from pydantic import BaseModel, ConfigDict, field_validator

class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    role: Literal["user"] = "user"

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not 8 <= len(value.encode("utf-8")) <= 72:
            raise ValueError("Password must be 8 to 72 UTF-8 bytes")
        return value

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str

    model_config = ConfigDict(from_attributes=True)

class UserDelete(BaseModel):
    id: int

class UserDeleteResponse(BaseModel):
    success: bool

class UserUpdate(BaseModel):
    id: int
    name: str | None = None
    email: str | None = None
    role: Literal["admin", "user"] | None = None

class UserLogin(BaseModel):
    email: str
    password: str

class RefreshTokenRequest(BaseModel):
    refresh_token: str
