from fastapi import APIRouter
from ML.infer import predict_score

router = APIRouter()

@router.post("/evaluate")
def evaluate(payload: dict):
    return {
        "score": predict_score(
            payload["topic"], 
            payload["question"], 
            payload["answer"]
        )
    }
