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
