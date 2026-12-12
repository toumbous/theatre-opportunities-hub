import unittest
from datetime import date, datetime, timezone
from student import assess_agora, assess_eurodesk
from publication import shortlist

class CollectorTests(unittest.TestCase):
    def test_civis_bachelor(self):
        x=assess_agora("Digital storytelling","Open to Bachelor's and Master's students at CIVIS member universities. Physical mobility in Rome. Travel grant.")
        self.assertEqual(x["audience_hint"],"undergraduate")
        self.assertTrue(x["greece_hint"])

    def test_civis_master_only(self):
        x=assess_agora("Digital media","Master students only at CIVIS universities. Physical mobility in Rome. Travel grant.")
        self.assertNotEqual(x["audience_hint"],"undergraduate")

    def test_eurodesk_eu_resident(self):
        x=assess_eurodesk("Youth exchange","Young people aged 18-25, residents of the EU, travel abroad. Travel costs are covered.")
        self.assertEqual(x["audience_hint"],"undergraduate")

    def test_eurodesk_real_path(self):
        now=datetime(2026,12,12,12,tzinfo=timezone.utc)
        row=dict(source="Eurodesk",title="Youth exchange in France",url="https://programmes.eurodesk.eu/en/programme/20843/eu",
                 detail_status="ok",deadline_status="current_hint",deadline_hint="2027-01-15",deadline_candidates=["2027-01-15"],
                 student_score=80,student_rule_version=3,audience_hint="undergraduate",greece_hint=True,mobility_hint=True,
                 checked_at=now.isoformat())
        self.assertEqual(len(shortlist([row],[],date(2026,12,12),now)),1)
        row["url"]="https://programmes.eurodesk.eu/en/programme/not-a-programme/eu"
        self.assertEqual(shortlist([row],[],date(2026,12,12),now),[])

if __name__=="__main__":
    unittest.main()
