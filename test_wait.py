import unittest
from unittest.mock import Mock,patch
from test_portal import a
class Wait(unittest.TestCase):
    def test_shared(self):
        url='https://wd1.myworkdaysite.com/recruiting/wellsfargo/WellsFargoJobs/job/NY'
        self.assertTrue(a.portal84(url,'Wells Fargo'))
        for u in [url.replace('/wellsfargo/', '/other/'),url.replace('wd1.', 'wd1.evil.'),url.replace('https','http'),url.replace('/wellsfargo/','/wellsfargo/../other/')]:
            self.assertFalse(a.portal84(u,'Wells Fargo'))
        self.assertFalse(a.portal84(url,'Blackstone'))
    def simulate(self,ready,blocked=False):
        clock=[0]
        p=Mock(url='https://citi.wd5.myworkdayjobs.com/job/ny')
        p.is_closed.return_value=False
        def tick(ms):clock[0]+=ms/1000
        p.wait_for_timeout.side_effect=tick
        def phase(page):
            return 'ready' if clock[0]>=ready else 'verify' if blocked else 'register'
        with patch.object(a.time,'monotonic',side_effect=lambda:clock[0]),patch.object(a,'phase84',side_effect=phase),patch.object(a,'account83',return_value='Check registration email or create button') as attempt,patch.object(a,'cookies81',return_value=False):
            result=a.wait84(p,'Citi',set(),300)
            return result,clock[0],attempt.call_count
    def test_timer(self):
        result,elapsed,calls=self.simulate(500,True)
        self.assertIn('300',result)
        self.assertEqual(elapsed,300)
        self.assertEqual(calls,0)
    def test_resume(self):
        result,elapsed,calls=self.simulate(240,True)
        self.assertEqual(result,'again')
        self.assertEqual(elapsed,240)
        self.assertEqual(calls,0)
    def test_delayed(self):
        result,elapsed,calls=self.simulate(8)
        self.assertEqual(result,'again')
        self.assertGreater(calls,1)
    def test_duplicate(self):
        self.assertTrue(a.twins84(dict(job='123',labels=['Apply']),dict(job='123',labels=['Apply'])))
        self.assertFalse(a.twins84(dict(job='123',labels=['Apply']),dict(job='124',labels=['Apply'])))
        self.assertFalse(a.twins84(dict(labels=['Apply']),dict(labels=['Apply'])))
    def test_button(self):
        real=Mock();real.get_attribute.side_effect=lambda x:'createAccountSubmitButton' if x=='data-automation-id' else None
        other=Mock();other.get_attribute.return_value=None
        self.assertEqual(a.submit84([other,real]),[real])
        self.assertEqual(a.submit84([other,other]),[])
    def test_no_repeat(self):
        p=Mock(url='https://citi.wd5.myworkdayjobs.com/job/abc')
        p.is_closed.return_value=False
        with patch.object(a,'phase84',side_effect=['register','ready']),patch.object(a,'account83') as create:
            self.assertEqual(a.wait84(p,'Citi',{('account83','citi.wd5.myworkdayjobs.com')},a.time.monotonic()+300),'again')
            create.assert_not_called()
    def test_changed_host(self):
        p=Mock(url='https://citi.wd5.myworkdayjobs.com/job/abc')
        p.is_closed.return_value=False
        p.wait_for_timeout.side_effect=lambda ms:setattr(p,'url','https://example.org')
        with patch.object(a,'phase84',return_value='verify'),patch.object(a,'account83') as create:
            self.assertIn('changed',a.wait84(p,'Citi',set(),a.time.monotonic()+300))
            create.assert_not_called()
    def test_email(self):
        self.assertEqual(a.PERSON['email'],'alex@example.invalid')
    def test_already_expired(self):
        p=Mock(url='https://citi.wd5.myworkdayjobs.com/job/abc')
        self.assertIn('300',a.wait84(p,'Citi',set(),0))
        p.wait_for_timeout.assert_not_called()
