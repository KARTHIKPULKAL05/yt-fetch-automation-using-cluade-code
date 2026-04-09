"""
analyze_youtube.py

Loads raw YouTube data from `.tmp/youtube_raw.json`, computes summary statistics,
creates charts with matplotlib/seaborn, and writes a CSV summary and chart images.
"""

import json
import csv
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

RAW_PATH = Path('.tmp') / 'youtube_raw.json'
CSV_PATH = Path('.tmp') / 'summary.csv'
CHART_DIR = Path('.tmp') / 'charts'

def load_data():
    with RAW_PATH.open('r', encoding='utf-8') as f:
        return json.load(f)

def to_dataframe(videos):
    df = pd.DataFrame(videos)
    # Convert numeric fields
    df['view_count'] = pd.to_numeric(df.get('viewCount', 0), errors='coerce')
    df['like_count'] = pd.to_numeric(df.get('likeCount', 0), errors='coerce')
    df['comment_count'] = pd.to_numeric(df.get('commentCount', 0), errors='coerce')
    df['published_at'] = pd.to_datetime(df['published_at'])
    return df

def compute_top_videos(df, n=5):
    return df.nlargest(n, 'view_count')

def sentiment_score(title):
    # Simple keyword‑based sentiment proxy
    positive = ['guide', 'tutorial', 'deep dive', 'best']
    negative = ['fail', 'problem', 'error', 'issue']
    title_lower = title.lower()
    score = sum(word in title_lower for word in positive) - sum(word in title_lower for word in negative)
    return score

def enrich(df):
    df['sentiment'] = df['title'].apply(sentiment_score)
    # Ensure published_at is a datetime for calculations
    df['published_at'] = pd.to_datetime(df['published_at'], errors='coerce')
    # Views per day metric
    df['days_since'] = (pd.Timestamp.utcnow() - df['published_at']).dt.days.replace(0, 1)
    df['views_per_day'] = df['view_count'] / df['days_since']
    return df

def save_summary(df):
    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CSV_PATH, index=False)
    print(f'Summary CSV saved to {CSV_PATH}')

def plot_charts(df):
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    # 1. Views per day distribution
    plt.figure(figsize=(8,5))
    sns.histplot(df['views_per_day'].dropna(), bins=30, kde=True)
    plt.title('Views per Day Distribution')
    plt.xlabel('Views per Day')
    plt.tight_layout()
    view_chart = CHART_DIR / 'views_per_day.png'
    plt.savefig(view_chart)
    plt.close()
    # 2. Sentiment distribution
    plt.figure(figsize=(8,5))
    sns.countplot(x='sentiment', data=df)
    plt.title('Title Sentiment Distribution')
    plt.xlabel('Sentiment Score')
    plt.tight_layout()
    sentiment_chart = CHART_DIR / 'sentiment.png'
    plt.savefig(sentiment_chart)
    plt.close()
    print(f'Charts saved to {CHART_DIR}')

def main():
    videos = load_data()
    df = to_dataframe(videos)
    df = enrich(df)
    top5 = compute_top_videos(df)
    print('Top 5 videos by view count:')
    print(top5[['title', 'view_count']])
    save_summary(df)
    plot_charts(df)

if __name__ == '__main__':
    main()
