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

class WorkdayRecovery(unittest.TestCase):
    def setUp(self):
        self.site='blackstone.wd1.myworkdayjobs.com'
        self.p=Mock(url='https://'+self.site+'/job/ny')
        self.p.is_closed.return_value=False

    def test_prior_registration_routes_to_login(self):
        with patch.object(a,'phase84',side_effect=['register','ready']),patch.object(a,'cookies81',return_value=False), \
             patch.object(a,'registered_before',create=True,return_value=True),patch.object(a,'workday_login',create=True,return_value='again') as login, \
             patch.object(a,'account83') as create,patch.object(a,'demo',False),patch.object(a.args,'accounts',True),patch.object(a.args,'submit',True),patch.object(a,'secret83','test-only'):
            self.assertEqual(a.wait84(self.p,'Blackstone',set(),a.time.monotonic()+30),'again')
            login.assert_called_once()
            create.assert_not_called()

    def field(self,key='country',value='Canada'):
        return dict(key=key,value=value,type='select-one',required=True,row='',readonly=False,legend='',options=[[0,'Canada'],[1,'United States']],id='f')

    def change(self,fields,seen):
        snap=dict(fields=fields)
        root=Mock()
        root.evaluate.return_value=snap
        with patch.dict(a.profile,country='United States of America',phone_device_type='Mobile'),patch.object(a,'setfield',return_value=True) as write:
            result=a.correct_default(self.p,self.p,root,snap,seen)
            self.assertEqual(write.call_count,int(result))
            return result

    def test_required_defaults_once(self):
        seen=set()
        self.assertTrue(self.change([self.field()],seen))
        self.assertFalse(self.change([self.field()],seen))
        phone=dict(self.field('phone device type','Home'),options=[[0,'Home'],[1,'Cell Phone']])
        self.assertTrue(self.change([phone],seen))

    def test_no_guess(self):
        f=self.field()
        for fields in ([dict(f,required=False)],[dict(f,options=[])],[f,f],[dict(f,type='text')],
                       [dict(f,value='US')],[dict(f,options=[[0,'US'],[1,'USA']])],[dict(f,row='work')],
                       [self.field('email','wrong@example.invalid')]):
            with self.subTest(fields=fields):self.assertFalse(self.change(fields,set()))

    def test_form_rechecks_after_edit(self):
        root=Mock()
        snap=dict(fields=[self.field()])
        root.evaluate.side_effect=[snap,dict(fields=[self.field(value='USA')])]
        with patch.object(a,'demo',False),patch.object(a.args,'submit',True):
            self.assertTrue(a.await_edit(self.p,root,snap,['country'],a.time.monotonic()+10))
        self.assertEqual(root.evaluate.call_count,2)

    def test_form_timeout(self):
        clock=[0]
        root=Mock()
        snap=dict(fields=[self.field()])
        root.evaluate.return_value=snap
        self.p.wait_for_timeout.side_effect=lambda ms:clock.__setitem__(0,clock[0]+ms/1000)
        with patch.object(a.time,'monotonic',side_effect=lambda:clock[0]),patch.object(a,'demo',False),patch.object(a.args,'submit',True):
            self.assertFalse(a.await_edit(self.p,root,snap,['country'],300))
        self.assertEqual(clock[0],300)

    def test_login_guards(self):
        with patch.object(a,'demo',False),patch.object(a.args,'submit',True),patch.object(a.args,'accounts',True),patch.object(a,'secret83','test-only'):
            self.assertIn('Manual',a.workday_login(self.p,'Other',set()))
            with patch.object(a,'phase84',return_value='verify'):
                self.assertIn('Waiting',a.workday_login(self.p,'Blackstone',set()))
            self.p.locator.assert_not_called()

    def test_login_once(self):
        password=Mock()
        password.count.return_value=1
        password.input_value.return_value=''
        self.p.locator.return_value=password
        root=password.locator.return_value
        root.count.return_value=1
        root.evaluate.return_value=True
        email=root.locator.return_value
        email.count.return_value=1
        email.input_value.side_effect=lambda:a.PERSON['email'] if email.fill.called else ''
        submit=root.get_by_role.return_value
        submit.count.return_value=1
        with patch.object(a,'demo',False),patch.object(a.args,'submit',True),patch.object(a.args,'accounts',True),patch.object(a,'secret83','test-only'),patch.object(a,'phase84',return_value='register'),patch.object(a,'login_requests',set()):
            root.evaluate.return_value=False
            self.assertIn('changed',a.workday_login(self.p,'Blackstone',set()))
            password.fill.assert_not_called()
            root.evaluate.return_value=True
            for _ in range(2):a.workday_login(self.p,'Blackstone',set())
            submit.click.assert_called_once()
            password.fill.assert_called_once()

    def test_redirected_employer_popup(self):
        from test_portal import Page
        page=Page()
        page.context=Mock(pages=[page])
        button=Mock()
        button.get_attribute.return_value='https://jobs.example.org/out'
        popup=Mock(url='https://employer.example.org/jobs/88')
        popup.opener.return_value=None
        popup.is_closed.return_value=False
        button.click.side_effect=lambda **kw:page.context.pages.append(popup)
        with patch.object(a,'approved_destination',return_value=False):
            self.assertIs(a.follow(page,button,expected_job=('Example','Intern')),page)
        page.context.pages=[page]
        with patch.object(a,'approved_destination',return_value=True):
            self.assertIs(a.follow(page,button,expected_job=('Example','Intern')),popup)

    def test_registration_history_scoped_to_applicant_and_employer(self):
        import sqlite3
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        with patch.object(a,'db',db):
            self.assertFalse(a.registered_before(self.site))
            self.assertTrue(a.claim83(self.site,'create'))
            self.assertTrue(a.registered_before(self.site))
            self.assertFalse(a.registered_before('other.wd1.myworkdayjobs.com'))
            with patch.dict(a.PERSON,email='other@example.invalid'):
                self.assertFalse(a.registered_before(self.site))

    def test_repair_both_defaults_then_reach_delivery(self):
        from test_portal import Page
        page=Page()
        page.url=self.p.url
        root=Mock()
        root.locator.return_value.count.return_value=0
        fields=[self.field(),dict(self.field('phone device type','Home'),options=[[0,'Home'],[1,'Mobile']]),
                dict(self.field('email',a.PERSON['email']),type='email')]
        snap=dict(fields=fields,heading='My information',actions=[dict(text='Submit application',final=True)])
        root.evaluate.side_effect=lambda js:snap if js==a.SNAP else True
        def write(p,fr,root,field,value,**kwargs):
            self.assertTrue(kwargs['replace_default'])
            field['value']=value
            return True
        with patch.dict(a.profile,country='United States of America',phone_device_type='Mobile',email=a.PERSON['email']), \
             patch.object(a,'verify83',return_value=True),patch.object(a,'lock_job',return_value=True),patch.object(a,'accept83',return_value=False), \
             patch.object(a,'locate',return_value=(page,root,snap)),patch.object(a,'setfield',side_effect=write) as fill, \
             patch.object(a,'reconcile',return_value=('ready',[])),patch.object(a,'blocked',return_value=[]), \
             patch.object(a,'deliver',return_value='ready_for_review') as deliver:
            self.assertEqual(a.external76(None,page,'100','Intern','Blackstone'),('ready_for_review',[]))
            self.assertEqual(fill.call_count,2)
            deliver.assert_called_once()

class WorkdayLoginRoute(unittest.TestCase):
    def screen(self,text='My Information',active='',url='https://blackstone.wd1.myworkdayjobs.com/login'):
        p=Mock(url=url)
        def locator(selector):
            node=Mock()
            node.inner_text.return_value=text
            node.count.return_value=int(bool(active and active in selector))
            return node
        p.locator.side_effect=locator
        return p

    def test_same_url_after_login(self):
        p=self.screen()
        self.assertEqual(a.phase84(p),'ready')
        self.assertFalse(a.challenge(p))

    def test_application_loop_can_resume(self):
        p=self.screen('My Information\nFirst Name\nLast Name')
        p.is_closed.return_value=False
        with patch.object(a.time,'monotonic',side_effect=[0,1,300,300,300]):
            self.assertEqual(a.wait84(p,'Blackstone',set(),300),'again')
        self.assertFalse(a.challenge(p))

    def test_real_gates_still_block(self):
        for p in (self.screen(active='password'),self.screen(active='captcha'),
                  self.screen(active='one-time-code'),self.screen(active='aria-busy'),
                  self.screen('My Information\nVerify your email'),self.screen('Sign In'),
                  self.screen('My Information\nEnter your one-time passcode'),
                  self.screen('My Information\nVerify you are human'),
                  self.screen('My Information\nSign in to apply'),self.screen(''),
                  self.screen(url='https://www.linkedin.com/login'),
                  self.screen(url='https://example.org/login'),
                  self.screen(url='https://blackstone.wd1.myworkdayjobs.com/login/challenge')):
            self.assertTrue(a.challenge(p))
            self.assertNotEqual(a.phase84(p),'ready')

class AccountHandoff(unittest.TestCase):
    def setUp(self):
        self.site='citi.wd5.myworkdayjobs.com'
        self.p=Mock(url='https://'+self.site+'/apply')
        self.p.is_closed.return_value=False

    def route(self,n,text,seen=None):
        self.p.locator.return_value.count.return_value=n
        self.p.locator.return_value.inner_text.return_value=text
        with patch.object(a,'phase84',side_effect=['register','ready']),patch.object(a,'registered_before',return_value=True), \
             patch.object(a,'account83',return_value='again') as create,patch.object(a,'workday_login',return_value='again') as login, \
             patch.object(a,'demo',False),patch.object(a.args,'accounts',True),patch.object(a.args,'submit',True), \
             patch.object(a,'secret83','test-only'),patch.object(a,'cookies81',return_value=False),patch.object(a,'account_entry83',return_value=[Mock()]):
            self.assertEqual(a.wait84(self.p,'Citi',seen or set(),a.time.monotonic()+30),'again')
            return create.call_count,login.call_count

    def test_stale_attempt_on_create_screen(self):
        self.assertEqual(self.route(2,'Create Account'),(1,0))
        self.assertEqual(self.route(0,'Create Account'),(1,0))

    def test_existing_account(self):
        self.assertEqual(self.route(2,'An account already exists for this email'),(0,1))
        self.assertEqual(self.route(1,'Sign In'),(0,1))

    def test_pending_create_is_not_switched(self):
        self.assertEqual(self.route(2,'Create Account',{('account83',self.site)}),(0,0))

    def test_legacy_recovery_once(self):
        import sqlite3
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        with patch.object(a,'db',db):
            self.assertTrue(a.claim83(self.site,'create'))
            self.assertTrue(a.reserve_registration(self.site))
            self.assertFalse(a.reserve_registration(self.site))
            self.assertTrue(a.reserve_registration('other'))
            self.assertTrue(a.registered_before('other'))
            self.assertFalse(a.reserve_registration('other'))

    def test_manual_registration_to_form(self):
        def locator(selector):
            node=Mock()
            node.count.return_value=int('aria-busy' in selector)
            node.inner_text.return_value='My Information\nFirst Name'
            return node
        self.p.locator.side_effect=locator
        self.p.evaluate.return_value=True
        self.assertEqual(a.phase84(self.p),'ready')
        with patch.object(a,'account_entry83',return_value=[Mock()]),patch.object(a.time,'monotonic',side_effect=[0,301,301,301,301]):
            self.assertEqual(a.wait84(self.p,'Citi',set(),300,inline=True),'again')

    def test_application_on_login_route(self):
        self.p.url='https://'+self.site+'/login'
        self.p.evaluate.return_value=True
        self.p.locator.side_effect=lambda selector:Mock(count=lambda:int('aria-busy' in selector),inner_text=lambda **kw:'My Information\nFirst Name')
        self.assertFalse(a.challenge(self.p))

    def test_verification_precedes_form(self):
        self.p.evaluate.return_value=True
        self.p.locator.return_value.count.return_value=0
        self.p.locator.return_value.inner_text.return_value='Verify your email\nMy Information'
        self.assertEqual(a.phase84(self.p),'verify')

    def test_autofill_once_after_account(self):
        stage=('resume81','stage')
        control=('resume81','autofill','Autofill with Resume')
        self.p.is_closed.return_value=False
        for sent in (False,True):
            seen={stage,control}
            if sent:seen.add(('resume81','sent'))
            for attempt in range(2):
                seen.update((stage,control))
                with patch.object(a,'phase84',side_effect=['verify','ready']):
                    self.assertEqual(a.wait84(self.p,'Citi',seen,a.time.monotonic()+20),'again')
                self.assertEqual(stage in seen,sent or attempt==1)
                self.assertEqual(control in seen,sent or attempt==1)
