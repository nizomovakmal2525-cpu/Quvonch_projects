import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'youtube'))
import daily


class DailyTest(unittest.TestCase):
    publish='2026-12-19T23:00:00Z'

    def test_manual_trial_counts_once_for_first_batch_only(self):
        state={str(n):dict(digest=str(n),publish=self.publish,status='scheduled') for n in range(9)}
        state['trial']=dict(digest='trial',status='trial')
        rows=[dict(src=str(n),digest=str(n)) for n in range(25)]
        self.assertTrue(daily.credit_first_release(state))
        self.assertFalse(daily.credit_first_release(state))
        self.assertNotIn('publish',state['trial'])
        self.assertEqual(daily.choose(rows,state,set(),self.publish),[])
        self.assertEqual(len(daily.choose(rows,state,set(),'2026-12-20T23:00:00Z')),10)

    def test_pause(self):
        ledger=MagicMock(state={})
        library=MagicMock(rows=[dict(src=str(i),digest=str(i),tags='tag') for i in range(12)])
        with patch('daily.control',return_value={'enabled':False}),patch('daily.submit') as post:
            daily.schedule('token',{'sync':'test'},library,ledger,set(),self.publish)
            post.assert_not_called()
            ledger.save.assert_not_called()

    def test_forecast(self):
        library=MagicMock(rows=[dict(src=str(i),digest=str(i)) for i in range(60)])
        data=daily.panel_data({'sync':'test'},library,{},set(),datetime(2026,12,19,21,tzinfo=timezone.utc))
        self.assertEqual(len({r['src'] for r in data['entries']}),40)
        actual=daily.choose(library.rows,{},set(),self.publish,'test')
        self.assertEqual([r['src'] for r in actual],[r['src'] for r in data['entries'][:10]])

    def test_tashkent(self):
        for h in (17,20,21,22):
            self.assertEqual(daily.target(datetime(2026,12,19,h,17,tzinfo=timezone.utc)),self.publish)
        for h,m in ((22,55),(23,0),(0,5)):
            self.assertIsNone(daily.target(datetime(2026,12,19,h,m,tzinfo=timezone.utc)))

    def test_custom_time_and_local_day(self):
        self.assertEqual(daily.target(datetime(2026,12,19,18,tzinfo=timezone.utc),'00:07'),
                         '2026-12-19T19:07:00Z')
        self.assertEqual(daily.target(datetime(2026,12,20,18,tzinfo=timezone.utc),'23:59'),
                         '2026-12-20T18:59:00Z')
        self.assertIsNone(daily.target(datetime(2026,12,19,19,1,tzinfo=timezone.utc),'00:07'))
        rows=[dict(src=str(n),digest=str(n)) for n in range(50)]
        state={'1':dict(publish=self.publish,digest='1',status='scheduled')}
        self.assertEqual(len(daily.choose(rows,state,set(),'2026-12-20T13:15:00Z',limit=3)),2)
        self.assertEqual(len(daily.choose(rows,state,set(),'2026-12-20T19:00:00Z',limit=3)),3)
        data=daily.panel_data({'sync':'test'},MagicMock(rows=rows),state,set(),
                              datetime(2026,12,19,21,tzinfo=timezone.utc),3,'18:15')
        self.assertEqual(len(data['entries']),12)
        self.assertEqual([r['src'] for r in data['entries'][1:3]],data['orders']['2026-12-20'][:2])

    def test_settings_changed_midrun(self):
        ledger=MagicMock(state={})
        library=MagicMock(rows=[dict(src='a',digest='a',tags='a')])
        with patch('daily.control',return_value={'enabled':True,'limit':1,'time':'06:04'}),patch('daily.submit') as post:
            daily.schedule('token',{'sync':'test'},library,ledger,set(),self.publish)
            post.assert_not_called()
            ledger.save.assert_not_called()

    def test_random_without_replacement(self):
        rows=[dict(src=str(n),digest=str(n)) for n in range(18)]
        rows.append(dict(src='copy',digest='0'))
        state={'1':dict(digest='1',publish=self.publish)}
        results=set()
        for _ in range(30):
            selected=daily.choose(rows,state,{'0','2'},self.publish)
            names={item['src'] for item in selected}
            self.assertEqual(len(names),9)
            self.assertFalse(names & {'0','1','copy','2'})
            results.add(frozenset(names))
        self.assertGreater(len(results),1)
        self.assertEqual(daily.choose(rows[:4],state,{'0','2'},self.publish),[rows[3]])

    def test_no_repeat_and_privacy(self):
        state={str(n):dict(digest=str(n),publish=self.publish) for n in range(10)}
        self.assertEqual(daily.choose([dict(src='new',digest='new')],state,set(),self.publish),[])
        result=dict(id='ok',snippet=dict(channelId='channel'),
                    status=dict(uploadStatus='uploaded',privacyStatus='private',publishAt=self.publish))
        self.assertTrue(daily.accepted(result,self.publish,'channel'))
        self.assertFalse(daily.accepted(result,self.publish,'different'))
        result['status'].pop('publishAt')
        self.assertFalse(daily.accepted(result,self.publish,'channel'))

    @patch('daily.target',return_value=publish)
    @patch('daily.submit',side_effect=TimeoutError)
    def test_ambiguous_post(self,submit,target):
        ledger=MagicMock(state={})
        library=MagicMock(rows=[dict(src='one',digest='one',tags='a,b')])
        with patch('daily.control',return_value={'enabled':True}), self.assertRaises(TimeoutError):
            daily.schedule('token',{'sync':'test'},library,ledger,set(),self.publish)
        ledger.save.assert_called_once()
        with self.assertRaises(RuntimeError):
            daily.schedule('token',{'sync':'test'},library,ledger,set(),self.publish)
        submit.assert_called_once()


if __name__=='__main__':
    unittest.main()
