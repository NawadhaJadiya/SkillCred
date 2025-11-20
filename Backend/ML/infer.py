from sentence_transformers import SentenceTransformer
import joblib
import numpy as np

pipeline = joblib.load("ML/artifacts/pipeline.joblib")

reg = pipeline["regressor"]
embed_model_name = pipeline["embed_model_name"]
smin = pipeline["score_min"]
smax = pipeline["score_max"]

embed_model = SentenceTransformer(embed_model_name)

def predict_score(topic, question, answer):
    text = f"[{topic}] {question} --- {answer}"
    embedding = embed_model.encode([text], convert_to_numpy=True)
    pred_norm = reg.predict(embedding)[0]
    pred_norm = np.clip(pred_norm, 0, 1)
    score = pred_norm * (smax - smin) + smin
    return float(score)
