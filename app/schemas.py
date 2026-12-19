"""Pydantic models: what the API accepts and returns."""
from datetime import date, datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, HttpUrl, field_validator


class RoleName(str, Enum):
    HR = "hr"
    CANDIDATE = "candidate"


class AssignmentStatus(str, Enum):
    ASSIGNED = "assigned"
    SUBMITTED = "submitted"
    COMPLETED = "completed"
    REJECTED = "rejected"


# ---------- Users & auth ----------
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


# ---------- Tasks ----------
class TaskCreate(BaseModel):
    """HR creates a task and picks the candidates in the same request."""

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=3, max_length=150, examples=["Build a todo REST API"])
    description: str = Field(min_length=5, max_length=2000)
    deadline: date | None = None
    candidate_ids: list[int] = Field(min_length=1, examples=[[2, 3]])


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    deadline: date | None
    created_at: datetime


class CandidateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: EmailStr


class SubmitRequest(BaseModel):
    """Candidate submits the link of their finished work."""

    model_config = ConfigDict(str_strip_whitespace=True)

    link: HttpUrl = Field(examples=["https://github.com/aryan/todo-api"])
    note: str | None = Field(default=None, max_length=500)

    @field_validator("link")
    @classmethod
    def check_link_length(cls, value: HttpUrl) -> HttpUrl:
        if len(str(value)) > 500:
            raise ValueError("Link is too long.")
        return value


class ReviewRequest(BaseModel):
    """HR's decision plus a written review."""

    model_config = ConfigDict(str_strip_whitespace=True)

    status: Literal["completed", "rejected"]
    comment: str = Field(min_length=3, max_length=1000, examples=["Clean code, good README."])


class AssignmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: AssignmentStatus
    assigned_at: datetime
    task: TaskResponse
    candidate: CandidateResponse
    submission_link: str | None
    submission_note: str | None
    submitted_at: datetime | None
    review_comment: str | None
    reviewed_at: datetime | None
