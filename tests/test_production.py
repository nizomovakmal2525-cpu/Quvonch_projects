"""Run with animation requirements, PyNaCl and Noto Color Emoji installed."""
from pathlib import Path
from unittest.mock import MagicMock, patch
from uuid import uuid4
import sys
import unittest
import gzip
import json

root = Path(__file__).resolve().parents[1]
sys.path.extend(str(root / n) for n in ('youtube', 'animation', '.'))
import production as prod


class ProductionTest(unittest.TestCase):
    def setUp(self):
        self.s=dict(seconds=55,quality=1080,fps=30,ratio='9:16',language='en',publish='library',
                    subtitles=True,music=True,effects=True,review=True)
        self.c=dict(id=str(uuid4()),group=str(uuid4()),created=100,priority=100,changed=100,version='a',
                    action='start',topic='gravity',settings=self.s)
        self.state=dict(jobs={},rows=[])
        self.plan=dict(title='What If Gravity Doubled?',script='one two '*55,description='Science',
            tags='gravity',uz='Agar',scenes=[dict(label='Gravity',symbol='🌎',motion='fall',setting='city')]*5)
        prod.reconcile(self.state,self.c)
        self.job=self.state['jobs'][self.c['id']]
        self.v=MagicMock()
        self.store=MagicMock()

    def command(self,action,**extra):
        self.c.update(action=action,changed=self.c['changed']+1,**extra)
        prod.reconcile(self.state,self.c)

    def test_ten_drafts_never_bill_vibi(self):
        for i in range(10):
            c={**self.c,'id':str(uuid4())}
            prod.reconcile(self.state,c)
            job=self.state['jobs'][c['id']]
            with patch.object(prod,'draft',return_value={**self.plan,'title':f'What If {i}?'}):
                prod.process(self.store,self.state,job,c,self.v,[])
            self.assertEqual(job['status'],'review')
        self.v.request.assert_not_called()

    def test_rejected_style_never_bills_or_falls_back(self):
        self.job['settings'].update(style='op40',review=False)
        self.job['plan']=self.plan
        with patch.object(prod,'commands',return_value={self.c['id']:self.c}), \
             patch.object(prod.methods,'prepare',side_effect=prod.methods.Rejected('audit')), \
             patch.object(prod,'voice') as voice,patch.object(prod.film,'render') as legacy:
            with self.assertRaises(prod.methods.Rejected):
                prod.process(self.store,self.state,self.job,self.c,self.v,[])
            voice.assert_not_called()
            legacy.assert_not_called()

    def test_duplicate_blocked_before_billing(self):
        with self.assertRaises(prod.Hold):
            prod.check_plan(self.plan,self.s,['What if gravity doubled'])

    def test_cancel_is_final(self):
        self.command('pause')
        self.assertEqual(self.job['status'],'paused')
        self.command('resume')
        self.assertEqual(self.job['status'],'queued')
        self.command('cancel')
        self.command('retry')
        self.assertEqual(self.job['status'],'cancelled')

    def test_manual_release_only(self):
        self.job.update(status='ready')
        row=dict(id=self.job['id'],publishMode='library',eligible=False)
        self.state['rows'].append(row)
        self.command('release')
        self.assertFalse(row['eligible'])
        row['publishMode']='review'
        self.command('release')
        self.assertTrue(row['eligible'])

    def test_credit_guard_and_cached_retry(self):
        self.job.update(plan=self.plan,estimate=300)
        self.v.request.return_value={'credit_balance':10}
        with self.assertRaises(prod.Hold):
            prod.voice(self.store,self.state,self.job,self.v)
        self.assertNotIn('requested',self.job)
        self.v.request.side_effect=[dict(credit_balance=900),dict(voices=[
            dict(name='Bella - Professional, Bright, Warm',id='bella')]),dict(id='task'),
            dict(status='done',result=dict(audio_url='url'),credits_deducted=300),b'audio',dict(credit_balance=600)]
        self.assertEqual(prod.voice(self.store,self.state,self.job,self.v),b'audio')
        self.store.read.return_value=b'audio'
        self.assertEqual(prod.voice(self.store,self.state,self.job,self.v),b'audio')
        self.assertEqual(self.v.request.call_count,7)

    def test_ambiguous_payment_never_posts_again(self):
        self.job.update(requested=True,voice='bella',plan=self.plan)
        self.v.request.return_value={'tasks':[]}
        with self.assertRaises(prod.Hold):
            prod.voice(self.store,self.state,self.job,self.v)
        self.assertEqual(len(self.v.request.call_args.args),1)

    def test_guest_has_no_costs_or_private_fields(self):
        self.state.update(balance=42,rows=[dict(title='Test',cost=10,digest='hash',eligible=True)])
        self.job.update(cost=10,plan=self.plan,task='secret')
        prod.Films.save(self.store,self.state)
        name,data=self.store.write.call_args.args
        self.assertEqual(name,'view/index.bin')
        guest=json.loads(gzip.decompress(data))
        self.assertEqual(guest['rows'],[dict(title='Test')])
        self.assertNotIn('balance',guest)
        self.assertNotIn('task',guest['jobs'][self.job['id']])

    def test_short_draft_gets_one_correction_but_custom_script_is_preserved(self):
        def answer(text):
            response=MagicMock(ok=True)
            response.json.return_value=dict(candidates=[dict(content=dict(parts=[
                dict(text=json.dumps(dict(script=text)))]))])
            return response
        with patch.dict('os.environ',GEMINI_API_KEY_2='test'),patch.object(prod.requests,'post') as post:
            post.side_effect=[answer('short'),answer('correct '*120),answer('ignored')]
            plan=prod.draft(dict(self.c,mode='topic'),[])
            self.assertEqual(len(plan['script'].split()),120)
            custom=prod.draft(dict(self.c,mode='script',script='my script'),[])
            self.assertEqual(custom['script'],'my script')
            self.assertEqual(post.call_count,3)
