"""Pydantic models: what the API accepts and returns."""
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class RoleName(str, Enum):
    HR = "hr"
    CANDIDATE = "candidate"


class UserBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    full_name: str = Field(min_length=2, max_length=100, examples=["Aryan Kumar"])
    email: EmailStr = Field(examples=["aryan@example.com"])

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        return value.lower()


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=64, examples=["Strong123"])

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        if not (any(c.isalpha() for c in value) and any(c.isdigit() for c in value)):
            raise ValueError("Password must contain letters and numbers.")
        return value


class RoleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: RoleName


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: RoleResponse
    is_active: bool
    created_at: datetime


class LoginRequest(BaseModel):
    email: EmailStr
    password: str

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        return value.lower()


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
