from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import schemas.internshipSchemas as schema
import CRUD.createInternship as createInternship
from config.database import get_db
from models.internshipModel import Internship
from models.companyModel import Company
from jose import jwt
from auth import SECRET_KEY, ALGORITHM
from models.userModel import User

router = APIRouter(prefix="/internships", tags=["internships"])
security = HTTPBearer()

def get_current_company(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")
        is_user = payload.get("is_user")
        
        if is_user:
            raise HTTPException(status_code=403, detail="Only recruiters can post internships")
        
        company = db.query(Company).filter(Company.id == user_id).first()
        if not company:
            raise HTTPException(status_code=404, detail="Company not found")
        
        return user_id  
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Authentication error: {str(e)}")

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    """Verify token and return user_id for a student/user"""
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")
        is_user = payload.get("is_user")

        if not is_user:
            raise HTTPException(status_code=403, detail="Only students can access this endpoint")

        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        return user_id
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Authentication error: {str(e)}")


@router.get("/suitable", response_model=list[schema.internshipResponse])
def get_suitable_internships(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    user_id = get_current_user(credentials=credentials, db=db)

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

   
    user_skills = {}
    try:
        for s in user.skills or []:
            name = (s.get("name") if isinstance(s, dict) else getattr(s, "name", None))
            if not name:
                continue
            user_skills[name.lower()] = s
    except Exception:
        
        for s in user.skills or []:
            name = getattr(s, "name", None)
            if not name:
                continue
            user_skills[name.lower()] = s

    
    thresholds = {
        "beginner": 60,
        "intermediate": 45,
        "advanced": 30
    }

    internships = db.query(Internship).all()
    suitable = []

    for intern in internships:
        matched = False
        for req in intern.skill_stack or []:
            req_name = req.lower()
            if req_name in user_skills:
                s = user_skills[req_name]
                level = (s.get("level") if isinstance(s, dict) else getattr(s, "level", None))
                score = (s.get("score") if isinstance(s, dict) else getattr(s, "score", 0))
                if not level:
                    continue
                min_required = thresholds.get(level.lower(), 9999)
                try:
                    if int(score) >= int(min_required):
                        matched = True
                        break
                except Exception:
                    continue

        if matched:
            suitable.append(intern)

    return suitable

@router.post("", response_model=schema.internshipResponse)
async def create_internship(
    internship: schema.internshipCreate,
    company_id: int = Depends(get_current_company),
    db: Session = Depends(get_db)
):
    try:
       
        internship.company_id = company_id
        
        new_internship = await createInternship.create_internship(db=db, internship=internship)
        
        company = db.query(Company).filter(Company.id == company_id).first()
        if company:
            internships_list = list(company.internships) if company.internships else []
            internships_list.append(new_internship.id)
            company.internships = internships_list
            db.commit()
        
        return new_internship
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{internship_id}/apply", response_model=schema.internshipResponse)
def apply_to_internship(
    internship_id: int,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Authenticated student applies to an internship. Adds user id to applications array (idempotent)."""
    user_id = get_current_user(credentials=credentials, db=db)

    internship = db.query(Internship).filter(Internship.id == internship_id).first()
    if not internship:
        raise HTTPException(status_code=404, detail="Internship not found")

    try:
        apps = list(internship.applications) if internship.applications else []
    except Exception:
        apps = internship.applications or []

    if user_id in apps:
        return internship  # already applied

    apps.append(user_id)
    internship.applications = apps
    db.commit()
    db.refresh(internship)

    return internship

