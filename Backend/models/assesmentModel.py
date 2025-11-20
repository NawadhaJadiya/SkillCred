from sqlalchemy import Column, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, ARRAY as array
from config.database import Base

class Assesment(Base):
    __tablename__ = "assesments"
    id = Column(Integer, primary_key=True, index=True)
    skill = Column(String, nullable=False)
    questions = Column(array(String), default=[], nullable=False)  