# -*- coding: utf-8 -*-
"""YouTube 各回の無料配布物（/yt/<key>）の回帰テスト。

固定しているのは事故の型:
  ① 受け取った人が台帳（inquiry_store）に残らない＝名簿が増えない
  ② メールなしで配布物が出る／メール欄の確認が無い
  ③ ボット（署名なしの直POST）が台帳に入る
  ④ 存在しない key・規則外の key（../ など）で中身が出る
  ⑤ 規則外のJSON（題が30字超・表の列数ずれ）が載る
"""
import json
import os
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

_TMP = tempfile.mkdtemp(prefix='jgaia-ytgift-test-')
os.environ['INQUIRY_LOG_DIR'] = _TMP
os.environ['SECRET_KEY'] = 'test-secret'
for _k in ('RESEND_API_KEY', 'HCAPTCHA_SECRET', 'HCAPTCHA_SITEKEY'):
    os.environ.pop(_k, None)

import antispam   # noqa: E402
import yt_gift    # noqa: E402
from app import app  # noqa: E402


def _rows():
    p = os.path.join(_TMP, 'inquiries.jsonl')
    if not os.path.exists(p):
        return []
    return [json.loads(x) for x in open(p, encoding='utf-8') if x.strip()]


class YtGiftTest(unittest.TestCase):
    def setUp(self):
        os.environ['INQUIRY_LOG_DIR'] = _TMP
        p = os.path.join(_TMP, 'inquiries.jsonl')
        if os.path.exists(p):
            os.remove(p)
        antispam._RECENT.clear()
        self.c = app.test_client()

    def _ts(self):
        return antispam.issue_token(now=time.time() - 30)

    def test_get_shows_form_not_content(self):
        r = self.c.get('/yt/test_gift')
        html = r.get_data(as_text=True)
        self.assertEqual(r.status_code, 200)
        self.assertIn('仕事の棚卸し表', html)
        self.assertIn('name="email"', html)
        self.assertNotIn('任せられそうかを見分けるチェック', html)

    def test_post_saves_and_shows_content(self):
        r = self.c.post('/yt/test_gift', data={
            'email': 'someone@example.co.jp', 'name': '山田', 'ts': self._ts(),
            antispam.HONEYPOT_FIELD: ''})
        html = r.get_data(as_text=True)
        self.assertEqual(r.status_code, 200)
        self.assertIn('任せられそうかを見分けるチェック', html)
        self.assertIn('<table class="gift-table">', html)
        rows = _rows()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['kind'], 'yt_gift')
        self.assertEqual(rows[0]['email'], 'someone@example.co.jp')
        self.assertEqual(rows[0]['gift_key'], 'test_gift')
        self.assertEqual(rows[0]['from'], 'yt_gift')

    def test_bad_email_is_rejected(self):
        r = self.c.post('/yt/test_gift', data={'email': 'abc', 'ts': self._ts()})
        self.assertEqual(r.status_code, 400)
        self.assertNotIn('任せられそうかを見分けるチェック', r.get_data(as_text=True))
        self.assertEqual(_rows(), [])

    def test_bot_not_saved(self):
        r = self.c.post('/yt/test_gift', data={'email': 'bot@example.com'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(_rows(), [])

    def test_unknown_or_bad_key_404(self):
        for k in ('nope_none', 'Test_Gift', '..%2Fapp'):
            self.assertEqual(self.c.get('/yt/' + k).status_code, 404, k)

    def test_all_committed_gifts_valid(self):
        names = [n for n in os.listdir(yt_gift.GIFT_DIR) if n.endswith('.json')]
        self.assertTrue(names)
        for n in names:
            d = json.load(open(os.path.join(yt_gift.GIFT_DIR, n), encoding='utf-8'))
            self.assertEqual(yt_gift.validate(d, n[:-5]), [], n)

    def test_validate_catches_bad_shapes(self):
        ok = {'key': 'a1', 'title': 't', 'lead': 'l',
              'sections': [{'heading': 'h', 'items': ['x']}]}
        self.assertEqual(yt_gift.validate(ok), [])
        long_title = dict(ok, title='あ' * 31)
        self.assertTrue(yt_gift.validate(long_title))
        bad_table = dict(ok, sections=[{'heading': 'h', 'table': {
            'columns': ['a', 'b'], 'rows': [['1']]}}])
        self.assertTrue(yt_gift.validate(bad_table))
        both = dict(ok, sections=[{'heading': 'h', 'items': ['x'],
                                   'table': {'columns': ['a'], 'rows': []}}])
        self.assertTrue(yt_gift.validate(both))
        self.assertTrue(yt_gift.validate(dict(ok, key='../x')))


if __name__ == '__main__':
    unittest.main()
