"""Read-only channel reports. Publish only an encrypted owner snapshot."""
import base64
import hashlib
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from daily import AESGCM, Ledger, SealedBox, TRANSPORT, recipient

DATA = 'https://www.googleapis.com/youtube/v3/'
REPORTS = 'https://youtubeanalytics.googleapis.com/v2/reports'
PT = ZoneInfo('America/Los_Angeles')
METRICS = 'views,estimatedMinutesWatched,averageViewDuration,likes,subscribersGained,subscribersLost'
SCOPES = {'https://www.googleapis.com/auth/'+s for s in ('youtube.readonly','yt-analytics.readonly')}


def access(auth):
    post = {k:auth[k] for k in ('client_id','client_secret','refresh_token')}
    post['grant_type'] = 'refresh_token'
    with urllib.request.urlopen('https://oauth2.googleapis.com/token',
                                urllib.parse.urlencode(post).encode(), timeout=30) as response:
        data = json.load(response)
    if not SCOPES.issubset(data['scope'].split()):
        raise ValueError('Missing read permissions')
    return data['access_token']


def client(token):
    def get(path, **params):
        url = (REPORTS if path=='reports' else DATA+path)+'?'+urllib.parse.urlencode(params)
        req = urllib.request.Request(url,headers={'Authorization':'Bearer '+token})
        with urllib.request.urlopen(req,timeout=30) as response:
            return json.load(response)
    return get


def seconds(duration):
    m = re.fullmatch(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',duration)
    return sum(int(x or 0)*unit for x,unit in zip(m.groups(),[3600,60,1])) if m else 0


def video_metrics(item):
    stats = item.get('statistics', {})
    def count(key):
        return int(stats[key]) if stats.get(key) is not None else None
    return dict(views=count('viewCount'), likes=count('likeCount'), comments=count('commentCount'))


def add_subscribers(get, rows, now):
    """Use channel reporting days to avoid treating delayed data as zero."""
    if not rows:
        return
    end = now.astimezone(PT).date()
    published = {r['id']: datetime.fromisoformat(r['published'].replace('Z','+00:00')).astimezone(PT).date()
                 for r in rows}
    params = dict(ids='channel==MINE', metrics='views,subscribersGained', endDate=end.isoformat())
    try:
        days = get('reports', dimensions='day', startDate=(end-timedelta(days=28)).isoformat(),
                   sort='-day', **params)
        if not days.get('rows'):
            return
        cutoff = max(row[0] for row in days['rows'])
        for r in rows:
            r['subscriberThrough'] = cutoff
        eligible = [vid for vid, day in published.items() if day.isoformat() <= cutoff]
        if not eligible:
            return
        params['endDate'] = cutoff
        result = get('reports', dimensions='video', filters='video=='+','.join(eligible),
                     startDate=min(published.values()).isoformat(), sort='-views', maxResults=50, **params)
        columns = [h['name'] for h in result['columnHeaders']]
        counts = {v[columns.index('video')]:int(v[columns.index('subscribersGained')])
                  for v in result.get('rows', [])}
        for r in rows:
            r['subscribers'] = counts.get(r['id']) if r['id'] in eligible else None
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, TypeError, ValueError):
        print('::warning::Per-video subscriber counts unavailable')


def recent_views(get, channel, playlist):
    uploads = get('playlistItems', part='contentDetails', playlistId=playlist, maxResults=50)
    ids = list(dict.fromkeys(i['contentDetails']['videoId'] for i in uploads['items']))
    if not ids:
        return []
    items = get('videos', part='snippet,status,statistics', id=','.join(ids))['items']
    rows = []
    for item in items:
        info = item['snippet']
        if info['channelId'] != channel or item['status']['privacyStatus'] != 'public':
            continue
        rows.append(dict(id=item['id'], title=info['title'], published=info['publishedAt'],
                         **video_metrics(item)))
    return sorted(rows, key=lambda r: r['published'], reverse=True)[:10]


def snapshot(get, channel, now):
    mine = get('channels',part='snippet,statistics,contentDetails',mine='true')['items']
    if len(mine)!=1 or mine[0]['id']!=channel:
        raise ValueError('Wrong channel')
    info = mine[0]
    end = now.astimezone(PT).date()-timedelta(days=1)

    def report(days, dimension, **params):
        start = end-timedelta(days=days-1)
        response = get('reports',ids='channel==MINE',startDate=start.isoformat(),
                       endDate=end.isoformat(),dimensions=dimension,**params)
        names = [h['name'] for h in response['columnHeaders']]
        return [dict(zip(names,r,strict=True)) for r in response.get('rows',[])]

    daily = report(28,'day',metrics=METRICS,sort='day')
    periods = {}
    for days in (7,28):
        videos = []
        while True:
            page = report(days,'video',metrics=METRICS,sort='-views',
                          startIndex=len(videos)+1,maxResults=200)
            videos.extend(page)
            if len(page)<200:
                break
        start = (end-timedelta(days=days-1)).isoformat()
        periods[str(days)] = dict(start=start,days=[r for r in daily if r['day']>=start],videos=videos)

    ids = list(dict.fromkeys(r['video'] for p in periods.values() for r in p['videos']))
    meta = {}
    for i in range(0,len(ids),50):
        for item in get('videos',part='snippet,contentDetails',id=','.join(ids[i:i+50]))['items']:
            if item['snippet']['channelId']==channel:
                meta[item['id']] = dict(title=item['snippet']['title'],at=item['snippet']['publishedAt'],
                                        seconds=seconds(item['contentDetails']['duration']))
    curves = {}
    for vid in list(dict.fromkeys(r['video'] for p in periods.values() for r in p['videos'][:10])):
        if vid not in meta:
            continue
        try:
            points = report(28,'elapsedVideoTimeRatio',metrics='audienceWatchRatio',filters='video=='+vid)
            curves[vid] = sorted([[p['elapsedVideoTimeRatio'],p['audienceWatchRatio']] for p in points])
        except urllib.error.HTTPError as err:
            if err.code not in (400,403,404):
                raise
            print('::warning::Retention unavailable for some videos')
            break
    recent = None
    try:
        recent = recent_views(get, channel, info['contentDetails']['relatedPlaylists']['uploads'])
        print(f'::notice::Read YouTube view counts for {sum(r["views"] is not None for r in recent)} public videos')
    except (urllib.error.URLError, TimeoutError, KeyError, ValueError):
        print('::warning::Recent video counts unavailable')
    return dict(recent=recent,updated=now.isoformat(),end=end.isoformat(),channel=info['snippet']['title'],
                subscribers=info['statistics'].get('subscriberCount'),periods=periods,meta=meta,curves=curves)


def seal(data, sync):
    key = hashlib.sha256(('youtube-analytics:'+sync).encode()).digest()
    iv = os.urandom(12)
    return iv+AESGCM(key).encrypt(iv,json.dumps(data,separators=(',',':')).encode(),None)


def main():
    secret = os.environ.pop('ANALYTICS_JSON','')
    if not secret:
        print('::notice::Waiting for separate read-only Analytics consent')
        return
    # The uploader token is used locally only to unlock the expected channel and owner key.
    auth = json.loads(os.environ.pop('YOUTUBE_OAUTH_JSON'))
    worker = json.loads(SealedBox(recipient(auth['refresh_token'],TRANSPORT)).decrypt(
        Path('youtube/worker.sealed').read_bytes()))
    data = snapshot(client(access(json.loads(secret))),worker['channel'],datetime.now(timezone.utc))
    ledger = Ledger(worker)
    payload = dict(branch='youtube-state',message='Refresh encrypted owner statistics',
                   content=base64.b64encode(seal(data,worker['sync'])).decode())
    try:
        payload['sha'] = ledger.request('?ref=youtube-state',file='analytics.bin')['sha']
    except urllib.error.HTTPError as err:
        if err.code!=404:
            raise
    ledger.request(data=payload,file='analytics.bin')
    print('::notice::Encrypted Analytics report saved')


if __name__=='__main__':
    try:
        main()
    except urllib.error.HTTPError as e:
        raise SystemExit(f'::error::Analytics HTTP {e.code}. Check API access and authorization.')
    except Exception as e:
        raise SystemExit('::error::Analytics stopped. Check channel and permissions. '+type(e).__name__)
