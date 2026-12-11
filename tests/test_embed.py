import unittest
from bs4 import BeautifulSoup
from hub import embed_markup, ROOT


class EmbedTests(unittest.TestCase):
    def test_shared_frontend_and_data_targets(self):
        html = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        page = BeautifulSoup(embed_markup(html), "html.parser")
        self.assertIn("hub-embed", page.body["class"])
        for target in ("search", "category", "funding", "results", "status",
                       "discovery-status", "discovery-results"):
            self.assertIsNotNone(page.find(id=target))
        self.assertIsNotNone(page.find("script", src="app.js"))
        self.assertIsNotNone(page.find("link", href="style.css"))
        self.assertIsNone(page.footer.find("a"))
        self.assertIn("πιλοτικό", page.footer.get_text())

    def test_preserve_existing_body_class(self):
        page = BeautifulSoup(embed_markup('<html><body class="existing"><footer>Test</footer></body></html>'), "html.parser")
        self.assertEqual(page.body["class"], ["existing", "hub-embed"])


if __name__ == "__main__":
    unittest.main()
