"""Check alignment against actual narration when generated scene labels drift."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.extend(str(Path(__file__).resolve().parents[1]/x) for x in ('animation','youtube','.'))
import production
from animation import showcase,visual_cues

class VisualCues(unittest.TestCase):
    def test_shifted_labels_follow_audio(self):
        scenes=[dict(label='Laptop'),dict(label='Train'),dict(label='Other')]
        mapped=visual_cues.match(scenes,'Traffic lights go dark.\n\nA hospital starts up.\nOther.')
        self.assertEqual([s.get('subject') for s in mapped],['traffic','hospital',None])
        self.assertEqual(scenes[0],dict(label='Laptop'))
        self.assertEqual(visual_cues.match(scenes,'Only one paragraph'),scenes)

    def test_recover_previous_motion_names(self):
        c,p=showcase.order('blueprint',0)
        p['scenes'][0]['motion']='brake'
        p['scenes'][1]['motion']='gear'
        with patch.object(production.film.m,'icon'):
            production.check_plan(p,c['settings'],[])
        self.assertEqual([s['motion'] for s in p['scenes'][:2]],['freeze','orbit'])
        p['scenes'][0]['motion']='unsupported'
        with self.assertRaises(production.Hold):
            production.check_plan(p,c['settings'],[])
