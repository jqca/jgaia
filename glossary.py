"""用語集ページの本文を、用語のJSONから作る（JQCA・JGAIAで同じ部品を使う）。

JSONの形：{"site": "...", "terms": [{id, category, term, yomi, english, short, detail, misconception, link}]}
- 50音の並び（読みの1文字目で あ・か・さ… の行に分ける）
- 上に検索の欄と分類のボタン。1語ごとに #id で直接開ける
- 検索エンジン向けに DefinedTermSet の構造化データを出す
"""
import html
import json
import unicodedata

ROWS = [("あ", "あいうえお"), ("か", "かきくけこ"), ("さ", "さしすせそ"), ("た", "たちつてと"),
        ("な", "なにぬねの"), ("は", "はひふへほ"), ("ま", "まみむめも"), ("や", "やゆよ"),
        ("ら", "らりるれろ"), ("わ", "わをん")]

CSS = """
.gl-wrap{max-width:960px;margin:0 auto;padding:0 16px 48px;box-sizing:border-box}
.gl-wrap *{box-sizing:border-box}
.gl-lead{line-height:1.9;color:#333;margin:0 0 1.2em}
.gl-tools{position:sticky;top:0;z-index:5;background:#fff;padding:12px 0 8px;border-bottom:1px solid #e3e6ea}
.gl-search{width:100%;font-size:16px;padding:10px 12px;border:1px solid #c5ccd6;border-radius:8px}
.gl-cats,.gl-kana{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.gl-cats button{font-size:14px;padding:6px 12px;border:1px solid #c5ccd6;border-radius:999px;background:#fff;color:#223;cursor:pointer}
.gl-cats button[aria-pressed="true"]{background:var(--gl-accent);border-color:var(--gl-accent);color:#fff}
.gl-kana a{display:inline-block;min-width:2.2em;text-align:center;font-size:14px;padding:4px 6px;border:1px solid #e3e6ea;border-radius:6px;color:var(--gl-accent);text-decoration:none}
.gl-kana a.off{color:#bbb;pointer-events:none}
.gl-count{font-size:13px;color:#667;margin-top:6px}
.gl-row-h{font-size:1.3rem;font-weight:800;color:var(--gl-accent);border-bottom:2px solid var(--gl-accent);margin:1.6em 0 .6em;padding-bottom:.2em}
.gl-term{border:1px solid #e3e6ea;border-radius:10px;padding:14px 16px;margin:0 0 12px;background:#fff;scroll-margin-top:170px;overflow-wrap:anywhere}
.gl-term:target{border-color:var(--gl-accent);box-shadow:0 0 0 3px rgba(0,0,0,.06)}
.gl-term h3{font-size:1.15rem;margin:0;line-height:1.5;color:#112}
.gl-term h3 a.gl-anchor{color:#aab;text-decoration:none;font-size:.85em;margin-left:.4em}
.gl-meta{font-size:13px;color:#667;margin:2px 0 8px}
.gl-cat{display:inline-block;font-size:12px;padding:1px 8px;border-radius:999px;background:#eef1f5;color:#334;margin-right:6px}
.gl-short{font-weight:700;margin:0 0 6px;line-height:1.7}
.gl-detail{margin:0 0 6px;line-height:1.8;color:#333}
.gl-mis{margin:8px 0 0;padding:8px 10px;background:#fff8e6;border-left:4px solid #e8b100;line-height:1.7;font-size:.95em}
.gl-mis b{margin-right:.3em}
.gl-link{display:inline-block;margin-top:8px;font-size:14px;color:var(--gl-accent)}
.gl-none{display:none;padding:24px;text-align:center;color:#667}
.gl-other{margin-top:2.4em;padding:16px;border-radius:10px;background:#f4f6f9;line-height:1.8}
.gl-other a{color:var(--gl-accent);font-weight:700}
.gl-hidden{display:none}
@media (max-width:600px){.gl-term{padding:12px}.gl-tools{top:0}}
"""

JS = """
(function(){
 var q=document.getElementById('gl-q'),cats=document.querySelectorAll('.gl-cats button'),
     terms=document.querySelectorAll('.gl-term'),rows=document.querySelectorAll('.gl-row'),
     cnt=document.getElementById('gl-count'),none=document.getElementById('gl-none'),cat='';
 function norm(s){return (s||'').toLowerCase().normalize('NFKC').replace(/[\\u30a1-\\u30f6]/g,function(c){return String.fromCharCode(c.charCodeAt(0)-0x60)});}
 function apply(){
  var w=norm(q.value).trim(),n=0;
  terms.forEach(function(t){var ok=(!cat||t.getAttribute('data-cat')===cat)&&(!w||norm(t.getAttribute('data-s')).indexOf(w)>=0);
   t.classList.toggle('gl-hidden',!ok);if(ok)n++;});
  rows.forEach(function(r){r.classList.toggle('gl-hidden',!r.querySelector('.gl-term:not(.gl-hidden)'));});
  cnt.textContent=n+' 語';none.style.display=n?'none':'block';
 }
 q.addEventListener('input',apply);
 cats.forEach(function(b){b.addEventListener('click',function(){cat=b.getAttribute('data-cat');
  cats.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});apply();});});
 if(location.hash){q.value='';}
 apply();
})();
"""


def _kana_row(yomi):
    c = (yomi or " ")[0]
    c = unicodedata.normalize("NFKC", c)
    if "ァ" <= c <= "ヶ":
        c = chr(ord(c) - 0x60)
    base = unicodedata.normalize("NFD", c)[0]
    small = {"ぁ": "あ", "ぃ": "い", "ぅ": "う", "ぇ": "え", "ぉ": "お", "ゃ": "や", "ゅ": "ゆ", "ょ": "よ", "っ": "つ"}
    base = small.get(base, base)
    for head, chars in ROWS:
        if base in chars:
            return head
    return "英数"


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["terms"]


def render(terms, site_url, page_path, title, lead, other_html, accent="#041f4e"):
    """(css, 本文HTML, 構造化データのscriptタグ) を返す。"""
    e = html.escape
    terms = sorted(terms, key=lambda t: unicodedata.normalize("NFKC", t.get("yomi") or t["term"]))
    groups = {}
    for t in terms:
        groups.setdefault(_kana_row(t.get("yomi")), []).append(t)
    order = [h for h, _ in ROWS] + ["英数"]
    cats = []
    for t in terms:
        if t["category"] not in cats:
            cats.append(t["category"])

    out = ['<div class="gl-wrap" style="--gl-accent:%s">' % accent, '<p class="gl-lead">%s</p>' % lead]
    out.append('<div class="gl-tools">')
    out.append('<input id="gl-q" class="gl-search" type="search" placeholder="用語・読み・英語で探す" aria-label="用語を探す">')
    out.append('<div class="gl-cats" role="group" aria-label="分類"><button type="button" data-cat="" aria-pressed="true">すべて</button>')
    for c in cats:
        out.append('<button type="button" data-cat="%s" aria-pressed="false">%s</button>' % (e(c), e(c)))
    out.append('</div><nav class="gl-kana" aria-label="50音">')
    for h in order:
        if h in groups:
            out.append('<a href="#row-%s">%s</a>' % (e(h), e(h)))
        elif h != "英数":
            out.append('<a class="off" aria-disabled="true">%s</a>' % e(h))
    out.append('</nav><div class="gl-count" id="gl-count">%d 語</div></div>' % len(terms))

    for h in order:
        if h not in groups:
            continue
        out.append('<section class="gl-row" id="row-%s"><h2 class="gl-row-h">%s</h2>' % (e(h), e(h)))
        for t in groups[h]:
            s = " ".join([t["term"], t.get("yomi", ""), t.get("english", ""), t.get("short", ""), t.get("detail", ""), t["category"]])
            out.append('<article class="gl-term" id="%s" data-cat="%s" data-s="%s">' % (e(t["id"]), e(t["category"]), e(s)))
            out.append('<h3>%s<a class="gl-anchor" href="#%s" aria-label="この語へのリンク">#</a></h3>' % (e(t["term"]), e(t["id"])))
            meta = '<span class="gl-cat">%s</span>' % e(t["category"])
            if t.get("yomi"):
                meta += "読み：%s" % e(t["yomi"])
            if t.get("english"):
                meta += "　英語：<span lang=\"en\">%s</span>" % e(t["english"])
            out.append('<div class="gl-meta">%s</div>' % meta)
            out.append('<p class="gl-short">%s</p>' % e(t.get("short", "")))
            if t.get("detail"):
                out.append('<p class="gl-detail">%s</p>' % e(t["detail"]))
            if (t.get("misconception") or "").strip():
                out.append('<p class="gl-mis"><b>よくある誤解</b>%s</p>' % e(t["misconception"]))
            if t.get("link"):
                out.append('<a class="gl-link" href="%s">関係するページを見る &rarr;</a>' % e(t["link"]))
            out.append("</article>")
        out.append("</section>")
    out.append('<div class="gl-none" id="gl-none">該当する用語がありません。別のことばで探してください。</div>')
    out.append('<div class="gl-other">%s</div>' % other_html)
    out.append("</div>")
    out.append("<script>%s</script>" % JS)

    url = site_url.rstrip("/") + page_path
    ld = {
        "@context": "https://schema.org", "@type": "DefinedTermSet", "@id": url, "name": title, "url": url,
        "inLanguage": "ja",
        "hasDefinedTerm": [{"@type": "DefinedTerm", "@id": url + "#" + t["id"], "name": t["term"],
                            "alternateName": t.get("english") or None, "description": t.get("short"),
                            "url": url + "#" + t["id"], "inDefinedTermSet": url} for t in terms],
    }
    for d in ld["hasDefinedTerm"]:
        if not d["alternateName"]:
            del d["alternateName"]
    ldtag = '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
    return CSS, "\n".join(out), ldtag
