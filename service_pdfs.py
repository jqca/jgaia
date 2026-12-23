"""サービス紹介PDF（A4横1枚）の「資料をダウンロード」の入口。

2026-12-24 社長のご指示（台帳 729c856bc57b・社内ルール608番）：
  「サービスのページを公開するときは、A4の紹介PDFを同時に出し、ページからダウンロードできるようにする。
    PDFが無いうちは、公開を『済』にしない。」
- PDF は static/downloads/<id>.pdf（作り方：会社フォルダ development/service-pdfs/make_pdfs.py。
  文面は公開中のページの本文だけから作り、数字は照合済み）。
- 入口は2か所：各サービスのページの見出し（最初の </h1>）の直後に「資料をダウンロード（PDF）」のボタン、
  トップページのフッターの前に全サービスの一覧。押せばすぐPDFが開く（お名前・メールの入力は求めない）。
⛔ ページを1枚ずつ書き換えない＝ここ1か所で差し込む（ページを足したら PAGES に1行足す）。
⛔ 無いPDFへのボタンは出さない（ファイルの有無を見てから出す）。
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "static", "downloads")
URL = "/static/downloads/"

# ページ → (PDFのid, 一覧に出す名前)
PAGES = {
    "/ai-evaluation": ("jgaia-ai-evaluation", "生成AI 導入評価サービス"),
    "/ai-staff": ("jgaia-ai-staff", "AI社員の自動立ち上げ"),
    "/dc-planning": ("jgaia-dc-planning", "AIデータセンター計画"),
    "/en/dc-planning": ("jgaia-dc-planning-en", "AI Data Center Planning (English)"),
    "/course": ("jgaia-course", "資格・認定講座"),
    "/vibe-coding": ("jgaia-vibe-coding", "バイブコーディング講座"),
    "/solo-ceo": ("jgaia-solo-ceo", "一人会社AI経営講座"),
    "/solo-ceo/series": ("jgaia-solo-ceo", "一人会社AI経営講座"),
    "/solo-ceo/series/secretary": ("jgaia-solo-ceo-secretary", "一人会社AI経営講座 部門別編 秘書編"),
    "/solo-ceo/series/sales": ("jgaia-solo-ceo-sales", "一人会社AI経営講座 部門別編 営業編"),
    "/solo-ceo/series/accounting": ("jgaia-solo-ceo-accounting", "一人会社AI経営講座 部門別編 経理編"),
    "/solo-ceo/series/research": ("jgaia-solo-ceo-research", "一人会社AI経営講座 部門別編 研究開発編"),
    "/solo-ceo/series/process": ("jgaia-solo-ceo-process", "一人会社AI経営講座 部門別編 工程管理編"),
    "/solo-ceo/landlord": ("jgaia-solo-ceo-landlord", "一人会社AI経営講座 業種別 大家さん編"),
    "/security-diagnosis": ("jgaia-security-diagnosis", "Webサイト健全性診断"),
    "/kids/robot-kit": ("jgaia-robot-kit", "声で動かすロボットキット"),
}

_BTN_STYLE = ("display:inline-block;margin:16px 0 16px;padding:10px 20px;border-radius:999px;"
              "background:#fff;color:#041f4e;border:2px solid #1f5fbf;font-weight:700;"
              "font-size:15px;line-height:1.4;text-decoration:none;box-shadow:0 2px 6px rgba(4,31,78,.12)")


def exists(pid):
    return os.path.isfile(os.path.join(DIR, pid + ".pdf"))


def button(pid, en=False):
    label = "Download the brochure (PDF)" if en else "資料をダウンロード（PDF）"
    return ('<p class="svc-pdf"><a href="%s%s.pdf" target="_blank" rel="noopener" style="%s">'
            '%s</a></p>' % (URL, pid, _BTN_STYLE, label))


def index_section():
    seen, items = set(), []
    for path, (pid, name) in PAGES.items():
        if pid in seen or not exists(pid):
            continue
        seen.add(pid)
        items.append('<li style="margin:0;list-style:none"><a href="%s%s.pdf" target="_blank" rel="noopener" '
                     'style="display:block;padding:12px 14px;border:1px solid #cfd8e6;border-radius:10px;'
                     'background:#fff;color:#041f4e;font-weight:700;text-decoration:none">%s'
                     '<span style="display:block;font-weight:400;font-size:13px;color:#5a6577;margin-top:2px">'
                     'A4・1枚（PDF）</span></a></li>' % (URL, pid, name))
    if not items:
        return ""
    return ('<section id="downloads" style="background:#f7f8fc;padding:48px 20px">'
            '<div style="max-width:1100px;margin:0 auto">'
            '<h2 style="color:#041f4e;font-size:26px;margin:0 0 8px">資料ダウンロード</h2>'
            '<p style="margin:0 0 20px;color:#333">各サービスの紹介資料（A4・1枚）です。'
            'お名前などのご入力なしで、すぐにご覧いただけます。</p>'
            '<ul style="display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px;'
            'padding:0;margin:0">%s</ul></div></section>' % "".join(items))


_H1_END = re.compile(r"</h1\s*>", re.I)
_FOOTER = re.compile(r"<footer\b", re.I)


def inject(path, body):
    """HTML（文字列）にボタン・一覧を差し込んだものを返す。当てはまらなければそのまま。"""
    path = path.rstrip("/") or "/"
    if path == "/":
        sec = index_section()
        m = _FOOTER.search(body)
        if sec and m and 'id="downloads"' not in body:
            return body[:m.start()] + sec + body[m.start():]
        return body
    hit = PAGES.get(path)
    if not hit or not exists(hit[0]) or 'class="svc-pdf"' in body:
        return body
    m = _H1_END.search(body)
    if not m:
        return body
    return body[:m.end()] + button(hit[0], en=path.startswith("/en/")) + body[m.end():]


def register(app):
    @app.after_request
    def _service_pdf_entry(resp):
        try:
            from flask import request
            if (request.method != "GET" or resp.status_code != 200 or resp.direct_passthrough
                    or not (resp.mimetype or "").startswith("text/html")):
                return resp
            body = resp.get_data(as_text=True)
            new = inject(request.path, body)
            if new != body:
                resp.set_data(new)
        except Exception:      # noqa: BLE001  入口の差し込みでページを落とさない
            pass
        return resp
