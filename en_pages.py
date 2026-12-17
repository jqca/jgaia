"""英語版のページ（/en, /en/*）。

- テンプレートは templates/en_*.html。型は solo_ceo.html＋_solo_ceo_css.html（紺のヒーロー＋白い本文）。
- ヘッダー・フッター・背景は base.html のまま。page_lang="en" を渡すと、base.html が
  メニュー（_nav_en.html・_mobile_nav_en.html）とフッターの文字を英語に切り替える。
- ja_path は「日本語」ボタンの行き先（同じ内容の日本語ページ）。
- 内容の正は日本語版の各ページ（2026-12-18 時点）。数字を変えたら日本語版と両方直す。
"""
from flask import render_template

# (URL, テンプレート, 日本語版のURL)
EN_PAGES = [
    ("/en", "en_index.html", "/"),
    ("/en/about", "en_about.html", "/company-info"),
    ("/en/certification", "en_certification.html", "/course"),
    ("/en/services", "en_services.html", "/ai-evaluation"),
    ("/en/membership", "en_membership.html", "/join-us"),
    ("/en/contact", "en_contact.html", "/contact"),
]


def register_en_routes(app):
    for rule, template, ja_path in EN_PAGES:
        def view(template=template, ja_path=ja_path):
            return render_template(template, page_lang="en", ja_path=ja_path)
        endpoint = "en_" + (rule.strip("/").replace("/", "_") or "index")
        app.add_url_rule(rule, endpoint, view)
        # 末尾に / を付けたURLでも開けるようにする
        app.add_url_rule(rule + "/", endpoint + "_slash", view)
