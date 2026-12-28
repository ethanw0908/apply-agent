from test_portal import a
from unittest.mock import patch,Mock
import unittest
class Recovery(unittest.TestCase):
    def test_uploaded(self):
        msg='Candidate_Resume.pdf: Successfully Uploaded!'
        self.assertEqual(a.blocked(dict(fields=[],errors=[msg])),[])
        self.assertEqual(a.blocked(dict(fields=[],errors=[msg,'Required'])),['Required'])
    def test_negative(self):
        for m in ['resume.pdf: Upload failed','Candidate_Resume.pdf: Successfully Uploaded! Invalid email','Not successfully uploaded','Required']:
            self.assertEqual(a.blocked(dict(fields=[],errors=[m])),[m])
    def test_inline(self):
        p=Mock();p.locator.return_value.count.return_value=0
        p.locator.return_value.inner_text.return_value='Create Account\nAlready registered? Sign In'
        p.url='https://citi.wd5.myworkdayjobs.com/apply'
        self.assertEqual(a.phase84(p),'register')
    def test_wells(self):
        url='https://wd1.myworkdaysite.com/en-US/recruiting/wellsfargo/WellsFargoJobs/job/NY'
        self.assertTrue(a.portal84(url,'Wells Fargo'))
        self.assertFalse(a.portal84(url.replace('wellsfargo','other'),'Wells Fargo'))
        self.assertTrue(a.manual85(url.replace('wellsfargo','other'),'Wells Fargo'))
    def test_keyring(self):
        with patch.object(a.subprocess,'run',return_value=Mock(returncode=0,stdout='sample-only\n')) as run:
            self.assertEqual(a.key85(),'sample-only')
            self.assertTrue(a.key85('sample-only'))
            self.assertNotIn('sample-only',str(run.call_args.args))
            self.assertEqual(run.call_args.kwargs['input'],'sample-only')
    def test_no_plaintext(self):
        with patch.object(a.subprocess,'run',side_effect=FileNotFoundError):
            self.assertFalse(a.key85('fake'))
            self.assertFalse(a.key85())
    def test_oracle(self):
        url='https://jpmc.fa.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX/job/12345/'
        info=dict(heading='Finance Intern',scoped=True,labels=['Apply'])
        self.assertTrue(a.oracle85(url,'Finance Intern',info))
        self.assertFalse(a.oracle85(url,'Other Intern',info))
        self.assertFalse(a.oracle85(url,'Finance Intern',dict(info,scoped=False)))
    def test_attempt(self):
        p=Mock(url='https://citi.wd5.myworkdayjobs.com/job/NY')
        p.locator.return_value.count.return_value=0
        e=Mock();e.evaluate.return_value=True;e.click.side_effect=a.Error('detached')
        seen=set()
        with patch.object(a,'demo',False),patch.object(a.args,'accounts',True),patch.object(a.args,'submit',True),patch.object(a,'secret83','synthetic'),patch.object(a,'account_entry83',return_value=[e]):
            with self.assertRaises(a.Error):a.account83(p,'Citi',seen)
        self.assertNotIn(('register83',a.host(p.url)),seen)
    def test_continue_after_wait(self):
        p=Mock(url='https://wd1.myworkdaysite.com/shared')
        p.is_closed.return_value=False
        with patch.object(a,'phase84',side_effect=['register','verify','ready']),patch.object(a,'account83') as create:
            self.assertEqual(a.wait84(p,'Wells Fargo',set(),a.time.monotonic()+300),'again')
            create.assert_not_called()
    def test_wait_keyring_timeout(self):
        with patch.object(a.subprocess,'run',side_effect=a.subprocess.TimeoutExpired('secret-tool',20)):
            self.assertFalse(a.key85('test-only'))
    def test_continue_upload(self):
        self.assertTrue(a.next_button(dict(actions=[dict(text='Save and Continue',id=2,enabled=True,final=False,score=3)])))
        self.assertTrue(a.blocked(dict(fields=[dict(type='text',key='email',required=True,value='',invalid=False)],errors=['Candidate_Resume.pdf: Successfully Uploaded!'])))
    def test_ready_after_inline(self):
        p=Mock(url='https://citi.wd5.myworkdayjobs.com/job/NY')
        p.is_closed.return_value=False
        with patch.object(a,'phase84',return_value='ready'),patch.object(a,'account_entry83',side_effect=[[Mock()],[]]),patch.object(a,'cookies81',return_value=False),patch.object(a,'account83',return_value='again') as create:
            self.assertEqual(a.wait84(p,'Citi',set(),a.time.monotonic()+300,inline=True),'again')
            create.assert_called_once()
