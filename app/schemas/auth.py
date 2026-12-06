from pydantic import BaseModel, EmailStr

from pydantic import BaseModel, EmailStr, field_validator

class AuthRequest(BaseModel):
    email: EmailStr | None = None
    password: str | None = None

    @field_validator("email", mode="before")
    @classmethod
    def empty_email_to_none(cls, value):
        return None if isinstance(value, str) and not value.strip() else value