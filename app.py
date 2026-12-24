"""JGAIA コーポレートサイト + バイブコーディング講座

提供ルート:
- /                    トップページ
- /company-info        協会情報
- /team-members        協会メンバー紹介
- /course              資格・認定講座
- /member              協会員一覧
- /join-us             協会員募集
- /contact             お問い合わせ
- /tokutei             特定商取引法に基づく表記
- /vibe-coding         バイブコーディング講座LP（1ページ完結）
- /yt/<key>            YouTube 各回の無料配布物（メールアドレスと引き換え）
- /api/inquiry         問い合わせ受信（Resend）
- /healthz             ヘルスチェック
"""
import os
import re

from flask import Flask, send_file, render_template, request, redirect

from vibe_coding import register_vibe_coding_routes
from vibe_coding_courses import register_vibe_coding_course_routes
from vibe_coding_kids import register_vibe_coding_kids_routes
from vibe_coding_industry import register_vibe_coding_industry_routes
from solo_ceo import register_solo_ceo_routes
from booking_routes import register_booking_routes
from yt_gift import register_yt_gift_routes
from robot_kit import register_robot_kit_routes

RESEND_API_KEY = os.environ.get("RESEND_API_KEY", "")
FROM_EMAIL = "info@jgaia.org"
NOTIFY_EMAIL = "takano.hidetaka@gmail.com"

app = Flask(__name__, static_folder="static", static_url_path="/static")

# Railway のプロキシ配下で動くので、外向きURL（url_for(_external=True)）の
# スキームを X-Forwarded-Proto から判定させる。
# ⛔ これを外すと講師にお送りするURLが http:// になる（2026-08-09 実測）。
#    リダイレクトはされるが、コピーして配るURLとしては使えない。
from werkzeug.middleware.proxy_fix import ProxyFix  # noqa: E402
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

# アイコン（Lucide）。テンプレートから {{ icon('clock', 16) }} で呼べるようにする。
# ⛔ |safe を書かせないこと＝書き忘れると <svg> がそのまま文字として出る。
#    Markup を返して、常にそのまま描かれるようにしておく。
import icons  # noqa: E402
from markupsafe import Markup  # noqa: E402
app.jinja_env.globals['icon'] = lambda *a, **k: Markup(icons.icon(*a, **k))

register_vibe_coding_routes(app)
register_vibe_coding_course_routes(app)
register_vibe_coding_kids_routes(app)
register_booking_routes(app)
register_vibe_coding_industry_routes(app)
register_solo_ceo_routes(app)
# YouTube 各回の無料配布物（/yt/<key>）。中身は yt_gifts/<key>.json
register_yt_gift_routes(app)
# 子ども向け 声で動かすロボットキットの予約受付（/kids/robot-kit）
register_robot_kit_routes(app)

# 運営用：全講座について「いま予約できるか」を1枚で見る画面（/admin/booking-check）
# ⛔ register_booking_routes より後に読むこと（url_for('book_course') を使う）
from booking_check import register_booking_check_routes  # noqa: E402
register_booking_check_routes(app)


# セキュリティヘッダ（全レスポンス共通）。自社の健全性自己診断[低]指摘の是正（2026-12-08）。
# CSPの外部読込元は本番の実読込（Google Fonts / unpkg css-reset / jsdelivr particles.js /
# GTM(GA) / hCaptcha / ajax.googleapis / fonts.gstatic）に合わせて限定している。
# ⛔ 外部読込元を足すときは、必ず本番の実ブラウザ巡回でCSP違反ゼロを確認してから。
_CSP = "; ".join([
    "default-src 'self'",
    "base-uri 'self'",
    "object-src 'none'",
    "frame-ancestors 'self'",
    "form-action 'self'",
    "script-src 'self' 'unsafe-inline' https://www.googletagmanager.com "
    "https://cdn.jsdelivr.net https://ajax.googleapis.com "
    "https://js.hcaptcha.com https://*.hcaptcha.com "
    "https://static.cloudflareinsights.com",
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com "
    "https://unpkg.com https://*.hcaptcha.com",
    "font-src 'self' data: https://fonts.gstatic.com",
    "img-src 'self' data: https://www.googletagmanager.com https://www.google-analytics.com",
    "connect-src 'self' https://www.google-analytics.com "
    "https://region1.google-analytics.com https://*.hcaptcha.com "
    "https://cloudflareinsights.com",
    "frame-src https://*.hcaptcha.com",
])


@app.after_request
def _set_security_headers(resp):
    resp.headers.setdefault("Strict-Transport-Security",
                            "max-age=31536000; includeSubDomains")
    resp.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    resp.headers.setdefault("Permissions-Policy",
                            "geolocation=(), microphone=(), camera=()")
    resp.headers.setdefault("Content-Security-Policy", _CSP)
    return resp


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/company-info")
def company_info():
    return render_template("company_info.html")


@app.route("/team-members")
def team_members():
    return render_template("team_members.html")


@app.route("/course")
def course():
    return render_template("course.html")


@app.route("/member")
def member():
    return render_template("member.html")


@app.route("/join-us")
def join_us():
    return render_template("join_us.html")


# ご用件（2026-11-27 社長「作って」＝AI経営のご相談・登壇のご依頼の受付をここにまとめる。
# ⛔ 社外に出す受付の住所は www.jgaia.org。railway.app の住所を案内しない）
CONTACT_PURPOSES = ('AI経営のご相談', '登壇・講演のご依頼', '生成AI 導入評価サービス', 'Webサイト健全性診断', 'AI社員の割り振り診断・導入', 'AIデータセンター計画', 'その他のお問い合わせ')


def _lead_from(v):
    v = (v or '').strip().lower()
    return v if re.match(r'^[a-z][a-z0-9_]{1,19}$', v) else ''


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        purpose = (request.form.get("purpose") or "").strip()
        if purpose not in CONTACT_PURPOSES:
            purpose = CONTACT_PURPOSES[-1]
        lead_from = _lead_from(request.form.get("from"))
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip()
        company = (request.form.get("company") or "").strip()
        message = (request.form.get("message") or "").strip()

        # スパム判定。⛔ 弾いたことをボットに教えないため、画面は成功と同じにする。
        import antispam
        spam = antispam.check(request, {
            'name': name, 'email': email, 'message': message,
            antispam.HONEYPOT_FIELD: request.form.get(antispam.HONEYPOT_FIELD),
            'ts': request.form.get('ts'),
            'h-captcha-response': request.form.get('h-captcha-response'),
        })
        if spam:
            app.logger.info('[contact] スパムとして遮断: %s', spam)
            return render_template("contact.html", sent=True, purposes=CONTACT_PURPOSES)

        # ⛔ メールより先に保存する。メール送信が唯一の記録手段だと、
        #    枠切れ・障害のときに問い合わせが痕跡ごと消える。
        if name and email:
            try:
                from inquiry_store import save_inquiry
                save_inquiry('contact', {'name': name, 'email': email,
                                         'company': company, 'message': message,
                                         'purpose': purpose, 'from': lead_from})
            except Exception:
                app.logger.exception('[contact] 保存に失敗しました')

        if name and email and RESEND_API_KEY:
            try:
                import resend
                resend.api_key = RESEND_API_KEY

                body_lines = [
                    f"ご用件: {purpose}",
                    f"氏名: {name}",
                    f"メール: {email}",
                ]
                if company:
                    body_lines.append(f"会社名: {company}")
                if message:
                    body_lines.append(f"お問い合わせ内容:\n{message}")
                if lead_from:
                    body_lines.append(f"どこから: {lead_from}")
                body_html = "<br>".join(
                    line.replace("\n", "<br>") for line in body_lines
                )

                # 宛先は mail_targets で1か所に決める（協会の窓口＋代表者Cc）
                from mail_targets import notify_payload
                resend.Emails.send(notify_payload(
                    f"【JGAIA {purpose}】{name}様",
                    reply_to=email,
                    html=('<html><head><meta charset="utf-8"></head><body>'
                          f"{body_html}</body></html>"),
                ))

                resend.Emails.send({
                    "from": f"JGAIA <{FROM_EMAIL}>",
                    "to": [email],
                    "subject": "【JGAIA】お問い合わせありがとうございます",
                    "html": (
                        '<html><head><meta charset="utf-8"></head><body>'
                        f"<p>{name} 様</p>"
                        "<p>一般社団法人日本生成AI協会（JGAIA）へお問い合わせいただき"
                        "ありがとうございます。</p>"
                        "<p>内容を確認の上、担当者より2営業日以内にご連絡いたします。</p>"
                        "<hr>"
                        "<p>一般社団法人日本生成AI協会（JGAIA）<br>"
                        "〒104-0061 東京都中央区銀座1-22-11 銀座大竹ビジデンス2階<br>"
                        "info@jgaia.org<br>"
                        "https://www.jgaia.org/</p>"
                        "</body></html>"
                    ),
                })
            except Exception:
                # ⛔ 握り潰さない。申込は保存済み＝SoloOS の見張りが拾って予備の経路で知らせる
                app.logger.exception('[contact] 通知メールを送れませんでした（申込は保存済み）')

        return render_template("contact.html", sent=True, purposes=CONTACT_PURPOSES)
    purpose = request.args.get("purpose") or ''
    if purpose not in CONTACT_PURPOSES:
        purpose = CONTACT_PURPOSES[0]
    return render_template("contact.html", sent=False, purposes=CONTACT_PURPOSES,
                           purpose=purpose)


@app.route("/security-diagnosis")
def security_diagnosis():
    return render_template("security_diagnosis.html")


# 2026-12-11 社長「JQCAやJGAIAは技術評価機関になる」＝売る側でなくお客様の側に立つ中立の評価。
# 料金＝2026-12-11 12:09 社長決定「初回のご相談（30分）は無料／評価は内容に応じてお見積り」。数字を推測で足さない。
@app.route("/ai-evaluation")
def ai_evaluation():
    return render_template("ai_evaluation.html")


@app.route("/model-apps")
@app.route("/model-apps/")
def model_apps():
    """模範アプリの例（製造現場）＝導入評価サービスのお披露目用デモ集（元は model_apps_src/）。"""
    return render_template("model_apps.html")


# 2026-12-12 社内ルール276・277番：6本のデモも共通の枠（base.html）に乗せる。元のHTMLは model_apps_src/。
@app.route("/model-apps/<name>")
def model_app_demo(name):
    import model_apps_frame
    d = model_apps_frame.demo(name)
    if d is None:
        return redirect("/model-apps", code=302)
    return render_template("model_app_demo.html", d=d)


@app.before_request
def _old_model_app_urls():
    """旧URL /static/model-apps/<名前>.html（JQCAサイト等からのリンク）を新しい枠つきのページへ。"""
    m = re.match(r"^/static/model-apps/([0-9a-z_]+)\.html$", request.path)
    if m:
        return redirect("/model-apps" if m.group(1) == "index" else "/model-apps/" + m.group(1), code=301)


@app.route("/quantum-annealing-operations")
def quantum_annealing_operations():
    return render_template("quantum_annealing_operations.html")


@app.route("/gpu-guide")
def gpu_guide():
    return render_template("gpu_guide.html")


@app.route("/dc-planning")
def dc_planning():
    """AIデータセンター計画（開発中・先行相談受付中）。2026-12-22 社長「jgaiaにサービス紹介ページ公開して」。英語版は templates/en/dc_planning.html（2026-12-24）。"""
    return render_template("dc_planning.html")


@app.route("/ai-staff-org-course")
def ai_staff_org_course():
    """AI社員を「組織」として回す 実践講座のご案内（AI社長室の導入支援 続編モジュール）。
    主催JGAIA・販売ZebraQuantum。2026-12-24 社長「公開して。」（倉田経由）＝12/29 9:00公開予定。
    """
    return render_template("ai_staff_org_course.html")


@app.route("/faq")
def faq_page():
    """よくあるご質問のまとめ（各ページで公開中の問いと答えをそのまま集めたもの）。文は faq_data/faq_jgaia.json の1か所。
    2026-12-24 社長「はい」（相談962cdb8b7e6e）で公開。英語版は無い（en_pages で /en に出さない）。"""
    import faq
    sections = faq.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "faq_data", "faq_jgaia.json"))
    css, body, ld = faq.render(
        sections, "https://www.jgaia.org", "/faq", "よくあるご質問",
        "日本生成AI協会（JGAIA）の講座・キットについて、各ページに載せている「よくあるご質問」をこの1ページにまとめました。"
        "ことばで探すか、講座の名前から開いてください。",
        'ここにないご質問は、<a href="/contact">お問い合わせ</a>からお寄せください。'
        '用語の意味は<a href="/glossary">生成AI用語集</a>もご覧ください。')
    return render_template("faq.html", fq_css=Markup(css), fq_body=Markup(body), fq_ld=Markup(ld), en_path="/en")


@app.route("/glossary")
def glossary_page():
    """生成AI用語集（50語）。文は glossary_data/glossary_jgaia_ai.json の1か所。英語版は後日（en_pages で /en に出さない）。"""
    import glossary
    from markupsafe import Markup
    terms = glossary.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "glossary_data", "glossary_jgaia_ai.json"))
    css, body, ld = glossary.render(
        terms, "https://www.jgaia.org", "/glossary", "生成AI用語集",
        "生成AIを学ぶときによく出てくることばを、中学生にも分かる言葉で説明しています。"
        "上の欄で探すか、分類や50音から選んでください。1語ごとにリンクできます。",
        '<p style="margin:0 0 .6em;font-weight:700">ことばの意味が分かったら、検定で力を確かめてみませんか。</p>'
        '<p style="margin:0 0 .6em">当協会では「生成AIジェネラリスト検定」と「生成AIエンジニア認定」を'
        'ご用意しています。<a href="/course">講座・資格の一覧を見る &rarr;</a></p>'
        '<p style="margin:0 0 1em">動画講座の視聴から受験まで、オンラインの学習サイト'
        '<a href="https://www.qai-zen.com/?utm_source=jgaia_org&amp;utm_medium=referral&amp;utm_campaign=glossary">QAI-Zen</a>'
        'で完結します。</p>'
        '<p style="margin:0">量子コンピュータのことばは、日本量子コンピューティング協会（JQCA）の'
        '<a href="https://www.jqca.org/glossary">量子用語集</a>をご覧ください。</p>',
        accent="#041f4e")
    return render_template("glossary.html", gl_css=Markup(css), gl_body=Markup(body), gl_ld=Markup(ld), en_path="/en")


@app.context_processor
def _cancel_globals():
    """講座のキャンセル規定を、講座ページから1か所（booking.CANCEL_POLICY）で引く。"""
    import booking
    return {"course_cancel_policy": booking.CANCEL_POLICY}


@app.context_processor
def _subsidy_globals():
    """助成金の金額を、どのテンプレートからも1か所から引けるようにする。

    ⛔ 各テンプレートに金額を直書きしないこと（2026-08-15 実害）。廃止した
       事業外スキルアップ助成金の実質負担額が4ファイルに散っており、制度を
       切り替えてもそこだけ古いまま残っていた。テストは module 側しか
       見ておらず、テンプレートの直書きを1件も捕まえられなかった。
    """
    import booking
    s = booking.subsidy_for("GA")          # 個人向けの代表値
    # ⛔ 助成額を「代表値」で全講座に使い回さないこと（2026-08-15 実害）。
    #    GB を値上げした後も表の GB 行が GA の金額（¥49,800／実質¥15,846）の
    #    ままになっていた。講座ごとの値を引けるようにする。
    return {"prices": {c["code"]: c["price"] for c in booking.COURSES},
            "subsidy_of": {c["code"]: booking.subsidy_for(c["code"])
                           for c in booking.COURSES},
            # ⛔ 単位（/名）と「1研修あたり」を各画面に手打ちしないこと。
            #    出どころは booking.PRICE_UNIT / unit_price_note() の1か所
            "price_unit": booking.PRICE_UNIT,
            "price_suffix": booking.PRICE_SUFFIX,
            "unit_notes": {c["code"]: booking.unit_price_note(c["code"])
                           for c in booking.COURSES},
            "subsidy_net_typical": s["net"],
            "subsidy_grant_typical": s["grant"],
            # ⛔ 実質のご負担を出す画面には必ず注釈も出すこと（社長ご指摘
            #    2026-08-17）。出どころは booking の1か所で、各画面に
            #    文を書き起こさない。tests が「実質を出す画面に注釈があるか」
            #    を実際に描画して検査する。
            "subsidy_note": booking.SUBSIDY_DISCLAIMER_SHORT,
            "subsidy_note_full": booking.SUBSIDY_DISCLAIMER,
            "subsidy_cap_person": booking.SUBSIDY["cap_per_person"],
            "subsidy_cap_company": booking.SUBSIDY["cap_per_company"]}


@app.route("/subsidy")
def subsidy():
    """法人のお客様向け 助成金のご案内。

    ⛔ 金額・要件をこのページに直書きしないこと。判定と金額は
       booking.subsidy_for() の1か所から作る（制度が変わった日に、
       直し忘れた画面が古い金額を出し続ける＝法人はその額で申請して落ちる）。
    """
    import booking
    rows = []
    for c in booking.COURSES:
        s = booking.subsidy_for(c["code"])
        rows.append(dict(code=c["code"], name=c["name"], price=c["price"],
                         hours=s["hours"], grant=s["grant"], net=s["net"],
                         eligible=s["eligible"], reason=s["reason"],
                         # ⛔ 試験名を画面に手打ちしないこと（講座ごとに違う）
                         exam=(booking.exam_for(c["code"]) or {}).get("name", ""),
                         dx=booking.dx_skills(c["code"])))
    corp = booking.CORPORATE
    # ⛔ 「カード払いは助成の対象外」を、カードを提供していない日にも出さないこと。
    #    選べない支払方法の注意書きは読み手を迷わせる（2026-08-17）。
    #    ⛔ 渡し忘れるとJinjaが未定義を偽として扱い、Stripeを入れた日に
    #       「カードは対象外」の注意が消えたままになる＝必ず明示的に渡す。
    import payments as _pay
    return render_template(
        "subsidy.html", s=booking.subsidy_for("SP-A"), corp=corp,
        card_enabled=_pay.enabled(),
        q1=booking.corporate_quote(1, corp["included"])[0],
        q2=booking.corporate_quote(1, 20)[0],
        q3=booking.corporate_quote(3, corp["included"])[0],
        cap_person=booking.SUBSIDY["cap_per_person"],
        cap_company=booking.SUBSIDY["cap_per_company"],
        eligible=[r for r in rows if r["eligible"]],
        # ⛔ 「時間で外れたもの」だけを出す。子ども向けは受講者の立場の
        #    問題なので、時間の説明文に混ぜると誤解される
        not_eligible=[r for r in rows if not r["eligible"]
                      and r["code"] not in booking._SUBSIDY_NEVER])


@app.route("/tokutei")
def tokutei():
    # ⛔ 売主と返金の条件をテンプレートに直書きしないこと。講座の売主は
    #    ZebraQuantum で、条件は booking.py が唯一の出どころ（画面・メール・
    #    法定表示が別々の答えを出すのを防ぐ）
    import booking
    # ⛔ 価格帯も直書きしないこと（2026-08-17 に ¥228,000 が残っていた）。実価格から出す。
    _p = [c['price'] for c in booking.COURSES]
    price_range = '¥{:,}〜¥{:,}'.format(min(_p), max(_p))
    # ⛔ 決済手段を直書きしないこと（2026-08-17 実害）。カードの鍵が入っていないのに
    #    法定表示だけが「クレジットカード決済（VISA…）」と掲げていた＝提供していない
    #    支払方法を表示していた。実際の設定（payments.enabled）から出す。
    import payments
    return render_template("tokutei.html", seller=booking.SELLER,
                           cancel_policy=booking.CANCEL_POLICY,
                           extra_cost_note=booking.EXTRA_COST_NOTE,
                           price_range=price_range,
                           card_enabled=payments.enabled(),
                           delivery_note=booking.DELIVERY_NOTE)


@app.route("/sitemap.xml")
def sitemap():
    return send_file("static/sitemap.xml", mimetype="application/xml")


@app.route("/robots.txt")
def robots():
    return send_file("static/robots.txt", mimetype="text/plain")


@app.route("/llms.txt")
def llms_txt():
    """AIの回答に引用されるための要約ファイル（llms.txt）。

    検索の入口がAIの回答に移り、ユーザーはAIが挙げた名前から流入する。
    HTMLを読ませるより、何の団体で・どの講座が・いくらで・何時間かを
    機械が読める1枚にまとめたほうが正確に引用される。
    金額・時間は各ページの掲載値と一致させること（食い違うと誤案内になる）。
    """
    return send_file("static/llms.txt", mimetype="text/plain")


@app.context_processor
def inject_antispam():
    """全テンプレートにスパム対策の材料を渡す。

    ⛔ ここを外すとフォームの隠しフィールドが空になり、
       サーバー側の署名チェックで**正規の送信が全部落ちる**。
    """
    import antispam
    return {'form_ts': antispam.issue_token(),
            'hcaptcha_sitekey': antispam.sitekey(),
            'honeypot_field': antispam.HONEYPOT_FIELD}


@app.route("/healthz")
def healthz():
    """稼働確認に加えて、申込を受け取れる状態かどうかを返す。

    ページが200で開いてもメールの設定が無ければ申込は届かない。
    それを外から検知できるようにする（SoloOSの申込導線カナリアが毎時見る）。
    秘密は出さない。設定の有無と受付件数だけ。
    """
    from flask import jsonify
    from inquiry_store import count_inquiries
    # ⛔ この関数は他の import をすべて関数内で行っている。booking もここで
    #    取ること（外にあると思い込むと NameError で /healthz ごと落ちる）
    import booking
    # サイトから送れるのはHTTPのAPI（Resend）だけ。
    # ⛔ SMTPは書かない。Railwayが外向きSMTPを遮断しており必ず失敗する
    #    （2026-08-06実測）。送れなかったぶんは SoloOS が予備で拾う。
    mailer_kind = "resend" if os.environ.get("RESEND_API_KEY") else "missing"
    mailer = mailer_kind != "missing"
    try:
        saved = count_inquiries()
    except Exception:
        saved = None
    # 鍵の有無だけでは足りない。設定済みでも日次上限などで実際には
    # 送れていないことがある（2026-08-04に発生）。直近の失敗も返す。
    try:
        from solo_ceo import LAST_MAIL_ERROR
        mail_error = LAST_MAIL_ERROR.get("kind")
        mail_error_at = LAST_MAIL_ERROR.get("at")
    except Exception:
        mail_error = mail_error_at = None
    return jsonify({
        "status": "ok",
        "mailer": "configured" if mailer else "missing",
        "mailer_kind": mailer_kind,
        "mail_last_error": mail_error,
        "mail_last_error_at": mail_error_at,
        "inquiries_saved": saved,
        # ⛔ 「入ったかどうか」を推測で済ませないこと（2026-08-17）。振込先が
        #    未設定だと請求書が1枚も出せず、しかも申込は普通に入り続ける
        #    ＝気づかないまま「請求書をお送りします」と約束だけが積み上がる。
        # ⛔ 口座番号そのものは出さないこと。設定できているかだけ返す。
        "seller_bank": ("configured" if (booking.SELLER.get("bank") or "").strip()
                        else "missing"),
        "invoice_no": ("configured" if booking.SELLER.get("invoice_no")
                       else "missing"),
        # スパムで遮断した累計。0のまま増えないなら対策が効いていない疑い。
        "spam_blocked": (lambda: __import__('antispam').counts())(),
        "captcha": "on" if os.environ.get("HCAPTCHA_SECRET") else "off",
    })


# 英語版（/en と /en/*）。日本語版の全ページを /en の下にも出す。必ず全ルートの登録の後で呼ぶ。
from en_pages import register_en_routes  # noqa: E402
register_en_routes(app)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG") == "1")
