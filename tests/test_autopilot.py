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
