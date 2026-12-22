# -*- coding: utf-8 -*-
"""講座一覧（/vibe-coding）の各コースのカードの「実質」は、その講座の助成後の額であること。

2026-12-22 倉田の本番点検：GB のカードが「実質 ¥18,965」（GA の額）のまま、同じページの
助成金の表では GB は実質 ¥34,300 だった。カードが代表値 subsidy_net_typical を使い回していた。
⛔ カードは subsidy_of[コード]['net'] を使うこと（日本語・英語とも）。
"""
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
os.environ.setdefault('INQUIRY_LOG_DIR', tempfile.mkdtemp(prefix='jgaia-lpcard-test-'))
os.environ.setdefault('SECRET_KEY', 'test-secret')
os.environ.setdefault('INQUIRY_ADMIN_TOKEN', 'test-admin')


class LpCardSubsidyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import app as app_module
        cls.client = app_module.app.test_client()

    def _cards(self, path):
        body = self.client.get(path).get_data(as_text=True)
        out = {}
        parts = re.split(r'COURSE (G[A-E])</span>', body)
        for code, seg in zip(parts[1::2], parts[2::2]):
            m = re.search(r'price-subsidy">(.*?)</div>', seg, re.S)
            if m:
                out[code] = m.group(1)
        return out

    def test_each_card_shows_its_own_net(self):
        import booking
        for path in ('/vibe-coding', '/en/vibe-coding'):
            cards = self._cards(path)
            self.assertTrue({'GA', 'GB', 'GD', 'GE'} <= set(cards), (path, cards.keys()))
            for code, html in cards.items():
                s = booking.subsidy_for(code)
                if not s or not s.get('eligible'):
                    continue
                self.assertIn('{:,}'.format(s['net']), html, '%s %s' % (path, code))
            gb = booking.subsidy_for('GB')['net']
            ga = booking.subsidy_for('GA')['net']
            if gb != ga:
                self.assertNotIn('{:,}'.format(ga), cards['GB'], path)


if __name__ == '__main__':
    unittest.main()
