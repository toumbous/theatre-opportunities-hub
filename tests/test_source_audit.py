import unittest
from student import assess_swipe, assess_duth
from hub import clean_url
from publication import shortlist
from datetime import datetime, date, timezone

class SourceAuditTests(unittest.TestCase):
    def swipe(self,countries="Greece, France",where="Rome, Italy",kind="ESC volunteering",age="Ages 18-30"):
        return f"Type {kind} Organised by Example Where {where} When 1 Jan 2027 Who can apply {age} Open to participants from {countries} Deadline Apply by 18 Dec 2026 Topics Education About this call Creative workshops for children. How to apply Read the call."
    def test_swipe(self):
        x=assess_swipe("Creative school",self.swipe())
        self.assertEqual(x["audience_hint"],"undergraduate")
        self.assertEqual(x["country_hint"],"Rome, Italy")
        self.assertFalse(x["funding_signal"])
    def test_swipe_no_greece(self):
        self.assertEqual(assess_swipe("Creative school",self.swipe(countries="Germany, Tunisia"))["student_score"],0)
    def test_swipe_no_local(self):
        self.assertEqual(assess_swipe("Creative school",self.swipe(where="Athens, Greece"))["student_score"],0)
    def test_swipe_no_training(self):
        self.assertEqual(assess_swipe("Creative school",self.swipe(kind="Training course"))["student_score"],0)
    def test_duth_republication(self):
        x=assess_duth("Ανταλλαγή Νέων στη Γερμανία","Το πρόγραμμα φέρνει μαζί νέους από Ελλάδα, Γερμανία. Οικονομικό Καθεστώς Προγράμματος Διά Βίου Μάθησης: Υποτροφία Γεωγραφική Περιοχή: Εξωτερικό")
        self.assertTrue(x["greece_hint"])
        self.assertTrue(x["mobility_hint"])
    def test_duth_local(self):
        x=assess_duth("Ανταλλαγή Νέων στη Θεσσαλονίκη","Νέους από Ελλάδα και Γαλλία. Γεωγραφική Περιοχή: Εσωτερικό")
        self.assertEqual(x["student_score"],0)
    def test_ministry_url(self):
        a=clean_url("https://www.minedu.gov.gr/?catid=53&id=70549%3A24-07-26-scholarship&view=article")
        self.assertIn("id=70549%3A24-07-26-scholarship",a)
        self.assertIn("view=article",a)
    def test_duth_publication(self):
        now=datetime(2026,12,12,12,tzinfo=timezone.utc)
        x=dict(title="Youth exchange",source="Γραφείο Διασύνδεσης ΔΠΘ",url="https://euraxess.duth.gr/portal/?q=node%2F175228",student_score=80,student_rule_version=3,audience_hint="undergraduate",greece_hint=True,mobility_hint=True,detail_status="ok",deadline_status="current_hint",deadline_hint="2026-12-13",deadline_candidates=["2026-12-13"],checked_at=now.isoformat())
        self.assertEqual(len(shortlist([x],[],date(2026,12,12),now)),1)
