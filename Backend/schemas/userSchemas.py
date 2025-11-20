from pydantic import BaseModel
from typing import Optional as optional

class EducationObj(BaseModel):
    degree: str
    branch : str
    institution: str
    year_of_completion: int
    cgpa: float

class ExperienceObj(BaseModel):
    title: str
    company : str
    currently_working: bool
    start_date: str
    end_date: str
    description: str
    role : str

class ProjectObj(BaseModel):
    title: str
    link : str
    description: str
    technologies: list[str]

class SkillObj(BaseModel):
    name: str
    level : str
    score : int = 0
    count : int = 0
    
class UserCreate(BaseModel):
    name: str
    email: str
    phone : int
    password : str
    linkedIn : optional[str]
    github : optional[str]
    leetcode : optional[str]
    drive : optional[str]
    domain : str
    education : list[EducationObj]= []
    projects : list[ProjectObj] = []
    skills : list[SkillObj] = []
    experience : list[ExperienceObj] = []
    is_verified : bool = False


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    phone : int
    linkedIn : optional[str]
    github : optional[str]
    leetcode : optional[str]
    drive : optional[str]
    domain : str
    education: list[EducationObj]
    projects: list[ProjectObj]
    skills: list[SkillObj]
    experience: list[ExperienceObj]

    class Config:
        from_attributes = True  # Updated from orm_mode for Pydantic V2

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    email: str
    is_user: bool
    message: str
    user: UserResponse

class UserLogin(BaseModel):
    email: str
    password: str

    class Config:
        from_attributes = True  # Updated from orm_mode for Pydantic V2