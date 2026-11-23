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
  nhom_kinh, xingfa   cửa đi / cửa sổ (1–8 cánh), vách kính, cửa kính bản lề
                      sàn, lan can cầu thang
Anything else (khác, phụ kiện, a line with no kích thước) gets no drawing.
"""
import html
import io
import math
import re

from PIL import Image, ImageDraw

# PNG colours. The SVG takes the same values from the --dw-* tokens in
# app.css; keep the two in step.
_RGB = {"ink": (55, 71, 79), "al": (198, 207, 213), "glass": (220, 233, 244),
        "swing": (96, 125, 139), "dim": (84, 98, 110), "slat": (228, 233, 237),
        "line": (138, 153, 166)}
_OUTLINE = 0.8  # px, around every filled shape

_CANH = re.compile(r"(\d)\s*cánh")


def spec_for(item: dict) -> dict | None:
    """What to draw for one hạng mục, or None. Leaf count comes from an
    explicit "N cánh" in the mẫu / ghi chú / mô tả when there is one, else from
    the width (a leaf is rarely wider than ~1.1m on a cửa đi, ~0.85m on a sổ)."""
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
    if product not in ("nhom_kinh", "xingfa"):
        return None
    m = _CANH.search(f"{mau} {notes}")
    n = int(m.group(1)) if m and 1 <= int(m.group(1)) <= 8 else None
    if "lan can" in cong_nghe or "lan can" in notes:
        return {"kind": "lan_can", "w": w, "h": h}
    if "bản lề sàn" in cong_nghe or "bản lề sàn" in notes:
        return {"kind": "san", "w": w, "h": h, "n": n or (1 if w <= 1100 else 2 if w <= 2400 else 4)}
    if mau.startswith("vách") or (not mau and "vách" in notes):
        return {"kind": "vach", "w": w, "h": h, "n": n or max(1, math.ceil(w / 1200))}
    if mau.startswith("cửa sổ") or (not mau and "cửa sổ" in notes):
        door = False
    elif mau.startswith("cửa đi") or (not mau and "cửa đi" in notes):
        door = True
    else:  # Maxpro "Hệ 55", or a hand-priced line with no mẫu: go by height
        door = h >= 1800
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
    if kind == "keo":
        return "Cửa kéo có lá" if spec["la"] else "Cửa kéo không lá"
    return {"cuon": "Cửa cuốn", "vach": "Vách kính", "lan_can": "Lan can"}[kind]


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


def _dims(pen, x0, y0, x1, y1):
    """W under the drawing, H to its right, with architectural ticks."""
    def tick(x, y):
        pen.line([(x - 1.3, y + 1.3), (x + 1.3, y - 1.3)], "dim", 0.7)

    wy = y1 + 4.5
    for x in (x0, x1):
        pen.line([(x, y1 + 1.2), (x, wy + 1.8)], "dim", 0.5)
    pen.line([(x0, wy), (x1, wy)], "dim", 0.5)
    tick(x0, wy), tick(x1, wy)
    _glyph(pen, "W", (x0 + x1) / 2, wy + 4.6)
    hx = x1 + 4.5
    for y in (y0, y1):
        pen.line([(x1 + 1.2, y), (hx + 1.8, y)], "dim", 0.5)
    pen.line([(hx, y0), (hx, y1)], "dim", 0.5)
    tick(hx, y0), tick(hx, y1)
    _glyph(pen, "H", hx + 4.6, (y0 + y1) / 2)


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
    """Nhôm kính cửa đi / cửa sổ mở quay: khung bao, khung cánh, kính,
    opening lines to the hinge side, a handle on the active leaf (~1m up on a
    cửa đi, mid-height on a sổ)."""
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
        left = leaf[0] == "L"
        hinge, free = (gx0, gx1) if left else (gx1, gx0)
        pen.line([(free, gy0), (hinge, (gy0 + gy1) / 2), (free, gy1)], "swing", 0.6)
        if leaf.endswith("*"):
            tx = lx1 - c / 2 if left else lx0 + c / 2
            ty = y1 - 1050 * s if spec["kind"] == "di" else (gy0 + gy1) / 2
            ty = min(max(ty, gy0 + 4), gy1 - 4)
            pen.rect(tx - 0.75, ty - 3.5, tx + 0.75, ty + 3.5, "ink")
    _dims(pen, x0, y0, x1, y1)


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
        gh = iy1 - iy0
        for f in (0, .1):
            pen.line([(gx0 + cw * (.3 + f), iy0 + gh * (.42 + f)),
                      (gx0 + cw * (.52 + f), iy0 + gh * (.28 + f))], "swing", 0.5)
    _dims(pen, x0, y0, x1, y1)


def _san(pen, spec, W, H):
    """Cửa kính bản lề sàn: frameless tempered leaves, kẹp at the hinge
    corners, a long pull handle on each free edge."""
    x0, y0, x1, y1, s = _fit(spec, W, H)
    leaves, gap = _leaves(spec["n"]), 0.8
    cw = (x1 - x0 - (len(leaves) - 1) * gap) / len(leaves)
    for i, leaf in enumerate(leaves):
        gx0 = x0 + i * (cw + gap)
        gx1 = gx0 + cw
        pen.rect(gx0, y0, gx1, y1, "glass")
        left = leaf[0] == "L"
        hinge, free = (gx0, gx1) if left else (gx1, gx0)
        pen.line([(free, y0), (hinge, (y0 + y1) / 2), (free, y1)], "swing", 0.6)
        kx = gx0 if left else gx1 - 5
        pen.rect(kx, y0, kx + 5, y0 + 2.6, "ink")
        pen.rect(kx, y1 - 2.6, kx + 5, y1, "ink")
        tx, half = (gx1 - 3 if left else gx0 + 3), (y1 - y0) * .16
        pen.rect(tx - 0.7, (y0 + y1) / 2 - half, tx + 0.7, (y0 + y1) / 2 + half, "ink")
    _dims(pen, x0, y0, x1, y1)


def _lan_can(pen, spec, W, H):
    """Lan can: tay vịn on top, posts about every metre, glass between."""
    x0, y0, x1, y1, s = _fit(spec, W, H)
    rail = max(2.2, 50 * s)
    n = max(1, round(spec["w"] / 1000))
    pw = (x1 - x0) / n
    for i in range(n):
        px0 = x0 + i * pw
        pen.rect(px0 + 1.6, y0 + rail + 1.2, px0 + pw - 1.6, y1 - 1.5, "glass")
    for i in range(n + 1):
        cx = min(max(x0 + i * pw, x0 + 0.9), x1 - 0.9)
        pen.rect(cx - 0.9, y0 + rail, cx + 0.9, y1, "al")
    pen.rect(x0, y0, x1, y0 + rail, "al")
    _dims(pen, x0, y0, x1, y1)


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


_DRAW = {"di": _swing, "so": _swing, "vach": _vach, "san": _san, "lan_can": _lan_can,
         "cuon": _cuon, "keo": _keo}
