from sqlalchemy.orm import Session
import models.userModel as model, schemas.userSchemas as schemas
import bcrypt
import dotenv
import os

dotenv.load_dotenv()

async def create_user (db: Session, user: schemas.UserCreate):
    password_bytes = user.password.encode('utf-8')
    salt_bytes = bcrypt.gensalt()

    hashed_password_bytes = bcrypt.hashpw(password_bytes, salt_bytes)

    existing_user = db.query(model.User).filter(model.User.email == user.email).first()
    if existing_user:
        raise ValueError("Email already exists")
    
    # Check if LinkedIn exists
    existing_linkedIn = db.query(model.User).filter(model.User.linkedIn == user.linkedIn).first()
    if existing_linkedIn:
        raise ValueError("LinkedIn already exists")
    
    existing_phone = db.query(model.User).filter(model.User.phone == user.phone).first()
    if existing_phone:
        raise ValueError("Phone number already exists")
    
    existing_github = db.query(model.User).filter(model.User.github == user.github).first()
    if existing_github:
        raise ValueError("github already exists")
    
    existing_leetcode = db.query(model.User).filter(model.User.leetcode == user.leetcode).first()
    if existing_leetcode:
        raise ValueError("leetcode already exists")
    
    existing_drive = db.query(model.User).filter(model.User.drive == user.drive).first()
    if existing_drive:
        raise ValueError("drive already exists")
    

    db_user = model.User(
        name=user.name, 
        email=user.email, 
        phone=user.phone, 
        password=hashed_password_bytes.decode('utf-8'), 
        linkedIn=user.linkedIn, 
        github=user.github, 
        leetcode=user.leetcode, 
        drive=user.drive, 
        domain=user.domain,
        education=[e.model_dump() for e in user.education],
        projects=[p.model_dump() for p in user.projects],
        skills=[s.model_dump() for s in user.skills],
        experience=[ex.model_dump() for ex in user.experience],
        is_verified=user.is_verified
        )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user