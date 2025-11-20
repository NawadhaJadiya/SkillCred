from pydantic import BaseModel
from typing import Optional as optional

class internshipCreate(BaseModel):
    role : str
    description : str
    requirements : str
    skill_stack : list[str]
    location : str
    type : str  # remote, onsite, hybrid
    domain : str #tech, business, design, sales
    paid : bool
    stipend : str
    duration : optional[str]
    application_deadline : str
    company_id : int  # Foreign key to Company model
    joining_date : optional[str]
    applications : list[int] = []  # List of application ID who applied

class internshipResponse(BaseModel):
    id : int
    role : str
    description : str
    requirements : str
    skill_stack : list[str]
    location : str
    type : str  
    domains : str  # Changed from 'domain' to 'domains' to match model
    paid : bool
    stipend : str
    duration : optional[str]
    application_deadline : str
    company_id : int  
    joining_date : optional[str]
    applications : list[int] = []  

    class Config:
        from_attributes = True  # Updated from orm_mode for Pydantic V2