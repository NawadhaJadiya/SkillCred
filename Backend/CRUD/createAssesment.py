from sqlalchemy.orm import Session
import models.assesmentModel as model, schemas.assesmentSchemas as schemas

def create_assesment(db: Session, assesment: schemas.assesmentCreate):
    db_assesment = model.Assesment(
        skill=assesment.skill, 
        questions=assesment.questions
    )
        
    db.add(db_assesment)
    db.commit()
    db.refresh(db_assesment)
    return db_assesment