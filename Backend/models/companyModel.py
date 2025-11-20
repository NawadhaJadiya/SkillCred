from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.dialects.postgresql import JSONB, ARRAY as array
from config.database import Base

class Company(Base):
    __tablename__ = "companies"
    id = Column(Integer, nullable=False, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    email = Column(String, unique=True, nullable=False)
    is_verified = Column(Boolean, default=False)
    password = Column(String, nullable=False)
    phone = Column(Integer, unique=True, nullable=False)
    location = Column(String, nullable=False)
    description = Column(String, nullable=False)
    website = Column(String, unique=True, nullable=True)
    linkedIn = Column(String, unique=True, nullable=False)
    company_size = Column(String, nullable=False)
    founder = Column(String, nullable=False)
    internships = Column(array(Integer), default=[], nullable=True)  # List of internship IDs (as strings) posted by the company