from pydantic import BaseModel, Field, field_validator
from typing import Optional

class TaskCreate(BaseModel):
    title: str = Field(min_length=1)

    # validator to ensure title is not empty or whitespace using field_validator decorator
    @field_validator('title')
    @classmethod
    def validate_title(cls, v):
        v = v.strip()  
        if not v:
            raise ValueError('Title must not be empty')
        return v
    
class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None

    # validator to ensure title is not empty or whitespace using field_validator decorator
    # validators only run when the fields are provided. If a field is omitted, its default None is not rejected
    @field_validator('title')
    @classmethod
    def validate_title(cls, v):
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError('Title must not be empty')
        return v

    @field_validator("done")
    @classmethod
    def validate_done(cls, v):
        if v is None: 
            raise ValueError("Done cannot be null")
        return v
