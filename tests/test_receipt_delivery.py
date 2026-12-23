"""領収書・受講証明書の追加項目・確定メールの開催時間と形式・申込フォームの
開催形式（社長ご指示 2026-12-05「古井様へ返信する前に直せるものは直したい」）。

固定している事故の型:
  ・入金の記録より前に領収書が出る（受け取っていないお金の領収書）
  ・領収書に支払日・内訳・講座名・氏名・発行者・所在地のどれかが欠ける
  ・名義を替えたとき、領収書と請求書と受講証明書で発行者が食い違う
  ・受講証明書に発行者の所在地・支払日・開催形式が無い
  ・確定メールに開催時間・開催形式・参加URLの案内が無い
  ・画面から来た知らない開催形式をそのまま保存する
"""
import os
import time
import unittest

from test_booking import (_clear, _days_all, _far_day, _stub_resend,
                          _unstub_resend)

import antispam
import booking
from app import app


class _Base(unittest.TestCase):
    def setUp(self):
        _clear()
        app.logger.disabled = True
        self.c = app.test_client()
        i, _ = booking.register_instructor('山田', 'y@example.com', '',
                                           ['SP-A', 'GA'], '',
                                           _days_all(('SP-A', 'GA')))
        booking.verify_email(i['鍵'])
        booking.set_state(i['id'], '承認')
        antispam._RECENT.clear()
        self.day = _far_day(courses=('GA',))
        self._seller = dict(booking.SELLER)
        self._override = dict(booking.ISSUER_OVERRIDE)

    def tearDown(self):
        booking.SELLER.update(self._seller)
        booking.ISSUER_OVERRIDE.clear()
        booking.ISSUER_OVERRIDE.update(self._override)

    def _book(self, pay='bank', company='', **kw):
        rec, _ = booking.add_booking('GA', self.day, '古井 太郎',
                                     'f@example.com', company, 1, '',
                                     pay=pay, **kw)
        return rec


class Test領収書(_Base):

    def test_入金の記録より前には出さない(self):
        rec = self._book()
        data, err = booking.receipt_data(rec['id'])
        self.assertIsNone(data)
        self.assertIn('入金の記録がまだありません', err)
        r = self.c.get(f'/admin/booking/{rec["id"]}/receipt',
                       headers={'X-Admin-Token': 'test-admin'})
        self.assertEqual(r.status_code, 400)

    def test_6項目がすべて載る(self):
        rec = self._book(company='株式会社テスト')
        booking.mark_transfer_paid(rec['id'], on='2026-12-10')
        d, err = booking.receipt_data(rec['id'])
        self.assertIsNone(err)
        self.assertEqual(d['支払日'], '2026-12-10')                 # ①
        self.assertEqual(d['金額_税込_円'], rec['請求額_円'])          # ②
        self.assertEqual(d['小計_税抜_円'] + d['消費税_円'], d['金額_税込_円'])
        self.assertEqual(d['税率'], '10%')
        self.assertIn('GA 生成AI入門1日', d['講座名'])                # ③
        self.assertEqual(d['支払者氏名'], '古井 太郎')                # ④
        self.assertEqual(d['支払者会社名'], '株式会社テスト')
        self.assertEqual(d['発行者'], booking.SELLER['name'])         # ⑤
        self.assertEqual(d['発行者所在地'], booking.SELLER['address'])  # ⑥
        self.assertEqual(d['登録番号'], booking.SELLER['invoice_no'])

    def test_内訳は請求書と同じ式(self):
        rec = self._book()
        booking.SELLER['bank'] = 'テスト銀行'
        booking.mark_transfer_paid(rec['id'], on='2026-12-10')
        inv, _ = booking.invoice_data(rec['id'])
        d, _ = booking.receipt_data(rec['id'])
        self.assertEqual((inv['小計_税抜_円'], inv['消費税_円']),
                         (d['小計_税抜_円'], d['消費税_円']))

    def test_番号は何度出しても同じ(self):
        rec = self._book()
        booking.mark_transfer_paid(rec['id'], on='2026-12-10')
        a, _ = booking.receipt_data(rec['id'])
        b, _ = booking.receipt_data(rec['id'])
        self.assertEqual(a['領収書番号'], b['領収書番号'])
        self.assertTrue(a['領収書番号'].startswith('JGR-'))

    def test_取り消した申込には出さない(self):
        rec = self._book()
        booking.mark_transfer_paid(rec['id'], on='2026-12-10')
        booking.cancel_booking(rec['id'], 'テストの取消')
        d, err = booking.receipt_data(rec['id'])
        self.assertIsNone(d)

    def test_カード決済は決済日を支払日にする(self):
        rec = self._book(pending=True)
        booking.attach_checkout(rec['id'], 'cs_r1')
        booking.mark_paid('cs_r1')
        d, err = booking.receipt_data(rec['id'])
        self.assertIsNone(err)
        self.assertEqual(d['支払日'], booking.today_jst().isoformat())

    def test_名義の差し替えは1か所で3帳票にそろって効く(self):
        rec = self._book()
        booking.SELLER['bank'] = 'テスト銀行'
        booking.mark_transfer_paid(rec['id'], on='2026-12-10')
        booking.ISSUER_OVERRIDE.update({'name': '一般社団法人テスト協会',
                                        'address': '〒100-0001 テスト住所',
                                        'invoice_no': ''})
        r, _ = booking.receipt_data(rec['id'])
        inv, _ = booking.invoice_data(rec['id'])
        cert = booking.certificate_data(rec['id'])
        self.assertEqual({r['発行者'], inv['発行者'], cert['教育機関']},
                         {'一般社団法人テスト協会'})
        self.assertEqual({r['発行者所在地'], inv['発行者住所'], cert['発行者所在地']},
                         {'〒100-0001 テスト住所'})
        # ⛔ 未登録の名義に他の法人の登録番号を書かない
        self.assertEqual(r['登録番号'], '')
        self.assertIn('登録番号がない', r['注記'])
        # 特商法の販売業者は替わらない
        self.assertIn(self._seller['name'], booking.seller_footer())

    def test_PDFで出せる(self):
        rec = self._book()
        booking.mark_transfer_paid(rec['id'], on='2026-12-10')
        r = self.c.get(f'/admin/booking/{rec["id"]}/receipt',
                       headers={'X-Admin-Token': 'test-admin'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.mimetype, 'application/pdf')
        body = r.get_data()
        self.assertTrue(body.startswith(b'%PDF-'))
        self.assertIn(b'%%EOF', body[-10:])
        j = self.c.get(f'/admin/booking/{rec["id"]}/receipt?format=json',
                       headers={'X-Admin-Token': 'test-admin'}).get_json()
        self.assertEqual(j['支払日'], '2026-12-10')

    def test_合言葉がなければ出さない(self):
        rec = self._book()
        booking.mark_transfer_paid(rec['id'], on='2026-12-10')
        self.assertEqual(self.c.get(f'/admin/booking/{rec["id"]}/receipt')
                         .status_code, 403)


class Test受講証明書の追加項目(_Base):

    def test_所在地と支払日と形式と時間が載る(self):
        rec = self._book()
        d = booking.certificate_data(rec['id'])
        self.assertEqual(d['発行者所在地'], booking.SELLER['address'])
        self.assertEqual(d['総研修時間数'], 6)
        self.assertEqual(d['開催形式'], 'オンライン（同時双方向）')
        self.assertIn('10:00〜17:00', d['開催時間'])
        # ⛔ 入金前に支払日を入れない
        self.assertIsNone(d['支払日'])
        self.assertIn('入金の記録がまだありません', d['支払日の注記'])
        booking.mark_transfer_paid(rec['id'], on='2026-12-10')
        d = booking.certificate_data(rec['id'])
        self.assertEqual(d['支払日'], '2026-12-10')
        self.assertEqual(d['支払日の注記'], '')

    def test_欄の無い古い申込はオンライン(self):
        rec = self._book()
        rows = booking.bookings()
        rows[-1].pop('開催形式', None)
        booking._save('bookings.json', rows)
        self.assertEqual(booking.certificate_data(rec['id'])['開催形式'],
                         'オンライン（同時双方向）')


class Test開催時間の書き方(unittest.TestCase):

    def test_GAは研修6時間と昼休憩1時間(self):
        self.assertEqual(booking.schedule_note('GA'),
                         '10:00〜17:00（研修6時間・昼休憩1時間）')

    def test_複数回の講座は1回あたりで書く(self):
        n = booking.schedule_note('GC')
        self.assertIn('1回あたり研修2.5時間', n)
        self.assertNotIn('昼休憩', n)

    def test_全講座で休憩が負にならない(self):
        for c in booking.COURSES:
            self.assertNotIn('昼休憩-', booking.schedule_note(c['code']), c['code'])


class Test申込フォームと確定メール(_Base):

    def _payload(self, **kw):
        d = {'course': 'GA', 'day': self.day, 'name': '古井 太郎',
             'email': 'f@example.com', 'company': '', 'people': 1, 'applicant_type': 'individual',
             'message': '', 'pay': 'bank',
             antispam.HONEYPOT_FIELD: '',
             'ts': antispam.issue_token(now=time.time() - 6)}
        d.update(kw)
        return d

    def _apply_and_confirm(self, **kw):
        antispam._RECENT.clear()
        r = self.c.post('/api/book', json=self._payload(**kw))
        self.assertEqual(r.status_code, 200, r.get_data(as_text=True))
        rec = booking.bookings()[-1]
        sent = []
        _stub_resend(sent)
        try:
            self.c.get('/book/confirm/' + rec['確認鍵'])
        finally:
            _unstub_resend()
        mine = [p for p in sent if p.get('to') == ['f@example.com']]
        self.assertEqual(len(mine), 1)
        return booking.bookings()[-1], mine[0]['text']

    def test_フォームに開催形式の欄がある(self):
        html = self.c.get('/book/GA').get_data(as_text=True)
        self.assertIn('name="delivery" value="online" checked', html)
        self.assertIn('name="delivery" value="venue"', html)

    def test_既定はオンラインで確定メールに時間と形式とURLの案内(self):
        rec, text = self._apply_and_confirm()
        self.assertEqual(rec['開催形式'], 'online')
        self.assertIn('■ 開催時間: 10:00〜17:00（研修6時間・昼休憩1時間）', text)
        self.assertIn('■ 開催形式: オンライン（同時双方向）', text)
        self.assertIn(booking.DELIVERY_NOTE, text)
        self.assertIn('参加用URLは開催の前日までにお送りします', text)
        self.assertNotIn(booking.VENUE_NOTE, text)

    def test_会場を選ぶと諸経費の別途見積を書く(self):
        rec, text = self._apply_and_confirm(delivery='venue')
        self.assertEqual(rec['開催形式'], 'venue')
        self.assertIn('■ 開催形式: 会場開催', text)
        self.assertIn(booking.VENUE_NOTE, text)

    def test_知らない値は既定に収める(self):
        antispam._RECENT.clear()
        self.c.post('/api/book', json=self._payload(delivery='<script>'))
        self.assertEqual(booking.bookings()[-1]['開催形式'], 'online')


if __name__ == '__main__':
    unittest.main()
