"""JGAIA 声で動かすロボットキット（子ども向け）の予約受付（2026-12-08 社長ご指示）

  /kids/robot-kit          紹介と予約フォーム
  /api/robot-kit-reserve   予約API（保存してからメール）

⛔ ここは「予約」であって購入ではない。製品は開発中で、代金はいただかない。
   発売時期が決まったら予約の方へ先にご案内し、その時点で購入するかを
   選んでいただく（キャンセル料なし）。ページにも確認メールにも
   「お支払いは不要」「出荷日」を約束する文言を書かないこと。
⛔ 価格はここの PLANS だけが出どころ。テンプレートに直書きしない。
"""
import os
from flask import render_template, request, jsonify

RESEND_API_KEY = os.getenv('RESEND_API_KEY', '')

# 予定価格（税込）。発売時に正式価格を決め、予約の方へ先にお知らせする。
PLANS = {
    'home': {
        'name': 'ご家庭向け　ロボットキット 1台',
        'price': 14800,
        'unit': '台',
        'desc': 'ロボット1台分の部品・3Dプリント車体・組み立て説明書・タブレット用アプリ',
    },
    'school': {
        'name': '学校・学童向け　10台＋出前授業1回',
        'price': 198000,
        'unit': 'セット',
        'desc': 'ロボット10台・授業用の教材一式・JGAIA講師による出前授業（90分）1回',
    },
}


def register_robot_kit_routes(app):
    @app.route('/kids/robot-kit')
    def robot_kit():
        import en_pages
        import robot_kit_en
        return render_template('robot_kit.html', plans=en_pages.pick(PLANS, robot_kit_en.PLANS))

    @app.route('/api/robot-kit-reserve', methods=['POST'])
    def robot_kit_reserve():
        data = request.get_json() or {}
        name = (data.get('name') or '').strip()
        org = (data.get('org') or '').strip()
        email = (data.get('email') or '').strip()
        phone = (data.get('phone') or '').strip()
        plan = data.get('plan') or ''
        qty = (data.get('qty') or '').strip()
        child_age = (data.get('child_age') or '').strip()
        message = (data.get('message') or '').strip()

        import antispam
        if antispam.check(request, data):
            return jsonify({'success': True})

        if plan not in PLANS or not all([name, email, qty]):
            return jsonify({'success': False, 'error': 'missing fields'})
        p = PLANS[plan]

        # ⛔ メールより先に保存する。保存できなければ受付を成立させない。
        try:
            from inquiry_store import save_inquiry
            save_inquiry('robot-kit', {
                'name': name, 'org': org, 'email': email, 'phone': phone,
                'plan': p['name'], 'qty': qty, 'child_age': child_age,
                'message': message})
        except Exception:
            app.logger.exception('[robot-kit] 保存に失敗しました')
            return jsonify({'success': False, 'error': 'save failed'})

        if not RESEND_API_KEY:
            return jsonify({'success': True, 'mailed': False})

        # 英語ページ（/en/kids/robot-kit）から来た申込者には英語で自動返信する（社内通知は日本語のまま）。
        # /api は /en の下に無いので、英語ページが送る lang='en' と参照元で見分ける。
        import en_pages
        from_en = (en_pages.is_en() or data.get('lang') == 'en'
                   or '/en/' in (request.referrer or ''))

        summary = f"""お名前: {name}
学校・団体名: {org or 'なし'}
メール: {email}
電話: {phone or '未入力'}
ご予約の内容: {p['name']}（予定価格 {p['price']:,}円・税込／{p['unit']}）
数量: {qty}
お子さまの年齢・学年: {child_age or '未入力'}
メッセージ: {message or 'なし'}"""
        try:
            import resend
            resend.api_key = RESEND_API_KEY
            from mail_targets import notify_payload
            resend.Emails.send(notify_payload(
                f"【ロボットキット】ご予約: {name}様（{p['name']}・{qty}）",
                reply_to=email, text="【JGAIA ロボットキット ご予約】\n\n" + summary))
            if from_en:
                import robot_kit_en
                en_subject, en_text = robot_kit_en.customer_mail(
                    name, org, email, phone, plan, qty, child_age, message)
                resend.Emails.send({
                    'from': 'JGAIA Robot Kit <info@jgaia.org>',
                    'to': [email],
                    'subject': en_subject,
                    'text': en_text,
                })
                return jsonify({'success': True, 'mailed': True})
            resend.Emails.send({
                'from': 'JGAIA ロボットキット <info@jgaia.org>',
                'to': [email],
                'subject': '【JGAIA】ロボットキットのご予約を受け付けました',
                'text': f"""{name} 様

JGAIA「声で動かすロボットキット」をご予約いただき、ありがとうございます。
以下の内容でご予約を受け付けました。

━━━━━━━━━━━━━━━━━━━━
{summary}
━━━━━━━━━━━━━━━━━━━━

このキットは現在開発中です。いまの時点でお支払いは発生しません。
発売時期と正式な価格が決まりましたら、ご予約の方へ先にご案内します。
そのうえで購入されるかをお選びください（取り消しに費用はかかりません）。

ご質問は info@jgaia.org までお気軽にどうぞ。

一般社団法人 日本生成AI協会（JGAIA）
https://www.jgaia.org/kids/robot-kit
""",
            })
            return jsonify({'success': True, 'mailed': True})
        except Exception:
            app.logger.exception('[robot-kit] メール送信に失敗。予約は保存済み')
            return jsonify({'success': True, 'mailed': False})
