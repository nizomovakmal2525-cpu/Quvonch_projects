import json
import shutil
import subprocess
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.extend(str(Path(__file__).resolve().parents[1]/p) for p in ('youtube','animation','.'))
from animation import methods
from animation.methods import news
import news_samples
import production


class Broadcast(unittest.TestCase):
    @patch.object(methods,'guide')
    def test_editions(self,guide):
        ids=set()
        for i in range(3):
            command,plan=news_samples.order(i)
            ids.add(command['id'])
            self.assertEqual(news_samples.order(i)[0]['id'],command['id'])
            self.assertEqual(command['settings']['publish'],'library')
            production.check_plan(plan,command['settings'],[])
            shots=methods.storyboard(plan)
            for shot,card in zip(shots,plan['cards'],strict=True):
                shot['card']=card
            program=methods.program('op08',shots,command['settings'],'')
            self.assertEqual(program['code'],news.ENGINE)
            self.assertEqual(len(program['design']['rows']),len(shots))
        self.assertEqual(len(ids),3)

    @patch.object(methods,'guide')
    @patch.object(methods,'ask')
    def test_new_topic_cannot_supply_code_or_fake_source(self,ask,guide):
        card=dict(news_samples.order(0)[1]['cards'][1],index=7,value='alert(1)',source='Made up')
        ask.return_value=json.dumps(dict(scenes=[card]))
        shot=dict(index=7,narration='Water evaporates.')
        result=methods.program('op08',[shot],dict(language='en'),'')
        self.assertNotIn('alert(1)',result['code'])
        self.assertEqual(result['design']['rows'][7]['source'],'QV / WHAT IF')
        for invalid in [dict(index=8),dict(kind='html'),dict(fraction=2),dict(fraction=float('nan'))]:
            with self.assertRaises(ValueError):
                news.validate([shot],dict(scenes=[dict(card,**invalid)]))

    def test_caption_file(self):
        text=news.srt('one two three four five six seven'.split(),[.15,1,2,3,4,5,6.03],7)
        self.assertIn('00:00:00,150 --> 00:00:06,030',text)
        self.assertTrue(text.endswith('00:00:06,030 --> 00:00:07,000\nseven\n'))

    @unittest.skipUnless(shutil.which('node'),'requires Node')
    @patch.object(methods,'guide')
    def test_canvas_boundaries(self,guide):
        for i in range(3):
            command,plan=news_samples.order(i)
            shots=methods.storyboard(plan)
            for shot,card in zip(shots,plan['cards'],strict=True):
                shot['card']=card
            s=command['settings']
            program=methods.program('op08',shots,s,'')
            subprocess.run(['node','-e',"""
const [w,h,program]=JSON.parse(require('fs').readFileSync(0,'utf8'));
const ctx=new Proxy({
  arc(x,y,r){if(!(r>=0))throw Error('Invalid radius')},
  createLinearGradient(){return {addColorStop(){}}}
},{get:(obj,key)=>obj[key]??(()=>{})});
const draw=new Function('w','h','shots','design',program.code)(w,h,[],program.design);
for(const id of Object.keys(program.design.rows))
  for(const p of [0,.001,.03,.05,.1,.15,.25,.4,.73,.85,.99,1])
    draw(ctx,+id,p,p*5);
"""],input=json.dumps([*methods.film.dimensions(s),program]),text=True,check=True)

    def test_poster_skips_common_intro(self):
        self.assertEqual(news.cover_time(dict(timeline=[{},dict(at=4,seconds=5),{}])),7.6)
        self.assertEqual(news.cover_time({}),1)
