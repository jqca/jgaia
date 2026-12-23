"""申込フォームの「お申し込みの区分（個人／法人・団体）」（2026-12-23 社長「この際全て確認して」）。

受講料は 個人＝前払い／法人・団体＝月末締め翌月末払い。区分を聞かないと、会社名の記入で
推し量るしかなくなる（社内ルール570番）。ここでは
  ① 申込・相談フォームのあるページに区分の欄が無ければ落ちる
  ② サーバーが区分なしの申込を受け付けたら落ちる
  ③ こども向け（保護者の申込）は質問を足さず、記録にはいつも「個人」で入る
  ④ 開始希望日が今日から14日より先まで選べなければ落ちる
⛔ フォームを足したら FORM_PAGES に1行足す。
"""
import json
import os
import re
import sys
import tempfile
import unittest
from datetime import timedelta
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app  # noqa: E402

FORM_PAGES = [
    '/vibe-coding',
    '/vibe-coding/course-ga', '/vibe-coding/course-gb', '/vibe-coding/course-gc',
    '/vibe-coding/course-gd', '/vibe-coding/course-ge',
    '/vibe-coding/manufacturing', '/vibe-coding/healthcare', '/vibe-coding/finance',
    '/vibe-coding/logistics', '/vibe-coding/construction',
    '/solo-ceo', '/solo-ceo/course-spa', '/solo-ceo/course-spb', '/solo-ceo/course-spc',
    '/solo-ceo/series', '/solo-ceo/series/secretary', '/solo-ceo/series/process',
    '/solo-ceo/series/accounting', '/solo-ceo/series/sales', '/solo-ceo/series/research',
    '/ai-staff',
]
EN_PAGES = ['/en' + p for p in FORM_PAGES]
# /book/<code> の申込欄は開催日があるときだけ描かれる（試験の環境は講師0人）＝テンプレートの元で見る
BOOK_TEMPLATE = 'templates/course_book.html'

# 申込を受けるAPI（区分なしなら 400）
APIS = [
    ('/api/inquiry', 'json', {'name': '試', 'email': 'a@example.com', 'course': 'GA: 入門'}),
    ('/api/solo-inquiry', 'json', {'name': '試', 'email': 'a@example.com', 'course': 'SP-A: AI経営 入門1日'}),
    ('/api/industry-inquiry', 'json', {'name': '試', 'email': 'a@example.com', 'course': 'GM-A', 'industry': '製造業'}),
    ('/api/course-inquiry', 'form', {'name': '試', 'email': 'a@example.com', 'course': 'GA'}),
]


class ApplicantKindTest(unittest.TestCase):
    def setUp(self):
        self.c = app.test_client()
        self.tmp = tempfile.mkdtemp()
        self.env = mock.patch.dict(os.environ, {'INQUIRY_LOG_DIR': self.tmp, 'RESEND_API_KEY': ''})
        self.env.start()
        self.spam = mock.patch('antispam.check', return_value=None)
        self.spam.start()

    def tearDown(self):
        self.spam.stop()
        self.env.stop()

    def _get(self, path):
        r = self.c.get(path, follow_redirects=True)
        self.assertEqual(r.status_code, 200, path)
        return r.get_data(as_text=True)

    def _post(self, path, how, data):
        if how == 'json':
            return self.c.post(path, json=data)
        return self.c.post(path, data=data)

    def _saved(self):
        p = os.path.join(self.tmp, 'inquiries.jsonl')
        if not os.path.exists(p):
            return []
        with open(p, encoding='utf-8') as f:
            return [json.loads(x) for x in f if x.strip()]

    # ① 画面
    def test_form_pages_have_kind(self):
        for p in FORM_PAGES + EN_PAGES:
            t = self._get(p)
            self.assertIn('name="applicant_type" value="individual"', t, p)
            self.assertIn('name="applicant_type" value="corporate"', t, p)
            # 最初から選ばれていない
            self.assertNotRegex(t, r'<input type="radio" name="applicant_type"[^>]*checked', p)

    def test_book_template_has_kind(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, BOOK_TEMPLATE), encoding='utf-8') as f:
            t = f.read()
        self.assertIn('applicant_fields(', t)
        self.assertIn("applicant_type: akv.applicant_type", t)

    def test_wording(self):
        t = self._get('/vibe-coding/course-ga')
        self.assertIn('個人（ご本人がお支払い）', t)
        self.assertIn('法人・団体（会社・団体がお支払い）', t)
        self.assertIn('受講料は、受講日の前までにお支払いください。ご入金の確認後に接続先をお送りします。', t)
        self.assertIn('お支払いは、月末締め・翌月末払いです。', t)
        self.assertIn('請求書の宛名', t)
        # 「無料で相談」は「ご利用の区分」
        self.assertIn('ご利用の区分', self._get('/solo-ceo'))
        # /ai-staff は区分だけ（支払い条件を出さない）
        self.assertNotIn('月末締め・翌月末払い', self._get('/ai-staff'))

    def test_series_style_unified(self):
        for p in ('/solo-ceo/series', '/solo-ceo/series/secretary', '/solo-ceo/series/accounting',
                  '/en/solo-ceo/series', '/en/solo-ceo/series/sales'):
            t = self._get(p)
            self.assertNotIn('個人で受講" checked', t, p)
            self.assertNotIn('name="style"', t, p)

    def test_kids_no_question(self):
        self.assertNotIn('name="applicant_type"', self._get('/vibe-coding/kids'))

    # ② サーバー
    def test_api_requires_kind(self):
        for path, how, data in APIS:
            r = self._post(path, how, data)
            self.assertEqual(r.status_code, 400, path)
            r = self._post(path, how, {**data, 'applicant_type': 'corporate', 'company': 'テスト株式会社'})
            self.assertEqual(r.status_code, 400, path + ' 宛名なし')

    def test_api_saves_kind(self):
        r = self.c.post('/api/solo-inquiry', json={
            'name': '試', 'email': 'a@example.com', 'course': 'SP-A: AI経営 入門1日',
            'applicant_type': 'corporate', 'company': 'テスト株式会社', 'bill_to': 'テスト株式会社 御中'})
        self.assertEqual(r.status_code, 200)
        r = self.c.post('/api/solo-inquiry', json={
            'name': '試個', 'email': 'b@example.com', 'course': 'SP-A: AI経営 入門1日',
            'applicant_type': 'individual', 'company': '送ってきた会社'})
        self.assertEqual(r.status_code, 200)
        rows = self._saved()
        self.assertEqual(rows[0]['applicant_type'], 'corporate')
        self.assertEqual(rows[0]['bill_to'], 'テスト株式会社 御中')
        self.assertEqual(rows[1]['applicant_type'], 'individual')
        self.assertEqual(rows[1]['company'], '')          # 個人は会社名を受け取らない

    # ③ こども向け
    def test_kids_always_individual(self):
        r = self.c.post('/api/kids-inquiry', json={
            'parent_name': '保', 'child_age': '10', 'email': 'k@example.com', 'course': 'GK1'})
        self.assertEqual(r.status_code, 200)
        rows = self._saved()
        self.assertEqual(rows[-1]['applicant_type'], 'individual')

    # ④ 開始希望日
    def test_start_dates_reach_14_days(self):
        import booking
        import booking_routes
        limit = booking.today_jst() + timedelta(days=14)
        last = max(d for g in booking_routes._month_grids(3) for d in g['日'] if d)
        self.assertGreater(last, limit.isoformat())
        days = booking.open_days('GA')
        self.assertGreater(days[-1]['日付'], limit.isoformat())
        # 希望日の入力（type=date）に14日より手前の上限を付けていない
        for p in ('/solo-ceo/series', '/solo-ceo/series/secretary'):
            t = self._get(p)
            for m in re.findall(r'type="date"[^>]*max="([0-9-]+)"', t):
                self.assertGreater(m, limit.isoformat(), p)


    # 特定商取引法の表記（講座の銀行振込だけ・2026-12-23）
    def test_tokutei_course_bank_transfer(self):
        t = self._get('/tokutei')
        self.assertIn('個人のお客様：請求書に記載の期日（受講日より前）までにお振込みください。'
                      'ご入金の確認後に、接続先と教材をお送りします。', t)
        self.assertIn('法人・団体のお客様：月末締め、翌月末日までにお振込みください。', t)
        # 年会費・診断の欄は変えない（30日以内のまま2か所）
        self.assertEqual(t.count('請求書の発行日から30日以内にお振込みください。'), 2)
        e = self._get('/en/tokutei')
        self.assertIn('Individual customers: please transfer the payment by the due date', e)
        self.assertEqual(e.count('within 30 days of the invoice date'), 2)


if __name__ == '__main__':
    unittest.main()
