import unittest
from datetime import datetime, timezone, date
from crosscheck import evaluate, reconcile, primary_url, original_links, canonical
from publication import shortlist
from bs4 import BeautifulSoup

class CrosscheckTests(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,12,12,tzinfo=timezone.utc)
        self.secondary=dict(title="Freaky Flips",source="Γραφείο Διασύνδεσης ΔΠΘ",url="https://euraxess.duth.gr/portal/?q=node%2F175228",student_score=95,student_rule_version=3,audience_hint="undergraduate",greece_hint=True,mobility_hint=True,detail_status="ok",deadline_status="current_hint",deadline_hint="2026-12-13",deadline_candidates=["2026-12-13"],checked_at=self.now.isoformat())
        self.original="https://u-grow.gr/el/new-youth-exchange-8"
    def test_conflict(self):
        x=dict(self.secondary,**evaluate(self.secondary,[dict(url=self.original,status="read",dates=["2026-12-03"])]))
        self.assertEqual(x["crosscheck_status"],"conflict")
        self.assertEqual(shortlist([x],[],date(2026,12,12),self.now),[])
    def test_closed(self):
        self.assertEqual(evaluate(self.secondary,[dict(url=self.original,status="read",dates=[],closed=True)])["crosscheck_status"],"conflict")
    def test_unavailable_stays_unverified(self):
        x=dict(self.secondary,**evaluate(self.secondary,[dict(url=self.original,status="unavailable")]))
        self.assertEqual(shortlist([x],[],date(2026,12,12),self.now)[0]["crosscheck_status"],"unavailable")
    def test_agreement_not_approval(self):
        x=dict(self.secondary,**evaluate(self.secondary,[dict(url=self.original,status="read",dates=["2026-12-13"])]))
        row=shortlist([x],[],date(2026,12,12),self.now)[0]
        self.assertEqual(row["status"],"automatic_unverified")
        self.assertEqual(row["crosscheck_status"],"deadline_agrees")
    def test_primary_wins(self):
        primary=dict(self.secondary,source="U.Grow",url=self.original)
        result=shortlist([self.secondary,primary],[],date(2026,12,12),self.now)
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]["source"],"U.Grow")
    def test_linked_old_primary_blocks(self):
        secondary=dict(self.secondary,original_links=[self.original])
        primary=dict(self.secondary,source="U.Grow",url=self.original,deadline_hint="2026-12-03",deadline_candidates=["2026-12-03"],deadline_status="past")
        self.assertEqual(shortlist([secondary,primary],[],date(2026,12,12),self.now),[])
    def test_links_are_allowlisted(self):
        soup=BeautifulSoup('<main><a href="https://u-grow.gr/el/new-youth-exchange-8/">Call</a><a href="https://evil.example/thing">Bad</a><a href="https://u-grow.gr/">Home</a></main>',"html.parser")
        self.assertEqual(original_links(soup,"https://euraxess.duth.gr/"),[self.original+"/"])
        self.assertIsNone(primary_url("https://u-grow.gr:444/el/new-youth-exchange-8/"))
    def test_roles_do_not_merge(self):
        a=dict(self.secondary,source="European Youth Portal",title="Teacher",url="https://youth.europa.eu/solidarity/opportunity/123_en")
        b=dict(a,title="Project officer",url="https://youth.europa.eu/solidarity/opportunity/124_en")
        self.assertEqual(len(shortlist([a,b],[],date(2026,12,12),self.now)),2)
