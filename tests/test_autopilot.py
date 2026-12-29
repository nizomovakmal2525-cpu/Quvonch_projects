import sys
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch, MagicMock
sys.path.extend(str(Path(__file__).resolve().parents[1]/x) for x in ('youtube','animation','.'))
import autopilot as a
import daily
import production as prod


class Autopilot(unittest.TestCase):
    def setUp(self):
        self.now=datetime.now(a.TZ).replace(hour=3)
        self.day=self.now.date().isoformat()
        self.c=dict(a.DEFAULT,enabled=True)
        self.p=dict(config=self.c,stock=49,pending=0,signals=dict(trends=['Ocean'],best=['Light']))
        self.s=dict(pilot=self.p,balance=100000,rows=[],jobs={})

    def test_limits_and_cutover(self):
        self.s['jobs']['x']=dict(requested=True,reserved=49900,created=1798743599000)
        stamp=int(datetime(2026,12,31,23,59,tzinfo=a.TZ).timestamp()*1000)
        self.s['jobs']['x']['requestedAt']=stamp
        self.c.update(monthly=999999,daily=50000)
        self.assertEqual(a.budget(self.s,self.c,100,'2026-12-31'),'')
        self.assertEqual(a.budget(self.s,self.c,101,'2026-12-31'),'Kunlik limit')
        self.c['daily']=100000
        self.assertEqual(a.budget(self.s,self.c,101,'2026-12-31'),'Oylik limit')
        self.assertEqual(a.spending(self.s,'2027-01-01'),(0,0))
        self.s['jobs']['x']['cost']=120
        self.assertEqual(a.spending(self.s,'2026-12-31'),(120,120))

    def test_gate_before_billing(self):
        self.c.update(monthly=100)
        j=dict(id='new',estimate=50,plan=dict(script='a'*100),pilotDay=self.day)
        v=MagicMock()
        v.request.side_effect=[dict(credit_balance=3000),dict(voices=[dict(name='Bella - Professional Bright Warm',id='b')])]
        with patch.object(a,'settings',return_value=self.c),self.assertRaisesRegex(prod.Hold,'Oylik'):
            prod.voice(MagicMock(),self.s,j,v)
        self.assertEqual(v.request.call_count,2)
        self.assertNotIn('requested',j)

    def test_animation_library(self):
        from animation import showcase
        self.assertEqual(len(showcase.DATA),5)
        for key in showcase.DATA:
            c,p=showcase.order(key,0)
            s=c['settings']
            self.assertEqual(s['publish'],'library')
            prod.validate(s)
            prod.check_plan(p,s,[])
            with self.assertRaises(prod.Hold):
                prod.validate(dict(s,seconds=181))
            with self.assertRaises(prod.Hold):
                prod.validate(dict(s,seconds=60,ratio='9:16'))

    def test_duration_shelves(self):
        rows=[dict(src=str(i),digest=str(i),seconds=n) for i,n in enumerate([120,120.01,300,50])]
        self.s['jobs']['manual']=dict(status='queued',settings=dict(seconds=300,publish='auto'))
        self.c.update(format='long',mode='random')
        a.recount(self.s,rows,{}, {'2'})
        self.assertEqual(self.p['stocks'],dict(short=2,long=1))
        self.assertEqual((self.p['stock'],self.p['pending']),(1,1))
        a.prioritize(rows,self.p)
        self.assertEqual([r['src'] for r in rows if r.get('_rank',0) is not None],['1','2'])
        self.c.update(format='short')
        a.recount(self.s,rows,{}, {'2'})
        self.assertEqual((self.p['stock'],self.p['pending']),(2,0))
        self.c.update(format='mix')
        a.prioritize(rows,self.p)
        self.assertTrue(all('_rank' not in r for r in rows))

    def test_mixed_formats(self):
        self.c.update(format='mix',count=2)
        self.assertEqual(a.plan(self.s,self.now)['settings']['seconds'],55)
        self.s['jobs']['first']=dict(pilotDay=self.day,status='ready')
        s=a.plan(self.s,self.now)['settings']
        self.assertEqual((s['seconds'],s['ratio'],s['style']),(180,'16:9','auto'))

    def test_style_attribution(self):
        rows=[dict(src='a',title='Same',style='scale'),dict(src='b',title='Same',style='wave'),
              dict(src='c',title='New',style='micro')]
        stats=dict(meta={x:dict(title=t) for x,t in zip('xyz',['New','Same','new'])},
                   periods={'28':dict(videos=[dict(video=x,views=7,subscribersGained=1) for x in 'xyz'])})
        totals=a.style_stats(rows,{'a':dict(id='x')},stats)
        self.assertEqual(set(totals),{'scale','micro'})
        self.assertEqual(totals['scale'],dict(n=1,views=7,gained=1))

    def test_stock_and_idempotence(self):
        order=a.plan(self.s,self.now)
        self.assertEqual(order['id'],a.plan(self.s,self.now)['id'])
        self.assertEqual(order['signals'],['Ocean','Light'])
        prod.validate(order['settings'])
        self.p['pending']=1
        self.assertIsNone(a.plan(self.s,self.now))
        self.p.update(pending=0,stock=70)
        self.assertIsNone(a.plan(self.s,self.now))
        self.p.update(stock=1)
        self.assertIsNone(a.plan(self.s,self.now.replace(hour=0)))
        self.c['enabled']=False
        self.assertIsNone(a.plan(self.s,self.now))
        self.c.update(enabled=True,count=1)
        self.s['jobs']['x']=dict(pilotDay=self.day,status='error')
        self.assertIsNone(a.plan(self.s,self.now))

    def test_private_report(self):
        a.report(self.s,{},self.now)
        view=str(a.public(self.p))
        for k in ('reserve','cost','spent','monthly','daily','balance','manual'):
            self.assertNotIn(k,view)

    def test_selection(self):
        rows=[dict(src=k,digest=k,title=k) for k in 'abcd']
        ledger={'b':dict(digest='b')}
        self.assertEqual(a.inventory(rows,ledger,{'d'}),2)
        self.c.update(mode='manual',manual=['c','b','d'])
        a.prioritize(rows,self.p)
        pick=lambda: [r['src'] for r in daily.choose(rows,ledger,{'d'},'2026-12-21T23:00:00Z','s')]
        self.assertEqual(pick(),['c'])
        self.c.update(mode='smart')
        self.p['signals']['best']=['c']
        a.prioritize(rows,self.p)
        self.assertEqual(pick(),['c','a'])

    def test_telegram_dedup(self):
        self.c.update(telegram=True,changed=1)
        self.p.update(connected=True)
        a.report(self.s,{},self.now)
        with patch.dict('os.environ',TELEGRAM_BOT_TOKEN='mock',TELEGRAM_CHAT_ID='mock'),patch('requests.post') as send:
            for _ in range(2):
                a.notify(self.s,{'v':dict(timestamp=10,status='scheduled')})
            send.assert_called_once()

    def test_automatic_order_to_library(self):
        c=a.plan(self.s,self.now)
        prod.reconcile(self.s,c)
        j=self.s['jobs'][c['id']]
        j.update(pilotDay=c['pilotDay'],command=c)
        plan=dict(style='scale',title='What If Gravity Doubled?',script='one two '*55,description='Science',
            tags='gravity',uz='Agar',scenes=[dict(label='Gravity',symbol='🌎',motion='fall',setting='city')]*5)
        store=MagicMock()
        v=MagicMock()
        v.request.side_effect=[dict(credit_balance=3000),dict(voices=[dict(name='Bella - Professional Bright Warm',id='b')]),
            dict(id='task'),dict(status='done',result=dict(audio_url='url'),credits_deducted=440),b'voice',dict(credit_balance=2560)]
        with patch.object(a,'settings',return_value=self.c),patch.object(prod,'draft',return_value=plan), \
            patch('animation.frame_quality.scan',return_value=dict(held=False)), \
            patch.object(prod.film,'render') as render,patch.object(prod.film,'verify'),patch.object(prod.previews,'render'):
            render.return_value.read_bytes.return_value=b'video'
            prod.process(store,self.s,j,c,v,[])
        self.assertTrue(self.s['rows'][0]['eligible'])
        self.assertEqual(j['status'],'ready')
        self.assertEqual(a.spending(self.s,self.day),(440,440))
        self.assertEqual(len([call for call in v.request.call_args_list if len(call.args)>1]),1)

    def test_gemini_rejection_before_voice(self):
        c=a.plan(self.s,self.now)
        answers=[dict(title='What If Rain Stopped?',script='rain '*150),dict(hook=True,facts=False,engagement=True,scenes=True)]
        with patch.dict('os.environ',GEMINI_API_KEY_2='writer',GEMINI_API_KEY_4='critic'),patch('requests.post') as ask:
            import json
            ask.return_value.json.side_effect=[dict(candidates=[dict(content=dict(parts=[dict(text=json.dumps(d))]))]) for d in answers]
            with self.assertRaisesRegex(prod.Hold,'Gemini sifat'):
                prod.draft(c,[])
            self.assertEqual([x.kwargs['headers']['x-goog-api-key'] for x in ask.call_args_list],['writer','critic'])

    def test_daily_views(self):
        import evening
        import json
        from datetime import timezone, timedelta
        now=datetime(2026,12,21,16,tzinfo=timezone.utc)
        self.assertEqual(evening.delay(now),0)
        rows=[dict(title='Moon '+str(i),id=str(i),views=500+i) for i in range(10)]
        store=MagicMock()
        state={'counts':{'1':400}}
        with patch('requests.post') as send:
            evening.deliver(store,state,now-timedelta(seconds=1),rows,'mock','123')
            send.assert_not_called()
            def receipt(url,json,**kwargs):
                self.assertTrue(json['text'].index('Moon 9')<json['text'].index('Moon 1'))
                self.assertIn('501   ·   +101',json['text'])
                self.assertIn('Jami · 5 045',json['text'])
                self.assertIn('21:00',json['text'])
                result=MagicMock(status_code=200)
                result.json.return_value=dict(ok=True,result=dict(message_id=1,chat=dict(id=123,type='private'),text=json['text']))
                return result
            send.side_effect=receipt
            evening.deliver(store,state,now,rows,'mock','123')
            saved=json.loads(store.write.call_args.args[1])
            self.assertEqual(saved['counts']['1'],501)
            evening.deliver(store,saved,now+timedelta(minutes=37),rows,'mock','123')
            send.assert_called_once()

    def test_no_midnight_views(self):
        self.c.update(telegram=True,changed=1)
        self.p.update(connected=True,viewsSnapshot=dict(at=self.now.isoformat(),rows=[
            dict(title='Moon',id='1',views=0)]))
        a.report(self.s,{},self.now)
        with patch('requests.post') as send:
            a.notify(self.s,{})
            send.assert_not_called()
        text,_=a.views_message(self.p)
        self.assertIn('Jami · 0',text)

    def test_engagement(self):
        from analytics import add_subscribers, video_metrics
        get=MagicMock()
        get.side_effect=[dict(rows=[['2026-12-19',1000,12]]),
            dict(columnHeaders=[dict(name=k) for k in ['video','views','subscribersGained']],
                 rows=[['b',500,0],['a',400,11]])]
        rows=[dict(id=k,title=k,published=f'2026-12-{d}T12:00:00Z',
                   **video_metrics({'statistics':{'viewCount':'20','likeCount':'2','commentCount':'0'}}))
              for k,d in [('a',18),('b',19),('c',20)]]
        add_subscribers(get,rows,datetime(2026,12,21,tzinfo=a.TZ))
        self.assertEqual(get.call_args.kwargs['filters'],'video==a,b')
        self.assertEqual([r['subscribers'] for r in rows],[11,0,None])
        text,_=a.views_message(dict(updated=self.now.timestamp(),viewsSnapshot=dict(at=self.now.isoformat(),rows=rows)))
        self.assertIn('👍 2   💬 0   👤 11',text)
        self.assertIn('👤 —',text)
        self.assertIn('👤 0',text)
        self.assertIn('19.12.2026',text)
        self.assertIsNone(video_metrics({})['comments'])

    def test_delayed_subscribers(self):
        from evening import prepare
        row=dict(id='one',title='Moon',views=34,published=self.day)
        _,_,waiting=prepare({},self.now,[row],[])
        self.assertEqual(len(waiting),1)
        waiting[0].update(subscribers=0,subscriberThrough=self.day)
        text,counts,pending=prepare({},self.now,[dict(row,id='two',title='Sun',subscribers=4)],waiting)
        self.assertIn('👤 0 · Moon',text)
        self.assertEqual(counts,{'two':34})
        self.assertEqual(pending,[])
