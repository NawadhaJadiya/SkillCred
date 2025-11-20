from sqlalchemy.orm import Session
import models.internshipModel as model, schemas.internshipSchemas as schemas
import dotenv
import os

dotenv.load_dotenv()

async def create_internship (db: Session, internship: schemas.internshipCreate):
    db_internship = model.Internship(
        role=internship.role,
        description=internship.description, 
        requirements=internship.requirements,
        skill_stack=internship.skill_stack,  # Already a list[str]
        location=internship.location,
        type=internship.type,
        domains=internship.domain,  # Model uses 'domains', schema uses 'domain'
        paid=internship.paid,
        stipend=internship.stipend, 
        company_id=internship.company_id, 
        duration=internship.duration if internship.duration else "Not specified",  # Handle optional duration
        joining_date=internship.joining_date,
        application_deadline=internship.application_deadline,
        applications=internship.applications,
        )
    db.add(db_internship)
    db.commit()
    db.refresh(db_internship)
    return db_internship