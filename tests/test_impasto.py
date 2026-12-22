import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.extend(str(Path(__file__).resolve().parents[1]/p) for p in ('youtube','animation','.'))
from animation import methods
import production
import impasto_samples


class Impasto(unittest.TestCase):
    @patch.object(methods,'guide')
    def test_editions(self,guide):
        ids=set()
        for i in range(3):
            command,plan=impasto_samples.order(i)
            ids.add(command['id'])
            self.assertEqual(command['id'],impasto_samples.order(i)[0]['id'])
            s=command['settings']
            production.check_plan(plan,s,[])
            self.assertEqual(s['publish'],'library')
            shots=methods.storyboard(plan)
            for shot,card in zip(shots,plan['cards'],strict=True):
                shot['card']=card
            program=methods.program('op11',shots,s,'')
            rows=program['design']['rows']
            self.assertEqual([r['caption'] for r in rows.values()],plan['script'].splitlines())
            self.assertFalse(methods.director.repeated(rows))
            self.assertGreaterEqual(len({r['camera'] for r in rows.values()}),4)
        self.assertEqual(len(ids),3)

    @patch.object(methods,'guide')
    @patch.object(methods,'ask')
    def test_custom_planes(self,ask,guide):
        row=dict(index=2,subject='custom',habitat='ocean',camera='push',tone='dusk')
        shot=dict(index=2,label='Sail',narration='Wind lifts a sail.')
        def draw(shapes):
            ask.return_value=json.dumps(dict(scenes=[dict(row,geometry=json.dumps(shapes))]))
            return methods.program('op11',[shot],dict(subtitles=False,language='en'),'')['design']['rows'][2]
        face=['cream',10,80,40,20,40,80]
        self.assertEqual(draw([face])['caption'],'')
        self.assertEqual(draw([face])['drawing'],[face])
        for shapes in [[],[face]*41,[face[:-1]+[float('nan')]], [['script',*face[1:]]],
                       [face[:-1]], [face[:-1]+[False]], [face[:-1]+[101]]]:
            with self.assertRaises(methods.Rejected):
                draw(shapes)
