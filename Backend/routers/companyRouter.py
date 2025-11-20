from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import schemas.companySchemas as schema
import CRUD.createCompany as createCompany
from config.database import get_db
import auth
import bcrypt
from models.companyModel import Company

router = APIRouter(prefix="/companies", tags=["companies"])

@router.post("", response_model=schema.CompanyTokenResponse)
async def create_company(company: schema.companyCreate, db: Session = Depends(get_db)):
    try:
        new_company = await createCompany.create_company(db=db, company=company)
        access_token = auth.create_access_token(data={"user_id": new_company.id, "is_user": False})

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "company": new_company,
            "email": new_company.email,
            "is_user": False,
            "message": "Company created successfully"
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login", response_model=schema.CompanyTokenResponse)
def login_company(login_data: schema.CompanyLogin, db: Session = Depends(get_db)):
    
    company = db.query(Company).filter(Company.email == login_data.email).first()

    if not company:
        raise HTTPException(status_code=400, detail="Invalid email or password")

    if not bcrypt.checkpw(login_data.password.encode('utf-8'), company.password.encode('utf-8')):
        raise HTTPException(status_code=400, detail="Invalid email or password")
    
    access_token = auth.create_access_token(data={"user_id": company.id, "is_user": False})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "email": company.email,
        "is_user": False,
        "company": company,
        "message": "Login successful"
    }