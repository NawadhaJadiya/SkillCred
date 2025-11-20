from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from config.database import SessionLocal, engine, Base, get_db
import cloudinary
import cloudinary.uploader


router = APIRouter(prefix="/upload-pdf", tags=["upload-pdf"])

@router.post("")
def upload_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if(file.content_type != "application/pdf"):
        return {"error": "Invalid file type. Please upload a PDF file."}
    
    result = cloudinary.uploader.upload(
        file.file,
        resource_type="auto" 
        
    )

    return result