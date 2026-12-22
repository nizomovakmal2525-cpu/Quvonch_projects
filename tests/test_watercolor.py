import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.extend(str(Path(__file__).resolve().parents[1]/p) for p in ('youtube','animation','.'))
from animation import methods
import production
import watercolor_samples


class FieldJournal(unittest.TestCase):
    @patch.object(methods,'guide')
    def test_editions(self,guide):
        ids=set()
        for i in range(3):
            command,plan=watercolor_samples.order(i)
            ids.add(command['id'])
            self.assertEqual(command['id'],watercolor_samples.order(i)[0]['id'])
            s=command['settings']
            production.check_plan(plan,s,[])
            self.assertEqual(s['publish'],'library')
            shots=methods.storyboard(plan)
            for shot,card in zip(shots,plan['cards'],strict=True):
                shot['card']=card
            program=methods.program('op10',shots,s,'')
            rows=program['design']['rows']
            self.assertEqual([r['caption'] for r in rows.values()],plan['script'].splitlines())
            self.assertFalse(methods.director.repeated(rows))
            self.assertGreaterEqual(len({r['camera'] for r in rows.values()}),4)
        self.assertEqual(len(ids),3)

    @patch.object(methods,'guide')
    @patch.object(methods,'ask')
    def test_custom_marks(self,ask,guide):
        row=dict(index=6,subject='custom',habitat='mist',camera='push',note='Stem')
        shot=dict(index=6,label='Flower',narration='The flower opens.')
        def draw(marks):
            ask.return_value=json.dumps(dict(scenes=[dict(row,strokes=json.dumps(marks))]))
            return methods.program('op10',[shot],dict(subtitles=False,language='en'), '')['design']['rows'][6]
        mark=['jade',10,80,40,20,8,.75]
        self.assertEqual(draw([mark])['caption'],'')
        self.assertEqual(draw([mark])['drawing'],[mark])
        for marks in [[],[mark]*81,[mark[:-1]+[float('nan')]], [['script',*mark[1:]]],
                      [mark[:-2]+[101,1]], [mark[:-2]+[False,.5]]]:
            with self.assertRaises(methods.Rejected):
                draw(marks)
