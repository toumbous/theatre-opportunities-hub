import unittest
from student import assess, assess_hyp

class StudentTests(unittest.TestCase):
    def test_student_access(self):
        x=assess("International theatre workshop","Open to students. Greece is eligible. Travel costs are covered. In person.")
        self.assertEqual(x["student_score"],100)
        self.assertEqual(x["audience_hint"],"undergraduate")

    def test_oid_restriction(self):
        x=assess("Arts for youth","Students may apply. Greece. Travel grant. We seek organisations with a valid OID.")
        self.assertEqual(x["student_score"],0)
        self.assertEqual(x["audience_hint"],"organisation")

    def test_professional_not_student(self):
        x=assess("Residency","Professional artists only. Greece. Travel grant.")
        self.assertEqual(x["student_score"],0)

    def test_negative_funding(self):
        x=assess("Theatre workshop","Open to students. Greece. Travel costs are not covered. Accommodation is provided.")
        self.assertFalse(x["funding_signal"])

    def test_local_and_online(self):
        for title,body in [("Online-only theatre workshop","Open to students. Greece. Travel grant."),
                           ("Theatre workshop","Open to students. Location: Athens, Greece. Travel grant.")]:
            self.assertEqual(assess(title,body)["student_score"],0)

    def test_hyp_greek_fields(self):
        x=assess_hyp("ESC: Education", "Τύπος: EU Solidarity Corps Πού; Bergolo, Ιταλία Ποιοι; 1 άτομο, 18-30 ετών Πότε; 13/01/2027 Γλώσσα εργασίας: Αγγλικά Προθεσμία υποβολής αιτήσεων: 31/12/2026 Κάλυψη εξόδων ταξιδιού και διαμονή.")
        self.assertEqual(x["audience_hint"],"undergraduate")
        self.assertTrue(x["greece_hint"])
        self.assertEqual(x["country_hint"],"Bergolo, Ιταλία")

    def test_dance_management_and_education(self):
        x=assess("Dance and cultural management", "Open to students. Greece is eligible. Travel costs are covered. In person. Education.")
        self.assertTrue({"dance","management","education"}.issubset(x["topics"]))

if __name__=="__main__":
    unittest.main()
