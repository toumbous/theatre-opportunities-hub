import unittest
from datetime import date
from hub import active, identifier

class HubTests(unittest.TestCase):
    def item(self, **kw):
        return dict(title="Test", url="https://example.org/call", source="Test",
                    country="France", category="workshop", funding="unknown",
                    eligibility="Students", summary="Example only",
                    deadline="2027-01-01", verified_on="2026-12-01", **kw)

    def test_expired(self):
        self.assertEqual(active([self.item()], date(2027, 1, 2)), [])

    def test_dedup(self):
        x = self.item()
        y = dict(x, url=x["url"] + "?utm_source=test")
        self.assertEqual(len(active([x,y], date(2026,12,11))), 1)

    def test_bad_url(self):
        with self.assertRaises(ValueError):
            identifier("javascript:alert(1)")

    def test_missing_field(self):
        x = self.item()
        del x["eligibility"]
        with self.assertRaises(ValueError):
            active([x], date(2026,12,11))

if __name__ == "__main__":
    unittest.main()
