import unittest
from unittest.mock import Mock,patch
from test_portal import a

class Surname(unittest.TestCase):
    def fill(self,key,**kw):
        p=Mock(url='https://careers.example.org/')
        f=dict(id='surname',key=key,legend='',type='text',required=True,value='',row='',options=[],readonly=False)
        f.update(kw)
        s=dict(rows={},fields=[f],actions=[],errors=[])
        p.evaluate.return_value=s
        with patch.dict(a.profile,last_name='Applicant'),patch.object(a,'setfield',return_value=True) as put:
            a.reconcile(p,p,p,s)
            return put.call_args.args[-1] if put.called else None
    def test_family_name(self):
        self.assertEqual(self.fill('family name'),'Applicant')
    def test_variants(self):
        for k in ['last name','family name','legal family name','your family name','surname','lastname']:
            with self.subTest(k=k):self.assertEqual(self.fill(k),'Applicant')
    def test_sensitive(self):
        for k in ['family member name','does a family member work here','family name of relative','family status','relative','family name at birth']:
            self.assertTrue(a.protect(k))
            self.assertIsNone(self.fill(k))
    def test_relative_section(self):
        self.assertIsNone(self.fill('family name',legend='emergency contact'))
    def test_leave_existing_and_optional(self):
        for kw in [dict(required=False),dict(value='Existing'),dict(readonly=True)]:
            self.assertIsNone(self.fill('family name',**kw))
    def test_stale_learning(self):
        with patch.dict(a.learned['links'],{'family name':'first_name'}),patch.dict(a.profile,first_name='Wrong'):
            self.assertEqual(self.fill('family name'),'Applicant')
    def test_non_name_controls(self):
        for kind in ('checkbox','radio','textarea','select-one'):
            with self.subTest(kind=kind):self.assertIsNone(self.fill('family name',type=kind))
