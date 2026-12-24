# -*- coding: utf-8 -*-
"""掲載ページの「開催形式」が本番の既定（オンライン）と食い違わないこと。

2026-12-06 社長ご叱責の続き：講座の一覧ページに「会場＋オンライン」、FAQに
「会場受講とオンライン受講をお選びいただけます」、部門別編に「会場＋オンライン同時開催」、
キッズに「会場開催」と書いてあり、本番の既定（オンライン（同時双方向）・会場は諸経費別途
見積）と合っていなかった。受講者は会場に行くものと思い、会場費が別とも知らずに申し込む。
⛔ 開催形式の文言は booking.delivery_label() / DELIVERY_FORMS の1か所から作ること。
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
os.environ.setdefault('INQUIRY_LOG_DIR', tempfile.mkdtemp(prefix='jgaia-delivery-test-'))
os.environ.setdefault('SECRET_KEY', 'test-secret')
os.environ.setdefault('INQUIRY_ADMIN_TOKEN', 'test-admin')

PAGES = [
    '/vibe-coding', '/vibe-coding/kids',
    '/vibe-coding/course-ga', '/vibe-coding/course-gap', '/vibe-coding/course-gb',
    '/vibe-coding/course-gc', '/vibe-coding/course-gd', '/vibe-coding/course-ge',
    '/vibe-coding/manufacturing', '/vibe-coding/healthcare', '/vibe-coding/finance',
    '/vibe-coding/logistics', '/vibe-coding/construction',
    '/solo-ceo', '/solo-ceo/series', "/solo-ceo/series/secretary", "/solo-ceo/series/process", "/solo-ceo/series/research",
    "/solo-ceo/series/accounting", "/solo-ceo/series/sales", "/solo-ceo/landlord",
    '/solo-ceo/course-spa', '/solo-ceo/course-spb', '/solo-ceo/course-spc',
    '/llms.txt',
]
# 会場を既定に見せる書き方（いずれも12/6まで実際に掲載されていた）
BAD = ['会場＋オンライン</span>', '会場＋オンライン同時開催。', '会場受講とオンライン受講',
       '>会場開催<', '>会場・親子参加<', '>会場・ペア参加<', '会場 + オンライン同時配信',
       '会場（少人数制）']


class DeliveryWordingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import app as app_module
        cls.client = app_module.app.test_client()

    def test_pages_do_not_present_venue_as_default(self):
        for path in PAGES:
            r = self.client.get(path)
            self.assertEqual(r.status_code, 200, path)
            body = r.get_data(as_text=True)
            for bad in BAD:
                self.assertNotIn(bad, body, '%s に「%s」' % (path, bad))

    def test_series_format_comes_from_booking(self):
        import booking
        import solo_ceo
        self.assertEqual(solo_ceo.SERIES_FORMAT, booking.delivery_label())

    def test_overview_mentions_online_default(self):
        body = self.client.get('/vibe-coding').get_data(as_text=True)
        self.assertIn('オンライン（同時双方向）での開催が既定', body)


if __name__ == '__main__':
    unittest.main()
