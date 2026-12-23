"""サービス紹介PDFの入口（2026-12-24 社長のご指示・社内ルール608番）。

⛔ ここが落ちたら、サービスのページから資料がダウンロードできない＝公開を『済』にできない状態。
"""
import os
import unittest

import service_pdfs
from app import app


class サービス紹介PDF(unittest.TestCase):
    def setUp(self):
        self.c = app.test_client()

    def test_全サービスのPDFが置いてある(self):
        for path, (pid, _name) in service_pdfs.PAGES.items():
            self.assertTrue(service_pdfs.exists(pid), "%s のPDF %s.pdf がありません" % (path, pid))

    def test_各ページにボタンが出て押せばPDFが開く(self):
        for path, (pid, _name) in service_pdfs.PAGES.items():
            r = self.c.get(path)
            self.assertEqual(r.status_code, 200, path)
            html = r.get_data(as_text=True)
            self.assertIn('class="svc-pdf"', html, path)
            href = "/static/downloads/%s.pdf" % pid
            self.assertIn(href, html, path)
            f = self.c.get(href)
            self.assertEqual(f.status_code, 200, href)
            self.assertEqual(f.mimetype, "application/pdf", href)
            f.close()

    def test_ボタンは1つだけ(self):
        html = self.c.get("/ai-staff").get_data(as_text=True)
        self.assertEqual(html.count('class="svc-pdf"'), 1)

    def test_トップに一覧が出る(self):
        html = self.c.get("/").get_data(as_text=True)
        self.assertIn('id="downloads"', html)
        for _path, (pid, _name) in service_pdfs.PAGES.items():
            self.assertIn("%s.pdf" % pid, html)

    def test_入力を求めない(self):
        # 押したらすぐPDF＝フォームや登録のページを挟まない
        html = service_pdfs.button("jgaia-ai-staff")
        self.assertNotIn("<form", html)
        self.assertIn('href="/static/downloads/jgaia-ai-staff.pdf"', html)

    def test_PDFの無いページにはボタンを出さない(self):
        body = "<h1>x</h1>"
        old = service_pdfs.PAGES.get("/zz")
        service_pdfs.PAGES["/zz"] = ("no-such-file", "x")
        try:
            self.assertEqual(service_pdfs.inject("/zz", body), body)
        finally:
            service_pdfs.PAGES.pop("/zz")

    def test_PDFは1枚で重すぎない(self):
        for name in os.listdir(service_pdfs.DIR):
            size = os.path.getsize(os.path.join(service_pdfs.DIR, name))
            self.assertLess(size, 2 * 1024 * 1024, name)


if __name__ == "__main__":
    unittest.main()
