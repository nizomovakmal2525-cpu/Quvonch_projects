"""Refresh counts for the ten videos in the latest encrypted channel report."""
import base64
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from analytics import AESGCM, Ledger, SealedBox, TRANSPORT, access, client, recipient, add_subscribers, video_metrics
from autopilot import views_message


def report():
    auth = json.loads(os.environ.pop('YOUTUBE_OAUTH_JSON'))
    worker = json.loads(SealedBox(recipient(auth['refresh_token'], TRANSPORT)).decrypt(
        Path('youtube/worker.sealed').read_bytes()))
    blob = Ledger(worker).request('?ref=youtube-state', file='analytics.bin')
    raw = base64.b64decode(blob['content'])
    key = hashlib.sha256(('youtube-analytics:'+worker['sync']).encode()).digest()
    rows = json.loads(AESGCM(key).decrypt(raw[:12], raw[12:], None))['recent']
    ids = [r['id'] for r in rows]
    if len(ids) != 10 or len(set(ids)) != 10:
        raise ValueError('Expected ten videos')
    get = client(access(json.loads(os.environ.pop('ANALYTICS_JSON'))))
    items = get('videos', part='snippet,status,statistics', id=','.join(ids))['items']
    by_id = {v['id']:v for v in items if v['snippet']['channelId']==worker['channel']
             and v['status']['privacyStatus']=='public'}
    for row in rows:
        item = by_id[row['id']]
        row.update(title=item['snippet']['title'], published=item['snippet']['publishedAt'], **video_metrics(item))
    now = datetime.now(timezone.utc)
    add_subscribers(get, rows, now)
    text, counts = views_message(dict(updated=now.timestamp(),
        viewsSnapshot=dict(at=now.isoformat(), rows=rows)))
    if len(counts)!=10:
        raise ValueError('Incomplete report')
    return text
