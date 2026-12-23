"""「よくあるご質問」まとめページの本文を、問いと答えのJSONから作る（JQCA・JGAIAで同じ部品を使う）。

JSONの形：{"site": "...", "sections": [{"key", "label", "url", "items": [{"q", "a_html"}]}]}
- 文は各ページで公開している問いと答えをそのまま集めたもの（書き換え・要約をしない）
- 元のページ（講座ごと）に分けて並べ、上に検索の欄と、元ページへの目次
- 1問ずつ #id で直接開ける・検索エンジン向けに FAQPage の構造化データを出す
2026-12-24 社長「はい」（相談962cdb8b7e6e）で公開。
"""
import html
import json
import re

CSS = """
.fq-wrap{max-width:960px;margin:0 auto;padding:0 16px 48px;box-sizing:border-box}
.fq-wrap *{box-sizing:border-box}
.fq-lead{line-height:1.9;color:#333;margin:0 0 1.2em}
.fq-tools{position:sticky;top:0;z-index:5;background:#fff;padding:12px 0 8px;border-bottom:1px solid #e3e6ea}
.fq-search{width:100%;font-size:16px;padding:10px 12px;border:1px solid #c5ccd6;border-radius:8px}
.fq-toc{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.fq-toc a{display:inline-block;font-size:13px;padding:5px 11px;border:1px solid #c5ccd6;border-radius:999px;color:var(--fq-accent);text-decoration:none;background:#fff}
.fq-count{font-size:13px;color:#667;margin-top:6px}
.fq-sec{scroll-margin-top:150px}
.fq-sec-h{font-size:1.25rem;font-weight:800;color:var(--fq-accent);border-bottom:2px solid var(--fq-accent);margin:1.8em 0 .3em;padding-bottom:.2em;line-height:1.5}
.fq-src{font-size:13px;color:#667;margin:0 0 .8em}
.fq-src a{color:var(--fq-accent)}
.fq-item{border:1px solid #e3e6ea;border-radius:10px;margin:0 0 10px;background:#fff;scroll-margin-top:150px;overflow-wrap:anywhere}
.fq-item:target{border-color:var(--fq-accent);box-shadow:0 0 0 3px rgba(0,0,0,.06)}
.fq-item summary{cursor:pointer;font-weight:700;padding:14px 16px 14px 44px;position:relative;line-height:1.6;list-style:none;color:#112}
.fq-item summary::-webkit-details-marker{display:none}
.fq-item summary::before{content:"Q";position:absolute;left:14px;top:12px;font-weight:800;color:var(--fq-accent);font-size:1.1em}
.fq-item summary::after{content:"＋";position:absolute;right:14px;top:12px;color:#99a}
.fq-item[open] summary::after{content:"－"}
.fq-a{padding:0 16px 14px 44px;line-height:1.85;color:#333;position:relative}
.fq-a::before{content:"A";position:absolute;left:14px;top:0;font-weight:800;color:#c0392b;font-size:1.1em}
.fq-a p{margin:0 0 .6em}
.fq-a ul,.fq-a ol{margin:0 0 .6em 1.2em;padding:0}
.fq-a a{color:var(--fq-accent);text-decoration:underline}
.fq-none{display:none;padding:24px;text-align:center;color:#667}
.fq-other{margin-top:2.4em;padding:16px;border-radius:10px;background:#f4f6f9;line-height:1.8}
.fq-other a{color:var(--fq-accent);font-weight:700}
.fq-hidden{display:none}
@media (max-width:600px){.fq-item summary{padding:12px 36px 12px 40px}.fq-a{padding:0 12px 12px 40px}}
"""

JS = """
<script>
(function(){
 var q=document.getElementById('fq-q'),items=document.querySelectorAll('.fq-item'),
     secs=document.querySelectorAll('.fq-sec'),cnt=document.getElementById('fq-count'),none=document.getElementById('fq-none');
 function norm(s){return (s||'').toLowerCase().normalize('NFKC').replace(/[\\u30a1-\\u30f6]/g,function(c){return String.fromCharCode(c.charCodeAt(0)-0x60)});}
 function apply(){
  var w=norm(q.value).trim(),n=0;
  items.forEach(function(t){var ok=!w||norm(t.textContent).indexOf(w)>=0;
   t.classList.toggle('fq-hidden',!ok);if(ok){n++;if(w)t.open=true;}});
  secs.forEach(function(s){s.classList.toggle('fq-hidden',!s.querySelector('.fq-item:not(.fq-hidden)'));});
  cnt.textContent=n+' 問';none.style.display=n?'none':'block';
 }
 q.addEventListener('input',apply);
 function openHash(){var h=location.hash&&document.getElementById(decodeURIComponent(location.hash.slice(1)));
  if(h&&h.tagName==='DETAILS')h.open=true;}
 window.addEventListener('hashchange',openHash);openHash();apply();
})();
</script>
"""


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["sections"]


def _plain(a_html):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", a_html))).strip()


def render(sections, site_url, page_path, title, lead, other_html, accent="#041f4e"):
    """(css, body, ld) を返す。body は検索欄・目次・各問い。ld は FAQPage の構造化データ。"""
    total = sum(len(s["items"]) for s in sections)
    e = html.escape
    out = ['<div class="fq-wrap" style="--fq-accent:%s">' % accent,
           '<p class="fq-lead">%s</p>' % lead,
           '<div class="fq-tools"><input id="fq-q" class="fq-search" type="search" '
           'placeholder="ことばで探す（例：料金、申し込み、オンライン）" aria-label="よくあるご質問を探す">',
           '<nav class="fq-toc" aria-label="講座・ページごとの目次">']
    for s in sections:
        out.append('<a href="#%s">%s</a>' % (e(s["key"]), e(s["label"])))
    out.append('</nav><div class="fq-count" id="fq-count">%d 問</div></div>' % total)
    ld_items = []
    for s in sections:
        out.append('<section class="fq-sec" id="%s"><h2 class="fq-sec-h">%s</h2>' % (e(s["key"]), e(s["label"])))
        out.append('<p class="fq-src">元のページ：<a href="%s">%s</a></p>' % (e(s["url"]), e(s["url"])))
        for i, it in enumerate(s["items"], 1):
            qid = "%s-%d" % (s["key"], i)
            out.append('<details class="fq-item" id="%s"><summary>%s</summary><div class="fq-a">%s</div></details>'
                       % (e(qid), e(it["q"]), it["a_html"]))
            ld_items.append({"@type": "Question", "name": it["q"],
                             "acceptedAnswer": {"@type": "Answer", "text": _plain(it["a_html"])}})
        out.append('</section>')
    out.append('<div class="fq-none" id="fq-none">見つかりませんでした。ことばを変えてお試しください。</div>')
    out.append('<div class="fq-other">%s</div>' % other_html)
    out.append(JS)
    out.append('</div>')
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "@id": site_url + page_path,
          "name": title, "url": site_url + page_path, "inLanguage": "ja", "mainEntity": ld_items}
    ld_tag = '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
    return CSS, "\n".join(out), ld_tag
