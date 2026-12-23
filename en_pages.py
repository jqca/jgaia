"""英語版のページ（/en と /en/*）。日本語版の全ページを、同じ場所に /en を前に付けて出す。

仕組み（2026-12-18 社長「全頁対応しろ」）
- URL：日本語版の各ページ（GET のあるルール）を、そのまま /en を前に付けて登録し直す
  （/solo-ceo → /en/solo-ceo、/ → /en）。見る関数（view）は日本語版と同じものを使う。
- テンプレート：/en の下を開いているときだけ、templates/en/<名前> があればそちらを使う
  （日本語版 templates/<名前> と同じ組み方で、文だけ英語にしたもの）。無ければ日本語版を出す。
  base.html は共通（page_lang で英語のメニュー・フッターに切り替わる）。
- 文がPythonの中にあるページ（講座の一覧など）は、各モジュールの *_en.py に英語の表を置き、
  en_pages.pick(日本語, 英語) で選ぶ。
- 送信（フォーム）や予約の処理は日本語版と同じ。/book・講師用の個別URL・/api は英語版を作らない。
⛔ 日本語版のページを足したら、templates/en/ に同じ名前の英語版を足す（無いと /en の下でも日本語のまま出る）。
"""
import json
import os
import re

from flask import before_render_template, has_request_context, redirect, request

# Pythonの中の日本語の文（料金の単位・キャンセル規定・販売者・講座名など）を、英語ページを描く
# 直前だけ英語に差し替える対応表（日本語の文 → 英語の文）。元の表（booking.SELLER など）は書き換えない。
_STRINGS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "en_strings.json")
try:
    with open(_STRINGS_PATH, encoding="utf-8") as _f:
        EN_STRINGS = json.load(_f)
except FileNotFoundError:
    EN_STRINGS = {}
# 数字や日付が入る文は型で直す（正規表現 → 置き換え）
EN_PATTERNS = [
    (re.compile(r"^1研修 ¥([\d,]+)/名（税込） × 全(\d+)研修$"), r"¥\1 per person per session (tax incl.) × \2 sessions"),
    (re.compile(r"^(\d{4})年(\d{1,2})月(\d{1,2})日（(.)）$"), None),
    (re.compile(r"^(\d{1,2})/(\d{1,2})（(.)）(.*)$"), None),
]
_WD = {"月": "Mon", "火": "Tue", "水": "Wed", "木": "Thu", "金": "Fri", "土": "Sat", "日": "Sun"}
_JA = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
_COLLECT = os.environ.get("EN_COLLECT_FILE")


_CURRENT_KEY = [""]
# 送る値・照合に使う値を持つ変数は訳さない（訳すとフォームの受付・照合が壊れる）
KEEP_KEYS = {"purposes", "purpose", "plans"}


def en_text(value: str) -> str:
    """日本語の文を英語に。対応表・型に無ければそのまま返す。"""
    if value in EN_STRINGS:
        return EN_STRINGS[value]
    m = EN_PATTERNS[0][0].match(value)
    if m:
        return m.expand(EN_PATTERNS[0][1])
    m = EN_PATTERNS[1][0].match(value)
    if m:
        import calendar
        return "{} {}, {} ({})".format(calendar.month_abbr[int(m.group(2))], int(m.group(3)), m.group(1), _WD.get(m.group(4), m.group(4)))
    m = EN_PATTERNS[2][0].match(value)
    if m and not _JA.search(m.group(4)):
        import calendar
        return "{} {} ({}){}".format(calendar.month_abbr[int(m.group(1))], int(m.group(2)), _WD.get(m.group(3), m.group(3)), m.group(4))
    if _COLLECT and _JA.search(value):
        with open(_COLLECT, "a", encoding="utf-8") as f:
            f.write(json.dumps({"path": request.path if has_request_context() else "", "key": _CURRENT_KEY[0], "s": value}, ensure_ascii=False) + "\n")
    return value


def _translate(value, depth=0):
    if depth > 6:
        return value
    if isinstance(value, str):
        return en_text(value) if _JA.search(value) else value
    if isinstance(value, dict):
        return {k: _translate(v, depth + 1) for k, v in value.items()}
    if isinstance(value, list):
        return [_translate(v, depth + 1) for v in value]
    if isinstance(value, tuple):
        return tuple(_translate(v, depth + 1) for v in value)
    return value

# 英語版を作らないURL（処理専用・社内用・本人宛ての個別URL）
SKIP_PREFIXES = ("/api", "/static", "/admin", "/en", "/healthz", "/book", "/instructor/schedule",
                 "/instructor/verify", "/yt/", "/sitemap.xml", "/robots.txt", "/llms.txt", "/stripe",
                 "/webhook", "/glossary", "/dc-planning", "/faq")

# 12/18 未明に作った要約ページの旧URL → 全訳したページへ
OLD_SUMMARY_PAGES = {
    "/en/about": "/en/company-info",
    "/en/certification": "/en/course",
    "/en/services": "/en/ai-evaluation",
    "/en/membership": "/en/join-us",
}


def is_en() -> bool:
    return has_request_context() and (request.path == "/en" or request.path.startswith("/en/"))


def pick(ja, en):
    """英語ページを出しているときは英語の値、それ以外は日本語の値を返す。"""
    return en if (is_en() and en is not None) else ja


def ja_path_of(path: str) -> str:
    return re.sub(r"^/en(?=/|$)", "", path) or "/"


def register_en_routes(app):
    template_dir = os.path.join(app.root_path, app.template_folder or "templates")
    env = app.jinja_env
    original_get_template = env.get_template

    def get_template(name, parent=None, globals=None):
        if (isinstance(name, str) and is_en() and not name.startswith("en/")
                and os.path.exists(os.path.join(template_dir, "en", name))):
            name = "en/" + name
        return original_get_template(name, parent, globals)

    env.get_template = get_template

    @before_render_template.connect_via(app)
    def _english_context(sender, template, context, **extra):
        if not is_en():
            return
        for key in list(context.keys()):
            if key in ("request", "session", "g", "config", "url_for", "get_flashed_messages"):
                continue
            if key in KEEP_KEYS:
                continue
            value = context[key]
            _CURRENT_KEY[0] = key
            if isinstance(value, (str, dict, list, tuple)):
                context[key] = _translate(value)

    @app.context_processor
    def _language_context():
        query = request.query_string.decode("utf-8", "ignore") if has_request_context() else ""
        suffix = ("?" + query) if query else ""
        if is_en():
            return {"page_lang": "en", "ja_path": ja_path_of(request.path) + suffix}
        if has_request_context():
            return {"en_path": ("/en" if request.path == "/" else "/en" + request.path) + suffix}
        return {}

    for old, new in OLD_SUMMARY_PAGES.items():
        app.add_url_rule(old, "en_old_" + old.rsplit("/", 1)[-1],
                         lambda new=new: redirect(new, code=301))

    for rule in list(app.url_map.iter_rules()):
        if rule.endpoint == "static" or "GET" not in rule.methods:
            continue
        if rule.rule.startswith(SKIP_PREFIXES) or rule.rule in OLD_SUMMARY_PAGES:
            continue
        new_rule = "/en" if rule.rule == "/" else "/en" + rule.rule
        app.add_url_rule(
            new_rule,
            "en__" + rule.endpoint,
            app.view_functions[rule.endpoint],
            methods=sorted(m for m in rule.methods if m not in ("HEAD", "OPTIONS")),
            defaults=rule.defaults,
            strict_slashes=rule.strict_slashes,
        )
    # /en/ でも開けるように
    if "/en/" not in {r.rule for r in app.url_map.iter_rules()}:
        app.add_url_rule("/en/", "en__root_slash", lambda: redirect("/en", code=301))
