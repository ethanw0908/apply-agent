import unittest, json, tempfile
from pathlib import Path
from unittest.mock import patch,Mock
from test_portal import a
q='which subject did you study'
ctx=dict(profile={'major':'Economics'},confirmed={},resume='I studied economics and built financial models.')
choices=['Select one','History','Economics']
class Answers(unittest.TestCase):
    def setUp(self):
        from fixtures import fixture_pdf
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.fixture=fixture_pdf(Path(folder.name)/"resume.pdf")
    def test_sentence(self):
        for key in ['choice','text','answer']:
            self.assertEqual(a.validate({key:'I studied economics.', 'source':'economics'},q,choices,ctx,250),'Economics')
    def test_no_guess(self):
        for text in ['I did not study economics.', 'I studied economics and history.', 'I studied finance.', '', 'Economics or history','I studied economic history.']:
            self.assertIsNone(a.validate(dict(text=text,source='economics'),q,choices,ctx,250))
    def test_duplicate(self):
        self.assertIsNone(a.validate(dict(text='I studied economics.',source='economics'),q,choices+['ECONOMICS'],ctx,250))
    def test_unsupported(self):
        for out in [dict(text='I studied history.',source='economics'),dict(action='skip',text='Economics',source='economics'),dict(text='Economics',source='wrong')]:
            self.assertIsNone(a.validate(out,q,choices,ctx,250))
    def test_model_label(self):
        with patch.object(a,'ask',return_value={'answer':'I studied economics.'}):
            self.assertEqual(a.option_for('Economics',['History','Economics (General)']),(None,False))
            self.assertEqual(a.option_for('I studied economics.',choices),('Economics',False))
    def test_saved_field(self):
        self.assertEqual(a.column(q),'major')
        self.assertNotEqual(a.column('which subject did you not study'),'major')
    def test_batch(self):
        p=Mock(url='https://jobs.example.org/app')
        f=dict(key=q,id='test',row='',required=True,readonly=False,type='select-one',value='',legend='',options=list(enumerate(choices)))
        s=dict(fields=[f],rows={})
        p.evaluate.return_value=s
        with patch.object(a,'demo',False),patch.object(a.args,'batch',True),patch.object(a.args,'draft',True),patch.object(a,'ask',return_value={'text':'I studied economics.'}),patch.object(a,'setfield',return_value=True) as write:
            self.assertEqual(a.semantic(p,p,p,s,{}),('rescan',[]))
            write.assert_called_once_with(p,p,p,f,'Economics')
    def test_source_retry(self):
        def reply(i):
            return dict(done=True,model=a.model,message={'content':json.dumps(dict(source_id=i,first='I studied economics.',second='I built financial models.'))})
        for i in (1,0):
            with patch.object(a,'windows',return_value='mock'),patch.object(a,'service',side_effect=[reply(0),reply(i)]) as service:
                result=a.propose('how would you describe yourself in two sentences',[],'textarea',ctx,500,{})
                self.assertEqual(service.call_count,2)
                self.assertEqual(result,'I studied economics. I built financial models.' if i else None)
    def test_pdf(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'resume.txt';path.write_text('old evidence')
            with patch.object(a,'cv',path),patch.object(a,'pdf',self.fixture):
                text=a.evidence('test')['resume']
                self.assertIn('fixture marker',text)
                self.assertNotIn('old evidence',text)
                self.assertNotIn('@',text)
    def test_work(self):
        self.assertIn('sample description',a.WORK[3]['description'])
        self.assertEqual(a.WORK[1]['end'],'2026-12')
        self.assertEqual(a.SCHOOL['year'],'2029')
    def test_live_start(self):
        with patch.object(a,'pdf',self.fixture),patch.object(a.args,'linkedin',True),patch.object(a,'demo',False),patch.object(a,'doctor',side_effect=AssertionError('synthetic on live startup')),patch.object(a,'sync_playwright',side_effect=RuntimeError('browser reached')):
            with self.assertRaisesRegex(RuntimeError,'browser reached'):a.run()
    def test_upload_name(self):
        with patch.object(a,'demo',False),patch.object(a,'UPLOAD82','Candidate_Resume.pdf'):
            upload=a.read_pdf81(self.fixture)
            self.assertEqual(upload['name'],'Candidate_Resume.pdf')
            self.assertTrue(a.uploaded81(dict(items=[],busy=False,status=upload['name'])))
            self.assertEqual(upload['buffer'],self.fixture.read_bytes())
    def test_old_portal(self):
        from test_portal import Page,Item
        p=Page();p.message='resume.pdf'
        f=Item(p,'file','Resume')
        with patch.object(a,'UPLOAD82','Candidate_Resume.pdf'):
            self.assertIn('Previous',a.upload(p,{'jobs.example.org'},set()))
        self.assertFalse(f.calls)
    def test_ambiguous_index(self):
        for reply in ({'index':0,'text':'Economics'},{'action':'choose','choice':2,'source':'economics'}):
            self.assertIsNone(a.validate(dict(source='economics',**{k:v for k,v in reply.items() if k!='source'}),q,choices,ctx,250))
    def test_unavailable(self):
        with patch.object(a,'ask',side_effect=SystemExit('offline')):
            self.assertEqual(a.option_for('Economics',choices),('Economics',False))
            self.assertEqual(a.option_for('Economics',['History']),(None,False))
    def test_old_rows(self):
        old=dict(company='Example Service',title='Analyst',end='2025-12')
        with patch.object(a,'demo',False),patch.dict(a.data,work=a.WORK),patch.dict(a.learned,rows={'work':[old]}):
            self.assertEqual(a.bank('work'),a.WORK)
    def test_saved_prose(self):
        for value in ['I studied Economics.','I studied economics.']:
            self.assertEqual(a.option_for(value,choices),('Economics',False))
    def test_question_no_source(self):
        with patch.object(a,'ask',return_value={'answer':'I studied economics.'}):
            self.assertEqual(a.propose(q,choices,'select-one',ctx,150,{}),'Economics')
