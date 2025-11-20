from sqlalchemy.orm import session
from sqlalchemy.orm.attributes import flag_modified
from sqlalchemy import text
from fastapi import APIRouter, Depends, HTTPException, Form, UploadFile
from datetime import datetime
import schemas.assesmentSchemas as schema
import schemas.interviewSchemas as schema
from config.database import get_db
import json
from typing import List
import random
import os
import math
from faster_whisper import WhisperModel
import ffmpeg
from ML.infer import predict_score
from models.userModel import User

model = WhisperModel("base") 


router = APIRouter(prefix="/interviews", tags=["interviews"])

UPLOAD_DIR = "uploads/audio"
os.makedirs(UPLOAD_DIR, exist_ok=True)
def convert_to_wav(input_path, output_path):
    (
        ffmpeg
        .input(input_path)
        .output(output_path, format="wav")
        .run(overwrite_output=True)
    )


@router.post("/{user_id}")
async def submit_interview_answer(
    user_id: int,
    question: str = Form(...),
    domain: str = Form(...),
    questionId: int = Form(...),
    audio: UploadFile = None,
    db: session = Depends(get_db)
):
    try:
        if not audio:
            raise HTTPException(status_code=400, detail="No audio file provided")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"user{user_id}_{domain}_{questionId}_{timestamp}.webm"
        filepath = os.path.join(UPLOAD_DIR, filename)

        webm_path = f"uploads/audio/{audio.filename}"
        wav_path = webm_path.replace(".webm", ".wav")

        with open(webm_path, "wb") as f:
          f.write(await audio.read())

        segments, _ = model.transcribe(webm_path)
        text = " ".join([segment.text for segment in segments])

        print(text)

        score = predict_score(domain, question, text)
        print("Predicted Score:", score)

        # Update user's skill score in database
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Get user's skills - create a copy to ensure SQLAlchemy detects changes
        skills = list(user.skills) if user.skills else []
        
        # Find the skill matching the domain
        skill_found = False
        for skill in skills:
            if skill.get('name') == domain:
                skill_found = True
                current_score = float(skill.get('score', 0))
                current_count = int(skill.get('count', 0))
                
                
                if current_count == 0:
                    
                    skill['score'] = math.ceil(float(score))
                    skill['count'] = 1
                else:

                    total_score = (current_score * current_count) + float(score)
                    new_count = current_count + 1
                    new_average_score = total_score / new_count
                    skill['score'] = math.ceil(float(new_average_score))
                    skill['count'] = new_count
                
                break
        
        # If skill not found, add it (shouldn't happen in normal flow, but handle it)
        if not skill_found:
            skills.append({
                'name': domain,
                'level': 'beginner',  # Default level, should be set from user profile
                'score': float(score),
                'count': 1
            })
        
        # Update user's skills in database - create new list to trigger change detection
        user.skills = skills
        flag_modified(user, "skills")  # Explicitly flag the JSONB field as modified
        db.commit()
        db.refresh(user)
        
        # Get the updated skill for logging
        updated_skill = next((s for s in skills if s.get('name') == domain), None)
        if updated_skill:
            print(f"Updated skill '{domain}' for user {user_id}: score={updated_skill.get('score')}, count={updated_skill.get('count')}")

        return {
            "message": text,
            "user_id": user_id,
            "question": question,
            "domain": domain,
            "file_saved_as": filename,
            "score": score,
        }
    
        

    except Exception as e:
        print("Error uploading answer:", e)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{user_id}", response_model=schema.InterviewResponse)
async def get_interview_by_user_id(user_id: int, db: session = Depends(get_db)):
    skill = db.execute(
    text("SELECT skills FROM users WHERE id = :id"),
    {"id": user_id}
).fetchone()

    if not skill:
        raise HTTPException(status_code=404, detail="Interview not found")
    
    skills = skill[0]

    n = len(skills)

    count = 0
    alternate = False

    if(n == 1):
        count = 5
    elif(n <= 3):
        count = 3
    elif(n <= 5):
        count = 2
    elif(n <= 7):
        count = 1
    else:
        count = 1
        alternate = True

    all_questions = db.execute(text("SELECT * FROM assesments")).fetchall()

    questions_by_skill = {}
    response = []

    for q in all_questions:
        skill_name = q[1]     
        questions = q[2]      
        questions_by_skill[skill_name] = questions

    
    for s in skills:
        name = s['name']
        level = s['level']

        print(name)
        size = len(questions_by_skill[name])

        print(size)

        for i in range(count):
            if(level == "beginner"):
                n = random.randint(0, size//3 - 1)
                q = questions_by_skill[name][n]
            elif(level == "intermediate"):
                n = random.randint(size//3, 2*size//3 - 1)
                q = questions_by_skill[name][n]
            else:
                n = random.randint(2*size//3, size - 1)
                q = questions_by_skill[name][n]
        
            response.append((name, q))
    print(response)
            
    return {"questions": [{"skill": s, "question": q} for s, q in response]}



