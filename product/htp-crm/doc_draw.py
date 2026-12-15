"""Hình minh họa: an elevation drawing of each hạng mục for the customer
documents (báo giá xlsx, hóa đơn, biên nhận), in the style of the nhôm kính
quote Hughie picked on 18/11/2026: mặt đứng seen from outside, W / H
dimension lines, and each leaf's opening lines meeting at its hinge side.

One drawing routine, two outputs, so every document shows the same picture:
inline SVG for the HTML pages (coloured by the .dw-* rules in app.css) and a
PNG from Pillow for the xlsx (xlsx can't carry SVG portably). The W / H labels
are strokes, not text, so no font file is needed on the VPS.

What gets drawn, from the hạng mục's product / công nghệ / mẫu / ghi chú / size:
  cua_cuon            hộp lô cuốn, ray, nan, thanh đáy
  cua_keo             ray trên / dưới, thanh U; "Có lá" closed, "Không lá" chéo
  nhom_kinh, xingfa   by its kiểu cửa (pricing.NK_KIEU): cửa đi / cửa sổ mở quay,
                      mở trượt, xếp trượt, cửa sổ mở hất (1–8 cánh), vách kính
                      cố định, cửa kính bản lề sàn (+ vách bên), lan can kính
                      cầu thang / ban công (tay vịn, kẹp or máng)
  "composite" in công nghệ (nhôm kính kiểu or a khác line): solid cánh, 2 panels
Anything else (khác, phụ kiện, a line with no kích thước) gets no drawing, and
a document whose lines have none leaves the Hình minh họa column out.
"""
import html
import io
import math
import re

from PIL import Image, ImageDraw

from pricing import NK_KIEU

# PNG colours. The SVG takes the same values from the --dw-* tokens in
# app.css; keep the two in step.
_RGB = {"ink": (55, 71, 79), "al": (198, 207, 213), "glass": (220, 233, 244),
        "swing": (96, 125, 139), "dim": (84, 98, 110), "slat": (228, 233, 237),
        "line": (138, 153, 166)}
_OUTLINE = 0.8  # px, around every filled shape

_CANH = re.compile(r"(\d)\s*cánh")


def spec_for(item: dict) -> dict | None:
    """What to draw for one hạng mục, or None. A nhôm kính line picked by its
    kiểu cửa (24/11/2026) is drawn as named. An older line ("Nhôm Việt" /
    "Cửa đi 1.4ly") says door / sổ / vách in its mẫu, and the family wrote the
    rest in ghi chú ("cửa sổ lùa 2 cánh"). Leaf count: an explicit "N cánh",
    else the width (a leaf is rarely wider than ~1.1m on a cửa đi, ~0.85m on a sổ)."""
    w, h = item.get("ngang_mm") or 0, item.get("cao_mm") or 0
    if w <= 0 or h <= 0:
        return None
    product = item.get("product")
    mau = (item.get("mau") or "").lower()
    cong_nghe = (item.get("cong_nghe") or "").lower()
    notes = " ".join(str(item.get(k) or "") for k in ("ghi_chu", "description")).lower()
    if product == "cua_cuon":
        return {"kind": "cuon", "w": w, "h": h}
    if product == "cua_keo":
        return {"kind": "keo", "w": w, "h": h, "la": cong_nghe.startswith("có lá")}
    composite = "composite" in cong_nghe  # the nhôm kính kiểu, or a khác line named so
    if product not in ("nhom_kinh", "xingfa") and not composite:
        return None
    kieu = item.get("cong_nghe") in NK_KIEU
    what = cong_nghe if kieu else f"{cong_nghe} {mau} {notes}"  # what the line says it is
    m = _CANH.search(f"{what} {notes}")
    n = int(m.group(1)) if m and 1 <= int(m.group(1)) <= 8 else None
    if composite:
        return {"kind": "composite", "w": w, "h": h, "n": min(n, 2) if n else 1 if w <= 1100 else 2}
    if "lan can" in what:
        return {"kind": "lan_can", "w": w, "h": h, "thang": "ban công" not in what,
                "mang": "máng" in mau}
    if "bản lề sàn" in what:  # 1–2 cánh swing; any width past them is vách bên
        return {"kind": "san", "w": w, "h": h, "n": min(n, 2) if n else 1 if w <= 1100 else 2}
    head = cong_nghe if kieu else mau  # 'cửa đi …' / 'cửa sổ …' / 'vách …'
    if kieu and head.startswith("kính"):  # a tấm kính cường lực: one plain pane
        return {"kind": "vach", "w": w, "h": h, "n": 1}
    if head.startswith("vách") or (not head and "vách" in notes):
        return {"kind": "vach", "w": w, "h": h, "n": n or max(1, math.ceil(w / 1200))}
    if head.startswith("cửa sổ") or (not head and "cửa sổ" in notes):
        door = False
    elif head.startswith("cửa đi") or (not head and "cửa đi" in notes):
        door = True
    else:  # Maxpro "Hệ 55", or a hand-priced line with no mẫu: go by height
        door = h >= 1800
    if "xếp" in what:
        return {"kind": "xep", "door": door, "w": w, "h": h, "n": n or min(8, max(2, round(w / 800)))}
    if "trượt" in what or "lùa" in what:
        return {"kind": "truot", "door": door, "w": w, "h": h,
                "n": n or (2 if w <= (3000 if door else 2400) else 4)}
    if "hất" in what and not door:
        return {"kind": "hat", "door": False, "w": w, "h": h, "n": n or (1 if w <= 900 else 2)}
    if n is None:
        n = (1 if w <= 1100 else 2 if w <= 2200 else 4) if door else \
            (1 if w <= 850 else 2 if w <= 1700 else 4)
    return {"kind": "di" if door else "so", "w": w, "h": h, "n": n}


def label(spec: dict) -> str:
    """Spoken name of the drawing (SVG aria-label)."""
    kind = spec["kind"]
    if kind in ("di", "so", "san"):
        name = {"di": "Cửa đi", "so": "Cửa sổ", "san": "Cửa kính bản lề sàn"}[kind]
        return f"{name} {spec['n']} cánh"
    if kind in ("truot", "xep", "hat"):
        way = {"truot": "mở trượt", "xep": "xếp trượt", "hat": "mở hất"}[kind]
        return f"{'Cửa đi' if spec['door'] else 'Cửa sổ'} {way} {spec['n']} cánh"
    if kind == "keo":
        return "Cửa kéo có lá" if spec["la"] else "Cửa kéo không lá"
    if kind == "lan_can":
        return "Lan can cầu thang" if spec["thang"] else "Lan can ban công"
    if kind == "composite":
        return f"Cửa đi composite {spec['n']} cánh"
    return {"cuon": "Cửa cuốn", "vach": "Vách kính"}[kind]


def svg(item: dict, w: int = 112, h: int = 86) -> str:
    """Inline <svg> for the HTML documents, or "" when there's nothing to draw."""
    spec = spec_for(item)
    if not spec:
        return ""
    pen = _Svg(w, h)
    _DRAW[spec["kind"]](pen, spec, w, h)
    return pen.done(f"Hình minh họa: {label(spec)}")


def png(item: dict, w: int, h: int, keep: int = 3) -> io.BytesIO | None:
    """PNG for the xlsx: ``w`` × ``h`` display px, stored at ``keep``× so it
    stays sharp in print. None when there's nothing to draw."""
    spec = spec_for(item)
    if not spec:
        return None
    pen = _Png(w, h)
    _DRAW[spec["kind"]](pen, spec, w, h)
    return pen.done(keep)


# ── Pens: the same calls drawn as SVG or as pixels ────────────────────────
class _Svg:
    def __init__(self, w: int, h: int):
        self.w, self.h, self.out = w, h, []

    # Colour attributes too, not just the class: the PDF renderer (weasyprint)
    # doesn't apply app.css to inline SVG. In the browser the CSS overrides them.
    def rect(self, x0, y0, x1, y1, cls):
        paint = (f'fill="rgb{_RGB["ink"]}"' if cls == "ink" else
                 f'fill="rgb{_RGB[cls]}" stroke="rgb{_RGB["ink"]}" stroke-width="{_OUTLINE}"')
        self.out.append(f'<rect class="dw-{cls}" x="{x0:.1f}" y="{y0:.1f}" '
                        f'width="{max(0, x1 - x0):.1f}" height="{max(0, y1 - y0):.1f}" {paint}/>')

    def poly(self, pts, cls):
        """A filled shape that isn't a box (a sloped lan can panel)."""
        paint = (f'fill="rgb{_RGB["ink"]}"' if cls == "ink" else
                 f'fill="rgb{_RGB[cls]}" stroke="rgb{_RGB["ink"]}" stroke-width="{_OUTLINE}"')
        d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.out.append(f'<polygon class="dw-{cls}" points="{d}" {paint}/>')

    def line(self, pts, cls, width):
        d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.out.append(f'<polyline class="dw-{cls}" points="{d}" stroke-width="{width}" '
                        f'fill="none" stroke="rgb{_RGB[cls]}" stroke-linecap="round" '
                        'stroke-linejoin="round"/>')

    def done(self, aria: str) -> str:
        return (f'<svg class="dw" viewBox="0 0 {self.w} {self.h}" width="{self.w}" '
                f'height="{self.h}" role="img" aria-label="{html.escape(aria)}">'
                + "".join(self.out) + "</svg>")


class _Png:
    SS = 6  # drawn 6× large, then scaled down: smooth lines without antialias support

    def __init__(self, w: int, h: int):
        self.w, self.h = w, h
        self.im = Image.new("RGB", (w * self.SS, h * self.SS), "white")
        self.d = ImageDraw.Draw(self.im)

    def rect(self, x0, y0, x1, y1, cls):
        s = self.SS
        box = [round(x0 * s), round(y0 * s), max(round(x0 * s), round(x1 * s)),
               max(round(y0 * s), round(y1 * s))]
        if cls == "ink":
            self.d.rectangle(box, fill=_RGB["ink"])
        else:
            self.d.rectangle(box, fill=_RGB[cls], outline=_RGB["ink"],
                             width=max(1, round(_OUTLINE * s)))

    def poly(self, pts, cls):
        s = self.SS
        xy = [(x * s, y * s) for x, y in pts]
        if cls == "ink":
            self.d.polygon(xy, fill=_RGB["ink"])
        else:
            self.d.polygon(xy, fill=_RGB[cls], outline=_RGB["ink"],
                           width=max(1, round(_OUTLINE * s)))

    def line(self, pts, cls, width):
        s = self.SS
        self.d.line([(x * s, y * s) for x, y in pts], fill=_RGB[cls],
                    width=max(1, round(width * s)), joint="curve")

    def done(self, keep: int) -> io.BytesIO:
        buf = io.BytesIO()
        self.im.resize((self.w * keep, self.h * keep), Image.LANCZOS).save(
            buf, format="PNG", optimize=True)
        buf.seek(0)
        return buf


# ── Shared geometry ───────────────────────────────────────────────────────
_PAD, _GAP = 2.5, 12  # canvas edge; room for the dimension lines + W / H


def _fit(spec, W, H):
    """Place the w × h mm object in the canvas, leaving room for its dimension
    lines below and to the right. -> (x0, y0, x1, y1, px per mm)."""
    s = min((W - 2 * _PAD - _GAP) / spec["w"], (H - 2 * _PAD - _GAP) / spec["h"])
    fw, fh = spec["w"] * s, spec["h"] * s
    x0, y0 = (W - fw - _GAP) / 2, (H - fh - _GAP) / 2
    return x0, y0, x0 + fw, y0 + fh, s


def _glyph(pen, ch, cx, cy, size=5.6):
    """'W' or 'H' as strokes centred on (cx, cy)."""
    w = size * (0.95 if ch == "W" else 0.7)
    x0, y0 = cx - w / 2, cy - size / 2
    if ch == "W":
        pen.line([(x0 + u * w, y0 + v * size)
                  for u, v in ((0, 0), (.22, 1), (.5, .4), (.78, 1), (1, 0))], "dim", 0.9)
    else:
        pen.line([(x0, y0), (x0, y0 + size)], "dim", 0.9)
        pen.line([(x0 + w, y0), (x0 + w, y0 + size)], "dim", 0.9)
        pen.line([(x0, y0 + size / 2), (x0 + w, y0 + size / 2)], "dim", 0.9)


def _dims(pen, x0, y0, x1, y1, hy=None):
    """W under the drawing, H to its right, with architectural ticks. ``hy`` =
    (top, bottom) when H is only part of the height (a lan can cầu thang)."""
    def tick(x, y):
        pen.line([(x - 1.3, y + 1.3), (x + 1.3, y - 1.3)], "dim", 0.7)

    wy = y1 + 4.5
    for x in (x0, x1):
        pen.line([(x, y1 + 1.2), (x, wy + 1.8)], "dim", 0.5)
    pen.line([(x0, wy), (x1, wy)], "dim", 0.5)
    tick(x0, wy), tick(x1, wy)
    _glyph(pen, "W", (x0 + x1) / 2, wy + 4.6)
    hx = x1 + 4.5
    ht, hb = hy or (y0, y1)
    for y in (ht, hb):
        pen.line([(x1 + 1.2, y), (hx + 1.8, y)], "dim", 0.5)
    pen.line([(hx, ht), (hx, hb)], "dim", 0.5)
    tick(hx, ht), tick(hx, hb)
    _glyph(pen, "H", hx + 4.6, (ht + hb) / 2)


def _leaves(n: int) -> list[str]:
    """Hinge side per leaf, left to right: the left half hangs left, the right
    half right; '*' marks the leaf with the handle / lock (the centre-left
    one). 4 cánh -> ['L', 'L*', 'R', 'R']."""
    left = math.ceil(n / 2)
    out = ["L"] * left + ["R"] * (n - left)
    out[left - 1] += "*"
    return out


# ── The drawings ──────────────────────────────────────────────────────────
def _swing(pen, spec, W, H):
    """Nhôm kính cửa đi / cửa sổ mở quay or mở hất: khung bao, khung cánh,
    kính, opening lines meeting at the hinge side (the top rail of a mở hất), a
    handle on the active leaf (~1m up on a cửa đi, mid-height on a sổ) or on
    the bottom rail of every mở hất cánh."""
    x0, y0, x1, y1, s = _fit(spec, W, H)
    k, c = 2.4, 2.0  # khung bao / khung cánh face, px
    pen.rect(x0, y0, x1, y1, "al")
    ix0, iy0, ix1, iy1 = x0 + k, y0 + k, x1 - k, y1 - k
    leaves = _leaves(spec["n"])
    cw = (ix1 - ix0) / len(leaves)
    for i, leaf in enumerate(leaves):
        lx0, lx1 = ix0 + i * cw, ix0 + (i + 1) * cw
        pen.rect(lx0, iy0, lx1, iy1, "al")
        gx0, gy0, gx1, gy1 = lx0 + c, iy0 + c, lx1 - c, iy1 - c
        pen.rect(gx0, gy0, gx1, gy1, "glass")
        if spec["kind"] == "hat":
            mx = (gx0 + gx1) / 2
            pen.line([(gx0, gy1), (mx, gy0), (gx1, gy1)], "swing", 0.6)
            pen.rect(mx - 3, iy1 - c / 2 - 0.75, mx + 3, iy1 - c / 2 + 0.75, "ink")
            continue
        left = leaf[0] == "L"
        hinge, free = (gx0, gx1) if left else (gx1, gx0)
        pen.line([(free, gy0), (hinge, (gy0 + gy1) / 2), (free, gy1)], "swing", 0.6)
        if leaf.endswith("*"):
            tx = lx1 - c / 2 if left else lx0 + c / 2
            ty = y1 - 1050 * s if spec["kind"] == "di" else (gy0 + gy1) / 2
            ty = min(max(ty, gy0 + 4), gy1 - 4)
            pen.rect(tx - 0.75, ty - 3.5, tx + 0.75, ty + 3.5, "ink")
    _dims(pen, x0, y0, x1, y1)


def _handle_y(spec, s, y1, iy0, iy1):
    """Tay nắm height: ~1m up on a cửa đi, mid-height on a sổ."""
    ty = y1 - 1050 * s if spec["door"] else (iy0 + iy1) / 2
    return min(max(ty, iy0 + 4), iy1 - 4)


def _arrow(pen, xa, xb, y):
    """The slide arrow, head at xb."""
    d = 2.2 if xb > xa else -2.2
    pen.line([(xa, y), (xb, y)], "swing", 0.6)
    pen.line([(xb - d, y - 1.5), (xb, y), (xb - d, y + 1.5)], "swing", 0.6)


def _truot(pen, spec, W, H):
    """Cửa đi / cửa sổ mở trượt (lùa): cánh side by side in the khung bao, an
    arrow on each cánh that slides (both of 2; the middle two of 4, which run
    out behind the outer ones) and its tay nắm on the stile nearest the middle."""
    x0, y0, x1, y1, s = _fit(spec, W, H)
    k, c = 2.4, 2.0
    pen.rect(x0, y0, x1, y1, "al")
    ix0, iy0, ix1, iy1 = x0 + k, y0 + k, x1 - k, y1 - k
    n = spec["n"]
    cw = (ix1 - ix0) / n
    slides = ({0: 1, 1: -1} if n == 2 else {n // 2 - 1: -1, n // 2: 1} if n % 2 == 0
              else {i: -1 for i in range(1, n)})  # cánh -> which way it opens
    for i in range(n):
        lx0, lx1 = ix0 + i * cw, ix0 + (i + 1) * cw
        pen.rect(lx0, iy0, lx1, iy1, "al")
        pen.rect(lx0 + c, iy0 + c, lx1 - c, iy1 - c, "glass")
        if i not in slides:
            continue
        cx, half = (lx0 + lx1) / 2, cw * 0.2
        _arrow(pen, cx - slides[i] * half, cx + slides[i] * half, (iy0 + iy1) / 2)
        tx = lx1 - c / 2 if cx < (x0 + x1) / 2 else lx0 + c / 2
        ty = _handle_y(spec, s, y1, iy0, iy1)
        pen.rect(tx - 0.75, ty - 3.5, tx + 0.75, ty + 3.5, "ink")
    _dims(pen, x0, y0, x1, y1)


def _xep(pen, spec, W, H):
    """Cửa xếp trượt: cánh hinged in pairs that fold against each other along
    the ray. Each pair's opening lines meet at the fold between them, so the
    row reads as the zig-zag it folds into; tay nắm on the last cánh's free edge."""
    x0, y0, x1, y1, s = _fit(spec, W, H)
    k, c = 2.4, 2.0
    pen.rect(x0, y0, x1, y1, "al")
    ix0, iy0, ix1, iy1 = x0 + k, y0 + k, x1 - k, y1 - k
    n = spec["n"]
    cw = (ix1 - ix0) / n
    for i in range(n):
        lx0, lx1 = ix0 + i * cw, ix0 + (i + 1) * cw
        pen.rect(lx0, iy0, lx1, iy1, "al")
        gx0, gy0, gx1, gy1 = lx0 + c, iy0 + c, lx1 - c, iy1 - c
        pen.rect(gx0, gy0, gx1, gy1, "glass")
        fold, free = (gx1, gx0) if i % 2 == 0 else (gx0, gx1)
        pen.line([(free, gy0), (fold, (gy0 + gy1) / 2), (free, gy1)], "swing", 0.6)
    ty = _handle_y(spec, s, y1, iy0, iy1)
    pen.rect(ix1 - c / 2 - 0.75, ty - 3.5, ix1 - c / 2 + 0.75, ty + 3.5, "ink")
    _dims(pen, x0, y0, x1, y1)


def _glare(pen, gx0, gy0, gx1, gy1):
    """Two short strokes across a pane: the mark for fixed glass."""
    cw, gh = gx1 - gx0, gy1 - gy0
    for f in (0, .1):
        pen.line([(gx0 + cw * (.3 + f), gy0 + gh * (.42 + f)),
                  (gx0 + cw * (.52 + f), gy0 + gh * (.28 + f))], "swing", 0.5)


def _vach(pen, spec, W, H):
    """Vách kính: fixed panes in a frame, marked with two glare strokes."""
    x0, y0, x1, y1, s = _fit(spec, W, H)
    k, m = 2.4, 1.6  # frame, mullion
    pen.rect(x0, y0, x1, y1, "al")
    ix0, iy0, iy1 = x0 + k, y0 + k, y1 - k
    n = spec["n"]
    cw = (x1 - k - ix0 - (n - 1) * m) / n
    for i in range(n):
        gx0 = ix0 + i * (cw + m)
        pen.rect(gx0, iy0, gx0 + cw, iy1, "glass")
        _glare(pen, gx0, iy0, gx0 + cw, iy1)
    _dims(pen, x0, y0, x1, y1)


def _san(pen, spec, W, H):
    """Cửa kính bản lề sàn: frameless cường lực. Each cánh swings on the bản lề
    sàn under its hinge edge: kẹp trên and kẹp dưới at those corners, the
    opening lines meeting there, a long tay nắm by the free edge and the khóa
    sàn at its foot. A cánh is at most ~1.1m; the rest of the width is vách bên
    (fixed glass in nẹp U), beside a 1-cánh door or one each side of a 2-cánh."""
    x0, y0, x1, y1, s = _fit(spec, W, H)
    n, w = spec["n"], spec["w"]
    leaf = w / n if w / n <= 1100 else 1000  # mm
    side = w - n * leaf
    panels = [("fix", side / 2)] if side and n == 2 else []
    panels += [(lf, leaf) for lf in _leaves(n)]
    if side:
        panels.append(("fix", side / 2 if n == 2 else side))
    gap = 0.8
    span = x1 - x0 - (len(panels) - 1) * gap
    gx1 = x0 - gap
    for kind, mm in panels:
        gx0 = gx1 + gap
        gx1 = gx0 + span * mm / w
        pen.rect(gx0, y0, gx1, y1, "glass")
        if kind == "fix":
            pen.rect(gx0, y0, gx1, y0 + 1.3, "al")
            pen.rect(gx0, y1 - 1.3, gx1, y1, "al")
            _glare(pen, gx0, y0, gx1, y1)
            continue
        left = kind[0] == "L"
        hinge, free = (gx0, gx1) if left else (gx1, gx0)
        pen.line([(free, y0), (hinge, (y0 + y1) / 2), (free, y1)], "swing", 0.6)
        kx = gx0 if left else gx1 - 5
        pen.rect(kx, y0, kx + 5, y0 + 2.6, "ink")  # kẹp trên
        pen.rect(kx, y1 - 2.6, kx + 5, y1, "ink")  # kẹp dưới, on the bản lề sàn
        tx, half = (gx1 - 3 if left else gx0 + 3), (y1 - y0) * .16
        pen.rect(tx - 0.7, (y0 + y1) / 2 - half, tx + 0.7, (y0 + y1) / 2 + half, "ink")
        pen.rect(tx - 1.2, y1 - 2, tx + 1.2, y1, "ink")  # khóa sàn
    _dims(pen, x0, y0, x1, y1)


_THANG = 0.6  # a cầu thang's rise per run, as drawn (~31°)


def _lan_can(pen, spec, W, H):
    """Lan can kính: cường lực panels about 1m wide with a hairline gap, held at
    the foot by kẹp (two a panel) or standing in the máng of a "Máng cover",
    under a tay vịn running the whole length. On a cầu thang the run climbs
    over the bậc, so the panels are parallelograms and H is the railing height."""
    w, h = spec["w"], spec["h"]
    rise = w * _THANG if spec["thang"] else 0
    x0, y0, x1, y1, s = _fit({"w": w, "h": h + rise}, W, H)
    k = rise * s / (x1 - x0)  # px of climb per px of run

    def base(x):  # the bậc nosing line on a cầu thang, the sàn on a ban công
        return y1 - (x - x0) * k

    def band(xa, xb, top, bottom):  # a slab from ``bottom`` to ``top`` px above base()
        return [(xa, base(xa) - top), (xb, base(xb) - top),
                (xb, base(xb) - bottom), (xa, base(xa) - bottom)]

    hp, rail, foot = h * s, max(2.4, 55 * s), max(2.6, 90 * s)
    if spec["thang"]:
        steps = max(3, round(w / 300))
        t = (x1 - x0) / steps
        pts = [(x0, y1)]
        for i in range(1, steps + 1):
            pts += [(x0 + i * t, y1 - (i - 1) * t * k), (x0 + i * t, y1 - i * t * k)]
        pen.line(pts, "line", 0.6)
    else:
        pen.line([(x0 - 2, y1), (x1 + 2, y1)], "line", 0.6)
    n = max(1, round(w / 1000))
    pw = (x1 - x0) / n
    for i in range(n):
        gx0, gx1 = x0 + i * pw + 0.4, x0 + (i + 1) * pw - 0.4
        pen.poly(band(gx0, gx1, hp - rail * 0.5, foot), "glass")
        if not spec["mang"]:
            for f in (0.25, 0.75):
                kx = gx0 + (gx1 - gx0) * f
                pen.rect(kx - 1.1, base(kx) - foot - 1.4, kx + 1.1, base(kx), "ink")
    if spec["mang"]:
        pen.poly(band(x0, x1, foot + 1.2, 0), "al")
    pen.poly(band(x0 - 1, x1 + 1, hp, hp - rail), "ink")  # tay vịn
    _dims(pen, x0, y0, x1, y1, hy=(base(x1) - hp, base(x1)))


def _cuon(pen, spec, W, H):
    """Cửa cuốn: hộp lô cuốn across the top, ray each side, nan, thanh đáy
    with its khóa."""
    x0, y0, x1, y1, s = _fit(spec, W, H)
    box, rail, day = max(5.0, 320 * s), max(1.8, 55 * s), max(2.4, 60 * s)
    pen.rect(x0, y0 + box, x0 + rail, y1, "al")
    pen.rect(x1 - rail, y0 + box, x1, y1, "al")
    cx0, cx1 = x0 + rail, x1 - rail
    pen.rect(cx0, y0 + box, cx1, y1 - day, "slat")
    pitch = max(2.6, 85 * s)
    y = y0 + box + pitch
    while y < y1 - day - 0.8:
        pen.line([(cx0, y), (cx1, y)], "line", 0.45)
        y += pitch
    pen.rect(cx0, y1 - day, cx1, y1, "al")
    mx = (cx0 + cx1) / 2
    pen.rect(mx - 2.2, y1 - day * .72, mx + 2.2, y1 - day * .28, "ink")
    pen.rect(x0, y0, x1, y0 + box, "al")
    _dims(pen, x0, y0, x1, y1)


def _keo(pen, spec, W, H):
    """Cửa kéo: ray trên / dưới, thanh U at a ~11cm pitch; "Có lá" closes the
    gaps with lá, "Không lá" shows the crossed chéo."""
    x0, y0, x1, y1, s = _fit(spec, W, H)
    tr, bw = max(2.0, 45 * s), 1.5
    iy0, iy1 = y0 + tr, y1 - tr
    n = max(2, round((x1 - x0 - bw) / max(6.5, 115 * s)))
    pitch = (x1 - x0 - bw) / n
    for j in range(n):
        gx0, gx1 = x0 + j * pitch + bw, x0 + (j + 1) * pitch
        if spec["la"]:
            pen.rect(gx0, iy0, gx1, iy1, "al")
            continue
        cell, y = (gx1 - gx0) * 2.2, iy0
        while y < iy1 - 0.5:
            yb = min(y + cell, iy1)
            pen.line([(gx0, y), (gx1, yb)], "line", 0.5)
            pen.line([(gx1, y), (gx0, yb)], "line", 0.5)
            y += cell
    for j in range(n + 1):
        bx = x0 + j * pitch
        pen.rect(bx, iy0, bx + bw, iy1, "al")
    my = (iy0 + iy1) / 2
    pen.rect(x1 - bw - 2.4, my - 3, x1 - bw - 0.8, my + 3, "ink")
    pen.rect(x0, y0, x1, iy0, "al")
    pen.rect(x0, iy1, x1, y1, "al")
    _dims(pen, x0, y0, x1, y1)


def _composite(pen, spec, W, H):
    """Cửa đi composite: khung bao and a solid cánh (no kính) with two raised
    panels, opening lines meeting at the hinge side, tay nắm ~1m up."""
    x0, y0, x1, y1, s = _fit(spec, W, H)
    k = 2.4
    pen.rect(x0, y0, x1, y1, "al")
    ix0, iy0, ix1, iy1 = x0 + k, y0 + k, x1 - k, y1 - k
    leaves = _leaves(spec["n"])
    cw = (ix1 - ix0) / len(leaves)
    for i, leaf in enumerate(leaves):
        lx0, lx1 = ix0 + i * cw, ix0 + (i + 1) * cw
        pen.rect(lx0, iy0, lx1, iy1, "slat")
        m, mid = max(2.2, cw * .17), iy0 + (iy1 - iy0) * .42
        pen.rect(lx0 + m, iy0 + m, lx1 - m, mid - m / 2, "slat")
        pen.rect(lx0 + m, mid + m / 2, lx1 - m, iy1 - m, "slat")
        left = leaf[0] == "L"
        hinge, free = (lx0, lx1) if left else (lx1, lx0)
        pen.line([(free, iy0), (hinge, (iy0 + iy1) / 2), (free, iy1)], "swing", 0.6)
        if leaf.endswith("*"):
            tx = lx1 - 1.6 if left else lx0 + 1.6
            ty = min(max(y1 - 1050 * s, iy0 + 4), iy1 - 4)
            pen.rect(tx - 0.75, ty - 3.5, tx + 0.75, ty + 3.5, "ink")
    _dims(pen, x0, y0, x1, y1)


_DRAW = {"di": _swing, "so": _swing, "hat": _swing, "truot": _truot, "xep": _xep,
         "vach": _vach, "san": _san, "lan_can": _lan_can, "cuon": _cuon, "keo": _keo,
         "composite": _composite}
