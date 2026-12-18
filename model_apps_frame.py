# -*- coding: utf-8 -*-
"""模範アプリ（No.1〜No.7）を JGAIA の共通の枠（base.html のヘッダー・フッター）に乗せて出す（2026-12-12 社内ルール276・277番）。

元のHTMLは model_apps_src/ に置く（static の下に単独ページを置かない）。表示のたびに
元のHTMLから <style> と <body> の中身を取り出し、CSS は .ma-app の中だけに効くよう付け替えて
templates/model_app_demo.html（base.html を継承）に流し込む。
旧URL /static/model-apps/<名前>.html は /model-apps/<名前> へ 301 で転送する（JQCAサイトなど外からのリンクを切らない）。
"""
import os
import re
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "model_apps_src")
SRC_EN = os.path.join(HERE, "model_apps_src_en")   # 英語版（/en の下で、同じ名前があればこちらを使う）
NAMES = ("01_schedule", "02_inspection", "03_maintenance", "04_inventory", "05_knowhow",
         "06_quantum_crypto_readiness", "07_cyber_factory",
         "08_agv_swarm", "09_robot_arm", "10_part_design", "11_safety_design", "12_delivery_route", "13_paint_sequence", "14_factory_layout", "15_supply_switch", "16_power_peak", "17_maintenance_crew")
SCOPE = ".ma-app"


def _scope_selector(sel: str) -> str:
    sel = sel.strip()
    if not sel:
        return sel
    if sel in ("html", "body", "html,body", ":root"):
        return SCOPE
    if sel == "*":
        return SCOPE + " *"
    sel = re.sub(r"^(html\s+body|body|html|:root)\b", SCOPE, sel)
    return sel if sel.startswith(SCOPE) else SCOPE + " " + sel


def scope_css(css: str) -> str:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out, i, n = [], 0, len(css)
    while i < n:
        j = css.find("{", i)
        if j < 0:
            break
        head = css[i:j].strip()
        if head.startswith("@media") or head.startswith("@supports"):
            depth, k = 1, j + 1
            while k < n and depth:
                depth += {"{": 1, "}": -1}.get(css[k], 0)
                k += 1
            out.append(head + "{" + scope_css(css[j + 1:k - 1]) + "}")
            i = k
            continue
        k = css.find("}", j)
        body = css[j + 1:k]
        if head.startswith("@"):            # @keyframes 等はそのまま（中の } を数える）
            depth, k = 1, j + 1
            while k < n and depth:
                depth += {"{": 1, "}": -1}.get(css[k], 0)
                k += 1
            out.append(css[i:k])
            i = k
            continue
        out.append(",".join(_scope_selector(s) for s in head.split(",")) + "{" + body + "}")
        i = k + 1
    return "\n".join(out)


@lru_cache(maxsize=40)
def _load(name: str, mtime: float, lang: str = "ja"):
    src_dir = SRC_EN if lang == "en" else SRC
    with open(os.path.join(src_dir, name + ".html"), encoding="utf-8") as f:
        html = f.read()
    with open(os.path.join(SRC, "common.css"), encoding="utf-8") as f:
        common = f.read()
    title = re.search(r"<title>(.*?)</title>", html, re.S)
    styles = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html, re.S))
    body = re.search(r"<body[^>]*>(.*)</body>", html, re.S).group(1)
    body = body.replace('src="common.js"', 'src="/static/model-apps/common.js"')
    body = body.replace('src="three.min.js"', 'src="/static/model-apps/three.min.js"')  # 3D描画（three.js r158・MIT）
    h1 = re.search(r"<h1>(.*?)</h1>", body, re.S)
    return {
        "title": ((title.group(1).split("｜")[0].split(" | ")[0] if lang == "en" else title.group(1).split("｜")[0])
                  if title else name),
        "h1": h1.group(1) if h1 else "",
        "css": scope_css(common + "\n" + styles),
        "body": body,
    }


def demo(name: str):
    if name not in NAMES:
        return None
    from en_pages import is_en
    lang = "ja"
    p = os.path.join(SRC, name + ".html")
    if is_en() and os.path.exists(os.path.join(SRC_EN, name + ".html")):
        lang = "en"
        p = os.path.join(SRC_EN, name + ".html")
    return _load(name, max(os.path.getmtime(p), os.path.getmtime(os.path.join(SRC, "common.css"))), lang)
