import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.extend(str(Path(__file__).resolve().parents[1]/p) for p in ('youtube','animation','.'))
from animation import methods
import production
import crayon_samples


class PictureBook(unittest.TestCase):
    @patch.object(methods,'guide')
    def test_library_editions(self,guide):
        ids=set()
        for i in range(3):
            command,plan=crayon_samples.order(i)
            ids.add(command['id'])
            self.assertEqual(command['id'],crayon_samples.order(i)[0]['id'])
            s=command['settings']
            production.check_plan(plan,s,[])
            self.assertEqual(s['publish'],'library')
            shots=methods.storyboard(plan)
            for shot,card in zip(shots,plan['cards'],strict=True):
                shot['card']=card
            rows=methods.program('op09',shots,s,'')['design']['rows']
            self.assertEqual([x['caption'] for x in rows.values()],plan['script'].splitlines())
            self.assertFalse(methods.director.repeated(rows))
        self.assertEqual(len(ids),3)

    @patch.object(methods,'guide')
    @patch.object(methods,'ask')
    def test_generated_drawings(self,ask,guide):
        shapes=[dict(color='pink',points=[[0,0],[50,98],[100,1]])]
        row=dict(index=4,hero='custom',companion='none',backdrop='sky',drawing=shapes,action='rise',camera='pan')
        shot=dict(index=4,label='Sail',narration='The sail rose.')
        def render(**kwargs):
            ask.return_value=json.dumps(dict(scenes=[{**row,**kwargs}]))
            return methods.program('op09',[shot],dict(subtitles=False),'')
        self.assertEqual(render()['design']['rows'][4]['caption'],'')
        for invalid in [dict(index=1),dict(hero='js'),dict(drawing=[]),dict(camera='unknown'),
                        dict(drawing=[dict(color='red',points=[[0,0],[1,2],[2,111]])])]:
            with self.assertRaises(methods.Rejected):
                render(**invalid)
