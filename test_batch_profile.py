import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from batch_profile import levels, resume_path
from test_portal import a


class Batch(unittest.TestCase):
    @patch.dict(os.environ, {"APPLY_RESUME": ""})
    def test_desktop(self):
        with tempfile.TemporaryDirectory() as d:
            desktop = Path(d)
            person = dict(first_name="Example", last_name="Applicant")
            self.assertEqual(resume_path(person, "fallback", desktop), "fallback")
            cv = desktop / "Example  Applicant - Finance Résumé.PDF"
            cv.touch()
            self.assertEqual(resume_path(person, None, desktop), cv)
            (desktop / "example applicant finance resume.pdf").touch()
            with self.assertRaises(SystemExit):
                resume_path(person, None, desktop)

    def test_levels(self):
        records = [dict(language="Spanish", native=False)]
        result = levels(records, "Spanish=Intermediate,Italian=Fluent")
        self.assertEqual(result[0]["reading"], "Intermediate")
        self.assertFalse(result[0]["native"])
        self.assertNotIn("native", result[1])
        self.assertNotIn("reading", records[0])
        with self.assertRaises(SystemExit):
            levels([], "Italian=unknown")

    def test_uncertain_registration(self):
        p=Mock()
        p.locator.return_value.count.return_value=2
        p.locator.return_value.inner_text.return_value='Create Account'
        with patch.object(a,'registration_actions',return_value={'create-v2'}):
            self.assertEqual(a.account_action(p,'site',set()),'manual')
            p.locator.return_value.inner_text.return_value='Account already exists'
            self.assertEqual(a.account_action(p,'site',set()),'login')

    def test_extra_blank_row_only(self):
        snap=dict(rows={'x':dict(kind='work',blank=False),'y':dict(kind='work',blank=True)},
                  fields=[dict(row='x',key='company',value='Example'),dict(row='y',key='company',value='')],
                  actions=[dict(id='d',text='Delete',enabled=True,final=False,removable=True,row='y')])
        root=Mock()
        button=root.locator.return_value
        with patch.object(a,'bank',side_effect=lambda k:[dict(company='Example')] if k=='work' else []):
            snap['rows']['y']['blank']=False
            self.assertIsNone(a.resize_records(root,snap,set()))
            button.click.assert_not_called()
            snap['rows']['y']['blank']=True
            root.evaluate.side_effect=[snap,dict(rows={'x':snap['rows']['x']})]
            self.assertEqual(a.resize_records(root,snap,set()),'rescan')
            button.click.assert_called_once()

    def test_add_once(self):
        root=Mock()
        snap=dict(rows={},fields=[],actions=[dict(id='a',text='Add Language',enabled=True,
                  final=False,removable=True,row='')])
        root.evaluate.return_value=snap
        seen=set()
        with patch.object(a,'bank',side_effect=lambda k:[dict(language='Spanish')] if k=='language' else []):
            for _ in range(2):
                self.assertEqual(a.resize_records(root,snap,seen),'review')
            root.locator.return_value.click.assert_called_once()
