"""Track public short videos with the existing read-only YouTube authorization."""
import json
import os
from analytics import access, client

def check(get):
    items=get('search',part='snippet',type='video',q='what if science shorts',
              videoDuration='short',maxResults=5)['items']
    videos=get('videos',part='statistics,contentDetails',id=','.join(v['id']['videoId'] for v in items))['items']
    channels=get('channels',part='statistics',id=items[0]['snippet']['channelId'])['items']
    assert videos and channels
    print(f'::notice::OAuth only, no API key. Search {len(items)}, videos {len(videos)}, channels {len(channels)}')

if __name__=='__main__':
    check(client(access(json.loads(os.environ.pop('ANALYTICS_JSON')))))
