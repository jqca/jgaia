# -*- coding: utf-8 -*-
"""AI秘書講座（/solo-ceo/ai-secretary）の紹介ページと申込。

2026-12-09 社長ご指示「AI秘書だけを扱う講座を開発して。」で新設。
確かめること：
- ページが開き、受講料・定員・開催形式がサーバーの値（1か所）から出ている
- 申込は総論・部門別編と同じ /api/solo-inquiry に届き、保存される
- 総論ページ・メニュー・llms.txt から辿れる
- 対外ページに書いてはいけないもの（講師の氏名、内部の版番号、ソフト名、未定・先行申込）が無い
- 載せる画像がそろっている
"""
import json
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.environ.setdefault('INQUIRY_LOG_DIR', tempfile.mkdtemp(prefix='jgaia-secretary-test-'))
os.environ.setdefault('SECRET_KEY', 'test-secret')
os.environ.setdefault('INQUIRY_ADMIN_TOKEN', 'test-admin')

PATH = '/solo-ceo/ai-secretary'


class AiSecretaryPageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import app as app_module
        cls.app = app_module.app
        cls.client = app_module.app.test_client()
        cls.body = cls.client.get(PATH).get_data(as_text=True)

    def test_page_opens(self):
        self.assertEqual(self.client.get(PATH).status_code, 200)
        self.assertIn('AI秘書講座', self.body)

    def test_price_capacity_format_come_from_one_place(self):
        import booking
        import solo_ceo
        self.assertEqual(solo_ceo.SECRETARY_PRICE, 49800)
        # 総論の入門1日・部門別編1編と同じ「6時間」の値段にそろえてある
        self.assertEqual(solo_ceo.SECRETARY_PRICE, solo_ceo.SERIES_PRICE)
        self.assertEqual(solo_ceo.SECRETARY_FORMAT, booking.delivery_label())
        self.assertIn('¥{:,}'.format(solo_ceo.SECRETARY_PRICE), self.body)
        self.assertIn('定員{}名'.format(solo_ceo.SECRETARY_CAPACITY), self.body)
        self.assertIn(booking.delivery_label(), self.body)
        self.assertIn('var AS_PRICE = {};'.format(solo_ceo.SECRETARY_PRICE), self.body)
        # 単位は手打ちしない（部門別編と同じ決まり）
        self.assertIn(booking.PRICE_UNIT + booking.PRICE_SUFFIX, self.body)

    def test_both_plans_and_whole_day_are_shown(self):
        import solo_ceo
        for p in solo_ceo.SECRETARY_PLANS:
            self.assertIn(p['label'], self.body)
        for s in solo_ceo.SECRETARY_DAY:
            self.assertIn(s['title'], self.body)
        self.assertGreaterEqual(len(solo_ceo.SECRETARY_HOOKS), 3)  # 仕掛けは3つ以上

    def test_form_posts_to_shared_inquiry_api_and_asks_dates(self):
        self.assertIn("fetch('/api/solo-inquiry'", self.body)
        for i in ('fi-d1', 'fi-d2', 'fi-d3'):
            self.assertIn('id="%s"' % i, self.body)
        self.assertIn("'AI秘書講座 申込: '", self.body)

    def test_inquiry_is_saved(self):
        import time
        import antispam
        from inquiry_store import read_inquiries
        antispam._RECENT.clear()
        before = len(read_inquiries())
        payload = {
            'name': '試験 太郎', 'email': 'secretary-test@example.com',
            'course': 'AI秘書講座 申込: 1日版（個人で受講）', 'company': '',
            'message': '【希望日】第1 2027-01-20\n【人数】1名\n【受講方法】オンライン\n'
                       '【お見積りの目安】AI秘書講座（1日版）× 1名 = ¥49,800（税込）',
            antispam.HONEYPOT_FIELD: '',
            'ts': antispam.issue_token(now=time.time() - 6),
        }
        r = self.client.post('/api/solo-inquiry', data=json.dumps(payload),
                             content_type='application/json',
                             headers={'User-Agent': 'Mozilla/5.0 (Macintosh) Test'})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.get_json().get('ok'))
        self.assertNotEqual(r.get_json().get('mail_sent'), 'deferred', 'スパムとして落とされた')
        rows = read_inquiries()
        self.assertEqual(len(rows), before + 1)
        self.assertTrue(any(row.get('course', '').startswith('AI秘書講座') for row in rows))

    def test_reachable_from_overview_menu_and_llms(self):
        top = self.client.get('/solo-ceo').get_data(as_text=True)
        self.assertIn('href="/solo-ceo/ai-secretary"', top)
        self.assertIn('href="/solo-ceo/ai-secretary"', self.client.get('/').get_data(as_text=True))
        self.assertIn('/solo-ceo/ai-secretary', self.client.get('/llms.txt').get_data(as_text=True))

    def test_no_forbidden_words_on_public_page(self):
        text = re.sub(r'<script.*?</script>', '', self.body, flags=re.S)
        # 講師の氏名・経歴は了承なしに出さない／内部の版番号を書かない／未定で逃げない
        for bad in ['高野', '秀隆', 'v0', 'v1', '未定', '先行申込', '先行登録',
                    'SoloOS', 'ChatGPT', 'Claude', 'Gemini', 'Discord', 'LINE', 'Teams',
                    '長大', '倉田', '秋山']:
            self.assertNotIn(bad, text, 'ページに「%s」' % bad)

    def test_images_exist(self):
        for name in ('hero', 'voice', 'desk', 'class'):
            src = '/static/img/ai-secretary/%s.jpg' % name
            self.assertIn(src, self.body)
            self.assertTrue(os.path.exists(os.path.join(ROOT, src.lstrip('/'))), src)
        self.assertIn('イメージ画像です', self.body)


if __name__ == '__main__':
    unittest.main()
