# train.py
"""
Simple SBERT + Ridge regression trainer.
Input CSV must have columns: topic,question,answer,score
Score must be numeric (e.g. 1-100). The script normalizes internally and outputs a pipeline file.

Usage:
    python train.py --csv data/example_train.csv --out artifacts/pipeline.joblib
"""

import os
import argparse
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.linear_model import Ridge
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error
import joblib
from tqdm import tqdm
import pickle

def make_context(row):
    # consistent context format used both in training and inference
    return f"[{row['topic']}] {row['question']} \n---\n {row['answer']}"

def load_and_prep(csv_path):
    df = pd.read_csv(csv_path)
    # keep only needed columns
    required = ['topic','question','answer','score']
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns in CSV: {missing}")
    df = df.dropna(subset=required)
    # coerce score to numeric
    df['score'] = pd.to_numeric(df['score'], errors='coerce')
    df = df.dropna(subset=['score'])
    # clamp scores to 1-100 if outside (you can change this)
    df['score'] = df['score'].clip(1,100)
    # normalization scale
    smin, smax = df['score'].min(), df['score'].max()
    # To keep final outputs stable across varied label scales we normalize to [0,1]
    if smin == smax:
        df['score_norm'] = 0.5  # all same score -> middle
    else:
        df['score_norm'] = (df['score'] - smin) / (smax - smin)
    df['context'] = df.apply(make_context, axis=1)
    return df, float(smin), float(smax)

def embed_texts(model, texts, batch_size=32):
    return model.encode(texts, batch_size=batch_size, show_progress_bar=True, convert_to_numpy=True)

def main(args):
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    print("Loading data...")
    df, smin, smax = load_and_prep(args.csv)
    print(f"Loaded {len(df)} examples. Score range in data: {smin} to {smax}")

    print("Loading SBERT model:", args.embed_model)
    embed_model = SentenceTransformer(args.embed_model)

    print("Computing embeddings...")
    X = embed_texts(embed_model, df['context'].tolist(), batch_size=args.batch_size)
    y = df['score_norm'].values

    # split
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=args.val_split, random_state=42)
    print(f"Train size: {len(X_train)}, Val size: {len(X_val)}")

    # train simple regressor
    print("Training Ridge regressor...")
    reg = Ridge(alpha=args.alpha, random_state=42)
    reg.fit(X_train, y_train)

    # val metrics (on normalized scale)
    y_pred = reg.predict(X_val)
    y_pred = np.clip(y_pred, 0.0, 1.0)
    mae = mean_absolute_error(y_val, y_pred)
    mse = mean_squared_error(y_val, y_pred)
    print(f"Validation MAE (norm): {mae:.4f}, MSE (norm): {mse:.6f}")

    # Save pipeline
    pipeline = {
        'regressor': reg,
        'embed_model_name': args.embed_model,
        'score_min': smin,
        'score_max': smax,
    }
    joblib.dump(pipeline, args.out)
    print(f"Saved pipeline to {args.out}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--csv', required=True, help='Training CSV path')
    parser.add_argument('--out', default='artifacts/pipeline.joblib', help='Output pipeline path')
    parser.add_argument('--embed_model', default='all-mpnet-base-v2', help='SentenceTransformer model name')
    parser.add_argument('--batch_size', type=int, default=32)
    parser.add_argument('--val_split', type=float, default=0.1)
    parser.add_argument('--alpha', type=float, default=1.0)
    args = parser.parse_args()
    main(args)
