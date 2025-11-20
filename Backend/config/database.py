from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os

load_dotenv()  

SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(SQLALCHEMY_DATABASE_URL) 
#This is the main function from SQLAlchemy that creates a database engine. The 
# engine is a central point of communication with your specific database. 
# Think of it as the connection manager

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
#This function creates a session class. 

#declarative_base(): This function returns a special class that your database models 
# (the Python classes representing your database tables) will inherit from.
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
