import io
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image

sys.path.extend(str(Path(__file__).resolve().parents[1]/p) for p in ('youtube','animation','.'))
import production
from animation import methods
from autopilot import style_stats


class Methods(unittest.TestCase):
    def test_catalog_order(self):
        expected=set(range(1,100))-set(range(1,8))-{35,42,56,57,66,*range(86,91),*range(94,99)}
        self.assertEqual(list(methods.CAT),[f'op{i:02}' for i in sorted(expected)])
        self.assertEqual(len(set(x['sha'] for x in methods.CAT.values())),77)
        for k in methods.CAT:
            self.assertEqual(methods.keys({'style':k}),[k])

    def test_sentence_cuts_preserve_all_spoken_words(self):
        p=dict(script='A planet. Two moons!\nNow three?',scenes=[dict(label='Orbit'),dict(label='Change')])
        cuts=methods.storyboard(p)
        self.assertEqual([x['scene'] for x in cuts],[0,0,1])
        self.assertEqual(' '.join(x['narration'] for x in cuts).split(),p['script'].split())

    def test_mixed_order(self):
        for value in ('op08','op08,classic','op08,op08','op08,op09,op10,op11','op08,op01'):
            with self.assertRaises(methods.Rejected):
                methods.keys(dict(style='opMix',mix=value))
        keys=methods.keys(dict(style='opMix',mix='op40,op08,op48'))
        self.assertEqual([keys[methods.group(i,3,5)] for i in range(5)],['op40','op40','op08','op08','op48'])

    def test_preview_rejects_duplicate(self):
        buf=io.BytesIO()
        img=Image.new('RGB',(720,720))
        img.paste('red',(100,100,400,400))
        img.save(buf,'JPEG')
        with self.assertRaisesRegex(methods.Rejected,'Takroriy'):
            methods.audit('op40',[],dict(quality=720,ratio='1:1'),[buf.getvalue()]*2)

    def test_guide_mismatch(self):
        methods.guide.cache_clear()
        with patch.object(methods.requests,'get') as get:
            get.return_value.status_code=200
            get.return_value.content=b'unapproved'
            with self.assertRaises(methods.Rejected):
                methods.guide('op40')

    def test_analytics(self):
        rows=[dict(src='a',title='Title',methods=['op08','op10'],style='opMix')]
        data={'periods':{'28':dict(videos=[dict(video='123',views=42)])}}
        stats=style_stats(rows,{'a':dict(id='123')},data)
        self.assertEqual(set(stats),{'op08','op10'})
        self.assertEqual(stats['op10']['views'],42)
