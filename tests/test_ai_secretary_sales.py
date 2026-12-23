# -*- coding: utf-8 -*-
"""AI秘書講座 部門別編 営業編（/solo-ceo/ai-secretary/sales）の紹介ページと申込。

2026-12-11 社長ご判断「両方いっぺんに」で、AI秘書講座の続きとして新設。
確かめること（tests/test_ai_secretary.py と同じ観点）：
- ページが開き、受講料・定員・開催形式・3講座まとめての値段がサーバーの値（1か所）から出ている
- 申込は総論・部門別編・AI秘書講座と同じ /api/solo-inquiry に届き、保存される
- AI秘書講座のページ「続けて受ける講座」・メニュー・llms.txt から辿れる
- FAQで部門別編との違いを書いている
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
os.environ.setdefault('INQUIRY_LOG_DIR', tempfile.mkdtemp(prefix='jgaia-secretary-sales-test-'))
os.environ.setdefault('SECRET_KEY', 'test-secret')
os.environ.setdefault('INQUIRY_ADMIN_TOKEN', 'test-admin')

KEY = 'sales'
PATH = "/solo-ceo/series/" + KEY


class AiSecretarySalesPageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import app as app_module
        import solo_ceo
        cls.app = app_module.app
        cls.client = app_module.app.test_client()
        cls.body = cls.client.get(PATH).get_data(as_text=True)
        cls.c = solo_ceo.SECRETARY_SEQUELS[KEY]

    def test_page_opens(self):
        self.assertEqual(self.client.get(PATH).status_code, 200)
        self.assertIn(self.c['name'], self.body)
        self.assertEqual(self.c['name'], '部門別編 営業編')

    def test_unknown_sequel_is_404(self):
        self.assertEqual(self.client.get('/solo-ceo/series/no-such-course').status_code, 404)

    def test_price_capacity_format_come_from_one_place(self):
        import booking
        import solo_ceo
        # 受講料・定員・形式は AI秘書講座と同じ値を使う（別に持たない）
        self.assertEqual(solo_ceo.SECRETARY_PRICE, 79800)
        self.assertEqual(solo_ceo.SECRETARY_FORMAT, booking.delivery_label())
        self.assertIn('¥{:,}'.format(solo_ceo.SECRETARY_PRICE), self.body)
        self.assertIn('定員{}名'.format(solo_ceo.SECRETARY_CAPACITY), self.body)
        self.assertIn(booking.delivery_label(), self.body)
        self.assertIn('var AS_PRICE = {};'.format(solo_ceo.SECRETARY_PRICE), self.body)
        # 3講座まとめて＝部門別編の「3編まとめて」と同じ値（手打ちしない）
        self.assertEqual(solo_ceo.SECRETARY_SET_PRICE, solo_ceo.SERIES_BUNDLE[5])
        self.assertEqual(solo_ceo.SECRETARY_SET_PRICE, 318000)  # 5編すべて
        self.assertIn('¥{:,}'.format(solo_ceo.SECRETARY_SET_PRICE), self.body)
        self.assertIn('var AS_SET_PRICE = {};'.format(solo_ceo.SECRETARY_SET_PRICE), self.body)
        # 単位は手打ちしない（部門別編と同じ決まり）
        self.assertIn(booking.PRICE_UNIT + booking.PRICE_SUFFIX, self.body)

    def test_both_plans_and_whole_day_are_shown(self):
        import solo_ceo
        for p in solo_ceo.SECRETARY_PLANS:
            self.assertIn(p['label'], self.body)
        for s in self.c['day']:
            self.assertIn(s['title'], self.body)
            self.assertTrue(s['work'], s['title'])  # 場面ごとに手を動かす演習がある
        self.assertGreaterEqual(len(self.c['hooks']), 3)  # 仕掛けは3つ以上
        self.assertTrue(any(s['title'] == '事故の再現劇' for s in self.c['day']))
        for q, _a in self.c['faq']:
            self.assertIn(q, self.body)

    def test_required_scenes(self):
        text = json.dumps(self.c, ensure_ascii=False)
        for w in ['見込み客として登録しますか', '見込み → 接触中 → 提案中 → 合意 → 実施中 → 請求・入金 → フォロー', '「検討する」', '様子を見る', 'お礼', '議事メモ', '道のり', '逆算', '提案書', 'フォロー', '了承なし', '最新の返事', '敬称', 'もう決めたことを聞き直す', '送信済み']:
            self.assertIn(w, text, '場面「%s」が無い' % w)

    def test_faq_separates_from_series(self):
        # 部門別編（その部門をAIでどう回すか）と、こちら（手順をこなす自分の秘書を作る）の違いを書く
        qa = [q + a for q, a in self.c['faq']]
        self.assertFalse(any("バックオフィス編" in t for t in qa))  # 2026-12-11 部門別編の1編になった
        self.assertIn('href="/solo-ceo/series"', self.body)

    def test_form_posts_to_shared_inquiry_api_and_asks_dates(self):
        self.assertIn("fetch('/api/solo-inquiry'", self.body)
        for i in ('fi-d1', 'fi-d2', 'fi-d3'):
            self.assertIn('id="%s"' % i, self.body)
        self.assertIn("AS_NAME + ' 申込'", self.body)
        self.assertIn('name="scope" value="set"', self.body)

    def test_inquiry_is_saved(self):
        import time
        import antispam
        from inquiry_store import read_inquiries
        antispam._RECENT.clear()
        before = len(read_inquiries())
        payload = {
            'name': '試験 太郎', 'email': 'secretary-sales-test@example.com',
            'course': '部門別編 営業編 申込: 1日版（個人）', 'company': '', 'applicant_type': 'individual',
            'message': '【希望日】第1 2027-01-20\n【範囲】部門別編 営業編のみ\n【人数】1名\n【受講方法】オンライン\n'
                       '【お見積りの目安】部門別編 営業編（1日版）× 1名 = ¥79,800（税込）',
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
        self.assertTrue(any(row.get('course', '').startswith('部門別編 営業編') for row in rows))

    def test_reachable_from_secretary_page_menu_and_llms(self):
        sec = self.client.get("/solo-ceo/series/secretary").get_data(as_text=True)
        self.assertIn("部門別編のほかの編", sec)
        self.assertIn('href="%s"' % PATH, sec)
        self.assertIn('href="%s"' % PATH, self.client.get('/').get_data(as_text=True))
        self.assertIn(PATH, self.client.get('/llms.txt').get_data(as_text=True))
        self.assertIn('href="/solo-ceo/series/secretary"', self.body)

    def test_no_forbidden_words_on_public_page(self):
        text = re.sub(r'<script.*?</script>', '', self.body, flags=re.S)
        # 講師の氏名・経歴は了承なしに出さない／内部の版番号を書かない／未定で逃げない／ソフト名を書かない
        for bad in ['高野', '秀隆', 'v0', 'v1', '未定', '先行申込', '先行登録', '準備中',
                    'SoloOS', 'ChatGPT', 'Claude', 'Gemini', 'Discord', 'LINE', 'Teams',
                    'Excel', 'freee', 'マネーフォワード', '弥生', 'Salesforce', 'HubSpot',
                    '長大', '倉田', '秋山', '家永']:
            self.assertNotIn(bad, text, 'ページに「%s」' % bad)

    def test_image_exists(self):
        src = self.c['img']
        self.assertTrue(src.startswith('/static/img/ai-secretary/'))
        self.assertIn('src="%s"' % src, self.body)
        self.assertTrue(os.path.exists(os.path.join(ROOT, src.lstrip('/'))), src)
        self.assertIn('イメージ画像です', self.body)


if __name__ == '__main__':
    unittest.main()
