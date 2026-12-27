from copy import deepcopy
from pathlib import Path
import sys
from unittest import TestCase
from unittest.mock import Mock

root=Path(__file__).resolve().parents[1]
sys.path.extend(str(root / p) for p in ('youtube','animation','.'))
import production
import story_editor as story


class StoryTest(TestCase):
    def setUp(self):
        self.plan=dict(arc='mystery',title='What If Shadows Moved?',uz='Agar',tags='shadow',
            description='Light',scenes=[dict(label=str(i),visual=f'Clue {i}',motion='fall',
            symbol='🌎',setting='city',narration=f'Clue {i} appears in the shadow of the lamp tonight.')
            for i in range(6)])
        self.ok=dict.fromkeys(story.CHECKS,True)
        self.ok['note']='Dalil'

    def run_editor(self,answers):
        self.ask=Mock(side_effect=deepcopy(answers))
        schema=dict(required=['script'],properties=dict(script={},scenes=dict(items=dict(properties={},required=[]))))
        return story.compose(self.ask,'test',schema,'mystery',6,60,production.Hold)

    def test_arc_and_visual_reach_storyboard(self):
        p=self.run_editor([self.plan,self.ok])
        self.assertEqual(len(p['script'].splitlines()),6)
        self.assertEqual(p['scenes'][-1]['beat'],'Yechim')
        self.assertEqual(production.methods.storyboard(p)[2]['visual'],'Clue 2')
        self.assertEqual(self.ask.call_args.kwargs['role'],'tekshiruv')
        p['script']=p['script'].replace('\n',' ',1)
        with self.assertRaisesRegex(production.Hold,'alohida'):
            production.check_plan(p,dict(language='en',seconds=30),[])

    def test_rewrite_is_checked_again(self):
        p=self.run_editor([self.plan,dict(self.ok,ending=False),self.plan,self.ok])
        self.assertEqual(self.ask.call_count,4)
        self.assertIn('ending',self.ask.call_args_list[2].args[0])
        self.assertEqual(p['editorNote'],'Dalil')

    def test_second_rejection_stops(self):
        with self.assertRaises(production.Hold):
            self.run_editor([self.plan,dict(self.ok,facts=False)]*2)
        self.assertEqual(self.ask.call_count,4)

    def test_duplicate_scene_repaired_before_critic(self):
        bad=deepcopy(self.plan)
        bad['scenes'][1]=bad['scenes'][0]
        self.run_editor([bad,self.plan,self.ok])
        self.assertEqual(self.ask.call_count,3)

    def test_durations(self):
        for n in range(5,37):
            for arc,(_,names) in story.ARCS.items():
                beats=story.stages(arc,n)
                self.assertEqual(len(beats),n)
                self.assertEqual(list(dict.fromkeys(beats)),names)
