"""No network, real jobs or applicant data. Run with python -m unittest -v test_portal."""
import os,sys,importlib,unittest
from pathlib import Path
from unittest.mock import patch,Mock
from types import SimpleNamespace
from contextlib import contextmanager
from io import BytesIO
from pypdf import PdfWriter
with patch.object(sys,'argv',['test','--check']):
    a=importlib.import_module(os.getenv('AGENT_MODULE','agent'))

def pdfbytes():
    w=PdfWriter();w.add_blank_page(width=612,height=792)
    b=BytesIO();w.write(b);return b.getvalue()

class Item:
    def __init__(self,page,kind,name,**extra):
        self.page=page;self.kind=kind;self.name=name;self.calls=0;self.files=[]
        self.d=dict(id=str(id(self)),kind=kind,label=name,cookie=False,context='',safe=True,accept='',files=self.files);self.d.update(extra)
        page.items.append(self)
    def get_attribute(self,key):return self.d.get(key)
    def evaluate(self,js,*args):
        if js.startswith("e=>e.type==='file'"):return self.d.get('allowed',True)
        if js.startswith('e=>e.required'):return self.d.get('required',False)
        if js.startswith('e=>['):return self.name
        if 'files.length' in js:return len(self.files)
        return self.d
    def is_enabled(self,**kw):return True
    def is_visible(self):return True
    def is_disabled(self):return False
    def count(self):return 1
    def owner_frame(self):return self.page
    def click(self,**kw):
        self.calls+=1
        if self.kind=='cookie':self.page.items.remove(self)
        elif self.kind=='autofill':
            self.page.items.remove(self)
            self.page.pending=True
        elif self.kind=='picker':self.page.chooser=self
    def set_input_files(self,file,**kw):
        if self.kind=="file":self.calls+=1
        self.files.append('resume.pdf')
        if self.page.ack:self.page.message='resume.pdf uploaded successfully'
class Page:
    url='https://jobs.example.org/job/1'
    def __init__(self):
        self.frames=[self];self.main_frame=self;self.items=[];self.pending=False;self.ack=True
        self.message='';self.waits=0;self.chooser=None
    def wait_for_timeout(self,n):
        self.waits+=1
        if self.pending and self.waits>=2:
            self.pending=False;Item(self,'file','Resume')
    def is_closed(self):return False
    def evaluate(self,js,*args):
        if 'data-r81' in js:return dict(items=[x.d for x in self.items],status=self.message,busy=False)
        return False
    def locator(self,sel):
        if 'data-r81' in sel:
            for x in self.items:
                if '"'+x.d['id']+'"' in sel:return x
        m=Mock();m.count.return_value=0;m.element_handles.return_value=[x for x in self.items if x.kind=='file']
        m.inner_text.return_value=self.message
        return m
    def get_by_text(self,*args,**kw):
        m=Mock();m.count.return_value=int(bool(self.message));return m
    def get_by_role(self,*args,**kw):
        m=Mock();m.all.return_value=[];return m
    @contextmanager
    def expect_file_chooser(self,**kw):
        event=SimpleNamespace()
        yield event
        if not self.chooser:raise a.Error('chooser timeout')
        event.value=SimpleNamespace(element=self.chooser,set_files=self.chooser.set_input_files)

class Portal(unittest.TestCase):
    def setUp(self):
        self.p=Page();self.seen=set();self.allowed={'jobs.example.org'}
        a.pdf.parent.mkdir(parents=True,exist_ok=True);a.pdf.write_bytes(pdfbytes())
    def upload(self):return a.upload(self.p,self.allowed,self.seen)
    def test_cookie_only(self):
        el=Item(self.p,'cookie','Accept all',cookie=True)
        self.upload()
        self.assertEqual(el.calls,1)
    def test_autofill_first(self):
        el=Item(self.p,'autofill','Autofill with Resume')
        self.upload()
        self.assertEqual(el.calls,1)
    def test_implicit_resume(self):
        el=Item(self.p,'file','Upload CV')
        self.upload()
        self.assertEqual(el.calls,1)
    def test_chooser(self):
        el=Item(self.p,'picker','Choose résumé')
        self.upload()
        self.assertEqual(el.calls,1)
        self.assertEqual(el.files,['resume.pdf'])
    def test_no_false_success_on_retry(self):
        self.p.ack=False
        el=Item(self.p,'file','Resume',required=True)
        self.upload()
        self.assertTrue(self.upload() or el.files==['resume.pdf'] and 'resume.pdf' in self.p.message)
        self.assertEqual(el.calls,1)
    def test_missing_pdf(self):
        el=Item(self.p,'file','Resume')
        a.pdf.unlink()
        self.assertTrue(self.upload())
        self.assertFalse(el.calls)
    def test_sequence(self):
        c=Item(self.p,'cookie','Accept all cookies',cookie=True)
        b=Item(self.p,'autofill','Autofill with Resume')
        for _ in range(3):self.assertEqual(self.upload(),'again')
        self.assertEqual(self.upload(),'')
        self.assertEqual((c.calls,b.calls,self.p.items[0].files),(1,1,['resume.pdf']))
    def test_frame(self):
        fr=Page();fr.url='https://cmp.example.org/choices';self.p.frames.append(fr)
        c=Item(fr,'cookie','Allow all',cookie=True)
        f=Item(fr,'file','Resume')
        self.upload();self.upload()
        self.assertEqual((c.calls,f.calls),(1,0))
    def test_scoped_qwen(self):
        good=Item(self.p,'cookie','I agree',cookie=True)
        bad=[Item(self.p,'cookie',k,cookie=True) for k in ('Accept terms','Reject all','Only necessary','Submit application','Agree to privacy policy')]
        bad.append(Item(self.p,'cookie','Accept all'))
        with patch.object(a,'qwen81',return_value=0) as q:
            self.upload()
            q.assert_called_once_with('cookie',['i agree'])
        self.assertEqual(good.calls,1)
        self.assertFalse(any(i.calls for i in bad))
    def test_service(self):
        import time,json
        def run(value,delay=0):
            def backend(*args,**kw):
                time.sleep(delay)
                if value is None:raise ConnectionError
                return dict(model=a.model,done=True,message=dict(content=value))
            with patch.object(a,'demo',False),patch.object(a.args,'draft',True),patch.object(a,'windows',return_value='fake'),patch.object(a,'service',side_effect=backend):
                return a.qwen81('cookie',['i agree'],.05)
        self.assertEqual(run('{"index":1}'),0)
        for x in (None,'','invalid','{"index":true}','{"index":-1}','{"index":2}'):self.assertIsNone(run(x))
        self.assertIsNone(run('{"index":1}',.2))
    def test_ambiguous_picker(self):
        b=Item(self.p,'picker','Upload CV from computer')
        with patch.object(a,'qwen81',return_value=0) as q:
            self.assertEqual(self.upload(),'again')
            q.assert_called_once()
        self.assertEqual(b.files,['resume.pdf'])
    def test_untrusted_model(self):
        b=Item(self.p,'cookie','I agree',cookie=True)
        for index in (-1,True,None,1,{}):
            with patch.object(a,'qwen81',return_value=index):a.cookies81(self.p,set())
        self.assertFalse(b.calls)
    def test_wrong_origin(self):
        f=Item(self.p,'file','Résumé')
        for self.p.url in ('https://www.linkedin.com/jobs','http://jobs.example.org','https://jobs.example.org.bad.com','https://jobs.example.org/login','https://accounts.google.com/'):
            self.upload()
        self.assertFalse(f.calls)
    def test_file_constraints(self):
        f=Item(self.p,'file','Resume',accept='.docx')
        self.assertTrue(self.upload())
        f.d['accept']='APPLICATION/PDF, .docx'
        g=Item(self.p,'file','CV')
        self.assertTrue(self.upload())
        self.assertFalse(f.calls+g.calls)
    def test_invalid_pdf(self):
        with patch.object(a,'demo',False):
            self.assertEqual(a.read_pdf81(a.pdf)['buffer'],a.pdf.read_bytes())
            for b in (b'',b'not a PDF',b'%PDF-1.6',pdfbytes()[:-12]):
                a.pdf.write_bytes(b)
                with self.assertRaises(Exception):a.read_pdf81(a.pdf)
            w=PdfWriter();w.encrypt('example');w.write(str(a.pdf))
            with self.assertRaises(ValueError):a.read_pdf81(a.pdf)
            with a.pdf.open('wb') as fp:fp.truncate(25*1024*1024+1)
            with self.assertRaises(ValueError):a.read_pdf81(a.pdf)
    def test_rejected(self):
        f=Item(self.p,'file','Resume')
        self.p.wait_for_timeout=lambda n:setattr(self.p,'message','Upload failed')
        self.assertIn('rejected',self.upload())
        self.assertTrue(self.upload())
        self.assertEqual(f.calls,1)
    def test_confirmation(self):
        f=Item(self.p,'file','Resume')
        c=Item(self.p,'attach','Submit resume')
        c.click=Mock(side_effect=lambda **kw:self.p.items.remove(c))
        self.assertEqual(self.upload(),'again')
        self.assertEqual(self.upload(),'')
        c.click.assert_called_once()
        self.assertEqual(f.calls,1)
    def test_reload(self):
        f=Item(self.p,'file','Résumé',native=True)
        self.upload();self.seen.clear()
        self.assertEqual(self.upload(),'')
        self.assertEqual(f.calls,1)
    def test_existing_attachment(self):
        f=Item(self.p,'file','Résumé')
        f.files.append('unrelated.pdf')
        self.assertTrue(self.upload())
        self.assertEqual(f.calls,0)
    def test_unsafe_chooser(self):
        f=Item(self.p,'picker','Choose resume',allowed=False)
        self.assertTrue(self.upload())
        self.assertFalse(f.files)
    def test_delayed_cookie_during_upload(self):
        Item(self.p,'file','CV')
        c=Item(self.p,'cookie','Allow all cookies',cookie=True)
        self.p.items.remove(c)
        def delay(n):
            if not c.calls and c not in self.p.items:self.p.items.append(c)
        self.p.wait_for_timeout=delay
        self.assertEqual(self.upload(),'again')
        self.assertEqual(c.calls,1)
    def test_destination_switch(self):
        f=Item(self.p,'file','Resume')
        original=a.item81
        def change(*args):
            el=original(*args);self.p.url='https://jobs.example.org/job/another';return el
        with patch.object(a,'item81',side_effect=change):self.assertTrue(self.upload())
        self.assertFalse(f.calls)
    def test_external_before_form(self):
        f=Item(self.p,'file','CV')
        with patch.object(a,'approved_destination',return_value=True),patch.object(a,'lock_job',return_value=True),patch.object(a,'locate',side_effect=RuntimeError('reached locate')):
            with self.assertRaisesRegex(RuntimeError,'reached locate'):a.external76(None,self.p,'123','Intern','Example')
        self.assertEqual(f.files,['resume.pdf'])
    def test_unverified_employer(self):
        f=Item(self.p,'file','CV')
        with patch.object(a,'approved_destination',return_value=False):
            self.assertEqual(a.external76(None,self.p,'123','Intern','Example')[0],'review_needed')
        self.assertFalse(f.calls)
    def test_busy_limit(self):
        f=Item(self.p,'file','Resume')
        with patch.object(a,'scan81',return_value=dict(items=[f.d],status='',busy=True)):
            self.assertIn('busy',self.upload())
        self.assertEqual(self.p.waits,20)
        self.assertFalse(f.calls)
    def test_unknown_native_chooser(self):
        b=Item(self.p,'picker','Select file',accept='image/png')
        self.assertTrue(self.upload())
        self.assertFalse(b.files)
    def test_delayed_error(self):
        f=Item(self.p,'file','Resume')
        self.upload()
        self.p.items.clear();self.p.message='Failed to parse resume'
        self.assertTrue(self.upload())
        self.assertEqual(f.calls,1)
    def test_unrelated_success(self):
        f=Item(self.p,'file','Résumé')
        self.p.message='Cover letter successfully uploaded'
        self.upload()
        self.assertEqual(f.calls,1)
    def test_retry_transient_banner(self):
        c=Item(self.p,'cookie','Accept all',cookie=True)
        c.click=Mock(side_effect=[a.Error('detached'),None])
        self.assertTrue(a.cookies81(self.p,self.seen))
        self.assertEqual(c.click.call_count,2)
    def test_timeout_does_not_skip_next_cookie(self):
        c=Item(self.p,'cookie','I agree',cookie=True)
        with patch.object(a,'qwen81',side_effect=[None,0]):
            a.cookies81(self.p,self.seen)
            a.cookies81(self.p,self.seen)
        self.assertEqual(c.calls,1)
    def test_stale_attachment_evidence(self):
        f=Item(self.p,'file','Resume')
        self.upload();f.files.clear();self.p.message=''
        self.assertTrue(self.upload())
        self.assertEqual(f.calls,1)
    def test_history_restart(self):
        import sqlite3
        path=a.base/'restart81.sqlite'
        with patch.object(a.args,'linkedin',True),patch.object(a.args,'retry_review',True):
            for status in ('in_progress','submission_unconfirmed','submitted','review_needed'):
                db=sqlite3.connect(path)
                db.execute("CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, dest TEXT UNIQUE, status TEXT)")
                db.execute("INSERT OR REPLACE INTO jobs VALUES ('8142','current',?)",(status,));db.commit();db.close()
                db=sqlite3.connect(path)
                with patch.object(a,'db',db):
                    self.assertFalse(a.lock_job('8142','different'))
                    self.assertEqual(a.lock_job('8142','current'),status=='review_needed')
                    self.assertFalse(a.lock_job('8142','current'))
                db.close()
    def test_autofill_then_hidden_input(self):
        b=Item(self.p,'autofill','Autofill with Resume')
        f=Item(self.p,'file','CV')
        self.p.wait_for_timeout=lambda n:None
        self.assertEqual(self.upload(),'again')
        self.assertEqual((b.calls,f.calls),(1,0))
        self.assertEqual(self.upload(),'again')
        self.assertEqual(f.calls,1)
    def test_different_file_after_success(self):
        f=Item(self.p,'file','Resume')
        self.upload();f.files[:]=['wrong_file.pdf']
        self.assertTrue(self.upload())
        self.assertEqual(f.calls,1)
