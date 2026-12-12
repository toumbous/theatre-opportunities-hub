import unittest
from datetime import date
from student import assess_greek_youth
from intelligence import analyze

class GreekCollectors(unittest.TestCase):
    def test_explicit_abroad(self):
        x=assess_greek_youth("Youth exchange in Italy", "Young people from Greece aged 18-30. Where: Palermo, Italy. Travel costs are covered.", "U.Grow")
        self.assertEqual(x["audience_hint"],"undergraduate")
        self.assertTrue(x["greece_hint"])
    def test_local_rejected(self):
        x=assess_greek_youth("Youth exchange in Greece", "Young people from Greece aged 18-30. Where: Corfu, Greece. Travel costs are covered.", "U.Grow")
        self.assertEqual(x["student_score"],0)
    def test_closed_rejected(self):
        x=assess_greek_youth("Youth exchange in Italy", "Young people from Greece aged 18-30. Where: Palermo, Italy. Applications are closed.", "U.Grow")
        self.assertEqual(x["student_score"],0)
    def test_greek_deadline(self):
        self.assertEqual(analyze("Call","Αιτήσεις έως 31 Δεκεμβρίου 2026",date(2026,12,12))["deadline_hint"],"2026-12-31")
