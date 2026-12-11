import unittest
from datetime import date
from intelligence import analyze, parse_date, review_html

class IntelligenceTests(unittest.TestCase):
    today = date(2026, 12, 11)

    def test_deadline_formats(self):
        for text in ("Application deadline: 15 January 2027",
                     "Apply by January 15, 2027",
                     "Deadline for applications: 15/01/2027"):
            self.assertEqual(analyze("Theatre workshop", text, self.today)["deadline_hint"], "2027-01-15")

    def test_no_unlabelled_date(self):
        self.assertIsNone(analyze("Workshop", "Event starts 15 January 2027", self.today)["deadline_hint"])

    def test_ambiguous(self):
        x = analyze("Workshop", "Deadline: 15 January 2027. Apply by 20 January 2027.", self.today)
        self.assertEqual(x["deadline_status"], "ambiguous")
        self.assertIsNone(x["deadline_hint"])

    def test_past(self):
        self.assertEqual(analyze("Workshop", "Deadline: 1 December 2026", self.today)["deadline_status"], "past")

    def test_rank(self):
        strong = analyze("International theatre workshop", "Students in Greece can apply. Travel grant available.", self.today)
        weak = analyze("Job vacancy", "Full time position", self.today)
        self.assertGreater(strong["score"], weak["score"])

    def test_funding_not_guaranteed(self):
        x = analyze("Workshop", "No funding is provided. Students may apply.", self.today)
        self.assertTrue(x["funding_hint"])
        self.assertNotIn("funding", x)

    def test_escape(self):
        html = review_html([{"url":"https://example.org","title":"<script>alert(1)</script>","source":"test"}], [])
        self.assertNotIn("<script>", html)

if __name__ == "__main__":
    unittest.main()
