import json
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

    @staticmethod
    def scene(index):
        parts=[dict(shape='circle',x=x,y=50,w=20,h=20,dx=5) for x in [20,50,80]]
        return dict(index=index,layers=parts,title='Example',detail='Example fact',
                    mode='spread',signal=[2,1,0,90],ratio=2)

    @patch.object(methods,'guide')
    @patch.object(methods,'ask')
    def test_studio_preserves_absolute_indices_and_only_runs_engine(self,ask,guide):
        shots=[dict(index=i,narration='New topic') for i in range(7,20)]
        rows=[self.scene(i) for i in range(7,20)]
        rows[0]['title']='throw Error("example")'
        for key in ('op40','op41','op44','op76','op93'):
            ask.side_effect=[json.dumps(dict(scenes=x)) for x in [rows[:12],rows[12:]]]
            program=methods.program(key,shots,dict(language='en'),'')
            self.assertEqual(program['code'],methods.studio.ENGINE)
            self.assertNotIn(rows[0]['title'],program['code'])
            self.assertEqual(list(program['design']['rows']),list(range(7,20)))
            self.assertEqual(program['design']['style'],key)
            if key=='op76':
                self.assertEqual(program['design']['rows'][7]['ratio'],2)

    def test_studio_invalid_drawings(self):
        for issue in ['static','order','path','ratio','empty','nan']:
            row=self.scene(0)
            parts=row['layers']
            if issue=='static':
                for part in parts:
                    part.pop('dx')
            elif issue=='order':
                row['index']=1
            elif issue=='path':
                parts[0]['shape']='M0 0;alert(1)'
            elif issue=='ratio':
                row['ratio']=0
            elif issue=='empty':
                parts[0]['w']=0
            else:
                parts[0]['x']=float('nan')
            with self.subTest(issue=issue),self.assertRaises(ValueError):
                methods.studio.validate('op76',[dict(index=0)],dict(scenes=[row]))

    @patch.object(methods.time,'sleep')
    @patch.object(methods.requests,'post')
    def test_gemini_waits_only_for_transient_limits(self,post,sleep):
        from unittest.mock import Mock
        ok=Mock(status_code=200)
        daily=Mock(status_code=429,text='RequestsPerDay')
        post.side_effect=[Mock(status_code=429,text='RequestsPerMinute'),ok,daily]
        self.assertIs(methods.gemini_post('test'),ok)
        self.assertIs(methods.gemini_post('test'),daily)
        sleep.assert_called_once_with(62)

    @patch.dict('os.environ',GEMINI_API_KEY_3='artist',GEMINI_API_KEY_4='critic')
    @patch.object(methods.requests,'post')
    def test_fixed_gemini_roles(self,post):
        response=post.return_value
        response.json.return_value=dict(candidates=[dict(finishReason='STOP',content=dict(parts=[dict(text='ok')]))])
        methods.ask('draw')
        methods.ask('audit',b'jpeg')
        self.assertEqual([x.kwargs['headers']['x-goog-api-key'] for x in post.call_args_list],['artist','critic'])
        response.status_code=429
        response.ok=False
        response.text='RequestsPerDay'
        with self.assertRaisesRegex(methods.Rejected,'animatsiya.*429'):
            methods.ask('draw')
        self.assertEqual(post.call_count,3)

    @patch.dict('os.environ',{'GEMINI_API_KEY':'ideas'},clear=True)
    def test_missing_artist_does_not_use_ideas(self):
        with self.assertRaisesRegex(methods.Rejected,'GEMINI_API_KEY_3'):
            methods.ask('draw')

    def test_grid_and_camera_controls(self):
        for key,field,good,bad in [
            ('op40','gridSide',3,1.5),('op40','gridSide',0,13),
            ('op41','fieldMetres',500000,-1),('op41','view','vortex','unknown')]:
            with self.subTest(field=field):
                validate=methods.studio.validate
                scene=self.scene(7)
                scene[field]=good
                shots=[dict(index=7)]
                self.assertEqual(validate(key,shots,dict(scenes=[scene]))[7][field],good)
                self.assertIn(field,methods.studio.scene_schema(key)['properties']['scenes']['items']['required'])
                scene[field]=bad
                with self.assertRaises(ValueError):
                    validate(key,shots,dict(scenes=[scene]))

    def test_procedural_geometry_is_generated_only_by_renderer(self):
        for key,layout in [('op40',dict(gridSide=4)),('op41',dict(view='cyclone'))]:
            row=dict(self.scene(0),layers=[],**layout)
            self.assertEqual(methods.studio.validate(key,[dict(index=0)],dict(scenes=[row]))[0]['layers'],[])
            for field in layout:
                del row[field]
            with self.assertRaises(ValueError):
                methods.studio.validate(key,[dict(index=0)],dict(scenes=[row]))
