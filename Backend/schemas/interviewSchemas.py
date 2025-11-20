from pydantic import BaseModel
from typing import Optional as optional
from typing import List

class QuestionItem(BaseModel):
    skill: str
    question: str

class InterviewResponse(BaseModel):
    questions: List[QuestionItem]
    
    class Config:
        from_attributes = True  # Updated from orm_mode for Pydantic V2