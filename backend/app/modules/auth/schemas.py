
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    username: str = Field(min_length=3, max_length=30)
    display_name: str = Field(min_length=1, max_length=80)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        value = value.strip()

        if not value.replace("_", "").replace("-", "").isalnum():
            raise ValueError(
                "Username may contain only letters, numbers, _ and -"
            )

        return value

    @field_validator("display_name")
    @classmethod
    def validate_display_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Display name cannot be empty")

        return value


class RegisterResponse(BaseModel):
    id: UUID
    email: EmailStr
    username: str
    display_name: str

    model_config = ConfigDict(from_attributes=True)
