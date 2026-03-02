from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field, EmailStr, field_validator


class CreateUserRequest(BaseModel):
    username: str = Field(min_length=6, max_length=30)
    email: EmailStr
    password: str
    first_name: Annotated[str | None, Field(min_length=2, max_length=30)] = None
    last_name: Annotated[str | None, Field(min_length=2, max_length=30)] = None


    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str):
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters long")
        if not any(c.isupper() for c in value):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in value):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in value):
            raise ValueError("Password must contain at least one digit")
        if not any(c in "@$!%*?&" for c in value):
            raise ValueError("Password must contain at least one special character (@$!%*?&)")
        return value


class ReadMeResponse(BaseModel):
    id: UUID
    username: str
    email: str
    first_name: str | None
    last_name: str | None
