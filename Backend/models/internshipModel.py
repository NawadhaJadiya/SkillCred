from sqlalchemy import Column, Integer, String, Boolean
from config.database import Base
from sqlalchemy.dialects.postgresql import JSONB, ARRAY as array

class Internship(Base):
    __tablename__ = "internships"
    id = Column(Integer, primary_key=True, index=True)
    role = Column(String, nullable=False)
    description = Column(String, nullable=False)
    requirements = Column(String, nullable=False)
    skill_stack = Column(array(String), default=[], nullable=False)
    location = Column(String, nullable=False)
    type = Column(String, nullable=False)  # remote, onsite, hybrid
    domains = Column(String, nullable=False) #tech, business, design, sales
    paid = Column(Boolean, nullable=False)
    stipend = Column(String, nullable=False)
    duration = Column(String, nullable=False)
    company_id = Column(Integer, nullable=False)  # Foreign key to Company model
    joining_date = Column(String)
    application_deadline = Column(String, nullable=False)
    applications = Column(array(Integer), default=[], nullable=False)  # List of application ID who applied
