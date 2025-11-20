from pydantic import BaseModel
from typing import Optional as optional

class assesmentResponse(BaseModel):
    id: int
    skill: str
    questions: list[str] = []

class assesmentCreate(BaseModel):
    skill: str
    questions: list[str] = []

    class Config:
        from_attributes = True  # Updated from orm_mode for Pydantic V2