from fastapi import APIRouter, HTTPException
import pandas as pd
from app.utils.sentiment import analyze_sentiment
from app.utils.topics import extract_topics
import os, json

router = APIRouter()

@router.get('/analysis/{filename}')
def analyze(filename: str):
    path = os.path.join('uploads', filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail='File not found')
    df = pd.read_csv(path)
    # assume text column is first non-empty string column; try common names
    text_col = None
    for c in ['feedback','review','comment','text']:
        if c in df.columns:
            text_col = c; break
    if text_col is None:
        # fallback to first string-like column
        for c in df.columns:
            if df[c].dtype == object:
                text_col = c; break
    if text_col is None:
        raise HTTPException(status_code=400, detail='No text column found in CSV')

    texts = df[text_col].fillna('').astype(str).tolist()
    sentiments = [analyze_sentiment(t) for t in texts]
    df['_sentiment'] = sentiments
    counts = df['_sentiment'].value_counts().to_dict()
    topics = extract_topics(texts, num_topics=3)

    sample = df.head(10).to_dict(orient='records')
    return {
        'rows': len(df),
        'sentiment_counts': {'Positive': counts.get('Positive',0), 'Neutral': counts.get('Neutral',0), 'Negative': counts.get('Negative',0)},
        'topics': topics,
        'sample_rows': sample
    }
