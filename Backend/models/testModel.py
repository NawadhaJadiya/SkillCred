from sqlalchemy import Column, Integer, String
from config.database import Base
from sqlalchemy.dialects.postgresql import JSONB

class Test(Base):
    __tablename__ = "tests"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    testIndex = Column(Integer, nullable=False)
    score_card = Column(JSONB, nullable=False) 