"""領収書などの帳票を PDF にする（外部ライブラリなし）。

⛔ reportlab 等を足さないこと（2026-12-05）。Railway の Python の版によっては
   入らず、配備ごと落ちる。帳票は「文字・線・枠」だけで足りるので自前で書く。

日本語は PDF 標準の CID フォント（HeiseiKakuGo-W5／HeiseiMin-W3・
Adobe-Japan1・UniJIS-UCS2-HW-H＝英数字を半角固定幅で組む）を埋め込まずに使う。Acrobat・Chrome・
macOS プレビューはいずれも OS の日本語フォントで表示する。
⛔ 基本多言語面の外の文字（絵文字など）は出せない＝'〓' に置き換える。
"""

A4 = (595.28, 841.89)          # pt（横・縦）

_FONTS = {'G': 'HeiseiKakuGo-W5', 'M': 'HeiseiMin-W3'}


def _hex(text):
    out = []
    for ch in str(text):
        cp = ord(ch)
        if cp > 0xFFFF:
            cp = 0x3013            # 〓
        out.append('%04X' % cp)
    return '<' + ''.join(out) + '>'


def text_width(text, size):
    """だいたいの文字幅（pt）。全角＝1em・半角＝0.5em で数える。"""
    w = 0.0
    for ch in str(text):
        w += 0.5 if ord(ch) < 0x2E80 or 0xFF61 <= ord(ch) <= 0xFF9F else 1.0
    return w * size


class Page:
    """座標は左下原点ではなく **左上原点**（帳票は上から書くので読みやすい）。"""

    def __init__(self, size=A4):
        self.w, self.h = size
        self.ops = []

    def text(self, x, y, s, size=10.5, font='G', align='left'):
        if align == 'right':
            x -= text_width(s, size)
        elif align == 'center':
            x -= text_width(s, size) / 2
        self.ops.append('BT /F%s %.2f Tf %.2f %.2f Td %s Tj ET'
                        % (font, size, x, self.h - y, _hex(s)))

    def line(self, x1, y1, x2, y2, width=0.6):
        self.ops.append('%.2f w %.2f %.2f m %.2f %.2f l S'
                        % (width, x1, self.h - y1, x2, self.h - y2))

    def rect(self, x, y, w, h, width=0.6, fill=None):
        if fill is not None:
            self.ops.append('%.3f g %.2f %.2f %.2f %.2f re f 0 g'
                            % (fill, x, self.h - y - h, w, h))
        if width:
            self.ops.append('%.2f w %.2f %.2f %.2f %.2f re S'
                            % (width, x, self.h - y - h, w, h))

    def stream(self):
        return '\n'.join(self.ops).encode('latin-1')


def build(pages, title=''):
    """Page のリストから PDF のバイト列を作る。"""
    objs = []                                   # 1始まりの番号 = index+1

    def add(body):
        objs.append(body)
        return len(objs)

    cat = add(None)
    pages_id = add(None)
    font_ids = {}
    for key, base in _FONTS.items():
        desc = add(('<< /Type /FontDescriptor /FontName /%s /Flags 6 '
                    '/FontBBox [-150 -331 1149 920] /ItalicAngle 0 /Ascent 880 '
                    '/Descent -120 /CapHeight 737 /StemV 93 >>' % base).encode())
        cid = add(('<< /Type /Font /Subtype /CIDFontType0 /BaseFont /%s '
                   '/CIDSystemInfo << /Registry (Adobe) /Ordering (Japan1) '
                   '/Supplement 2 >> /FontDescriptor %d 0 R /DW 1000 '
                   '/W [1 95 500 231 632 500] >>' % (base, desc)).encode())
        font_ids[key] = add(('<< /Type /Font /Subtype /Type0 /BaseFont /%s-UniJIS-UCS2-HW-H '
                             '/Encoding /UniJIS-UCS2-HW-H /DescendantFonts [%d 0 R] >>'
                             % (base, cid)).encode())
    fonts = ' '.join('/F%s %d 0 R' % (k, v) for k, v in font_ids.items())
    kids = []
    for p in pages:
        data = p.stream()
        sid = add(b'<< /Length %d >>\nstream\n' % len(data) + data + b'\nendstream')
        kids.append(add(('<< /Type /Page /Parent %d 0 R /MediaBox [0 0 %.2f %.2f] '
                         '/Resources << /Font << %s >> >> /Contents %d 0 R >>'
                         % (pages_id, p.w, p.h, fonts, sid)).encode()))
    objs[cat - 1] = ('<< /Type /Catalog /Pages %d 0 R >>' % pages_id).encode()
    objs[pages_id - 1] = ('<< /Type /Pages /Kids [%s] /Count %d >>'
                          % (' '.join('%d 0 R' % k for k in kids), len(kids))).encode()
    info = add(('<< /Title %s /Producer (JGAIA) >>' % _hex('﻿' + title)
                if title else '<< /Producer (JGAIA) >>').encode())

    out = bytearray(b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n')
    offsets = []
    for i, body in enumerate(objs, 1):
        offsets.append(len(out))
        out += b'%d 0 obj\n' % i + body + b'\nendobj\n'
    xref = len(out)
    out += b'xref\n0 %d\n0000000000 65535 f \n' % (len(objs) + 1)
    for off in offsets:
        out += b'%010d 00000 n \n' % off
    out += (b'trailer\n<< /Size %d /Root %d 0 R /Info %d 0 R >>\nstartxref\n%d\n%%%%EOF\n'
            % (len(objs) + 1, cat, info, xref))
    return bytes(out)


def _yen(n):
    return '¥{:,}'.format(int(n or 0))


def receipt_pdf(d):
    """領収書（booking.receipt_data の戻り値）を A4 縦 1枚の PDF にする。

    ⛔ ここで金額を計算し直さないこと。receipt_data が出した数字だけを書く。
    """
    p = Page()
    L, R = 56, p.w - 56
    p.text(p.w / 2, 92, '領 収 書', size=24, font='M', align='center')
    p.text(R, 128, '領収書番号　' + d['領収書番号'], size=9.5, align='right')
    p.text(R, 143, '発行日　' + d['発行日'], size=9.5, align='right')

    # 宛名（会社名があれば2行）
    y = 178
    if d.get('支払者会社名'):
        p.text(L, y, d['支払者会社名'], size=13)
        y += 22
    p.text(L, y, '{}　様'.format(d['支払者氏名']), size=15)
    p.line(L, y + 8, L + 300, y + 8, width=0.8)

    # 金額
    y += 44
    p.rect(L, y, R - L, 54, width=1.0, fill=0.95)
    p.text(L + 18, y + 33, '金額', size=12)
    p.text(R - 18, y + 37, '{}－（税込）'.format(_yen(d['金額_税込_円'])),
           size=22, font='M', align='right')
    y += 78
    p.text(L, y, '但し　' + d['但し書き'], size=11)
    y += 18
    p.text(L, y, '上記正に領収いたしました。', size=11)

    # 明細
    y += 34
    rows = [
        ('講座名', d['講座名']),
        ('開催日', '・'.join(d.get('開催日') or [])),
        ('人数', '{}名'.format(d.get('人数') or 1)),
        ('お支払日（入金日）', d['支払日']),
        ('お支払方法', d.get('支払方法') or ''),
        ('税抜金額', _yen(d['小計_税抜_円'])),
        ('消費税（{}対象）'.format(d['税率']), _yen(d['消費税_円'])),
        ('合計（税込）', _yen(d['金額_税込_円'])),
    ]
    rh = 24
    p.rect(L, y, R - L, rh * len(rows), width=0.6)
    for i, (k, v) in enumerate(rows):
        top = y + rh * i
        if i:
            p.line(L, top, R, top, width=0.3)
        p.rect(L, top, 130, rh, width=0, fill=0.93)
        p.text(L + 8, top + 16, k, size=9.5)
        # 長い講座名は文字を小さくして1行に収める
        sz = 10.5
        while text_width(v, sz) > (R - L - 150) and sz > 7:
            sz -= 0.5
        p.text(L + 140, top + 16, v, size=sz)
    p.line(L + 130, y, L + 130, y + rh * len(rows), width=0.3)
    y += rh * len(rows) + 16
    if d.get('注記'):
        p.text(L, y, '※ ' + d['注記'], size=8.5)
        y += 14

    # 発行者
    y = max(y + 30, 620)
    x = p.w / 2 + 10
    lines = [(d['発行者'], 12)]
    if d.get('発行者代表'):
        lines.append((d['発行者代表'], 10))
    lines.append((d['発行者所在地'], 9))
    if d.get('登録番号'):
        lines.append(('登録番号　' + d['登録番号'], 9.5))
    if d.get('発行者連絡先'):
        lines.append((d['発行者連絡先'], 9))
    for s, sz in lines:
        while text_width(s, sz) > (R - x) and sz > 6.5:
            sz -= 0.5
        p.text(x, y, s, size=sz)
        y += sz + 7
    if d.get('看板'):
        p.text(x, y + 2, '（{}　認定講座）'.format(d['看板']), size=8.5)
    return build([p], title='領収書 ' + d['領収書番号'])
