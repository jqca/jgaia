"""協会情報の役員欄とメンバー紹介（2026-12-20 社長「直ちに寺園君を外す」）。

役員は 代表理事 高野 秀隆／事務局長 末永 陽士。⛔ 寺園 諒雅を役員・メンバーに戻さない。
（特定商取引法の表記にある「株式会社ZebraQuantum 代表取締役 寺園 諒雅」は販売事業者の
法定表示で、協会の役員欄とは別。ここでは扱わない）
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app  # noqa: E402


class OfficersTest(unittest.TestCase):
    def setUp(self):
        self.c = app.test_client()

    def _get(self, path):
        r = self.c.get(path, follow_redirects=True)
        self.assertEqual(r.status_code, 200, path)
        return r.get_data(as_text=True)

    def test_company_info_ja(self):
        t = self._get('/company-info')
        self.assertIn('代表理事：高野 秀隆<br>事務局長：末永 陽士', t)
        self.assertNotIn('寺園', t)

    def test_company_info_en(self):
        t = self._get('/en/company-info')
        self.assertIn('Representative Director: Hidetaka Takano<br>Secretary General: Yoshi Suenaga', t)
        self.assertNotIn('Terazono', t)

    def test_team_members(self):
        self.assertNotIn('寺園', self._get('/team-members'))
        self.assertNotIn('Terazono', self._get('/en/team-members'))


if __name__ == '__main__':
    unittest.main()
