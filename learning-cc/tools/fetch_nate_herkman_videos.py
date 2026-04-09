"""
fetch_nate_herkman_videos.py

Fetches the 10 most recent YouTube videos from the channel "Nate Herkman" using the YouTube Data API.

Requires:
- YOUTUBE_API_KEY set in .env (already present in repository)
- googleapiclient.discovery library

Outputs JSON to `.tmp/nate_herkman_latest.json`.
"""

import os
import json
from pathlib import Path
from googleapiclient.discovery import build

# Load API key
YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')
if not YOUTUBE_API_KEY:
    raise RuntimeError('YOUTUBE_API_KEY not set in environment')

def build_service():
    return build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)

def get_channel_id(service, query='Nate Herkman'):
    """Search for a channel matching the query and return its channelId."""
    request = service.search().list(
        part='snippet',
        q=query,
        type='channel',
        maxResults=1
    )
    response = request.execute()
    items = response.get('items', [])
    if not items:
        raise RuntimeError(f'No channel found for query: {query}')
    return items[0]['id']['channelId']

def fetch_latest_videos(service, channel_id, count=10):
    """Return a list of the latest `count` videos for the given channel."""
    request = service.search().list(
        part='snippet',
        channelId=channel_id,
        order='date',
        type='video',
        maxResults=count
    )
    response = request.execute()
    videos = []
    for item in response.get('items', []):
        vid_id = item['id']['videoId']
        snippet = item['snippet']
        videos.append({
            'video_id': vid_id,
            'title': snippet['title'],
            'description': snippet.get('description', ''),
            'published_at': snippet['publishedAt'],
            'channel_id': channel_id,
            'channel_title': snippet.get('channelTitle')
        })
    return videos

def main():
    service = build_service()
    channel_id = get_channel_id(service)
    videos = fetch_latest_videos(service, channel_id, count=10)
    out_path = Path('.tmp') / 'nate_herkman_latest.json'
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open('w', encoding='utf-8') as f:
        json.dump(videos, f, ensure_ascii=False, indent=2)
    print(f'Saved {len(videos)} videos to {out_path}')

if __name__ == '__main__':
    main()
