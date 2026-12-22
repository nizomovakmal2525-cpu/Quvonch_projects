import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.extend(str(Path(__file__).resolve().parents[1]/p) for p in ('youtube','animation','.'))
from animation import methods
from animation.methods import director,studio


def scene(i,actor=''):
    layers=[dict(x=x,y=50,w=20,h=20,color=i,shape='disc' if not i else 'rect',dx=i+1)
            for x in (20,50,80)]
    return dict(index=i,actor=actor,title=f'Beat {i}',detail='Action',layers=layers,camera='track',
                cue='impact',mood='playful')


def make(rows):
    return studio.compile_program('op44',studio.validate('op44',rows,dict(scenes=rows)))


class Director(unittest.TestCase):
    def test_continuity(self):
        rows=make([scene(0,'Guide'),scene(1,'guide')])['design']['rows']
        self.assertEqual(rows[1]['layers'][0]['shape'],'disc')
        self.assertEqual(rows[1]['layers'][0]['color'],0)
        self.assertEqual(rows[1]['layers'][0]['dx'],2)
        self.assertEqual(rows[1]['layers'][1]['shape'],'rect')

    def test_duplicates_ignore_titles(self):
        program=make([scene(0),dict(scene(0),index=1,title='Another')])
        self.assertEqual(director.repeated(program['design']['rows']),[1])
        director.repair(program,make([scene(1)]))
        self.assertEqual(director.repeated(program['design']['rows']),[])

    def test_actual_timing_and_cached_rows(self):
        shots=[scene(0),scene(1)]
        prog=dict(make(shots),hook=True,risks=[],repairs=1)
        report=director.report(json.loads(json.dumps([prog])),shots,[0,2,12],music=False,effects=False)
        self.assertEqual(report['timeline'][1]['seconds'],10)
        self.assertEqual(report['risks'],[1])
        self.assertEqual(report['score'],sum(report['scores'].values()))
        self.assertLess(report['score'],100)
        self.assertIsNone(report['timeline'][1]['cue'])
        self.assertIsNone(report['mood'])

    @patch.object(methods,'frames',return_value=[])
    def test_repair_only_rejected_shots_and_recheck_all(self,frames):
        plan=dict(script='An engine. A wheel.',scenes=[dict(label='Parts')])
        config=dict(style='op44',seconds=20,ratio='9:16')
        def check(key,segment,s,images,reviewed,metrics):
            self.assertEqual(len(segment),2)
            failed=[1] if frames.call_count==1 else []
            metrics.update(hook=True,risks=[],failed=failed)
            return 'fix wheel' if failed else None
        with patch.object(methods,'audit',side_effect=check),patch.object(methods,'program',
                side_effect=[make([scene(0),scene(1)]),make([dict(scene(1),title='Repaired')])]) as plan_shots:
            result=methods.prepare(plan,config)[0]
            self.assertEqual([s['index'] for s in plan_shots.call_args_list[1].args[1]],[1])
            self.assertEqual(result['design']['rows'][1]['title'],'Repaired')
            self.assertEqual(result['repairs'],1)
            self.assertEqual(frames.call_count,2)

    def test_invalid_camera(self):
        with self.assertRaises(ValueError):
            make([dict(scene(0),camera='invalid')])

    @patch.object(methods,'frames',return_value=[])
    def test_optional_edit_outage_keeps_only_previously_approved_cut(self,frames):
        plan=dict(script='An engine. A wheel.',scenes=[dict(label='Parts')])
        config=dict(style='op44',seconds=20,ratio='9:16')
        def check(*args,metrics,**kwargs):
            metrics.update(hook=True,risks=[1],failed=[])
        with patch.object(methods,'audit',side_effect=check),patch.object(methods,'program',
                side_effect=[make([scene(0),scene(1)]),methods.Rejected('Gemini 503')]):
            result=methods.prepare(plan,config)[0]
            self.assertTrue(result['keptOriginal'])
            self.assertEqual(result['risks'],[1])

    @patch.object(methods,'frames',return_value=[])
    def test_rejected_cut_never_survives_outage(self,frames):
        plan=dict(script='An engine. A wheel.',scenes=[dict(label='Parts')])
        config=dict(style='op44',seconds=20,ratio='9:16')
        def check(*args,metrics,**kwargs):
            metrics.update(hook=True,risks=[],failed=[0])
            return 'redraw'
        with patch.object(methods,'audit',side_effect=check),patch.object(methods,'program',
                side_effect=[make([scene(0),scene(1)]),methods.Rejected('Gemini 503')]):
            with self.assertRaises(methods.Rejected):
                methods.prepare(plan,config)
