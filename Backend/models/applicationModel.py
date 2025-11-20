from config.database import Base
from sqlalchemy.dialects.postgresql import ARRAY as array, JSONB
from sqlalchemy import Column, Integer, String, Boolean

class Application(Base):
    __tablename__ = "applications"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, nullable=False)  
    internship_id = Column(Integer, nullable=False)
    company_id = Column(Integer, nullable=False)  
    resume = Column(String, nullable=False)  #resume link from cloudinary
    status = Column(String, default="applied")  #others accepted, rejected, under review
    applied_on = Column(String, nullable=False)  