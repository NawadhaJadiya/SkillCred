from sqlalchemy.orm import Session
import models.companyModel as model, schemas.companySchemas as schemas
import dotenv
import os
import bcrypt

dotenv.load_dotenv()

async def create_company (db: Session, company: schemas.companyCreate):
    password_bytes = company.password.encode('utf-8')
    salt_bytes = bcrypt.gensalt()
    hashed_password_bytes = bcrypt.hashpw(password_bytes, salt_bytes)

    existing_company = db.query(model.Company).filter(model.Company.email == company.email).first()
    if existing_company:
        raise ValueError("Email already exists")
    
    existing_name = db.query(model.Company).filter(model.Company.name == company.name).first()
    if existing_name:
        raise ValueError("Company name already exists")
    
    existing_phone = db.query(model.Company).filter(model.Company.phone == company.phone).first()
    if existing_phone:
        raise ValueError("Phone number already exists")
    
    if company.linkedIn:
        existing_linkedIn = db.query(model.Company).filter(model.Company.linkedIn == company.linkedIn).first()
        if existing_linkedIn:
            raise ValueError("LinkedIn already exists")
    
    if company.website:
        existing_website = db.query(model.Company).filter(model.Company.website == company.website).first()
        if existing_website:
            raise ValueError("Website already exists")

    db_company = model.Company(
        name=company.name, 
        email=company.email, 
        phone=company.phone, 
        password=hashed_password_bytes.decode('utf-8'),  
        location=company.location, 
        is_verified=company.is_verified,
        description=company.description,
        website=company.website,
        linkedIn=company.linkedIn,
        company_size=company.company_size,
        founder=company.founder,
        internships=[i for i in company.internships],
        )
    
    db.add(db_company)
    db.commit()
    db.refresh(db_company)
    return db_company