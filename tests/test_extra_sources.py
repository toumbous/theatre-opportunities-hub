import unittest
from datetime import date
from student import assess_esc, assess_civis
from intelligence import analyze
class ExtraSources(unittest.TestCase):
    def test_esc_country(self):
        text="Activity location: Poznan, Poland Activity type Individual volunteering Looking for participants from France, Greece, Italy Activity topics Culture Deadline: 30 January 2027"
        self.assertEqual(assess_esc("Culture project",text)["audience_hint"],"undergraduate")
        self.assertFalse(assess_esc("Culture project",text.replace("France, Greece, Italy","France, Italy"))["greece_hint"])
    def test_civis(self):
        text="Φοιτητές του ΕΚΠΑ, φυσική κινητικότητα στο εξωτερικό. Οικονομική υποστήριξη. Προθεσμία υποβολής: έως 31 Ιανουαρίου 2027."
        self.assertEqual(assess_civis("CIVIS BIPs",text)["audience_hint"],"undergraduate")
        self.assertEqual(analyze("CIVIS",text,date(2026,12,12))["deadline_hint"],"2027-01-31")
        self.assertNotEqual(assess_civis("CIVIS BIPs αποτελέσματα",text)["audience_hint"],"undergraduate")
