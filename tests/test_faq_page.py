"""よくあるご質問のまとめページ（/faq）。2026-12-24 社長「はい」（相談962cdb8b7e6e）。"""
import json
import os
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class FaqPageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("SECRET_KEY", "test")
        from app import app
        cls.c = app.test_client()

    def test_page_lists_all_questions(self):
        data = json.load(open(os.path.join(HERE, "faq_data", "faq_jgaia.json"), encoding="utf-8"))
        r = self.c.get("/faq")
        self.assertEqual(r.status_code, 200)
        body = r.get_data(as_text=True)
        n = 0
        for s in data["sections"]:
            for it in s["items"]:
                n += 1
                self.assertIn(it["q"].replace("&", "&amp;"), body)
        self.assertEqual(n, 19)
        self.assertIn('"@type": "FAQPage"', body)

    def test_links_from_menu_and_contact(self):
        self.assertIn('href="/faq"', self.c.get("/").get_data(as_text=True))
        contact = self.c.get("/contact").get_data(as_text=True)
        self.assertLess(contact.index('href="/faq"', contact.index("page-hero")), contact.index('class="contact-form"'))

    def test_no_english_copy(self):
        self.assertEqual(self.c.get("/en/faq").status_code, 404)


if __name__ == "__main__":
    unittest.main()
