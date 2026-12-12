import unittest, tempfile, json
from datetime import datetime, timezone, timedelta
from pathlib import Path
from resilience import merge_reviews
from hub import clean_url
from intelligence import analyze
from datetime import date

class ResilienceTests(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,12,12,tzinfo=timezone.utc)
        self.row=dict(url="https://example.org/call",detail_status="ok",deadline_status="current_hint",checked_at=self.now.isoformat())
    def merge(self,current,old):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"1";p.mkdir();(p/"candidates.json").write_text(json.dumps([old]))
            return merge_reviews(current,tmp,self.now)
    def test_retains_unchecked(self):
        self.assertTrue(self.merge([],self.row)[0]["carried_forward"])
    def test_does_not_override_fresh_closed(self):
        fresh=dict(self.row,deadline_status="past")
        self.assertEqual(self.merge([fresh],self.row),[fresh])
    def test_old_expired(self):
        self.assertEqual(self.merge([],dict(self.row,checked_at=(self.now-timedelta(days=3)).isoformat())),[])
    def test_no_access_denial_carry(self):
        fresh=dict(self.row,detail_status="error",detail_error="Detail HTTP 403")
        self.assertEqual(self.merge([fresh],self.row),[fresh])
    def test_duth_node(self):
        self.assertNotEqual(clean_url("https://euraxess.duth.gr/portal/?q=node%2F123"),clean_url("https://euraxess.duth.gr/portal/?q=node%2F124"))
    def test_deadline_greek_portal(self):
        self.assertEqual(analyze("Call","Καταληκτική Ημερομηνία: Παρασκευή, Δεκέμβριος 4, 2026",date(2026,12,1))["deadline_hint"],"2026-12-04")
