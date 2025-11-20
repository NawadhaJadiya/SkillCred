from pydantic import BaseModel
from typing import Optional as optional

class companyCreate(BaseModel):
    name: str
    email: str
    phone : int
    password : str
    location : str
    description : str
    website : optional[str] = None
    linkedIn : str
    company_size : str
    founder : str
    is_verified : optional[bool] = False
    internships : list[int] = []

class companyResponse(BaseModel):
    id: int
    name: str
    email: str
    phone : int
    location : str
    description : str
    website : optional[str] = None
    linkedIn : str
    company_size : str
    founder : str
    is_verified : bool = False
    internships : list[int] = []

    class Config:
        from_attributes = True  # Updated from orm_mode for Pydantic V2

class CompanyLogin(BaseModel):
    email: str
    password: str

    class Config:
        from_attributes = True  # Updated from orm_mode for Pydantic V2

class CompanyTokenResponse(BaseModel):
    access_token: str
    token_type: str
    email: str
    is_user: bool
    message: str
    company: companyResponse