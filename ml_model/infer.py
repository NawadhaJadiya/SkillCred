# infer.py
"""
Inference script for SBERT+Ridge pipeline.
Input CSV should have: topic,question,answer  (score optional)
Outputs CSV with column pred_score (1-100)

Usage:
    python infer.py --pipeline artifacts/pipeline.joblib --csv data/to_grade_example.csv --out results.csv
"""

import argparse
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
import joblib
import os

def make_context(topic, question, answer):
    return f"[{topic}] {question} \n---\n {answer}"

def load_pipeline(path):
    data = joblib.load(path)
    return data

def predict(pipeline_path, csv_in, csv_out, batch_size=32):
    pipe = load_pipeline(pipeline_path)
    model_name = pipe['embed_model_name']
    smin = float(pipe['score_min'])
    smax = float(pipe['score_max'])
    reg = pipe['regressor']

    model = SentenceTransformer(model_name)
    df = pd.read_csv(csv_in)
    if not all(c in df.columns for c in ['topic','question','answer']):
        raise ValueError("Input CSV must include columns: topic,question,answer")

    texts = [make_context(r['topic'], r['question'], r['answer']) for _, r in df.iterrows()]
    emb = model.encode(texts, batch_size=batch_size, show_progress_bar=True, convert_to_numpy=True)
    y_norm = reg.predict(emb)
    y_norm = np.clip(y_norm, 0.0, 1.0)
    # rescale to original training scale, but we want final in 1-100 as product requirement
    # We'll map normalized prediction to 1-100 directly (safer product output)
    y_1_100 = 1.0 + y_norm * 99.0
    df['pred_score'] = y_1_100
    df.to_csv(csv_out, index=False)
    print(f"Saved predictions to {csv_out}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--pipeline', required=True, help='path to pipeline.joblib')
    parser.add_argument('--csv', required=True, help='CSV to grade (topic,question,answer)')
    parser.add_argument('--out', default='results.csv', help='Output CSV with pred_score column')
    parser.add_argument('--batch_size', type=int, default=32)
    args = parser.parse_args()
    predict(args.pipeline, args.csv, args.out, batch_size=args.batch_size)
