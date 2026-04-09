"""
fetch_youtube.py

Fetches YouTube video and channel data for a given set of niche keywords using the YouTube Data API.

Requires:
- `YOUTUBE_API_KEY` in .env
- `googleapiclient.discovery` library

Outputs raw JSON to `.tmp/youtube_raw.json`.
"""

import os
import json
from googleapiclient.discovery import build
from pathlib import Path

# Load API key from .env (simple fallback)
YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')
if not YOUTUBE_API_KEY:
    raise RuntimeError('YOUTUBE_API_KEY not set in environment')

# Define search parameters – focus on AI & automation niche
KEYWORDS = [
    "AI",
    "Artificial Intelligence",
    "AI automation",
    "Machine Learning",
    "Deep Learning",
]
MAX_RESULTS_PER_QUERY = 50  # max per request (YouTube allows up to 50)
TOTAL_LIMIT = 200  # aim for ~200 videos total across keywords


def fetch_all_videos(service, query, total_limit=TOTAL_LIMIT):
    videos = []
    next_page_token = None
    while len(videos) < total_limit:
        request = service.search().list(
            part='snippet',
            q=query,
            type='video',
            order='viewCount',
            maxResults=min(MAX_RESULTS_PER_QUERY, total_limit - len(videos)),
            pageToken=next_page_token
        )
        resp = request.execute()
        items = resp.get('items', [])
        for item in items:
            video_id = item['id']['videoId']
            snippet = item['snippet']
            video_data = {
                'video_id': video_id,
                'title': snippet['title'],
                'description': snippet.get('description', ''),
                'published_at': snippet['publishedAt'],
                'channel_id': snippet['channelId'],
                'channel_title': snippet['channelTitle'],
                'keywords': query,
            }
            # Video stats
            stats_resp = service.videos().list(part='statistics', id=video_id).execute()
            stats = stats_resp.get('items', [{}])[0].get('statistics', {})
            video_data['viewCount'] = int(stats.get('viewCount', 0))
            video_data['likeCount'] = int(stats.get('likeCount', 0))
            video_data['commentCount'] = int(stats.get('commentCount', 0))
            # Channel stats
            chan_resp = fetch_channel_stats(service, video_data['channel_id'])
            if chan_resp.get('items'):
                chan = chan_resp['items'][0]
                video_data['channel_subscribers'] = int(chan['statistics'].get('subscriberCount', 0))
                video_data['channel_view_count'] = int(chan['statistics'].get('viewCount', 0))
            videos.append(video_data)
            if len(videos) >= total_limit:
                break
        next_page_token = resp.get('nextPageToken')
        if not next_page_token:
            break
    return videos


def main():
    service = build_service()
    all_videos = []
    for kw in KEYWORDS:
        vids = fetch_all_videos(service, kw)
        all_videos.extend(vids)
        if len(all_videos) >= TOTAL_LIMIT:
            break
    # Trim in case we overshoot
    all_videos = all_videos[:TOTAL_LIMIT]
    out_path = Path('.tmp') / 'youtube_raw.json'
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open('w', encoding='utf-8') as f:
        json.dump(all_videos, f, ensure_ascii=False, indent=2)
    print(f'Saved {len(all_videos)} video records to {out_path}')

