import gzip
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'youtube'))
import rivals as r


class RivalTests(unittest.TestCase):
    def test_rates_are_measured_not_inferred(self):
        self.assertIsNone(r.delta([[0,300]]))
        self.assertIsNone(r.delta([[0,300],[5,320]]))
        self.assertEqual(r.delta([[0,300],[7200,340]]),20)
        self.assertEqual(r.delta([[0,120],[r.DAY,150]],24),30)
        self.assertIsNone(r.delta([[0,100],[r.DAY*3,400]],24))
        self.assertIsNone(r.delta([[0,None],[7*r.DAY,400]],168))
        self.assertEqual(r.delta([[0,100],[7*r.DAY,75]],168),-25)

    def test_window_and_buckets(self):
        history=[]
        for h in range(32*24):
            history=r.observe(history,h*3600,h)
        self.assertLess(len(history),80)
        self.assertLess(history[-1][0]-history[0][0],30*r.DAY)
        self.assertEqual(r.observe(history,history[-1][0]+1,333)[-1][1],333)

    def test_only_public_recent_short_videos(self):
        now=1770000000
        s=dict(own='owner',following={},favorites=[],discovered=r.stamp(now),seeds={'a':'c'})
        videos=[]
        for ident,duration,privacy in [('a','PT1M','public'),('b','PT181S','public'),('c','PT3S','private')]:
            videos.append(dict(id=ident,snippet=dict(channelId='c',title='The Moon',
                publishedAt=r.datetime.fromtimestamp(now-600,r.timezone.utc).isoformat()),
                contentDetails=dict(duration=duration),status=dict(privacyStatus=privacy),statistics=dict(viewCount='50')))
        def get(path,**kw):
            if path=='channels':
                return dict(items=[dict(id=k,snippet=dict(title=k),statistics=dict(hiddenSubscriberCount=True),
                     contentDetails=dict(relatedPlaylists=dict(uploads=k))) for k in ['owner','c']])
            if path=='playlistItems':
                return dict(items=[])
            return dict(items=videos)
        r.refresh(get,s,now)
        self.assertEqual(list(s['videos']),['a'])
        self.assertIsNone(s['channels']['c']['subs'])
        self.assertIsNone(s['videos']['a']['speed'])
        self.assertTrue(0<=s['videos']['a']['score']<=100)

    def test_queue_replay_and_guest_boundary(self):
        now=1770000000
        raw={}
        store=MagicMock()
        store.read.side_effect=lambda path,*args:raw.get(path)
        store.write.side_effect=lambda path,data:raw.update({path:data})
        actions=[dict(id=k,active=True,version='sig',changed=now*1000) for k in
                 ('star:ABCDEFGHIJK','video:ABCDEFGHIJK','follow:@space')]
        def refresh(get,s,now):
            s.update(updated=now,videos={},channels={})
        with patch.object(r,'controls',return_value=actions),patch.object(r,'refresh',refresh), \
             patch.object(r,'resolve',return_value='channel'),patch.object(r,'analyze',return_value={'text':'ok'}) as ai:
            r.run(None,store,'own',now)
            r.run(None,store,'own',now+1)
            self.assertEqual(ai.call_count,2)
        guest=json.loads(gzip.decompress(raw['view/rivals.bin']))
        self.assertEqual(guest['favorites'],['ABCDEFGHIJK'])
        self.assertEqual(guest['following'],{'@space':'channel'})
        self.assertNotIn('commands',guest)
        self.assertNotIn('seen',guest)
