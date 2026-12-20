"""Public US chart for the English-language idea generator."""
import base64
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from analytics import access, client

def main():
    get=client(access(json.loads(os.environ.pop('ANALYTICS_JSON'))))
    result=get('videos',part='snippet',chart='mostPopular',regionCode='US',maxResults=50)
    rows=[{'title':v['snippet']['title'],'id':v['id']} for v in result['items']]
    if not rows:
        raise ValueError('No chart')
    url='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/contents/trends.json'
    headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'}
    content=json.dumps(dict(at=datetime.now(timezone.utc).isoformat(),rows=rows)).encode()
    payload=dict(branch='youtube-state',message='Update US chart for ideas',content=base64.b64encode(content).decode())
    try:
        with urllib.request.urlopen(urllib.request.Request(url+'?ref=youtube-state',headers=headers),timeout=30) as r:
            payload['sha']=json.load(r)['sha']
    except urllib.error.HTTPError as e:
        if e.code!=404:
            raise
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers,method='PUT',data=json.dumps(payload).encode()),timeout=30):
        print('::notice::US trending rows',len(rows))

if __name__=='__main__':
    main()
