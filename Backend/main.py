from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
import models.userModel as userModel, schemas.userSchemas as userSchemas, CRUD.createUser as createUser, models.assesmentModel as assesmentModel, schemas.assesmentSchemas as assesmentschemas, CRUD.createAssesment as createAssesment
from config.database import SessionLocal, engine, Base, get_db
from routers import userRouter, uploadPdfRouter, companyRouter, interviewRouter, evaluateAnswerRouter, internshipRouter
from fastapi.middleware.cors import CORSMiddleware

Base.metadata.create_all(bind=engine)
app = FastAPI()

origins = [
    "http://localhost:5173"
]

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,          # List of allowed origins
    allow_credentials=True,         # Allow cookies / auth headers
    allow_methods=["*"],            # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],            # Allow all headers
)

@app.get("/")
def read_root():
    return {"Hello": "World"}



app.include_router(userRouter.router)
app.include_router(uploadPdfRouter.router)
app.include_router(companyRouter.router)
app.include_router(interviewRouter.router)
app.include_router(evaluateAnswerRouter.router)
app.include_router(internshipRouter.router)
   

@app.post("/assesments", response_model=assesmentschemas.assesmentResponse)
def create_assesment(assesment: assesmentschemas.assesmentCreate, db: Session = Depends(get_db)):
    return createAssesment.create_assesment(db=db, assesment=assesment)