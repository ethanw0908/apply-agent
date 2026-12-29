"""Isolated Playwright fixture. All network requests are intercepted."""
import unittest,shutil
from test_portal import a,pdfbytes

class Browser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pw=a.sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        exe=shutil.which('google-chrome') or shutil.which('chromium')
        cls.browser=pw.chromium.launch(headless=True,executable_path=exe)
        cls.addClassCleanup(cls.browser.close)
    def setUp(self):
        a.pdf.parent.mkdir(exist_ok=True);a.pdf.write_bytes(pdfbytes())
        self.p=self.browser.new_page(service_workers='block')
        self.addCleanup(self.p.close)
        self.p.set_default_timeout(3500)
        self.p.route('**/*',lambda r:r.fulfill(content_type='text/html',body='<body></body>'))
        self.p.goto('https://careers.example.org/app')
        self.seen=set()
    def go(self):return a.upload(self.p,{'careers.example.org'},self.seen)
    def test_sequential(self):
        self.p.set_content("""<div role=dialog>We use cookies<button onclick="this.parentElement.remove()">Accept all</button></div>
        <button onclick="this.remove();setTimeout(()=>document.querySelector('section').hidden=false,250)">Autofill with Resume</button>
        <section hidden><label>Résumé<input disabled hidden type=file accept=".pdf"></label><button type=button onclick="document.querySelector('output').textContent='resume.pdf';this.remove()">Upload resume</button></section>
        <output></output><button onclick="window.sent=1">Submit application</button>
        <script>new MutationObserver(()=>document.querySelector('input').disabled=false).observe(document.querySelector('section'),{attributes:true})</script>""")
        for _ in range(3):self.assertEqual(self.go(),'again')
        self.assertEqual(self.go(),'')
        self.assertEqual(self.p.locator('output').inner_text(),'resume.pdf')
        self.assertFalse(self.p.evaluate('!!window.sent'))
    def test_filechooser(self):
        self.p.set_content("""<section><button onclick="let f=document.createElement('input');f.type='file';f.onchange=()=>document.querySelector('output').textContent=f.files[0].name;document.body.append(f);f.click()">Choose CV</button></section><output></output>""")
        self.assertEqual(self.go(),'again')
        self.assertEqual(self.p.locator('output').inner_text(),'resume.pdf')
    def test_other_documents(self):
        self.p.set_content("""<form><label>Cover Letter<input type=file required></label><label>Transcript<input type=file></label>
            <button type=button onclick="window.sent=true">Accept all</button><a href="/cookies">Cookie policy</a></form>""")
        self.assertEqual(self.go(),'')
        self.assertFalse(self.p.evaluate("!!window.sent||[...document.querySelectorAll('input')].some(x=>x.files.length)"))
    def test_cross_origin_cookie(self):
        self.p.set_content('<iframe src="https://cmp.example.org/page"></iframe>')
        frame=self.p.frames[-1]
        frame.set_content('<div id="onetrust-banner"><button onclick="this.remove()">Allow all</button></div>')
        self.assertEqual(self.go(),'again')
        self.assertEqual(frame.locator('button').count(),0)
    def test_hidden_native(self):
        self.p.set_content('<form enctype="multipart/form-data"><label>CV<input type=file hidden></label></form>')
        self.assertEqual(self.go(),'again')
        self.assertEqual(self.p.locator('input').evaluate('e=>e.files[0].name'),'resume.pdf')
        self.assertEqual(self.go(),'')
    def test_subject_dropdown(self):
        from unittest.mock import patch
        self.p.set_content("""<form><h2>Application questions</h2>
        <label>Which subject did you study?<select required>
        <option value="">Select</option><option>History</option><option>Economics</option>
        </select></label><button type=button onclick="window.sent=true">Submit application</button></form>""")
        fr,root,s=a.locate(self.p,{'careers.example.org'})
        with patch.object(a,'demo',False),patch.object(a.args,'batch',True),patch.object(a.args,'draft',True),patch.object(a,'ask',return_value={'answer':'I studied economics.'}):
            self.assertEqual(a.semantic(self.p,fr,root,s,{}),('rescan',[]))
        self.assertEqual(self.p.locator('select').input_value(),'Economics')
        self.assertFalse(self.p.evaluate('!!window.sent'))
    def test_employer_chain(self):
        from unittest.mock import patch
        self.p.set_content("""<h1>Example Finance Intern</h1>
          <form>Newsletter<input type=email></form>
          <aside><button id="first" onclick="this.remove();document.querySelector('dialog').showModal()">Apply now</button></aside>
          <dialog><button onclick="this.parentElement.remove();document.querySelector('form[hidden]').hidden=false">Apply manually</button></dialog>
          <form hidden><label>Given name<input required></label><label>Family name<input required></label>
          <label>Email<input type=email required></label>
          <label><input type=checkbox required>I agree with the terms and conditions</label>
          <button type=button onclick="window.sent=true">Submit application</button></form>""")
        with patch.object(a.args,'submit',True),patch.object(a.args,'accept_terms',True),patch.dict(a.profile,{'first_name':'Test','last_name':'Applicant','email':a.PERSON['email']}):
            status,notes=a.external76(None,self.p,'route-test','Finance Intern','Example')
            self.assertEqual(status,'ready_for_review',notes)
        self.assertTrue(self.p.locator('input[type=checkbox]').is_checked())
        self.assertEqual(self.p.locator('form').first.locator('input').input_value(),'')
        self.assertFalse(self.p.evaluate('!!window.sent'))
    def test_account_registration(self):
        from unittest.mock import patch
        self.p.goto('https://blackstone.wd1.myworkdayjobs.com/app')
        self.p.set_content("""<form onsubmit="event.preventDefault();window.recorded=true;this.remove()">
        <input required type=email><input required type=password><input required type=password>
        <label><input type=checkbox required>I agree to the terms and conditions</label>
        <button>Create Account</button></form>""")
        with patch.object(a,'demo',False),patch.object(a.args,'accounts',True),patch.object(a.args,'accept_terms',True),patch.object(a.args,'submit',True),patch.object(a,'secret83','synthetic-only'):
            self.assertEqual(a.account83(self.p,'Blackstone',set()),'again')
        self.assertTrue(self.p.evaluate('!!window.recorded'))
    def test_account_destination(self):
        from unittest.mock import patch
        self.p.goto('https://blackstone.wd1.myworkdayjobs.com/app')
        self.p.set_content("""<form action="https://other.example.org/post"><input type=email>
        <input type=password><input type=password><button>Create Account</button></form>""")
        with patch.object(a,'demo',False),patch.object(a.args,'accounts',True),patch.object(a.args,'submit',True),patch.object(a,'secret83','synthetic-only'):
            self.assertIn('destination',a.account83(self.p,'Blackstone',set()))
        self.assertFalse(self.p.evaluate("[...document.querySelectorAll('input')].some(e=>e.value)"))
    def test_delayed_registration(self):
        from unittest.mock import patch
        import time
        self.p.goto('https://citi.wd5.myworkdayjobs.com/job/ny')
        self.p.set_content("""<form method=post onsubmit="event.preventDefault();window.count++;window.candidate=this.querySelector('input').value;this.remove();document.body.innerText='Verify your email';setTimeout(()=>document.body.innerText='Application questions',900)">
        <label>Email Address<input type=text required></label>
        <input type=password required><input type=password required>
        <button type=button onclick="window.wrong=true">Create Account</button>
        <button hidden type=submit data-automation-id=createAccountSubmitButton>Create Account</button></form>
        <script>window.count=0;setTimeout(()=>document.querySelector('[hidden]').hidden=false,450)</script>""")
        with patch.object(a,'demo',False),patch.object(a.args,'accounts',True),patch.object(a.args,'submit',True),patch.object(a,'secret83','synthetic-only'):
            self.assertEqual(a.wait84(self.p,'Citi',set(),time.monotonic()+15),'again')
        self.assertEqual(self.p.evaluate('[window.count,window.candidate,!!window.wrong]'),[1,a.PERSON['email'],False])
    def test_success_alert_and_next(self):
        self.p.set_content("""<form><h2>My Information</h2>
          <div role=alert>Candidate_Resume.pdf: Successfully Uploaded!</div>
          <label>First Name<input required value="Test"></label>
          <footer><button type=button onclick="this.form.innerHTML='<h2>Review application</h2><button>Submit application</button>'">Save and Continue</button></footer></form>""")
        fr,root,s=a.locate(self.p,{'careers.example.org'})
        self.assertEqual(a.blocked(s),[])
        self.assertEqual(a.navigate(self.p,root,s)[1],'')
        self.assertTrue(self.p.get_by_text('Submit application').is_visible())
    def test_application_to_confirmed_receipt(self):
        """Use the real delivery code with an isolated DB and intercepted .example.org pages."""
        from unittest.mock import patch
        import sqlite3
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('CREATE TABLE jobs(id TEXT PRIMARY KEY, dest TEXT UNIQUE, status TEXT)')
        self.p.goto('https://careers.example.org/posting?jobId=401')
        self.p.set_content("""<h1>Example Finance Intern</h1>
        <main><label>Location<input></label><button onclick="resume()">Apply Now</button></main>
        <script>
        let main=document.querySelector('main');
        window.sends=0;
        function resume(){
          main.innerHTML='<h2>Autofill with Resume</h2><label>Resume<input type=file></label><output></output><footer><button disabled type=button onclick="details()">Continue</button></footer>';
          main.querySelector('input').onchange=()=>{
            main.querySelector('output').textContent='Upload complete';
            main.querySelector('button').disabled=false;
          };
        }
        function details(){
          main.innerHTML='<h2>Personal information</h2><label>Email address<input type=email required></label><footer><button type=button onclick="review()">Review</button></footer>';
        }
        function review(){
          history.pushState({},'', '/review?jobId=401');
          document.querySelector('h1').remove();
          main.innerHTML='<h2>Review application</h2><button type=button onclick="deliver()">Submit application</button>';
        }
        function deliver(){
          window.sends++;
          main.textContent='Your application has been submitted.';
        }
        </script>""")
        with patch.object(a,'db',db),patch.object(a,'demo',False),patch.object(a.args,'linkedin',True),patch.object(a.args,'submit',True),patch.object(a.args,'batch',True),patch.dict(a.profile,a.PERSON):
            result=a.external76(self.p.context,self.p,'401','Finance Intern','Example')
            self.assertEqual(result,('submitted',[]))
            self.assertTrue(a.skip('401'))
        self.assertEqual(self.p.evaluate('window.sends'),1)

    def test_submit_resume_replaced_by_form(self):
        self.p.set_content("""<main>
          <section><label>Resume<input type=file></label>
          <button type=button onclick="details()">Submit Resume</button></section>
          </main><script>
          function details(){
            document.querySelector('main').innerHTML='<h2>My Information</h2><label>First Name<input required></label><label>Last Name<input required></label><button type=button>Continue</button>';
          }
          </script>""")
        self.assertEqual(self.go(),'again')
        self.assertEqual(self.go(),'')
        self.assertEqual(len(a.locate(self.p,{'careers.example.org'})[2]['fields']),2)

    def test_contact_defaults(self):
        from unittest.mock import patch
        self.p.set_content("""<form><h2>My Information</h2>
        <label for=c>Country</label><select id=c required><option>Canada</option><option>United States</option></select>
        <label for=t>Phone Device Type</label><select id=t required><option>Home</option><option>Cell Phone</option></select></form>""")
        root=self.p.locator('form')
        with patch.dict(a.profile,country='United States of America',phone_device_type='Mobile'):
            for _ in range(2):
                snap=root.evaluate(a.SNAP)
                self.assertTrue(a.correct_default(self.p,self.p.main_frame,root,snap,self.seen))
            self.assertEqual(a.check_saved(root.evaluate(a.SNAP)),[])

    def test_existing_login(self):
        from unittest.mock import patch
        self.p.goto('https://blackstone.wd1.myworkdayjobs.com/login')
        self.p.set_content("""<form method=post onsubmit="event.preventDefault();document.body.innerText='My Information'">
        <input type=email required><input type=password required autocomplete=current-password>
        <button>Sign In</button></form>""")
        with patch.object(a,'demo',False),patch.object(a.args,'submit',True),patch.object(a.args,'accounts',True),patch.object(a,'secret83','test-only'),patch.object(a,'login_requests',set()):
            self.assertIn('requested',a.workday_login(self.p,'Blackstone',self.seen))
            self.assertEqual(a.phase84(self.p),'ready')

    def test_legacy_create_to_active_form(self):
        from unittest.mock import patch
        import sqlite3,time
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        self.p.goto('https://citi.wd5.myworkdayjobs.com/login')
        self.p.set_content("""<form method=post onsubmit="event.preventDefault();this.remove();document.querySelector('main').hidden=false;window.creates++">
        <input type=email required><input type=password required><input type=password required>
        <button>Create Account</button></form>
        <aside aria-busy=true>Updating</aside>
        <main hidden><h2>My Information</h2><label>First Name<input required></label></main>
        <script>window.creates=0</script>""")
        with patch.object(a,'db',db),patch.object(a,'demo',False),patch.object(a.args,'accounts',True),patch.object(a.args,'submit',True),patch.object(a,'secret83','test-only'):
            self.assertTrue(a.claim83(a.host(self.p.url),'create'))
            self.assertEqual(a.wait84(self.p,'Citi',self.seen,time.monotonic()+15),'again')
            self.assertEqual(self.p.evaluate('window.creates'),1)
            self.assertFalse(a.challenge(self.p))
            self.assertIsNotNone(a.locate(self.p,{a.host(self.p.url)}))
