#!/usr/bin/env python3
"""Đồng phục Hưng Thành Phát — bản thiết kế gửi xưởng may, xưởng thêu, xưởng in.

    python htp/brand/dong-phuc/generate.py

Ra (cùng thư mục):
  dong-phuc-htp.html → .pdf → trang/dong-phuc-htp-trang-1..4.jpg   gửi Zalo cho xưởng may
  in-lung-ao.html    → .pdf                                         file in lưng tỉ lệ 1:1 cho xưởng in
  logo-theu-nau.png                                                 logo 1 màu nâu cho xưởng thêu
Hình vẽ áo tính bằng cm của áo size L: 1 đơn vị SVG = 1 cm trên áo thật, nên chữ in lưng
trên bản vẽ và trong file in 1:1 là cùng một hình.
"""
from __future__ import annotations

import math
import subprocess
import tempfile
from itertools import count
from pathlib import Path

import numpy as np
from PIL import Image, ImageFont

HERE = Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
LOGO_GOC = HERE.parent / "logo-htp-door.png"
LOGO = HERE / "logo-theu-nau.png"
XB = ImageFont.truetype(str(HERE / "fonts/BarlowCondensed-ExtraBold.ttf"), 1000)
BD = ImageFont.truetype(str(HERE / "fonts/BarlowCondensed-Bold.ttf"), 1000)

VANG, NAU, MUC = "#FACC15", "#4A220E", "#2A1408"
VANG_TRONG, NAU_TRONG = "#D4A20A", "#2C1307"  # mặt trong áo nhìn qua cổ
HOTLINE = "0963 021 639"
NGAY = "24/11/2026"
TEN = "HƯNG THÀNH PHÁT"
SP = "CỬA CUỐN · CỬA KÉO · NHÔM KÍNH"
uid = count(1)


# ---------- logo thêu ----------

def lam_logo() -> float:
    """Logo 3D (vàng + nâu + bạc) → 1 màu nâu, nền trong. Trả về tỉ lệ cao/rộng.
    Thêu 1 màu vì chữ vàng của logo chìm trên áo vàng."""
    rgb = np.asarray(Image.open(LOGO_GOC).convert("RGB")).astype(float) / 255
    mx, mn = rgb.max(2), rgb.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    a = (np.clip((sat - 0.28) / 0.25, 0, 1) * 255).astype(np.uint8)  # nâu, vàng = chỉ; trắng, bạc, bóng = vải
    a[618:, 440:] = 0  # bỏ "Bảo Vệ Ngôi Nhà Bạn": ở cỡ thêu ngực 10 cm nét chữ dưới 1 mm
    ys, xs = np.nonzero(a > 8)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    out = np.zeros(a.shape + (4,), np.uint8)
    out[..., :3] = (0x4A, 0x22, 0x0E)
    out[..., 3] = a
    Image.fromarray(out).save(LOGO)
    return a.shape[0] / a.shape[1]


LOGO_TL = lam_logo()


def logo(x: float, y: float, w: float) -> str:
    return f'<image href="{LOGO.name}" x="{x:.2f}" y="{y:.2f}" width="{w}" height="{w * LOGO_TL:.2f}"/>'


# ---------- chữ in lưng ----------

def em(font: ImageFont.FreeTypeFont, text: str) -> tuple[float, float]:
    """(rộng, đỉnh dấu trên đường chân chữ) tính theo em."""
    return font.getlength(text) / 1000, -font.getbbox(text, anchor="ls")[1] / 1000


def cm(v: float) -> str:
    return f"{v:.1f}".replace(".", ",").replace(",0", "")


def chu(text: str, x: float, y: float, size: float, fill: str, nang: bool = True,
        rong: float | None = None, canh: str = "start") -> str:
    fit = f' textLength="{rong:.2f}" lengthAdjust="spacing"' if rong else ""
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="Barlow Condensed" font-weight="{800 if nang else 700}" '
            f'font-size="{size:.3f}" fill="{fill}" text-anchor="{canh}"{fit}>{text}</text>')


def in_lung(W: float = 36.0, lo: str = VANG) -> tuple[str, float]:
    """Lưng áo = cánh cửa cuốn sơn chữ: rãnh nan, tên, rãnh nan, dòng sản phẩm, thanh đáy mang hotline.
    1 màu nâu; chữ trong thanh đáy để trống cho lộ màu vải (lo). Trả về (svg, cao)."""
    t = 0.01 * W                                   # rãnh nan
    w1, top1 = em(XB, TEN)
    s1 = W / w1
    p1 = (top1 - 0.7) * s1 + 0.25                  # chừa dấu À Á trên chữ hoa
    w2, top2 = em(BD, SP)
    s2 = W / w2
    p2 = (top2 - 0.7) * s2 + 0.25
    b1 = t + p1 + 0.7 * s1
    y2 = b1 + p1
    b2 = y2 + t + p2 + 0.7 * s2
    y3 = b2 + p2                                   # thanh đáy
    pad, gap, pv = 0.027 * W, 0.033 * W, 0.03 * W
    fn = (W - 2 * pad - gap) / (em(XB, HOTLINE)[0] + 0.4 * em(XB, "HOTLINE")[0])
    fl = 0.4 * fn
    hb = 0.7 * fn + 2 * pv
    svg = (f'<rect x="0" y="0" width="{W}" height="{t:.2f}" fill="{NAU}"/>'
           + chu(TEN, 0, b1, s1, NAU, rong=W)
           + f'<rect x="0" y="{y2:.2f}" width="{W}" height="{t:.2f}" fill="{NAU}"/>'
           + chu(SP, 0, b2, s2, NAU, nang=False, rong=W)
           + f'<rect x="0" y="{y3:.2f}" width="{W}" height="{hb:.2f}" fill="{NAU}"/>'
           + chu("HOTLINE", pad, y3 + pv + 0.7 * fl, fl, lo)
           + chu("ZALO", pad, y3 + pv + 0.7 * fn, fl, lo)
           + chu(HOTLINE, W - pad, y3 + pv + 0.7 * fn, fn, lo, canh="end"))
    return svg, y3 + hb


def in_lung_gon(W: float = 20.0) -> tuple[str, float]:
    """Bản gọn cho áo showroom: tên, một rãnh, sản phẩm + hotline."""
    w1, top1 = em(XB, TEN)
    s1 = W / w1
    b1 = top1 * s1
    line2 = f"{SP} · {HOTLINE}"
    w2, top2 = em(BD, line2)
    s2 = W / w2
    yr = b1 + 0.45
    b2 = yr + 0.16 + 0.35 + top2 * s2
    svg = (chu(TEN, 0, b1, s1, NAU, rong=W)
           + f'<rect x="0" y="{yr:.2f}" width="{W}" height="0.16" fill="{NAU}"/>'
           + chu(line2, 0, b2, s2, NAU, nang=False, rong=W))
    return svg, b2 + 0.1


# ---------- hình học ----------

def P(*pts: tuple[float, float]) -> str:
    return " L ".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def dich(p, d, k):
    return (p[0] + k * d[0], p[1] + k * d[1])


def svg_khung(x0, y0, w, h, k, body, cls="ve"):
    return (f'<svg class="{cls}" viewBox="{x0} {y0} {w} {h}" width="{w * k:.1f}mm" height="{h * k:.1f}mm" '
            f'role="img">{body}</svg>')


NET = f'stroke="{MUC}" stroke-width="0.16" stroke-linejoin="round"'
VIEN = f'fill="none" {NET}'
DUONG_MAY = f'stroke="{MUC}" stroke-width="0.09" fill="none"'
CHI = f'stroke="{MUC}" stroke-opacity=".45" stroke-width="0.07" stroke-dasharray="0.34 0.22" fill="none"'
CHI_VANG = f'stroke="{VANG}" stroke-width="0.1" stroke-dasharray="0.42 0.26" fill="none"'


def nut(x, y, fill, r=0.55):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{MUC}" stroke-width="0.08"/>'
            f'<circle cx="{x - r * .3:.2f}" cy="{y}" r="{r * .16:.2f}" fill="{MUC}"/>'
            f'<circle cx="{x + r * .3:.2f}" cy="{y}" r="{r * .16:.2f}" fill="{MUC}"/>')


def danh_so(x, y, n, fs):
    r = fs * 0.62
    return (f'<g class="so"><circle cx="{x}" cy="{y}" r="{r:.2f}" fill="{NAU}" stroke="#fff" stroke-width="{fs * .1:.2f}"/>'
            f'<text x="{x}" y="{y + fs * .36:.2f}" font-size="{fs:.2f}" text-anchor="middle" fill="{VANG}" '
            f'font-weight="700">{n}</text></g>')


def kich_thuoc(x1, y1, x2, y2, nhan, fs, ben=-1):
    """Đường ghi kích thước có 2 vạch đầu; ben = -1 chữ phía trên/trái, 1 phía dưới/phải."""
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy)
    nx, ny = -dy / n * fs * .35, dx / n * fs * .35
    sw = fs * .055
    tx, ty = (x1 + x2) / 2, (y1 + y2) / 2
    if dy == 0:
        txt = f'<text x="{tx:.2f}" y="{ty + (fs * -.4 if ben < 0 else fs * 1.05):.2f}" font-size="{fs}" text-anchor="middle">{nhan}</text>'
    else:  # chữ dựng đứng dọc theo đường ghi
        x = tx + (fs * -.35 if ben < 0 else fs)
        txt = f'<text transform="translate({x:.2f} {ty:.2f}) rotate(-90)" font-size="{fs}" text-anchor="middle">{nhan}</text>'
    return (f'<g class="kt" stroke="{MUC}" stroke-width="{sw:.3f}">'
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'
            f'<line x1="{x1 - nx:.2f}" y1="{y1 - ny:.2f}" x2="{x1 + nx:.2f}" y2="{y1 + ny:.2f}"/>'
            f'<line x1="{x2 - nx:.2f}" y1="{y2 - ny:.2f}" x2="{x2 + nx:.2f}" y2="{y2 + ny:.2f}"/></g>'
            f'<g fill="{MUC}" stroke="none">{txt}</g>')


# ---------- áo thun cá sấu (polo) ----------
# size L: ngang ngực 53, dài 71 (tà sau 73), rộng vai 45, tay 20

def polo(mat: str, kieu: str, ghi: float = 0) -> str:
    """mat: 'truoc' | 'sau'. kieu: 'cong-trinh' (phối vai + sườn, in lớn) | 'showroom' (thân trơn, in gọn).
    ghi: cỡ chữ ghi chú kích thước (0 = không ghi)."""
    sau = mat == "sau"
    ct = kieu == "cong-trinh"
    gau = 73.0 if sau else 71.0
    S, U = (22.5, 4.6), (26.5, 25.6)
    d = (math.cos(math.radians(36)), math.sin(math.radians(36)))

    def nach(s):   # vai → nách
        return f"C {s * 22.9},12 {s * 24.2},21.5 {s * U[0]},{U[1]}"

    def vai(s):    # nách → vai
        return f"C {s * 24.2},21.5 {s * 22.9},12 {s * S[0]},{S[1]}"

    than = (f"M -9,0 L {-S[0]},{S[1]} {nach(-1)} L {-U[0]},{gau} L {U[0]},{gau} L {U[0]},{U[1]} {vai(1)} "
            f"L 9,0 Q 0,{4 if sau else 14} -9,0 Z")
    cid = f"c{next(uid)}"
    o = [f'<defs><clipPath id="{cid}"><path d="{than}"/></clipPath></defs>']

    for s in (-1, 1):  # tay áo + bo tay dệt nâu sọc vàng
        c1 = (s * (S[0] + 20 * d[0]), S[1] + 20 * d[1])
        c2 = (s * (U[0] + 7 * d[0]), U[1] + 7 * d[1])
        ds = (s * d[0], d[1])
        c1b, c2b = dich(c1, ds, -2.4), dich(c2, ds, -2.4)
        c1m, c2m = dich(c1, ds, -1.05), dich(c2, ds, -1.05)  # sọc 0,5 cm cách mép 0,8 cm
        o.append(f'<path d="M {s * S[0]},{S[1]} L {P(c1, c2)} L {s * U[0]},{U[1]} {vai(s)} Z" fill="{VANG}"/>')
        o.append(f'<path d="M {P(c1, c2, c2b, c1b)} Z" fill="{NAU}"/>')
        o.append(f'<path d="M {P(c1m, c2m)}" stroke="{VANG}" stroke-width="0.42"/>')
        o.append(f'<path d="M {P(c1b, c2b)}" {DUONG_MAY}/>')
        o.append(f'<path d="M {s * S[0]},{S[1]} L {P(c1, c2)} L {s * U[0]},{U[1]}" {VIEN}/>')

    o.append(f'<path d="{than}" fill="{VANG}"/>')
    khoi = []
    if ct:
        if sau:  # vai sau = hộp cuốn
            khoi.append(f'<rect x="-40" y="-10" width="80" height="23" fill="{NAU}"/>')
            khoi.append(f'<path d="M -40,13 L 40,13" {DUONG_MAY}/><path d="M -40,13.4 L 40,13.4" {CHI}/>')
        else:    # vai trước rộng 7 cm, song song đường vai
            n = (0.3225, 0.9466)
            a, b = dich((-9, 0), n, 7), dich((-S[0], S[1]), n, 7)
            dv = (-0.9466, 0.3225)
            bo = dich(b, dv, 12)
            pts = [(-40, -10), (40, -10), (40, bo[1]), (-bo[0], bo[1]), (-b[0], b[1]), (0, a[1] - 0.341 * -a[0]),
                   b, bo, (-40, bo[1])]
            khoi.append(f'<path d="M {P(*pts)} Z" fill="{NAU}"/>')
            edge = [bo, b, (0, a[1] - 0.341 * -a[0]), (-b[0], b[1]), (-bo[0], bo[1])]
            khoi.append(f'<path d="M {P(*edge)}" {DUONG_MAY}/>')
            khoi.append(f'<path d="M {P(*[(x, y + .4) for x, y in edge])}" {CHI}/>')
        for s in (-1, 1):  # sườn nâu = 2 ray cửa cuốn
            x = -27.5 if s < 0 else 22.5
            khoi.append(f'<rect x="{x}" y="25" width="5" height="60" fill="{NAU}"/>')
            khoi.append(f'<path d="M {s * 22.5},25 L {s * 22.5},{gau}" {DUONG_MAY}/>'
                        f'<path d="M {s * 22.1},25.3 L {s * 22.1},{gau}" {CHI}/>')
    khoi.append(f'<path d="M -30,{gau - 2.2} L 30,{gau - 2.2}" {CHI}/><path d="M -30,{gau - 2.6} L 30,{gau - 2.6}" {CHI}/>')
    o.append(f'<g clip-path="url(#{cid})">{"".join(khoi)}</g>')
    o.append(f'<path d="{than}" {VIEN}/>')

    if sau:
        o.append(f'<path d="M -9.6,-1.4 C -8.5,-2.7 -5,-3.1 0,-3.1 C 5,-3.1 8.5,-2.7 9.6,-1.4 L 10.3,1.4 '
                 f'C 6,2.5 -6,2.5 -10.3,1.4 Z" fill="{NAU}" {NET}/>')
        o.append(f'<path d="M -9.95,0.72 C -6,1.75 6,1.75 9.95,0.72" stroke="{VANG}" stroke-width="0.42" fill="none"/>')
        if ct:  # tấm cửa buông từ hộp cuốn xuống, cách vai nâu 3 cm
            art, h = in_lung()
            o.append(f'<g transform="translate(-18 16)">{art}</g>')
        else:
            art, h = in_lung_gon()
            o.append(f'<g transform="translate(-10 8)">{art}</g>')
    else:
        trong = NAU_TRONG if ct else VANG_TRONG
        o.append(f'<path d="M -9.7,0.9 C -10,-1 -8.6,-2.6 -5.5,-2.9 Q 0,-3.4 5.5,-2.9 C 8.6,-2.6 10,-1 9.7,0.9 '
                 f'L 7,1.1 Q 0,2.6 -7,1.1 Z" fill="{NAU}" {NET}/>')
        o.append(f'<path d="M -7,1.1 Q 0,2.6 7,1.1 C 5.6,3 3.3,5.2 1.2,6.9 L -1.2,6.9 C -3.3,5.2 -5.6,3 -7,1.1 Z" '
                 f'fill="{trong}"/>')
        o.append(f'<rect x="-1.6" y="6" width="3.2" height="13.6" fill="{NAU}" {NET}/>'
                 f'<rect x="-1.25" y="6.4" width="2.5" height="12.85" {CHI}/>'
                 f'<path d="M -1.25,18.3 L 1.25,19.25 M 1.25,18.3 L -1.25,19.25 M -1.25,18.3 L 1.25,18.3" {CHI}/>')
        o.append(nut(0, 10.2, VANG) + nut(0, 14.8, VANG))
        for s in (-1, 1):
            o.append(f'<path d="M {s * 9.7},0.9 C {s * 10.1},3.6 {s * 9.6},6.8 {s * 8.4},9.9 L {s * 1.2},6.9 '
                     f'C {s * 3.3},5.2 {s * 5.6},3 {s * 7},1.1 Z" fill="{NAU}" {NET}/>')
            o.append(f'<path d="M {s * 9.0},1.25 C {s * 9.36},3.7 {s * 8.9},6.5 {s * 7.85},9.1" '
                     f'stroke="{VANG}" stroke-width="0.42" fill="none"/>')
        o.append(logo(5.6, 17, 10))

    if ghi:
        fs = ghi
        if sau and ct:
            h = in_lung()[1]
            o.append(kich_thuoc(-18, 17.6 + h, 18, 17.6 + h, "36 cm", fs, ben=1))
            o.append(kich_thuoc(19.6, 16, 19.6, 16 + h, cm(h), fs, ben=1))
            o.append(danh_so(-20.3, 16 + h / 2, 7, fs) + danh_so(-12, gau - 5.5, 8, fs))
        elif not sau:
            o.append(kich_thuoc(5.6, 16.1, 15.6, 16.1, "10 cm", fs))
            o.append(kich_thuoc(1.6, 23.2, 5.6, 23.2, "4", fs, ben=1))
            o.append(danh_so(-11, 44, 1, fs) + danh_so(-15.5, 8.6, 2, fs) + danh_so(-24.7, 52, 3, fs)
                     + danh_so(-36.9, 24.1, 4, fs) + danh_so(-4.6, 14.2, 5, fs) + danh_so(18.6, 19.2, 6, fs))
    return "".join(o)


def ve_polo(mat, kieu, k, ghi=0):
    return svg_khung(-41, -4.5, 82, 79, k, polo(mat, kieu, ghi))


# ---------- áo kaki xưởng (dài tay) ----------
# size L: ngang ngực 56, dài 76, tay 58

def ao_xuong(mat: str) -> str:
    sau = mat == "sau"
    gau = 76.0
    S, U = (23.8, 5.0), (28.0, 26.5)
    d = (math.sin(math.radians(40)), math.cos(math.radians(40)))  # tay buông chéo 40° so với phương đứng

    def nach(s):
        return f"C {s * 24.2},12.5 {s * 25.6},21.5 {s * U[0]},{U[1]}"

    def vai(s):
        return f"C {s * 25.6},21.5 {s * 24.2},12.5 {s * S[0]},{S[1]}"

    than = (f"M -8.4,0 L {-S[0]},{S[1]} {nach(-1)} L {-U[0]},{gau} L {U[0]},{gau} L {U[0]},{U[1]} {vai(1)} "
            f"L 8.4,0 Q 0,{3.5 if sau else 15} -8.4,0 Z")
    cid = f"c{next(uid)}"
    o = [f'<defs><clipPath id="{cid}"><path d="{than}"/></clipPath></defs>']
    l2 = 58 - ((U[0] - S[0]) * -d[0] + (U[1] - S[1]) * d[1])
    for s in (-1, 1):
        ds = (s * d[0], d[1])
        sp, up = (s * S[0], S[1]), (s * U[0], U[1])
        c1, c2 = dich(sp, ds, 58), dich(up, ds, l2)
        c1b, c2b = dich(c1, ds, -6), dich(c2, ds, -6)
        o.append(f'<path d="M {P(sp, c1, c2, up)} {vai(s)} Z" fill="{VANG}"/>')
        o.append(f'<path d="M {P(c1, c2, c2b, c1b)} Z" fill="{NAU}" {NET}/>')
        m = dich(c1b, (c2b[0] - c1b[0], c2b[1] - c1b[1]), .25)
        o.append(nut(round(dich(m, ds, 3)[0], 2), round(dich(m, ds, 3)[1], 2), VANG))
        if sau:  # thép tay
            st = dich(c1b, (c2b[0] - c1b[0], c2b[1] - c1b[1]), .62)
            o.append(f'<path d="M {P(st, dich(st, ds, -11))}" {DUONG_MAY}/>')
        o.append(f'<path d="M {P(sp, c1, c2, up)}" {VIEN}/>')
    o.append(f'<path d="{than}" fill="{VANG}"/>')
    khoi = []
    if sau:  # cầu vai sau + 2 ly cho dễ giơ tay
        khoi.append(f'<rect x="-40" y="-10" width="80" height="24" fill="{NAU}"/>'
                    f'<path d="M -40,14 L 40,14" {DUONG_MAY}/><path d="M -40,14.4 L 40,14.4" {CHI}/>')
        for s in (-1, 1):
            khoi.append(f'<path d="M {s * 19},14 L {s * 19},20.5 M {s * 19},14 L {s * 20.2},16.5" {DUONG_MAY}/>')
    else:
        n = (0.309, 0.951)
        a, b = dich((-8.4, 0), n, 7), dich((-S[0], S[1]), n, 7)
        bo = dich(b, (-0.951, 0.309), 12)
        mid = (0, a[1] - 0.3247 * -a[0])
        pts = [(-40, -10), (40, -10), (40, bo[1]), (-bo[0], bo[1]), (-b[0], b[1]), mid, b, bo, (-40, bo[1])]
        khoi.append(f'<path d="M {P(*pts)} Z" fill="{NAU}"/>')
        edge = [bo, b, mid, (-b[0], b[1]), (-bo[0], bo[1])]
        khoi.append(f'<path d="M {P(*edge)}" {DUONG_MAY}/><path d="M {P(*[(x, y + .4) for x, y in edge])}" {CHI}/>')
    khoi.append(f'<path d="M -40,{gau - 2} L 40,{gau - 2}" {CHI}/>')
    o.append(f'<g clip-path="url(#{cid})">{"".join(khoi)}</g>')
    o.append(f'<path d="{than}" {VIEN}/>')

    if sau:
        o.append(f'<path d="M -8.8,-1 C -7.8,-2.6 -4.5,-3 0,-3 C 4.5,-3 7.8,-2.6 8.8,-1 L 9.4,2 C 5.5,3 -5.5,3 -9.4,2 Z" '
                 f'fill="{NAU}" {NET}/>')
        art, h = in_lung()
        o.append(f'<g transform="translate(-18 17)">{art}</g>')
    else:
        o.append(f'<path d="M -9.2,0.6 C -9.6,-1.4 -8,-2.8 -5,-3 Q 0,-3.4 5,-3 C 8,-2.8 9.6,-1.4 9.2,0.6 '
                 f'L 7,0.7 Q 0,1.6 -7,0.7 Z" fill="{NAU}" {NET}/>')
        o.append(f'<path d="M -7,0.7 Q 0,1.6 7,0.7 L 0.3,2.3 L -0.3,2.3 Z" fill="{NAU_TRONG}"/>')
        o.append(f'<rect x="-1.7" y="2" width="3.4" height="{gau - 2}" fill="{VANG}" {NET}/>'
                 f'<path d="M -1.3,2.4 L -1.3,{gau - .3} M 1.3,2.4 L 1.3,{gau - .3}" {CHI}/>')
        for i in range(8):
            o.append(nut(0, 8.5 + 9 * i, NAU))
        for s in (-1, 1):
            cx = s * 12
            o.append(f'<rect x="{cx - 6.5}" y="21" width="13" height="15" fill="{VANG}" {NET}/>'
                     f'<rect x="{cx - 6.1}" y="21.4" width="12.2" height="14.2" {CHI}/>')
            o.append(f'<path d="M {P((cx - 6.8, 20.3), (cx + 6.8, 20.3), (cx + 6.8, 24.6), (cx, 26), (cx - 6.8, 24.6))} Z" '
                     f'fill="{NAU}" {NET}/>')
            o.append(nut(cx, 24.2, VANG))
            o.append(f'<path d="M {s * 9.2},0.6 C {s * 9.5},3 {s * 9.8},6 {s * 10.2},9.2 L {s * 0.3},2.3 '
                     f'C {s * 2.6},1.9 {s * 5.2},1.2 {s * 7},0.7 Z" fill="{NAU}" {NET}/>')
        o.append(nut(0, 3.1, NAU, .5))
        o.append(logo(7.5, 12.6, 9))
    return "".join(o)


def ve_xuong(mat, k):
    return svg_khung(-63, -4.5, 126, 82, k, ao_xuong(mat))


# ---------- quần kaki túi hộp ----------

def quan() -> str:
    than = ("M -21,0 L 21,0 L 21,4 C 22.8,10 24,18 24,24 L 22.4,104 L 2.2,104 L 0.6,31 Q 0,29.6 -0.6,31 "
            "L -2.2,104 L -22.4,104 L -24,24 C -24,18 -22.8,10 -21,4 Z")
    o = [f'<path d="{than}" fill="{NAU}"/>',
         f'<path d="M -21,4 L 21,4" {DUONG_MAY}/>',
         f'<path d="M -20.6,0.6 L 20.6,0.6 M -20.6,3.4 L 20.6,3.4" {CHI_VANG}/>',
         f'<path d="M 0,4 L 0,29.6" {DUONG_MAY}/>',
         f'<path d="M -0.4,4.4 L -0.4,21.5 Q -0.4,25 -3.8,25.2" {CHI_VANG}/>']
    for s in (-1, 1):
        o.append(f'<path d="M {s * 12.5},4 L {s * 21.6},15" {DUONG_MAY}/>'
                 f'<path d="M {s * 12},4.4 L {s * 21},15.5" {CHI_VANG}/>')
        x0 = -23.6 if s < 0 else 12.8
        o.append(f'<rect x="{x0}" y="41" width="10.8" height="18" fill="{NAU}" {NET}/>'
                 f'<rect x="{x0 + .4}" y="41.4" width="10" height="17.2" {CHI_VANG}/>'
                 f'<rect x="{x0 - .3}" y="38.2" width="11.4" height="5" fill="{NAU}" {NET}/>'
                 f'<path d="M {x0 + .1},42.8 L {x0 + 11},42.8" {CHI_VANG}/>')
        o.append(f'<path d="M {s * 22.2},100.8 L {s * 2.5},100.8" {CHI_VANG}/>')
        for x in (5, 13.5, 20):
            o.append(f'<rect x="{s * x - .6}" y="-0.4" width="1.2" height="5.2" fill="{NAU}" {NET}/>')
    o.append(f'<path d="{than}" {VIEN}/>')
    o.append(nut(0, 2, NAU, .6))
    return "".join(o)


# ---------- nón lưỡi trai ----------

def non() -> str:
    tran = "M -10.6,13 C -10.6,4 -6,0 0,0 C 6,0 10.6,4 10.6,13 Z"
    truoc = "M -7.4,13.4 C -7.4,4.6 -4.3,0.45 0,0.3 C 4.3,0.45 7.4,4.6 7.4,13.4 Z"
    # lưỡi trai nhìn chính diện: dải cong hẹp hơn đỉnh nón, mép trước võng xuống
    luoi = "M -10.6,12.7 C -6,13.45 6,13.45 10.6,12.7 C 10.4,15.6 6.4,18.4 0,18.4 C -6.4,18.4 -10.4,15.6 -10.6,12.7 Z"
    chi = ("M -9.6,14.2 C -9.1,16.1 -5.8,17.65 0,17.65 C 5.8,17.65 9.1,16.1 9.6,14.2 "
           "M -8.8,14.6 C -8.2,15.9 -5.4,16.95 0,16.95 C 5.4,16.95 8.2,15.9 8.8,14.6")
    return (f'<path d="{tran}" fill="{NAU}" {NET}/><path d="{truoc}" fill="{VANG}" {NET}/>'
            f'<circle cx="-9" cy="6.4" r="0.35" fill="{NAU_TRONG}"/><circle cx="9" cy="6.4" r="0.35" fill="{NAU_TRONG}"/>'
            f'<circle cx="0" cy="0.15" r="0.75" fill="{NAU}" {NET}/>'
            + logo(-4, 4.6, 8)
            + f'<path d="{luoi}" fill="{NAU}" {NET}/><path d="{chi}" {CHI_VANG}/>')


def bo_det() -> str:
    """Mẫu bo dệt 1:1 (cm): nền nâu gân dọc, sọc vàng 0,5 cm cách mép ngoài (dưới) 0,8 cm."""
    w, h = 3.6, 3.0
    gan = "".join(f'<path d="M {x / 10},0 L {x / 10},{h}" stroke="#000" stroke-opacity=".22" stroke-width="0.04"/>'
                  for x in range(1, 36, 2))
    return (f'<rect width="{w}" height="{h}" fill="{NAU}"/><rect y="{h - 1.3}" width="{w}" height="0.5" fill="{VANG}"/>'
            + gan + kich_thuoc(w + .35, h - 1.3, w + .35, h - .8, "0,5", .26, ben=1)
            + kich_thuoc(w + 1.05, h - .8, w + 1.05, h, "0,8", .26, ben=1)
            + f'<text x="{w / 2}" y="{h + .5}" font-size=".26" text-anchor="middle" fill="{MUC}">mép ngoài</text>')


# ---------- trang ----------

CSS = """
@font-face { font-family: "Inter"; font-weight: 100 900; font-display: block;
  src: url("../../catalog/fonts/inter-latin.woff2") format("woff2");
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD; }
@font-face { font-family: "Inter"; font-weight: 100 900; font-display: block;
  src: url("../../catalog/fonts/inter-vietnamese.woff2") format("woff2");
  unicode-range: U+0102-0103, U+0110-0111, U+0128-0129, U+0168-0169, U+01A0-01A1, U+01AF-01B0, U+0300-0301, U+0303-0304, U+0308-0309, U+0323, U+0329, U+1EA0-1EF9, U+20AB; }
@font-face { font-family: "Barlow Condensed"; font-weight: 700; font-display: block; src: url("fonts/BarlowCondensed-Bold.ttf") format("truetype"); }
@font-face { font-family: "Barlow Condensed"; font-weight: 800; font-display: block; src: url("fonts/BarlowCondensed-ExtraBold.ttf") format("truetype"); }
@page { size: A4; margin: 0; }
:root { --vang: #FACC15; --nau: #4A220E; --muc: #2A1408; --mo: #6E5646; --kem: #FEF3C7; --vang-nhat: #FDE68A; }
* { box-sizing: border-box; }
html { background: #3A3330; }  /* nền quanh trang khi xem trên màn hình, không in ra */
body { margin: 0; font: 400 9.4pt/1.42 "Inter", "Segoe UI", Arial, sans-serif; color: var(--muc);
  font-variant-numeric: tabular-nums; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
::selection { background: var(--vang); color: var(--muc); }
.page { width: 210mm; height: 297mm; padding: 0 12mm 8mm; background: #fff; position: relative; overflow: hidden;
  display: flex; flex-direction: column; break-after: page; }
@media screen { .page { margin: 6mm auto; box-shadow: 0 1.5mm 5mm rgb(42 20 8 / .16); } }
svg { display: block; overflow: visible; }
svg text { font-variant-numeric: normal; }  /* chữ in đo bằng số rộng tự nhiên, không lấy số đều của body */
.band { margin: 0 -12mm; padding: 7mm 12mm 5.5mm; background: var(--nau); color: var(--vang); }
.band h1 { font: 800 13.5mm/1 "Barlow Condensed", sans-serif; text-transform: uppercase; margin: 0; letter-spacing: .005em; }
.band p { margin: 1.6mm 0 0; color: var(--vang-nhat); font-size: 9.6pt; }
h2 { font: 800 16pt/1.05 "Barlow Condensed", sans-serif; text-transform: uppercase; color: var(--nau); margin: 0 0 1.6mm; letter-spacing: .01em; }
h3 { font: 800 12.5pt/1.1 "Barlow Condensed", sans-serif; text-transform: uppercase; color: var(--nau); margin: 0 0 .8mm; letter-spacing: .01em; }
p { margin: 0; }
b { font-weight: 650; }
.mo { color: var(--mo); }
figure { margin: 0; }
figcaption { margin-top: 2mm; font-size: 8.4pt; line-height: 1.35; color: var(--mo); }
figcaption b { display: block; color: var(--nau); font: 800 11.5pt/1.1 "Barlow Condensed", sans-serif; text-transform: uppercase; }
.foot { margin-top: auto; padding-top: 2.4mm; border-top: .3mm solid var(--nau); font-size: 7.6pt; color: var(--mo);
  display: flex; justify-content: space-between; }

/* bìa */
.cover .band { padding: 8mm 12mm 6mm; position: relative; }
.cover .band .sub { position: absolute; right: 12mm; top: 9.5mm; width: 64mm; text-align: right; margin: 0;
  font-size: 9.6pt; line-height: 1.4; color: var(--vang-nhat); }
.cover .band .sub strong { display: block; color: var(--vang); font: 800 12.5pt/1.15 "Barlow Condensed", sans-serif; text-transform: uppercase; letter-spacing: .02em; }
.hero { display: flex; gap: 7mm; margin-top: 7mm; align-items: flex-start; }
.y-tuong { display: flex; flex-direction: column; gap: 4.6mm; padding-top: 2mm; }
.y-tuong p { font-size: 9.4pt; }
.lineup { display: flex; justify-content: space-between; align-items: flex-end; margin-top: 7mm; padding-top: 5mm;
  border-top: .3mm solid var(--nau); }
.lineup figure { display: flex; flex-direction: column; }
.mau { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; margin-top: 6mm; }
.chip { display: grid; grid-template-columns: 16mm 1fr; gap: 3.6mm; align-items: center; }
.chip i { display: block; height: 16mm; border-radius: 1mm; }
.chip p { font-size: 8.4pt; line-height: 1.4; color: var(--mo); }
.chip p b { color: var(--muc); font-size: 9.4pt; }

/* trang kỹ thuật */
.views { display: grid; grid-template-columns: 1fr 1fr; justify-items: center; align-items: start; margin-top: 5mm; }
.views figure { display: flex; flex-direction: column; align-items: center; }
.chi-tiet { display: flex; gap: 10mm; align-items: flex-start; margin-top: 5mm; }
.chi-tiet figcaption { margin-top: 1.6mm; }
.views figcaption { text-align: center; }
table.spec { width: 100%; border-collapse: collapse; margin-top: 5mm; font-size: 8.9pt; line-height: 1.4; }
.spec th, .spec td { text-align: left; vertical-align: top; padding: 1.6mm 2.4mm; border-bottom: .25mm solid #E8D9B5; }
.spec th { width: 30mm; color: var(--nau); font-weight: 700; white-space: nowrap; }
.spec th span { display: inline-grid; place-items: center; width: 4.6mm; height: 4.6mm; margin-right: 1.8mm; border-radius: 50%;
  background: var(--nau); color: var(--vang); font-size: 7.4pt; font-weight: 700; vertical-align: .2mm; }
.spec tr:nth-child(odd) td, .spec tr:nth-child(odd) th { background: var(--kem); }
.file { font-weight: 600; color: var(--nau); }
.row { display: flex; gap: 7mm; align-items: flex-start; }
.row + .row { margin-top: 5mm; }
dl.ds { margin: 0; display: grid; grid-template-columns: 19mm 1fr; column-gap: 3mm; row-gap: 1.7mm; font-size: 8.8pt; line-height: 1.4; }
.ds dt { color: var(--nau); font-weight: 700; }
.ds dd { margin: 0; }
.ds.stack { display: block; }
.ds.stack dt { margin-top: 1.8mm; }
.quan-non { display: grid; grid-template-columns: auto 1fr auto 1fr; gap: 6mm; align-items: start; }
.ds2 { display: grid; grid-template-columns: 1fr 1fr; column-gap: 7mm; }
section.khoi { margin-top: 5.5mm; }
section.khoi + section.khoi { margin-top: 6.5mm; padding-top: 5mm; border-top: .3mm solid var(--nau); }
ol.buoc { margin: 0; padding: 0; list-style: none; counter-reset: b; display: grid; grid-template-columns: 1fr 1fr; gap: 2.6mm 7mm; }
.buoc li { counter-increment: b; display: grid; grid-template-columns: 7mm 1fr; font-size: 8.8pt; line-height: 1.4; }
.buoc li::before { content: counter(b); font: 800 15pt/1 "Barlow Condensed", sans-serif; color: var(--nau); }
.buoc li:last-child:nth-child(odd) { grid-column: 1 / -1; }
table.sl { width: 100%; border-collapse: collapse; font-size: 8.6pt; margin-top: 2mm; }
.sl th, .sl td { border: .25mm solid #CDB58A; padding: 1.7mm 1.8mm; text-align: center; }
.sl thead th { background: var(--nau); color: var(--vang); font-weight: 650; border-color: var(--nau); }
.sl td:first-child { text-align: left; font-weight: 650; color: var(--nau); width: 36mm; }
.sl td.trong { height: 8mm; }
.note { margin-top: 3.5mm; padding: 2.6mm 3.4mm; background: var(--kem); font-size: 8.6pt; line-height: 1.4; }
"""


def foot(i, n=4):
    return (f'<footer class="foot"><span>Đồng phục Hưng Thành Phát · bản thiết kế {NGAY} · Hotline/Zalo {HOTLINE}</span>'
            f'<span>Trang {i}/{n}</span></footer>')


def band(title, sub):
    return f'<header class="band"><h1>{title}</h1><p>{sub}</p></header>'


def trang_bia() -> str:
    W = 186.0
    w1, top1 = em(XB, TEN)
    F = W / w1
    b1 = em(XB, "ĐỒNG PHỤC")[1] * F + 0.4
    b2 = b1 + 1.17 * F
    title = svg_khung(0, 0, W, b2 + 0.4, 1, chu("ĐỒNG PHỤC", 0, b1, F, VANG) + chu(TEN, 0, b2, F, VANG, rong=W), "title")
    lineup = "".join(
        f'<figure>{ve}<figcaption><b>{t}</b>{c}</figcaption></figure>' for ve, t, c in [
            (ve_polo("truoc", "cong-trinh", .6), "Áo công trình", "Thợ lắp đặt · cá sấu TC<br>phối vai, sườn nâu · in lưng lớn"),
            (ve_xuong("truoc", .6), "Áo xưởng", "Thợ hàn, thợ nhôm · kaki cotton 100%<br>dài tay, túi có nắp"),
            (ve_polo("truoc", "showroom", .6), "Áo showroom", "Bán hàng, kế toán · cá sấu cotton<br>cổ, nẹp, bo tay nâu · in lưng gọn"),
        ])
    return f"""<section class="page cover">
<header class="band">{title}
<p class="sub"><strong>Bản thiết kế {NGAY}</strong>Vàng HTP phối nâu logo<br>3 bộ theo công việc</p></header>
<div class="hero">
<figure>{ve_polo("sau", "cong-trinh", 1.3)}</figure>
<div class="y-tuong">
<div><h2>Lưng áo là một cánh cửa cuốn</h2>
<p>Vai nâu là hộp cuốn, hai sườn nâu là ray, tên và dòng sản phẩm in trên các nan, thanh đáy mang số hotline. Lúc lắp cửa, thợ đứng quay lưng ra đường: người đi ngang đọc được tên và số để gọi.</p></div>
<div><h3>Vàng HTP, cùng màu bảng báo giá</h3>
<p>Một màu vàng cho áo, catalog và bảng hiệu. Đứng bên kia đường vẫn nhận ra thợ Hưng Thành Phát.</p></div>
<div><h3>Nâu logo ở chỗ hay dơ</h3>
<p>Vai vác cuộn cửa, sườn chùi tay, cổ, bo tay và quần dùng màu nâu của logo để che dầu mỡ, bụi sắt. Logo thêu một màu nâu, vì chữ vàng của logo sẽ chìm trên nền áo vàng.</p></div>
</div></div>
<div class="lineup">{lineup}</div>
<div class="mau">
<div class="chip"><i style="background:{VANG}"></i><p><b>Vàng HTP</b> · {VANG} · gần Pantone 116 C<br>Vàng tươi ấm như bảng báo giá. Không lấy vàng chanh, không lấy vàng nghệ.</p></div>
<div class="chip"><i style="background:{NAU}"></i><p><b>Nâu HTP</b> · {NAU} · gần Pantone 4625 C<br>Nâu cà phê đậm như viền chữ trong logo.</p></div>
</div>
{foot(1)}</section>"""


def trang_cong_trinh() -> str:
    _, h = in_lung()
    rows = [
        ("Vải thân", "Cá sấu TC (65% cotton, 35% PE), 220–230 g/m², màu Vàng HTP. TC giữ màu dưới nắng và ít co hơn cotton 100%."),
        ("Vai nâu", "Cùng loại vải, màu Nâu HTP. Vai trước rộng 7 cm, đo vuông góc đường vai. Vai sau là đường ngang cách đỉnh vai 13 cm."),
        ("Sườn nâu", "Nâu HTP, rộng 8 cm (mỗi bên đường sườn 4 cm), chạy từ nách xuống gấu."),
        ("Cổ, bo tay", "Bo dệt Nâu HTP, 1 sọc Vàng HTP rộng 0,5 cm cách mép 0,8 cm."),
        ("Nẹp, nút", "Nẹp Nâu HTP rộng 3 cm, dài 13 cm, 2 nút màu vàng."),
        ("Logo ngực", f'Thêu vi tính 1 màu chỉ nâu, ngực trái, rộng 10 cm. Mép trên cách đỉnh vai 17 cm, mép trong cách nẹp 4 cm. '
                      f'File thêu: <span class="file">logo-theu-nau.png</span>'),
        ("In lưng", f'1 màu mực Nâu HTP, khổ 36 × {cm(h)} cm, một cỡ cho mọi size, căn giữa, mép trên cách vai nâu 3 cm. '
                    f'Chữ trong thanh hotline để trống cho lộ màu vải. In lụa khi may từ 30 áo, ít hơn thì in decal hoặc DTF. '
                    f'File 1:1: <span class="file">in-lung-ao.pdf</span>, trang 1.'),
        ("Gấu", "May 2 kim. Tà sau dài hơn tà trước 2 cm để che lưng khi trèo thang, cúi người. Xẻ tà 2 bên 4 cm."),
    ]
    body = "".join(f"<tr><th><span>{i}</span>{a}</th><td>{b}</td></tr>" for i, (a, b) in enumerate(rows, 1))
    return f"""<section class="page">
{band("Áo công trình", "Thợ lắp đặt · mặt trước và mặt sau · size L · hình vẽ tỉ lệ 1:10, số trên hình khớp với bảng")}
<div class="views">
<figure>{ve_polo("truoc", "cong-trinh", 1.0, ghi=2.3)}<figcaption>Mặt trước</figcaption></figure>
<figure>{ve_polo("sau", "cong-trinh", 1.0, ghi=2.3)}<figcaption>Mặt sau</figcaption></figure>
</div>
<table class="spec">{body}</table>
<div class="chi-tiet">
<figure>{svg_khung(0, 0, 10.8, 5.0, 10, f'<rect width="10.8" height="5" fill="{VANG}"/>' + logo(.4, .4, 10))}
<figcaption><b>Logo thêu · tỉ lệ 1:1</b>Rộng 10 cm khi in PDF đúng 100%. Dòng chữ nhỏ “Bảo Vệ Ngôi Nhà Bạn” đã bỏ vì nét dưới 1 mm, thêu không rõ.</figcaption></figure>
<figure>{svg_khung(0, 0, 5.6, 3.6, 10, bo_det())}
<figcaption><b>Bo cổ, bo tay · 1:1</b>Dệt nâu, sọc vàng 0,5 cm cách mép ngoài 0,8 cm.</figcaption></figure>
</div>
{foot(2)}</section>"""


def trang_xuong_showroom() -> str:
    _, hg = in_lung_gon()
    xuong = [
        ("Vải", "Kaki cotton 100%, 220–250 g/m², màu vàng gần Vàng HTP nhất. Không dùng vải pha PE: tia lửa hàn làm sợi PE chảy, dính vào da."),
        ("Phối nâu", "Cầu vai trước và sau, cổ, măng sét, nắp túi."),
        ("Kiểu", "Dài tay, măng sét cài nút. Cổ cài kín được để che cổ khi hàn. 2 túi ngực có nắp cài nút để tia lửa không rơi vào túi. 2 ly sau dưới cầu vai cho dễ giơ tay."),
        ("Logo", "Thêu 1 màu chỉ nâu, rộng 9 cm, ngực trái, phía trên nắp túi."),
        ("In lưng", 'Cùng file với áo công trình, mép trên cách cầu vai 3 cm. In lụa trên kaki.'),
        ("An toàn", "Khi hàn vẫn mặc thêm yếm da và găng tay. Áo cotton chỉ giảm bỏng, không thay đồ bảo hộ hàn."),
    ]
    show = [
        ("Vải", "Cá sấu cotton 100%, 220 g/m², Vàng HTP. Mặc trong nhà, ít nắng: cotton mát và mềm hơn."),
        ("Phối nâu", "Chỉ cổ, nẹp, bo tay, giống áo công trình. Thân vàng trơn, không phối vai, sườn: gọn khi tiếp khách."),
        ("Logo", "Như áo công trình: thêu nâu, rộng 10 cm."),
        ("In lưng", f'Bản gọn 20 × {cm(hg)} cm, mép trên cách đỉnh vai 8 cm: tên, sản phẩm, hotline. '
                    f'File 1:1: <span class="file">in-lung-ao.pdf</span>, trang 2.'),
    ]

    def dl(rows):
        return '<dl class="ds">' + "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in rows) + "</dl>"

    return f"""<section class="page">
{band("Áo xưởng · Áo showroom", "Cùng màu, cùng logo, khác vải theo công việc · hình vẽ size L")}
<section class="khoi">
<h2>Áo xưởng · thợ hàn, thợ nhôm</h2>
<div class="views" style="margin-top:2mm">
<figure>{ve_xuong("truoc", .7)}<figcaption>Mặt trước</figcaption></figure>
<figure>{ve_xuong("sau", .7)}<figcaption>Mặt sau</figcaption></figure>
</div>
<div class="ds2" style="margin-top:4mm">{dl(xuong[:3])}{dl(xuong[3:])}</div>
</section>
<section class="khoi">
<h2>Áo showroom · bán hàng, kế toán</h2>
<div class="views" style="margin-top:2mm">
<figure>{ve_polo("truoc", "showroom", .72)}<figcaption>Mặt trước</figcaption></figure>
<figure>{ve_polo("sau", "showroom", .72)}<figcaption>Mặt sau</figcaption></figure>
</div>
<div class="ds2" style="margin-top:4mm">{dl(show[:2])}{dl(show[2:])}</div>
</section>
{foot(3)}</section>"""


def trang_dat_may() -> str:
    quan_ds = [
        ("Vải", "Kaki TC hoặc cotton, 250–280 g/m², Nâu HTP."),
        ("Kiểu", "Quần túi hộp: 2 túi hộp đùi có nắp, lưng có đỉa cho thắt lưng."),
        ("Chỉ", "May chỉ vàng ở các đường may nổi, đồng bộ với áo."),
        ("Ai mặc", "Thợ lắp đặt, thợ xưởng. Showroom mặc quần tây tối màu của mình."),
    ]
    non_ds = [
        ("Kiểu", "Nón lưỡi trai 5 múi, mặt trước liền, không đường may giữa, để thêu logo."),
        ("Màu", "Mặt trước Vàng HTP. Các múi sau, lưỡi trai, nút đỉnh Nâu HTP. Chỉ lưỡi trai màu vàng."),
        ("Logo", "Thêu 1 màu chỉ nâu, rộng 8 cm, giữa mặt trước."),
        ("Vì sao", "Thợ đứng thang, người dưới đường nhìn lên thấy nón trước tiên. Che nắng khi lắp ngoài trời."),
    ]

    def dl(rows):
        return '<dl class="ds stack">' + "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in rows) + "</dl>"

    return f"""<section class="page">
{band("Quần, nón và đặt may", "Quần và nón cho thợ lắp đặt, thợ xưởng · quy trình duyệt mẫu · bảng số lượng")}
<section class="khoi quan-non">
<figure>{svg_khung(-26, -2, 52, 108, .62, quan())}</figure>
<div><h2>Quần kaki túi hộp</h2>{dl(quan_ds)}</div>
<figure>{svg_khung(-14, -1.5, 28, 21.5, 1.75, non())}</figure>
<div><h2>Nón lưỡi trai</h2>{dl(non_ds)}</div>
</section>
<section class="khoi">
<h2>Đặt may</h2>
<ol class="buoc">
<li><p>Gửi xưởng 3 file: bản thiết kế này (PDF hoặc ảnh JPG), <span class="file">logo-theu-nau.png</span> cho thêu, <span class="file">in-lung-ao.pdf</span> cho in.</p></li>
<li><p>Duyệt màu vải: xưởng gửi mẫu vải vàng và nâu. So với tờ báo giá in và logo trên bảng hiệu, không so trên màn hình điện thoại.</p></li>
<li><p>May 1 bộ mẫu mỗi loại. Giặt thử 2 lần để xem phai màu, co rút, bong chữ in, rồi mặc đi 1 công trình mới duyệt.</p></li>
<li><p>May hàng loạt theo bảng dưới. Mỗi bộ ghi tên người mặc lên bao.</p></li>
<li><p>Nhận hàng: màu đúng mẫu đã duyệt, logo rộng 10 cm đúng chỗ, chữ in lưng thẳng và căn giữa, kéo giãn không nứt, đủ số theo size.</p></li>
</ol>
<table class="sl">
<thead><tr><th style="text-align:left">Bộ phận</th><th>Số người</th><th>Áo / người</th><th>Quần / người</th><th>Nón / người</th>
<th>S</th><th>M</th><th>L</th><th>XL</th><th>XXL</th></tr></thead>
<tbody>
<tr><td>Thợ lắp đặt</td><td class="trong"></td><td>3 áo công trình</td><td>2</td><td>1</td>{'<td></td>' * 5}</tr>
<tr><td>Thợ xưởng</td><td class="trong"></td><td>3 áo xưởng</td><td>2</td><td>1</td>{'<td></td>' * 5}</tr>
<tr><td>Showroom, văn phòng</td><td class="trong"></td><td>2 áo showroom</td><td>—</td><td>—</td>{'<td></td>' * 5}</tr>
</tbody></table>
<p class="note"><b>Giặt:</b> nước lạnh, lộn trái áo, không ngâm thuốc tẩy, phơi trong bóng râm. Màu vàng giữ được lâu, chữ in không nứt.</p>
</section>
{foot(4)}</section>"""


def file_in() -> str:
    """File in lưng tỉ lệ 1:1: chỉ màu nâu là mực; phần trắng là để trống, lộ màu vải."""
    pages = []
    for i, (art, h, W, ten, cho) in enumerate([
        (*in_lung(lo="#fff"), 36, "áo công trình + áo xưởng", "mép trên cách vai nâu (cầu vai) 3 cm"),
        (*in_lung_gon(), 20, "áo showroom", "mép trên cách đỉnh vai 8 cm"),
    ], 1):
        dau = "".join(  # dấu cắt 4 góc
            f'<path d="M {x + sx * .4},{y} L {x + sx * 1.4},{y} M {x},{y + sy * .4} L {x},{y + sy * 1.4}" '
            f'stroke="#000" stroke-width="0.02"/>'
            for x, y, sx, sy in [(0, 0, -1, -1), (W, 0, 1, -1), (0, h, -1, 1), (W, h, 1, 1)])
        pages.append(f"""<section class="in">
{svg_khung(-2, -2, W + 4, h + 4, 10, art + dau)}
<p><b>Trang {i}/2 · In lưng {ten}</b> · tỉ lệ 1:1 · {W * 10:.0f} × {h * 10:.0f} mm · 1 màu mực Nâu HTP {NAU} (gần Pantone 4625 C) trên vải Vàng HTP {VANG}.<br>
Chỉ in phần màu nâu. Phần trắng, kể cả chữ trong thanh hotline, để trống cho lộ màu vải. Căn giữa lưng, {cho}.</p>
</section>""")
    css = CSS.split("@page")[0] + """
@page { size: 440mm 290mm; margin: 0; }
html, body { margin: 0; background: #fff; font: 400 10pt/1.45 "Inter", sans-serif; color: #2A1408; }
.in { width: 440mm; height: 290mm; display: flex; flex-direction: column; align-items: center; justify-content: center;
  gap: 10mm; break-after: page; }
.in p { width: 360mm; font-size: 10pt; }
svg { display: block; overflow: visible; }
"""
    return f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>In lưng áo Hưng Thành Phát 1:1</title><style>{css}</style></head><body>{"".join(pages)}</body></html>'


def xuat(html: Path, so_trang: int, jpg: bool) -> None:
    """HTML → PDF (Edge in) → JPG từng trang (gửi Zalo). Báo lỗi nếu trang nào tràn."""
    import fitz  # PyMuPDF

    pdf = html.with_suffix(".pdf")
    try:  # PDF cũ đang mở thì Edge không ghi đè được và im lặng giữ bản cũ
        pdf.unlink(missing_ok=True)
    except PermissionError:
        raise SystemExit(f"{pdf.name} đang mở trong trình đọc PDF — đóng file đó rồi chạy lại")
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer",
                    f"--user-data-dir={Path(tempfile.gettempdir()) / 'edge-pdf'}",
                    f"--print-to-pdf={pdf}", html.as_uri()], check=True, capture_output=True)
    doc = fitz.open(pdf)
    if doc.page_count != so_trang:
        raise SystemExit(f"{pdf.name} ra {doc.page_count} trang, cần {so_trang} — có trang bị tràn sang trang sau")
    out = HERE / "trang"
    out.mkdir(exist_ok=True)
    for i, page in enumerate(doc, 1):
        hit = page.search_for(f"Trang {i}/{so_trang}")
        if not hit or hit[0].y1 > page.rect.height - 2:
            raise SystemExit(f"{pdf.name} trang {i} bị tràn — bớt nội dung")
        if jpg:
            page.get_pixmap(dpi=200).pil_save(out / f"{html.stem}-trang-{i}.jpg", quality=90)
    print(f"wrote {pdf.name} ({doc.page_count} trang)")


if __name__ == "__main__":
    doc = HERE / "dong-phuc-htp.html"
    doc.write_text(f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Đồng phục Hưng Thành Phát</title>'
                   f'<style>{CSS}</style></head><body>{trang_bia()}{trang_cong_trinh()}{trang_xuong_showroom()}'
                   f'{trang_dat_may()}</body></html>', encoding="utf-8")
    art = HERE / "in-lung-ao.html"
    art.write_text(file_in(), encoding="utf-8")
    xuat(doc, 4, jpg=True)
    xuat(art, 2, jpg=False)
