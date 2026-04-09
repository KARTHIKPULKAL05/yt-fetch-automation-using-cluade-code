"""
fetch_ai_n8n_channels.py

Searches YouTube for channels that teach AI and n8n automation, limited to those based in the United States.
Outputs a JSON list of matching channels (channel_id, title, description, country, subscriber_count).
"""

import os
import json
from pathlib import Path
from googleapiclient.discovery import build

YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')
if not YOUTUBE_API_KEY:
    raise RuntimeError('YOUTUBE_API_KEY not set in environment')

KEYWORDS = ['AI', 'n8n', 'automation']
MAX_RESULTS = 50  # per request (max allowed)


def build_service():
    return build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)


def search_channels(service, query, max_results=MAX_RESULTS):
    request = service.search().list(
        part='snippet',
        q=query,
        type='channel',
        maxResults=max_results
    )
    return request.execute()


def get_channel_details(service, channel_id):
    request = service.channels().list(
        part='snippet,statistics',
        id=channel_id
    )
    return request.execute()


def main():
    service = build_service()
    # Build a combined query string
    query = ' '.join(KEYWORDS)
    resp = search_channels(service, query)
    results = []
    for item in resp.get('items', []):
        ch_id = item['id']['channelId']
        details = get_channel_details(service, ch_id)
        if not details.get('items'):
            continue
        ch = details['items'][0]
        snippet = ch.get('snippet', {})
        stats = ch.get('statistics', {})
        country = snippet.get('country')
        # Only keep US‑based channels (country code 'US')
        if country != 'US':
            continue
        results.append({
            'channel_id': ch_id,
            'title': snippet.get('title'),
            'description': snippet.get('description'),
            'country': country,
            'subscriber_count': int(stats.get('subscriberCount', 0))
        })
    out_path = Path('.tmp') / 'ai_n8n_channels.json'
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open('w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f'Found {len(results)} US channels. Saved to {out_path}')

if __name__ == '__main__':
    main()
