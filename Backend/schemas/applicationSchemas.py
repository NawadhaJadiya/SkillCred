from pydantic import BaseModel
from typing import Optional as optional

class applicationCreate(BaseModel):
    student_id : int
    internship_id : int
    company_id : int
    resume : str
    status : str = "applied"
    applied_on : str

class applicationResponse(BaseModel):
    id : int
    student_id : int
    internship_id : int
    company_id : int
    resume : str
    status : str
    applied_on : str

    class Config:
        from_attributes = True  # Updated from orm_mode for Pydantic V2