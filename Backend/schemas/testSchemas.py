from pydantic import BaseModel
from typing import Optional as optional

class testCreate(BaseModel):
    user_id: int
    testIndex: int
    score_card: dict

class testResponse(BaseModel):
    id: int
    user_id: int
    testIndex: int
    score_card: dict

    class Config:
        from_attributes = True  # Updated from orm_mode for Pydantic V2