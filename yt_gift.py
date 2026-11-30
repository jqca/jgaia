# -*- coding: utf-8 -*-
"""YouTube「ゆっくりAI経営ラボ」の各回の無料配布物（/yt/<key>）。

なぜ必要か（2026-11-30 社長ご指示）:
    番組で「詳しくは概要欄へ」と言っても、概要欄に受け取れる物が無かった。
    回ごとに中身に合った配布物（棚卸し表・チェックリスト等）をここに置き、
    受け取るときにメールアドレスを書いてもらう＝見込み客の名簿を増やす。

流れ:
    GET  /yt/<key>  題・説明・入力欄（メール必須・お名前任意）
    POST /yt/<key>  保存（inquiry_store・kind='yt_gift'）→ 配布物の本文を表示
    SoloOS は /admin/inquiries から拾って顧客台帳に入れる（流入元 yt_gift）。

配布物の中身は yt_gifts/<key>.json（リポジトリに入れる＝push で自動デプロイ）。
    ⛔ data/ に置かないこと。data/ は申込台帳の置き場で .gitignore 済み
       （公開リポジトリにお客様の情報を入れないため）。
    書き込みは SoloOS 側の tools/yt_gift.py put から（validate を同じ規則で通す）。

⛔ 受け取った人へ自動でメールを送らない（2026-11-30 社長ご指示・今回は作らない）。
⛔ 架空の数字・体験談を配布物に入れない（中身を作る側の決まり）。
"""
import json
import os
import re

GIFT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yt_gifts')
KEY_RE = re.compile(r'^[a-z0-9][a-z0-9_]{0,59}$')
EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
TITLE_MAX = 30
KIND = 'yt_gift'
# SoloOS の lib/lead_channel.CHANNELS と同じコード。⛔ 片方だけ変えないこと
CHANNEL = 'yt_gift'


def validate(data, key=None):
    """配布物のJSONを検査する。問題の一覧を返す（空なら合格）。"""
    errs = []
    if not isinstance(data, dict):
        return ['JSONの一番外側が {…} ではありません']
    k = data.get('key')
    if not isinstance(k, str) or not KEY_RE.match(k):
        errs.append('key は英小文字・数字・_ のみ（60字以内）')
    elif key is not None and k != key:
        errs.append(f'key がファイル名と違います（{k} / {key}）')
    title = data.get('title')
    if not isinstance(title, str) or not title.strip():
        errs.append('title がありません')
    elif len(title) > TITLE_MAX:
        errs.append(f'title が{TITLE_MAX}字を超えています（{len(title)}字）')
    lead = data.get('lead')
    if not isinstance(lead, str) or not lead.strip():
        errs.append('lead がありません')
    secs = data.get('sections')
    if not isinstance(secs, list) or not secs:
        errs.append('sections が1つもありません')
        return errs
    for i, s in enumerate(secs, 1):
        if not isinstance(s, dict):
            errs.append(f'sections[{i}] が {{…}} ではありません')
            continue
        if not isinstance(s.get('heading'), str) or not s['heading'].strip():
            errs.append(f'sections[{i}] に heading がありません')
        items, table = s.get('items'), s.get('table')
        if (items is None) == (table is None):
            errs.append(f'sections[{i}] は items か table のどちらか1つだけ')
            continue
        if items is not None:
            if (not isinstance(items, list) or not items
                    or not all(isinstance(x, str) and x.strip() for x in items)):
                errs.append(f'sections[{i}].items は空でない文字列の並び')
        else:
            cols = table.get('columns') if isinstance(table, dict) else None
            rows = table.get('rows') if isinstance(table, dict) else None
            if (not isinstance(cols, list) or not cols
                    or not all(isinstance(c, str) for c in cols)):
                errs.append(f'sections[{i}].table.columns は文字列の並び')
                continue
            if not isinstance(rows, list):
                errs.append(f'sections[{i}].table.rows は並び')
                continue
            for j, r in enumerate(rows, 1):
                if (not isinstance(r, list) or len(r) != len(cols)
                        or not all(isinstance(c, str) for c in r)):
                    errs.append(f'sections[{i}].table.rows[{j}] は列数{len(cols)}の文字列の並び')
    return errs


def load(key):
    """key の配布物を返す。無い・壊れている・規則外なら None（ページは404）。"""
    if not isinstance(key, str) or not KEY_RE.match(key):
        return None
    path = os.path.join(GIFT_DIR, key + '.json')
    if not os.path.exists(path):
        return None
    with open(path, 'rb') as f:
        raw = f.read()
    data = json.loads(raw.decode('utf-8'))
    if validate(data, key):
        return None
    # 載せた版の印。SoloOS の tools/yt_gift.py が「デプロイが済んだか」をこれで見る
    # （同じ key の差し替えでは 200 かどうかでは見分けられない）。
    data['_sha'] = content_sha(raw)
    return data


def content_sha(raw):
    import hashlib
    return hashlib.sha256(raw).hexdigest()[:16]


def register_yt_gift_routes(app):
    from flask import abort, render_template, request

    @app.route('/yt/<key>', methods=['GET', 'POST'])
    def yt_gift(key):
        try:
            gift = load(key)
        except Exception:
            app.logger.exception('[yt_gift] 配布物を読めません: %s', key)
            gift = None
        if gift is None:
            abort(404)
        if request.method == 'GET':
            return render_template('yt_gift.html', g=gift, opened=False, error='')

        email = (request.form.get('email') or '').strip()
        name = (request.form.get('name') or '').strip()[:100]
        if not EMAIL_RE.match(email) or len(email) > 254:
            return render_template('yt_gift.html', g=gift, opened=False,
                                   error='メールアドレスをご確認ください。',
                                   email=email, name=name), 400

        # スパム判定。⛔ 弾いたことをボットに教えない＝画面は受け取れた時と同じ。
        #    保存はしない（台帳がボットで埋まらない）。配布物は誰が見ても困らない。
        import antispam
        spam = antispam.check(request, {
            'name': name, 'email': email, 'message': '',
            antispam.HONEYPOT_FIELD: request.form.get(antispam.HONEYPOT_FIELD),
            'ts': request.form.get('ts'),
            'h-captcha-response': request.form.get('h-captcha-response'),
        })
        if spam:
            app.logger.info('[yt_gift] スパムとして遮断: %s', spam)
            return render_template('yt_gift.html', g=gift, opened=True, error='')

        try:
            from inquiry_store import save_inquiry
            save_inquiry(KIND, {
                'name': name, 'email': email,
                # SoloOS の台帳のメモに「どの回の何を受け取ったか」が残る
                'course': f"{gift['title']}（{gift['key']}）",
                'gift_key': gift['key'], 'from': CHANNEL,
            })
        except Exception:
            # ⛔ 保存に失敗しても配布物は出す（受け取りに来た人を手ぶらで帰さない）。
            #    ただし黙らない＝ログに残す。件数は /healthz の inquiries_saved で見える。
            app.logger.exception('[yt_gift] 受け取りの保存に失敗しました: %s', key)
        return render_template('yt_gift.html', g=gift, opened=True, error='')
