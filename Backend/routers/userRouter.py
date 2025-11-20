from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import schemas.userSchemas as schema
import CRUD.createUser as createUser
from config.database import get_db
from fastapi import HTTPException
import auth
import bcrypt
from models.userModel import User
from passlib.context import CryptContext

router = APIRouter(prefix="/users", tags=["users"])

@router.post("", response_model=schema.TokenResponse)
async def create_user(user: schema.UserCreate, db: Session = Depends(get_db)):
    try:
        new_user = await createUser.create_user(db=db, user=user)
        access_token = auth.create_access_token(data={"user_id": new_user.id, "is_user": True})
        # Sanitize user object for response (ensure integer fields where Pydantic expects int)
        def sanitize_user(u):
            # build a plain dict matching UserResponse
            user_dict = {
                "id": u.id,
                "name": u.name,
                "email": u.email,
                "phone": int(u.phone) if u.phone is not None else None,
                "linkedIn": u.linkedIn,
                "github": u.github,
                "leetcode": u.leetcode,
                "drive": u.drive,
                "domain": u.domain,
                "education": u.education or [],
                "projects": u.projects or [],
                "skills": [],
                "experience": u.experience or [],
            }

            for s in (u.skills or []):
                try:
                    name = s.get("name") if isinstance(s, dict) else getattr(s, "name", None)
                    level = s.get("level") if isinstance(s, dict) else getattr(s, "level", None)
                    score = s.get("score") if isinstance(s, dict) else getattr(s, "score", 0)
                    count = s.get("count") if isinstance(s, dict) else getattr(s, "count", 0)
                except Exception:
                    # fallback
                    name = getattr(s, "name", None)
                    level = getattr(s, "level", None)
                    score = getattr(s, "score", 0)
                    count = getattr(s, "count", 0)

                # Ensure numeric fields are ints (Pydantic expects int for score/count)
                try:
                    score = int(round(float(score)))
                except Exception:
                    try:
                        score = int(score)
                    except Exception:
                        score = 0

                try:
                    count = int(round(float(count)))
                except Exception:
                    try:
                        count = int(count)
                    except Exception:
                        count = 0

                user_dict["skills"].append({"name": name, "level": level, "score": score, "count": count})

            return user_dict

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": sanitize_user(new_user),
            "email" : new_user.email,
            "is_user": True,
            "message" : "User created successfully"
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

@router.post("/login", response_model=schema.TokenResponse)
def login_user(login_data: schema.UserLogin, db: Session = Depends(get_db)):
    
    user = db.query(User).filter(User.email == login_data.email).first()

    if not user:
        raise HTTPException(status_code=400, detail="Invalid email or password")

    if not bcrypt.checkpw(login_data.password.encode('utf-8'), user.password.encode('utf-8')):
        raise HTTPException(status_code=400, detail="Invalid email or password")
    
    access_token = auth.create_access_token(data={"user_id": user.id, "is_user": True})
    # sanitize user object before returning to satisfy response model types
    def sanitize_user(u):
        user_dict = {
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "phone": int(u.phone) if u.phone is not None else None,
            "linkedIn": u.linkedIn,
            "github": u.github,
            "leetcode": u.leetcode,
            "drive": u.drive,
            "domain": u.domain,
            "education": u.education or [],
            "projects": u.projects or [],
            "skills": [],
            "experience": u.experience or [],
        }

        for s in (u.skills or []):
            try:
                name = s.get("name") if isinstance(s, dict) else getattr(s, "name", None)
                level = s.get("level") if isinstance(s, dict) else getattr(s, "level", None)
                score = s.get("score") if isinstance(s, dict) else getattr(s, "score", 0)
                count = s.get("count") if isinstance(s, dict) else getattr(s, "count", 0)
            except Exception:
                name = getattr(s, "name", None)
                level = getattr(s, "level", None)
                score = getattr(s, "score", 0)
                count = getattr(s, "count", 0)

            try:
                score = int(round(float(score)))
            except Exception:
                try:
                    score = int(score)
                except Exception:
                    score = 0

            try:
                count = int(round(float(count)))
            except Exception:
                try:
                    count = int(count)
                except Exception:
                    count = 0

            user_dict["skills"].append({"name": name, "level": level, "score": score, "count": count})

        return user_dict

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "email": user.email,
        "is_user": True,
        "user": sanitize_user(user),
        "message": "Login successful"
    }