from unittest import TestCase
from unittest.mock import Mock,patch
from test_portal import a,Page,Item,pdfbytes

class Workflow(TestCase):
    def locate(self,text,fields,button):
        page=Page()
        root=Mock()
        page.locator=lambda sel:Mock(count=lambda:0,all=lambda:[root])
        root.inner_text.return_value=text
        snap=dict(fields=fields,actions=[button],rows={},errors=[],heading=text)
        root.evaluate.side_effect=lambda js:snap if js==a.SNAP else True
        return a.locate(page,{'jobs.example.org'})

    def test_continue_with_receipt(self):
        button=dict(text='Continue',enabled=True,final=False,score=3,id='go')
        self.assertIsNotNone(self.locate('Autofill with Resume\nUpload complete\nContinue',[],button))
        self.assertIsNone(self.locate('Autofill with Resume\nContinue',[],button))

    def test_listing_not_final(self):
        action=dict(text='Apply Now',enabled=True,final=True,score=0,id='apply')
        self.assertIsNone(self.locate('Job title: Analyst', [dict(type='text',key='location',required=False)],action))

    def test_autofill_to_login(self):
        p=Page()
        a.pdf.parent.mkdir(exist_ok=True)
        a.pdf.write_bytes(pdfbytes())
        button=Item(p,'autofill','Autofill with Resume')
        p.wait_for_timeout=lambda n:None
        with patch.object(a,'is_blocked',side_effect=lambda page:bool(button.calls)):
            self.assertEqual(a.upload(p,{'jobs.example.org'},set()),'again')

    def test_evidence(self):
        from workflow import review_matches
        job='https://sample.wd1.myworkdayjobs.com/job/NY/Firm_R1234'
        self.assertTrue(review_matches(job,job+'/apply/review','Finance Intern','Review application'))
        self.assertFalse(review_matches(job,job.replace('1234','2345'),'Finance Intern','Finance Intern'))
        self.assertFalse(review_matches(job,'https://sample.wd1.myworkdayjobs.com/review','Finance Intern','Review'))

    def test_bad_receipts(self):
        from workflow import resume_step
        for text in ('Cover letter upload complete', 'Resume not uploaded',
                     'Resume upload failed', 'Continue application'):
            self.assertFalse(resume_step(text))

    def test_wrong_host_and_query(self):
        from workflow import review_matches
        start='https://jobs.example.org/job?jobId=10'
        for end in ('https://other.example.org/review?jobId=10',
                    'https://jobs.example.org/review?jobId=11'):
            self.assertFalse(review_matches(start,end,'Intern','Intern'))

    def test_protected_profile(self):
        import local_profile as profiles
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'profile.json'
            with patch.object(profiles,'HOME',Path(folder)),patch.object(profiles,'PROFILE',path):
                with self.assertRaises(SystemExit):
                    profiles.migrate()
                path.write_text('{"PERSON":{}}')
                with self.assertRaises(ValueError):
                    profiles.migrate()
                self.assertEqual(path.read_text(),'{"PERSON":{}}')

class ResumeHandoff(TestCase):
    def setUp(self):
        self.p=Page()
        self.p.url='https://jobs.example.org/apply?jobId=44'
        self.p.ack=False
        self.file=Item(self.p,'file','Resume')
        self.button=Item(self.p,'attach','Submit resume')
        self.seen=set()
        a.pdf.parent.mkdir(exist_ok=True)
        a.pdf.write_bytes(pdfbytes())
        self.button.click=Mock(side_effect=self.advance)
        self.before=False
        self.after=True
        self.destination=self.p.url
        self.error=''
        self.interrupt=False

    def advance(self,**kw):
        self.p.items.clear()
        self.p.url=self.destination
        self.p.message=self.error

    def scan(self,fr):
        if not fr.items and self.interrupt:
            self.interrupt=False
            raise a.Error('Execution context was destroyed, most likely because of a navigation')
        return dict(fr.evaluate(a.SCAN81),personalForm=self.before if fr.items else self.after)

    def run_upload(self):
        with patch.object(a,'scan81',side_effect=self.scan):
            return a.upload(self.p,{'jobs.example.org'},self.seen)

    def test_submit_resume_to_form(self):
        self.assertEqual(self.run_upload(),'again')
        self.assertEqual(self.run_upload(),'')
        self.assertEqual(self.file.calls,1)
        self.button.click.assert_called_once()
        self.assertLess(self.p.waits,15)

    def test_transient_navigation(self):
        self.destination='https://jobs.example.org/info?jobId=44'
        self.interrupt=True
        self.assertEqual(self.run_upload(),'again')
        self.assertFalse(self.interrupt)

    def test_existing_form_is_not_progress(self):
        self.before=True
        self.assertIn('unconfirmed',self.run_upload())

    def test_rejected_even_with_new_form(self):
        self.error='Upload failed'
        self.assertIn('rejected',self.run_upload())

    def test_changed_job(self):
        self.destination='https://jobs.example.org/info?jobId=45'
        self.assertIn('redirect',self.run_upload())

class ParsedFields(TestCase):
    def run_form(self,issue):
        p=Page()
        root=Mock()
        root.locator.return_value.count.return_value=0
        s=dict(fields=[dict(key='first name',type='text',value='')],heading='My Information',actions=[])
        root.evaluate.side_effect=lambda js:s if js==a.SNAP else True
        with patch.object(a,'verify83',return_value=True),patch.object(a,'lock_job',return_value=True), \
             patch.object(a,'locate',return_value=(p,root,s)),patch.object(a,'check_saved',return_value=[issue]), \
             patch.object(a,'accept83',return_value=False),patch.object(a,'reconcile',return_value=('ready',[])) as fill, \
             patch.object(a,'blocked',return_value=[]),patch.object(a,'navigate') as navigate,patch.object(a,'deliver') as deliver:
            self.assertEqual(a.external76(None,p,'1','Intern','Example'),('review_needed',[issue]))
            navigate.assert_not_called()
            deliver.assert_not_called()
            return fill.call_count

    def test_row_conflict_allows_independent_fill(self):
        self.assertEqual(self.run_form('Verify existing work company'),1)

    def test_identity_conflict_still_stops_immediately(self):
        self.assertEqual(self.run_form('Check prefilled email'),0)

    def test_only_known_non_row_answers_are_written(self):
        p=Page()
        root=Mock()
        def field(key,row):
            return dict(key=key,row=row,type='text',required=True,value='',legend='',readonly=False,options=[])
        first=field('first name','')
        company=field('company','work1')
        s=dict(fields=[company,first],rows={'work1':dict(kind='work')},actions=[],heading='')
        root.evaluate.return_value=s
        with patch.object(a,'setfield',return_value=True) as write,patch.object(a,'semantic') as model:
            self.assertEqual(a.reconcile(p,p,root,s,independent_only=True)[0],'rescan')
            write.assert_called_once_with(p,p,root,first,a.resolve('first name'))
            first['value']='Filled'
            self.assertEqual(a.reconcile(p,p,root,s,independent_only=True)[0],'pause')
            self.assertEqual(write.call_count,1)
            model.assert_not_called()
