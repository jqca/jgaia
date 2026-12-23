# -*- coding: utf-8 -*-
"""業種別：大家さん編（/solo-ceo/landlord・2026-12-24 社長ご指示）。

決まり：値段は部門別編1編と同じ（SERIES_PRICE）・まとめ価格には入れない・
希望日は 2027-01-07 より前を選ばせない・下書きの帯や「案です」を残さない・
「大宮」「実績」を書かない・英語版は作らない。
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
os.environ.setdefault('INQUIRY_LOG_DIR', tempfile.mkdtemp(prefix='jgaia-landlord-test-'))
os.environ.setdefault('SECRET_KEY', 'test-secret')
os.environ.setdefault('INQUIRY_ADMIN_TOKEN', 'test-admin')


class LandlordPageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import app as app_module
        cls.client = app_module.app.test_client()
        r = cls.client.get('/solo-ceo/landlord')
        cls.status = r.status_code
        cls.body = r.get_data(as_text=True)

    def test_page_ok(self):
        self.assertEqual(self.status, 200)
        self.assertIn('大家の仕事が回る', self.body)

    def test_price_same_as_series_and_not_in_bundle(self):
        import solo_ceo
        self.assertEqual(solo_ceo.LANDLORD_PRICE, solo_ceo.SERIES_PRICE)
        self.assertIn('¥{:,}'.format(solo_ceo.SERIES_PRICE), self.body)
        self.assertEqual(solo_ceo.SERIES_BUNDLE, {3: 198000, 4: 258000, 5: 318000})
        self.assertNotIn('landlord', [s['id'] for s in solo_ceo.SERIES])

    def test_timetable_is_360_minutes(self):
        import solo_ceo
        self.assertEqual(sum(r['min'] for r in solo_ceo.LANDLORD_DAY if r['title']), 360)

    def test_earliest_date_guard(self):
        self.assertIn('"2027-01-07"', self.body)
        self.assertIn('ldMinDate', self.body)

    def test_no_draft_wording(self):
        for bad in ('下書き（まだ公開していません）', '案です', '料金の案', '大宮', '実績'):
            self.assertNotIn(bad, self.body, bad)

    def test_two_apply_buttons_and_form(self):
        self.assertGreaterEqual(self.body.count('希望日を伝えて申し込む'), 2)
        self.assertIn("/api/solo-inquiry", self.body)
        self.assertIn('大家さん編 申込: ', self.body)

    def test_series_page_links_here(self):
        body = self.client.get('/solo-ceo/series').get_data(as_text=True)
        self.assertIn('href="/solo-ceo/landlord"', body)

    def test_no_english_version(self):
        self.assertEqual(self.client.get('/en/solo-ceo/landlord').status_code, 404)


if __name__ == '__main__':
    unittest.main()
