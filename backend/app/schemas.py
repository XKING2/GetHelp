import re

from pydantic import BaseModel, Field, field_validator


class InviteUserRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    phone: str | None = Field(default=None, max_length=32)

    @field_validator("email")
    @classmethod
    def valid_email_shape(cls, value: str) -> str:
        value = value.strip().lower()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
            raise ValueError("valid email required")
        return value


class CreateTenantRequest(BaseModel):
    slug: str = Field(min_length=1, max_length=63)
    name: str = Field(min_length=1, max_length=160)


class InviteAdminRequest(InviteUserRequest):
    tenant_slug: str = Field(min_length=1, max_length=63)


class ActivationRequest(BaseModel):
    tenant_slug: str = Field(min_length=1, max_length=63)
    token: str = Field(min_length=32, max_length=128)
    password: str = Field(min_length=12, max_length=128)


class LoginRequest(BaseModel):
    tenant_slug: str | None = Field(default=None, min_length=1, max_length=63)
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def valid_email_shape(cls, value: str) -> str:
        value = value.strip().lower()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
            raise ValueError("valid email required")
        return value


class InviteResponse(BaseModel):
    email: str
    activation_token: str
    expires_at: str


class LoginResponse(BaseModel):
    token_type: str = "bearer"
    expires_at: str


class UserStatusUpdate(BaseModel):
    is_active: bool
