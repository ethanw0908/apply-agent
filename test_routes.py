import unittest,sqlite3
from unittest.mock import Mock,patch
from test_portal import a,Page
class Routes(unittest.TestCase):
    def test_two_apply_steps(self):
        pages=[Page() for _ in range(3)]
        for i,p in enumerate(pages):
            p.url+='/' + str(i)
            p.context=Mock(pages=[p])
            p.title=lambda:'Finance Intern'
        def scan(p,*args):
            if p is pages[2]:raise RuntimeError('form reached')
        with patch.object(a,'approved_destination',return_value=True),patch.object(a,'lock_job',return_value=True),patch.object(a,'locate',side_effect=scan),patch.object(a,'opener83',create=True,side_effect=[('a','first',''),('b','second','')]),patch.object(a,'follow',side_effect=pages[1:]) as follow:
            with self.assertRaisesRegex(RuntimeError,'form reached'):a.external76(None,pages[0],'111','Finance Intern','Example')
            self.assertEqual(follow.call_count,2)
    def test_workday_brand(self):
        url='https://guggenheim.wd1.myworkdayjobs.com/en-US/External/job/NY/A_R222'
        title='2028 Guggenheim Securities Investment Banking Summer Analyst – New York Equity Capital Markets'
        self.assertTrue(a.approved_destination(url,'Guggenheim Securities',title,'2028 Investment Banking Summer Analyst - New York Equity Capital Markets'))
        for wrong in ['2027 Investment Banking Summer Analyst - New York Equity Capital Markets','2028 Investment Banking Summer Analyst - New York Private Capital Solutions']:
            self.assertFalse(a.approved_destination(url,'Guggenheim Securities',title,wrong))
    def test_tenant(self):
        self.assertTrue(a.tenant83('blackstone.wd1.myworkdayjobs.com','Blackstone'))
        for h in ['blackstone.wd1.myworkdayjobs.com.evil.org','other.wd1.myworkdayjobs.com','blackstone.example.com','blackstone.wd1.myworkdayjobs.co']:
            self.assertFalse(a.tenant83(h,'Blackstone'))
    def test_form(self):
        s={'fields':[dict(key='given name',type='text',required=True),dict(key='family name',type='text',required=True)],'actions':[]}
        self.assertTrue(a.form83('',s))
        self.assertFalse(a.form83('Newsletter',s))
        self.assertFalse(a.form83('Apply now',dict(fields=[dict(type='search',key='search',required=False)],actions=[])))
    def test_opener(self):
        for label in ('Apply now','Apply for this job','Apply on company website','Start your application','Apply now (opens in a new window)','Apply for Finance Intern'):
            self.assertTrue(a.label83(label,'Finance Intern'),label)
        for label in ('Apply for Director','Quick Apply','Easy Apply','Apply and submit','Apply with LinkedIn','Submit application','Apply for Finance Intern 2027'):
            self.assertFalse(a.label83(label,'Finance Intern'),label)
    def test_account_replay(self):
        d=sqlite3.connect(':memory:')
        with patch.object(a,'db',d):
            self.assertTrue(a.claim83('bank','create'))
            self.assertFalse(a.claim83('bank','create'))
            self.assertTrue(a.claim83('bank2','create'))
        d.close()
    def test_untrusted_account(self):
        p=Page()
        with patch.object(a.args,'accounts',True,create=True),patch.object(a.args,'submit',True),patch.object(a,'demo',False):
            self.assertIn('unapproved',a.account83(p,'Example',set()).lower())
    def test_linkedin_retry(self):
        p=Page();p.context=Mock(pages=[p]);p.url='https://www.linkedin.com/jobs/search/'
        with patch.object(a,'resolve_card',side_effect=[a.Error('Locator.click: Timeout'), '123']) as get:
            self.assertEqual(a.card83(p,'key','Intern'),'123')
            self.assertEqual(get.call_count,2)
    def test_terms(self):
        with patch.object(a.args,'accept_terms',True),patch.object(a.args,'submit',True):
            for label in ['I agree with the terms and conditions','I accept the terms & conditions','I agree to the application terms and conditions']:
                self.assertTrue(a.terms83(label,True))
                self.assertFalse(a.terms83(label,False))
            for label in ['I agree to marketing','I certify these answers','I agree with the terms and conditions and receive emails','Signature','I agree']:
                self.assertFalse(a.terms83(label,True))
            f=dict(type='checkbox',key='i agree with the terms and conditions',legend='',value='checked',row='',required=True)
            self.assertEqual(a.check_saved(dict(fields=[f])),[])
            self.assertTrue(a.check_saved(dict(fields=[dict(f,required=False)])))
    def test_terms_off(self):
        self.assertFalse(a.terms83('I accept the terms and conditions',True))
    def test_no_retry_after_tab_change(self):
        p=Page();p.url='https://www.linkedin.com/jobs/search/';p.context=Mock(pages=[p])
        def switched(*args):
            p.context.pages.append(Page())
            raise a.Error('Timeout')
        with patch.object(a,'resolve_card',side_effect=switched) as get:
            with self.assertRaises(a.Error):a.card83(p,'key','Intern')
            self.assertEqual(get.call_count,1)
    def test_popup_no_opener(self):
        p=Page();p.context=Mock(pages=[p])
        b=Mock();b.get_attribute.return_value='https://jobs.example.org/job/88'
        popup=Mock(url=b.get_attribute.return_value)
        popup.opener.return_value=None;popup.is_closed.return_value=False
        b.click.side_effect=lambda **kw:p.context.pages.append(popup)
        self.assertIs(a.follow(p,b),popup)
    def test_registration(self):
        p=Mock(url='https://blackstone.wd1.myworkdayjobs.com/job/88')
        pw=Mock();pw.count.side_effect=[2,2,2,0]
        first,second=Mock(),Mock()
        first.input_value.return_value=second.input_value.return_value=''
        pw.all.return_value=[first,second];pw.nth.side_effect=[first,second]
        root=pw.first.locator.return_value
        root.count.return_value=1;root.inner_text.return_value='Create Account';root.evaluate.return_value=True
        email=Mock();email.count.return_value=1;email.input_value.side_effect=lambda:a.PERSON['email'] if email.fill.called else ''
        button=Mock();button.inner_text.return_value='Create Account'
        buttons=Mock();buttons.all.return_value=[button]
        empty=Mock();empty.count.return_value=0;empty.all.return_value=[]
        root.locator.side_effect=lambda sel:Mock(count=lambda:2) if 'password' in sel else email if 'email' in sel else buttons if 'button' in sel else empty
        p.locator.side_effect=lambda sel:pw if 'password' in sel else empty
        p.is_closed.return_value=False
        d=sqlite3.connect(':memory:')
        with patch.object(a,'demo',False),patch.object(a.args,'accounts',True),patch.object(a.args,'submit',True),patch.object(a,'secret83','mock-only'),patch.object(a,'db',d):
            self.assertEqual(a.account83(p,'Blackstone',set()),'again')
            for f in first,second:f.fill.assert_called_once_with('mock-only',timeout=2200)
            button.click.assert_called_once()
            self.assertNotIn('mock-only',str(list(d.iterdump())))
        d.close()
    def test_no_unrelated_account(self):
        self.assertFalse(a.tenant83('blackstone.wd1.myworkdayjobs.com','Guggenheim Securities'))
        self.assertFalse(a.tenant83('blackstone.wd1.myworkdayjobs.com','Blackstone Group Other'))
    def test_workday_path(self):
        url='https://blackstone.wd1.myworkdayjobs.com'
        self.assertFalse(a.same_job83(url+'/job/ny/Analyst_R1234',url+'/job/ny/Analyst_R1235/apply'))
        self.assertTrue(a.same_job83(url+'/job/ny/Analyst_R1234',url+'/job/ny/Analyst_R1234/apply/autofillWithResume'))
        self.assertFalse(a.same_job83(url+'/job?jobId=12',url+'/job?jobid=13'))
    def test_openers(self):
        p=Page();one=Mock();two=Mock()
        def make(e,href):
            e.element_handle.return_value=e
            e.evaluate.return_value=dict(href=href,id='',dialog=False,labels=['Apply now'])
        make(one,'/application');make(two,'/application')
        p.locator=lambda selector:Mock(all=lambda:[one,two])
        chosen,mark,reason=a.opener83(p,'Analyst',set())
        self.assertIs(chosen,one)
        self.assertFalse(a.opener83(p,'Analyst',{mark})[0])
        make(two,'/different')
        self.assertTrue(a.opener83(p,'Analyst',set())[2])
    def test_aria_terms_and_preselected(self):
        with patch.object(a.args,'accept_terms',True),patch.object(a.args,'submit',True):
            self.assertTrue(a.terms83('I agree with the terms and conditions *',True))
            self.assertFalse(a.terms83('I agree with the terms and conditions and sign this application',True))
            self.assertFalse(a.terms83('I agree with terms and conditions (optional)',True))
    def test_ambiguous_job(self):
        title='2028 Investment Banking Summer Analyst'
        self.assertFalse(a.approved_destination('https://blackstone.wd1.myworkdayjobs.com/job','Blackstone',title,'2027 Investment Banking Summer Analyst'))
        self.assertFalse(a.approved_destination('https://blackstone.wd1.myworkdayjobs.com/job','Other Firm',title,title))
    def test_apply_duplicate_without_target(self):
        p=Page()
        one,two=Mock(),Mock()
        for e in (one,two):
            e.evaluate.return_value=dict(href='',id='',dialog=False,labels=['Apply now'])
            e.element_handle.return_value=e
        p.locator=lambda selector:Mock(all=lambda:[one,two])
        self.assertTrue(a.opener83(p,'Analyst',set())[2])
    def test_no_click_three_way(self):
        p=Page();p.context=Mock(pages=[p])
        b=Mock();b.get_attribute.return_value='https://jobs.example.org/job/88'
        popup=Mock(url='https://jobs.example.org/job/89')
        popup.opener.return_value=None;popup.is_closed.return_value=False
        b.click.side_effect=lambda **kw:p.context.pages.append(popup)
        self.assertIs(a.follow(p,b),p)

class Startup(unittest.TestCase):
    def test_refresh_chrome_endpoint(self):
        pw=Mock()
        browser=Mock(contexts=[Mock()])
        connect=pw.chromium.connect_over_cdp
        connect.side_effect=[a.Error('stale endpoint'),browser]
        with patch.object(a.time,'sleep'):
            self.assertIs(a.connect_chrome(pw),browser)
        self.assertEqual(connect.call_count,2)
        for call in connect.call_args_list:
            self.assertEqual(call.args,('remote-debugging://chrome',))
            self.assertTrue(call.kwargs['no_defaults'])

    def test_unavailable(self):
        pw=Mock()
        pw.chromium.connect_over_cdp.side_effect=a.Error('ws://private-session')
        with patch.object(a.time,'sleep'),self.assertRaisesRegex(RuntimeError,'chrome://inspect') as caught:
            a.connect_chrome(pw)
        self.assertNotIn('private-session',str(caught.exception))
        self.assertEqual(pw.chromium.connect_over_cdp.call_count,2)

    def test_installer(self):
        import tempfile,os,subprocess
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder:
            home=Path(folder)
            py=home/'.venv/bin/python'
            py.parent.mkdir(parents=True)
            py.write_text('#!/bin/bash\necho "$*" >> "$APPLY_AGENT_HOME/log"\nif [[ "$1" == check_static.py && -f "$APPLY_AGENT_HOME/fail" ]]; then exit 1; fi\n')
            py.chmod(0o700)
            (home/'documents').mkdir()
            (home/'documents/resume.pdf').write_bytes(b'test')
            def install(*args):
                return subprocess.run(['bash','install.sh',*args],cwd=Path(__file__).parent,
                    env=dict(os.environ,APPLY_AGENT_HOME=folder),capture_output=True).returncode
            (home/'fail').touch()
            self.assertNotEqual(install(),0)
            (home/'fail').unlink()
            self.assertEqual(install(),0)
            self.assertEqual(install(),0)
            log=(home/'log').read_text()
            self.assertEqual(log.count('agent.py --check'),1)
            self.assertNotIn('--test-browser',log)
            self.assertEqual(install('--full-test'),0)
            log=(home/'log').read_text()
            self.assertEqual(log.count('--test-browser'),1)
            self.assertIn('test_browser_portal',log)
            self.assertNotEqual(install('--typo'),0)
