import unittest
import sys
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'youtube'))
from analytics import snapshot, seal, seconds, AESGCM, hashlib, json

now = datetime(2026,12,20,3,tzinfo=timezone.utc)


def fake(path, **query):
    if path=='channels':
        return dict(items=[dict(id='abc',contentDetails=dict(relatedPlaylists=dict(uploads='uploads')),snippet=dict(title='Quvonch'),statistics=dict(subscriberCount='380'))])
    if path=='playlistItems':
        return dict(items=[dict(contentDetails=dict(videoId=v)) for v in ('a','b','c','d')])
    if path=='videos' and 'statistics' in query['part']:
        return dict(items=[dict(id=v, snippet=dict(channelId='other' if v=='c' else 'abc',title=v,
            publishedAt=now.isoformat()),status=dict(privacyStatus='private' if v=='b' else 'public'),
            statistics={} if v=='d' else dict(viewCount='0')) for v in query['id'].split(',')])
    if path=='videos':
        return dict(items=[dict(id=v,snippet=dict(channelId='abc',title='Title '+v,publishedAt=now.isoformat()),
                                contentDetails=dict(duration='PT55S')) for v in query['id'].split(',')])
    dim = query['dimensions']
    if dim=='day':
        rows = [[f'2026-12-{n:02}', n*12,35,20,15,3,1] for n in range(1,19)]
    elif dim=='video':
        rows = [['v'+str(n),n*40,25,23,3,1,0] for n in range(12,0,-1)]
    else:
        rows = [[0.2,0.8],[0.4,0.5]]
    return dict(columnHeaders=[dict(name=k) for k in [dim]+query['metrics'].split(',')],rows=rows)


class Analytics(unittest.TestCase):
    def test_channel(self):
        with self.assertRaises(ValueError):
            snapshot(fake,'wrong',now)

    def test_dates_and_curve(self):
        report=snapshot(fake,'abc',now)
        self.assertEqual([(r['id'],r['views']) for r in report['recent']],[('a',0),('d',None)])
        self.assertEqual(report['end'],'2026-12-18')
        self.assertEqual(len(report['periods']['7']['days']),7)
        self.assertEqual(len(report['curves']),10)
        self.assertEqual(seconds('PT1H1M3S'),3663)
        self.assertEqual(report['meta']['v1']['seconds'],55)

    def test_sealed(self):
        data=snapshot(fake,'abc',now)
        raw=seal(data,'owner')
        self.assertNotIn(b'Quvonch',raw)
        key=hashlib.sha256(b'youtube-analytics:owner').digest()
        self.assertEqual(json.loads(AESGCM(key).decrypt(raw[:12],raw[12:],None)),data)

    def test_empty(self):
        def empty(path,**params):
            result=fake(path,**params)
            result.pop('rows',None)
            return result
        self.assertEqual(snapshot(empty,'abc',now)['periods']['7']['videos'],[])


if __name__=='__main__':
    unittest.main()
