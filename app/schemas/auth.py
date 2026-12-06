from pydantic import BaseModel, EmailStr

class AuthRequest(BaseModel):
    email: EmailStr | None = None      # The field is optional and defaults to None
    password: str | None = None