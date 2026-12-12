import unittest
from datetime import date
from hub import identifier, clean_url
from intelligence import analyze
class HYPTests(unittest.TestCase):
    def test_distinct_id(self):
        a="https://hellenicyouthparticipation.com/opportunity.php?Opportunity_id="
        self.assertNotEqual(identifier(a+"123"),identifier(a+"124"))
        self.assertEqual(clean_url(a+"123&utm_source=x"),a+"123")
    def test_greek_deadline(self):
        self.assertEqual(analyze("ESC","Προθεσμία υποβολής αιτήσεων: 31/12/2026",date(2026,12,12))["deadline_hint"],"2026-12-31")
