import unittest
from datetime import date, datetime, timezone, timedelta
from publication import shortlist

class PublicationTests(unittest.TestCase):
    now = datetime(2026,12,11,12,tzinfo=timezone.utc)
    today = date(2026,12,11)

    def candidate(self, **kw):
        x = dict(title="International arts workshop", source="SALTO Youth",
                 url="https://www.salto-youth.net/tools/european-training-calendar/training/test.123/",
                 detail_status="ok", deadline_status="current_hint", score=80,
                 student_score=80, student_rule_version=3, audience_hint="undergraduate",
                 greece_hint=True, mobility_hint=True, funding_signal=True, subject_score=20,
                 deadline_hint="2027-01-15", deadline_candidates=["2027-01-15"],
                 checked_at=self.now.isoformat(), signals=["students","greece","mobility","arts"],
                 eligibility_hint=["Students may apply"], funding_hint=["Travel grant"])
        x.update(kw)
        return x

    def run_gate(self, x, approved=None):
        return shortlist([x], approved or [], self.today, self.now)

    def test_unverified_only(self):
        row = self.run_gate(self.candidate())[0]
        self.assertEqual(row["status"], "automatic_unverified")
        self.assertNotIn("funding", row)
        self.assertNotIn("eligibility_hint", row)

    def test_reject_expired_or_ambiguous(self):
        for x in (self.candidate(deadline_hint="2026-12-10"),
                  self.candidate(deadline_status="ambiguous"),
                  self.candidate(deadline_candidates=["2027-01-15","2027-01-20"])):
            self.assertEqual(self.run_gate(x), [])

    def test_reject_stale_or_future(self):
        for t in (self.now-timedelta(days=3), self.now+timedelta(days=1)):
            self.assertEqual(self.run_gate(self.candidate(checked_at=t.isoformat())), [])

    def test_reject_untrusted_or_missing_evidence(self):
        for x in (self.candidate(url="https://example.org/call"),
                  self.candidate(source="IFTR"),
                  self.candidate(greece_hint=False),
                  self.candidate(audience_hint="organisation"),
                  self.candidate(detail_status="error")):
            self.assertEqual(self.run_gate(x), [])

    def test_general_mobility_allowed(self):
        self.assertEqual(len(self.run_gate(self.candidate(subject_score=0, topics=["mobility"], student_score=60))),1)

    def test_no_duplicate_approved(self):
        x = self.candidate()
        self.assertEqual(self.run_gate(x,[{"url":x["url"]}]), [])

if __name__ == "__main__":
    unittest.main()
