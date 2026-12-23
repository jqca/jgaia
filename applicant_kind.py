# -*- coding: utf-8 -*-
"""お申し込みの区分（個人／法人・団体）を全フォームで1か所に決める。

なぜ必要か（2026-12-23 社長「法人で申し込むのか個人で申し込むのか判別できるようにして無いの？」
「その他のJQCAサイトやJGAIAサイトは大丈夫なの？この際全て確認して。」）:
    受講料は、個人は前払い・法人は月末締め翌月末払い（社内ルール570番）。ところが
    申込フォームには区分を聞く欄が無く、会社名が書いてあるかどうかで推し量るしかなかった。
    会社名の記入では法人と決められない（個人事業主の屋号・勤務先を書く人がいる）。

方針（JQCA の /exam-prep-entry・PR #150 と同じ中身）:
    ・区分は必須。画面では最初どちらも選ばれていない
    ・個人＝会社名・部署・宛名を受け取らない。法人＝会社名・団体名と請求書の宛名が必須
    ・受付メール（事務局宛・申込者控え）と保存する申込の記録に「申込区分」「請求書の宛名」を入れる
    ・支払い条件の文はここが正。⛔ 各テンプレート・各APIに手で書かない

使い方（API側）:
    info, err = applicant_kind.parse(data, lang)
    if err: return {'error': err}, 400
    payload.update(applicant_kind.record(info))      # 保存する記録へ
    body += applicant_kind.mail_block(info, ...)      # メール本文へ
画面側は templates/_applicant_kind.html のマクロ applicant_fields() を使う。
"""
import re

KINDS = {
    'individual': {
        'label': '個人（ご本人がお支払い）',
        'label_en': 'Individual (you pay the fee yourself)',
        'short': '個人',
        'payment': '受講料は、受講日の前までにお支払いください。ご入金の確認後に接続先をお送りします。',
        'payment_en': ('Please pay the course fee before the course date. We will send you '
                       'the access details after we confirm your payment.'),
    },
    'corporate': {
        'label': '法人・団体（会社・団体がお支払い）',
        'label_en': 'Company / organization (your company or organization pays)',
        'short': '法人・団体',
        'payment': 'お支払いは、月末締め・翌月末払いです。',
        'payment_en': ('Payment terms: invoices are closed at the end of each month and '
                       'payable by the end of the following month.'),
    },
}

# 画面の見出し。「無料で相談」系のフォームは「ご利用の区分」（2026-12-23 依頼_1140）
HEADING_APPLY = 'お申し込みの区分'
HEADING_CONSULT = 'ご利用の区分'
HEADING_APPLY_EN = 'How are you applying?'
HEADING_CONSULT_EN = 'Who will use the service?'

# 相談の選択肢（講座の申込ではない）。この値のときは支払い条件を出さない。
# ⛔ 画面（_applicant_kind.html の正規表現）と同じ語にそろえること。
_NOT_APPLY_RE = re.compile(r'まだ|未定|法人研修|導入支援|相談|カスタマイズ|undecided|not sure|custom|consult',
                           re.IGNORECASE)

ERR = {
    'ja': {
        'kind': 'お申し込みの区分（個人／法人・団体）を選択してください。',
        'company': '会社名・団体名を入力してください。',
        'bill_to': '請求書の宛名を入力してください。',
        'long': '会社名・団体名・請求書の宛名・部署は100文字以内で入力してください。',
    },
    'en': {
        'kind': 'Please select how you are applying (individual or company/organization).',
        'company': 'Please enter your company or organization name.',
        'bill_to': 'Please enter the name to put on the invoice.',
        'long': 'Company, invoice name and department must be 100 characters or fewer.',
    },
}


def is_apply_course(course):
    """選ばれた講座が「申込」か（相談・未定ではないか）。空なら申込ではない。"""
    c = (course or '').strip()
    return bool(c) and not _NOT_APPLY_RE.search(c)


def parse(data, lang='ja'):
    """フォームの値から区分を読む。戻り値 (info, error)。error は利用者に見せる1文。

    ⛔ 区分はキー（individual／corporate）しか受け取らない。表示名は送られてきても使わない。
    """
    get = (lambda k: (data.get(k) or '')) if hasattr(data, 'get') else (lambda k: '')
    msgs = ERR['en' if lang == 'en' else 'ja']
    key = str(get('applicant_type')).strip()
    if key not in KINDS:
        return None, msgs['kind']
    corp = key == 'corporate'
    company = str(get('company')).strip() if corp else ''
    bill_to = str(get('bill_to')).strip() if corp else ''
    dept = str(get('department')).strip() if corp else ''
    if corp and not company:
        return None, msgs['company']
    if corp and not bill_to:
        return None, msgs['bill_to']
    if max(len(company), len(bill_to), len(dept)) > 100:
        return None, msgs['long']
    if any(ch in s for s in (company, bill_to, dept) for ch in '\r\n'):
        return None, msgs['long']
    return {'key': key, 'corporate': corp, 'company': company,
            'bill_to': bill_to, 'department': dept, **KINDS[key]}, None


def individual():
    """いつも個人として受ける申込（こども向け講座＝保護者の申込）の区分。"""
    return {'key': 'individual', 'corporate': False, 'company': '', 'bill_to': '',
            'department': '', **KINDS['individual']}


def bill_to_out(info, name):
    return info['bill_to'] if info['corporate'] else f'{name}（ご本人）'


def record(info, name=''):
    """保存する申込の記録に足す項目（SoloOS の台帳取り込みが読む）。"""
    return {'applicant_type': info['key'], 'applicant_label': info['label'],
            'bill_to': bill_to_out(info, name), 'department': info['department']}


def subject_tag(info):
    return f"法人・団体 {info['company']}" if info['corporate'] else '個人'


def mail_block(info, name, payment=True, lang='ja'):
    """メール本文に入れる区分の段（先頭に空行つき）。payment=False なら支払い条件を書かない。"""
    if lang == 'en':
        lines = ['', '[How you applied]', f"Applicant type : {info['label_en']}",
                 f"Invoice to     : {bill_to_out(info, name)}"]
        if payment:
            lines.append(f"Payment        : {info['payment_en']}")
    else:
        lines = ['', '【お申し込みの区分】', f"区分           : {info['label']}",
                 f"請求書の宛名   : {bill_to_out(info, name)}"]
        if info['corporate'] and info['department']:
            lines.append(f"部署・役職     : {info['department']}")
        if payment:
            lines.append(f"お支払い       : {info['payment']}")
    return '\n'.join(lines) + '\n'
