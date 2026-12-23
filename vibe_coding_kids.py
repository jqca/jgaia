"""JGAIA バイブコーディング講座 子ども向けコース（GK1/GK2/GK3）"""
import os
from flask import render_template, request, jsonify

RESEND_API_KEY = os.getenv('RESEND_API_KEY', '')


def register_vibe_coding_kids_routes(app):
    @app.route('/vibe-coding/kids')
    def vibe_coding_kids():
        # ⛔ 価格をテンプレートに直書きしないこと。booking.COURSES が唯一の
        #    出どころで、ここがズレると紹介と申込で金額が食い違う
        import booking
        # ⛔ 開催日があるのに「お申し込み」がフォームに落ちること（2026-08-17）。
        #    子ども向けも予約できる（実測22日）のに、このページだけ導線が
        #    無かった。判断は booking.open_slots() の1か所。
        return render_template(
            'vibe_coding_kids.html',
            kids={k: booking.COURSE_BY_CODE[k]['price']
                  for k in ('GK1', 'GK2', 'GK3')},
            slots={k: booking.open_slots(k) for k in ('GK1', 'GK2', 'GK3')})

    @app.route('/vibe-studio-kids')
    def vibe_studio_kids():
        return render_template('vibe_studio_kids.html')

    @app.route('/vibe-studio-kids/pricing')
    def vibe_studio_kids_pricing():
        return render_template('vibe_studio_kids_pricing.html')

    @app.route('/api/kids-inquiry', methods=['POST'])
    def kids_inquiry_api():
        data = request.get_json() or {}
        parent_name = data.get('parent_name', '')
        child_age = data.get('child_age', '')
        email = data.get('email', '')
        phone = data.get('phone', '')
        course = data.get('course', '')
        message = data.get('message', '')

        # スパム判定。⛔ 弾いたことをボットに教えない（成功と同じ形で返す）。
        import antispam
        if antispam.check(request, {**data, 'name': parent_name}):
            return jsonify({'success': True})

        if not all([parent_name, child_age, email, course]):
            return jsonify({'success': False, 'error': 'missing fields'})

        import applicant_kind
        kind_block = applicant_kind.mail_block(applicant_kind.individual(), parent_name)
        # ⛔ メールより先に保存する（枠切れ・障害で問い合わせを失わない）
        try:
            from inquiry_store import save_inquiry
            # 保護者の申込＝いつも「個人」（2026-12-23・質問は足さない）
            save_inquiry('kids', {'name': parent_name, 'email': email,
                                  'child_age': child_age, 'phone': phone,
                                  'course': course, 'message': message,
                                  **applicant_kind.record(applicant_kind.individual(), parent_name)})
        except Exception:
            app.logger.exception('[kids-inquiry] 保存に失敗しました')

        if not RESEND_API_KEY:
            return jsonify({'success': True})

        try:
            import resend
            resend.api_key = RESEND_API_KEY

            admin_body = f"""【JGAIA キッズ講座 お問い合わせ】

保護者名: {parent_name}
お子さまの年齢: {child_age}
メール: {email}
電話: {phone or '未入力'}
希望コース: {course}
メッセージ: {message or 'なし'}
{kind_block}"""
            from mail_targets import notify_payload
            resend.Emails.send(notify_payload(
                f"【キッズ講座】お問い合わせ: 個人 / {parent_name}様",
                reply_to=email, text=admin_body))

            confirm_body = f"""{parent_name} 様

この度はJGAIA キッズ・バイブコーディング講座にご関心をいただきありがとうございます。
以下の内容でお問い合わせを受け付けました。

━━━━━━━━━━━━━━━━━━━━
保護者名: {parent_name}
お子さまの年齢: {child_age}
希望コース: {course}
━━━━━━━━━━━━━━━━━━━━
{kind_block}
担当者より2営業日以内にご連絡いたします。
ご質問は info@jgaia.org までお気軽にどうぞ。

一般社団法人 日本生成AI協会（JGAIA）
キッズ・バイブコーディング講座 事務局
https://www.jgaia.org/vibe-coding/kids
"""
            confirm_from = "JGAIA キッズ講座 <info@jgaia.org>"
            confirm_subject = "【JGAIA キッズ講座】お問い合わせを受け付けました"
            # 英語ページ（/en/vibe-coding/kids）から来た申込者本人への自動返信だけ英語に。
            # 送り先 /api/kids-inquiry は /en の下に無いので、送信データの page_lang で見分ける。
            # 社内への通知（上）は日本語のまま。
            if data.get('page_lang') == 'en':
                confirm_body = f"""Dear {parent_name},

Thank you for your interest in the JGAIA Kids Vibe Coding courses.
We have received your inquiry with the following details.

--------------------
Parent/guardian name: {parent_name}
Child's age: {child_age}
Course: {course}
--------------------

A member of our staff will contact you within two business days.
If you have any questions, please feel free to contact info@jgaia.org.
Please note that our courses are conducted in Japanese.

Japan Generative AI Association (JGAIA)
Kids Vibe Coding Courses Office
https://www.jgaia.org/en/vibe-coding/kids
"""
                confirm_from = "JGAIA Kids Courses <info@jgaia.org>"
                confirm_subject = "[JGAIA Kids Courses] We have received your inquiry"
            resend.Emails.send({
                "from": confirm_from,
                "to": [email],
                "subject": confirm_subject,
                "text": confirm_body,
            })

            return jsonify({'success': True})
        except Exception as e:
            print(f'Resend error: {e}')
            return jsonify({'success': True})
