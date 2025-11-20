from sqlalchemy import Column, Integer, String, Boolean, ARRAY as array
from sqlalchemy.dialects.postgresql import JSONB
from config.database import Base

class User(Base):
    __tablename__ = "users"   

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(Integer, unique=True, nullable=False)
    password = Column(String, nullable=False)
    linkedIn = Column(String, unique=True)
    github = Column(String, unique=True)
    leetcode = Column(String, unique=True)
    drive = Column(String, nullable=True)
    domain = Column(String, nullable=False)
    education = Column(JSONB, default=[],nullable=False)
    projects = Column(JSONB, default=[],nullable=False)
    skills = Column(JSONB, default=[],nullable=False)
    experience = Column(JSONB, default=[],nullable=False)
    is_verified = Column(Boolean, default=False)

   
     
    
