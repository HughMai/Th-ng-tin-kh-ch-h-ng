"""Đưa catalog báo giá lên website hungthanhphat.vn (repo Website-HTP) — cùng nguồn giá.

Chạy:  PYTHONIOENCODING=utf-8 python export_web.py
Ghi:   Website-HTP/lib/bang-gia-data.ts       giá + danh sách mẫu (máy sinh — không sửa tay)
       Website-HTP/public/bang-gia/nan/*.webp  ảnh mẫu nan thật (anh-mau/ → bản web)

Khớp catalog in đợt 10/11/2026: cùng sản phẩm, cùng giá, cùng những khối đã bỏ.
Giá lấy y như generate.py: product/htp-crm/pricing.py, bảng KH; htp/gia_them.py thắng giá CRM
(GIA_DUC cho nan Đức, MOTOR_UC_KH cho motor Úc) và thêm các dòng chưa có trong CRM (tole sơn tĩnh
điện, tole siêu trường, song ngang thép). Ba sửa giá → chạy generate.py (PDF) và file này (web)
→ catalog in và website khớp nhau.
Không đưa lên web (catalog cũng không in): ô "Mẫu khác", tole mạ màu, song ngang Inox, song tròn
(chưa có giá), DNC Series, phụ kiện cửa kéo, phụ phí cửa nhỏ.
Giá `null` → website in "Liên hệ": mẫu chưa có giá, tole sơn tĩnh điện (WEB_KHONG_GIA, cố ý để
trống trên web) và bình tích điện YH / SH (catalog in để trống ô giá).

Thông số độ dày / nên dùng cho đâu (nghiên cứu từ trang hãng) KHÔNG nằm ở đây mà ở
Website-HTP/lib/bang-gia-specs.ts — sửa chữ ở đó, không cần chạy lại file này.
"""
import json
import re
import shutil
from datetime import date

from PIL import Image

import generate as G
import gia_them as T  # htp/gia_them.py — generate.py đã thêm htp/ vào sys.path

P = G.P
SITE = G.ROOT.parent / "Website-HTP"
NAN_DIR = SITE / "public" / "bang-gia" / "nan"
DATA_TS = SITE / "lib" / "bang-gia-data.ts"
MAU = G.HERE / "anh-mau"


def gia(product: str, cong_nghe: str, mau: str) -> int | None:
    p = P.get_price(product, cong_nghe, mau, G.TIER)
    return None if p is None else p * 1000


def do_day(mau: str) -> tuple[str, str]:
    """'6zem' -> ('6 zem', '0.6mm'), '1ly' -> ('1 ly', '1.0mm'), 'Tole màu 5.2 zem' -> (…, '0.52mm')."""
    m = re.search(r"(\d+(?:\.\d+)?)\s*(zem|ly)", mau)
    label = re.sub(r"(\d)(zem|ly)\b", r"\1 \2", mau)
    if not m:
        return label, ""
    v = float(m.group(1)) / (10 if m.group(2) == "zem" else 1)
    return label, (f"{v:.1f}mm" if v.is_integer() else f"{v:g}mm")


def motor_bounds() -> dict[str, tuple[float, float | None]]:
    """Ngưỡng diện tích (m²) đổi tải motor, dò từ chính hàm CRM resolve_motor_label
    (bước 0.1m²) — website không chép tay con số 12 / 14,5."""
    out: dict[str, list] = {}
    prev = None
    for a in (x / 10 for x in range(0, 1001)):
        label = P.resolve_motor_label("Moto + rmoc", a)
        if label != prev:
            out[label] = [a, None]
            if prev:
                out[prev][1] = a
            prev = label
    return {k: (v[0], v[1]) for k, v in out.items()}


def them(variants: list, khong_gia: bool = False) -> list[dict]:
    """Dòng giá của gia_them.py: (mẫu, giá KH, giá ĐL) → {mau, gia} theo bảng KH.
    Như generate.them_rows: dòng chưa có giá (None) thì bỏ. khong_gia: giữ dòng, giá để null."""
    return [{"mau": m, "gia": None if khong_gia else v}
            for m, kh, dl in variants if (v := T.gia(kh, dl, G.TIER)) is not None]


# Hughie 10/11/2026: website để trống giá dòng này (catalog in vẫn in giá)
WEB_KHONG_GIA = {"Cửa cuốn tole sơn tĩnh điện"}


def photo(stem: str) -> str | None:
    return f"/bang-gia/nan/{stem}.webp" if (MAU / f"{stem}.jpg").exists() else None


# Ảnh AI của catalog (anh-ai/) đưa lên web — CHỈ cho sản phẩm chưa có ảnh thật, và trang web luôn
# ghi "Ảnh minh họa". Không bao giờ dùng ở thư viện công trình / trang sản phẩm ("ảnh thực tế").
MINH_HOA_DIR = SITE / "public" / "bang-gia" / "minh-hoa"
MINH_HOA = ["song_ngang_thep", "nk_maxpro", "motor", "motor_uc", "binh", "khoa", "keo_co_la", "keo_khong_la"]


def export_minh_hoa() -> int:
    if MINH_HOA_DIR.exists():
        shutil.rmtree(MINH_HOA_DIR)
    MINH_HOA_DIR.mkdir(parents=True)
    for stem in MINH_HOA:
        im = Image.open(G.HERE / "anh-ai" / f"{stem}.png").convert("RGB")
        im.thumbnail((640, 640), Image.LANCZOS)
        im.save(MINH_HOA_DIR / f"{stem}.webp", "WEBP", quality=80, method=6)
    return len(MINH_HOA)


def export_images() -> int:
    """anh-mau/ (1800px JPG) → WebP 800px. Xóa sạch thư mục đích trước — chỉ thư mục của script này."""
    if NAN_DIR.exists():
        shutil.rmtree(NAN_DIR)
    NAN_DIR.mkdir(parents=True)
    n = 0
    for src in sorted(MAU.glob("*.jpg")):
        im = Image.open(src).convert("RGB")
        im.thumbnail((800, 800), Image.LANCZOS)
        im.save(NAN_DIR / f"{src.stem}.webp", "WEBP", quality=80, method=6)
        n += 1
    return n


def data() -> dict:
    nan = []
    for code, pic, brand, printed, crm in G.DUC_MODELS:
        hang, _, dong = brand.partition(" · ")
        gia_duc = T.GIA_DUC.get(crm)  # như generate.duc_price: GIA_DUC thắng giá CRM
        nan.append({"code": code, "brand": hang, "line": dong, "printed": printed,
                    "goc": photo(f"{pic}_goc"), "mat": photo(f"{pic}_mat"),
                    "gia": gia_duc if gia_duc is not None else gia("cua_cuon", G.DUC, crm)})

    tam_lien = []
    for key, (name, cn, _pic, _bullets) in zip(("dai_loan", "uc", "inox"), G.TAM_LIEN):
        rows = []
        for m in G.options("cua_cuon", cn):
            if m.startswith("DNC"):  # như generate.tam_lien_crm: DNC Series không in, không lên web
                continue
            label, mm = do_day(m)
            if "Úc" in cn:
                label = re.sub(r"\s*<br>\s*", " ", G.uc_label(m))
            rows.append({"mau": m, "label": label, "mm": mm, "gia": gia("cua_cuon", cn, m)})
        tam_lien.append({"key": key, "name": name, "rows": rows})
    # Dải ảnh chụp mẫu tole Úc thật, cùng thứ tự catalog; chỉ ảnh có trong anh-mau/.
    uc_swatches = [p for s in G.UC_SWATCHES if (p := photo(s))]

    keo = []
    for m in G.options("cua_keo"):
        label, mm = do_day(m)
        keo.append({"mau": m, "label": f"U {label}", "mm": mm,
                    "coLa": gia("cua_keo", "Có lá", m), "khongLa": gia("cua_keo", "Không lá", m)})

    bounds = motor_bounds()
    motor = [{"name": f"Motor + remote {kg}", "sucNang": kg, "dienTich": area[:1].upper() + area[1:],
              "tuM2": bounds[label][0], "denM2": bounds[label][1],
              "gia": P.motor_cost(label, G.TIER)} for label, kg, area in G.MOTOR_TIERS]
    motor.append({"name": "Motor + remote cửa Úc", "sucNang": None,
                  "dienTich": "Cửa cuốn công nghệ Úc, mọi kích thước", "tuM2": None, "denM2": None,
                  "gia": T.MOTOR_UC_KH})  # giá Hughie 10/11/2026 như catalog; CRM vẫn ghi giá cũ

    phu_kien = [
        {"key": "khoa_tole", "name": "Khóa ngang", "donVi": "cái",
         "gia": P.accessory_cost("Khóa ngang (tole)", G.TIER)},
        {"key": "khoa_uc", "name": "Khóa ngang", "donVi": "cái",
         "gia": P.accessory_cost("Khóa ngang (Úc)", G.TIER)},
    ]
    # Bình tích điện: hai loại của catalog (G.BINH). Catalog in để trống ô giá → web null = "Liên hệ".
    binh = [{"loai": b, "gia": None} for b in G.BINH]

    nhom = [{"group": cn, "rows": [{"mau": m, "gia": gia("nhom_kinh", cn, m)}
                                   for m in G.options("nhom_kinh", cn)]}
            for cn, _pics, _note in G.NHOM]

    # Dòng mới chưa có trong CRM (htp/gia_them.py), trừ những dòng catalog đã bỏ (G.BO_KHOI_CATALOG).
    # key = tên ảnh trong catalog, ổn định.
    tole_them = [{"key": pic, "name": name, "rows": them(v, khong_gia=name in WEB_KHONG_GIA)}
                 for name, pic, _b, v in T.TOLE if name not in G.BO_KHOI_CATALOG]
    song_ngang = [{"key": pic, "name": name, "rows": them(v)}
                  for name, pic, _b, v in T.SONG_NGANG if name not in G.BO_KHOI_CATALOG]

    # "Áp dụng từ" = ngày catalog in (catalog-htp.pdf) được tạo, để web và bản in ghi cùng một ngày.
    # Chạy lại file này để đưa ảnh mới lên web thì ngày KHÔNG nhảy sang hôm nay.
    pdf = G.HERE / "catalog-htp.pdf"
    ngay = date.fromtimestamp(pdf.stat().st_mtime) if pdf.exists() else date.today()

    return {"APPLIED_FROM": ngay.strftime("%d/%m/%Y"), "NAN_DUC": nan, "TAM_LIEN": tam_lien,
            "UC_SWATCHES": uc_swatches, "TOLE_THEM": tole_them, "SONG_NGANG": song_ngang,
            "CUA_KEO": keo, "MOTOR": motor, "PHU_KIEN": phu_kien, "BINH_TICH_DIEN": binh,
            "NHOM_KINH": nhom}


TYPES = """
/** Đơn giá đầy đủ (đồng). `null` = chưa niêm yết giá trên web → hiện "Liên hệ". */
export type Gia = number | null;

export interface MauNan {
  code: string; // mã in trên nan
  brand: string;
  line: string; // dòng in trên nan ("High class"…), "" nếu không có
  printed: string; // thông số in trên nan, "" nếu không có
  goc: string | null; // ảnh nghiêng (đã tách nền)
  mat: string | null; // ảnh thẳng mặt
  gia: Gia;
}
export interface DongGia { mau: string; label: string; mm: string; gia: Gia }
export interface NhomTamLien { key: "dai_loan" | "uc" | "inox"; name: string; rows: DongGia[] }
export interface DongKeo { mau: string; label: string; mm: string; coLa: Gia; khongLa: Gia }
export interface Motor {
  name: string;
  sucNang: string | null;
  dienTich: string;
  /** Khoảng diện tích cửa (m²) của tải này, dò từ CRM: tuM2 ≤ diện tích < denM2. null = không giới hạn / cửa Úc. */
  tuM2: number | null;
  denM2: number | null;
  gia: number;
}
export interface PhuKien { key: "khoa_tole" | "khoa_uc"; name: string; donVi: string; gia: number }
/** Bình tích điện, hai loại của catalog (YH, SH). Catalog in để trống ô giá → gia null. */
export interface BinhTichDien { loai: string; gia: Gia }
export interface NhomKinh { group: string; rows: { mau: string; gia: Gia }[] }
/** Dòng chưa có trong CRM (htp/gia_them.py). key = tole_son_tinh_dien | tole_sieu_truong | song_ngang_thep */
export interface SanPhamThem { key: string; name: string; rows: { mau: string; gia: Gia }[] }
"""

DECL = [("APPLIED_FROM", "string"), ("NAN_DUC", "MauNan[]"), ("TAM_LIEN", "NhomTamLien[]"),
        ("UC_SWATCHES", "string[]"), ("TOLE_THEM", "SanPhamThem[]"), ("SONG_NGANG", "SanPhamThem[]"),
        ("CUA_KEO", "DongKeo[]"), ("MOTOR", "Motor[]"), ("PHU_KIEN", "PhuKien[]"),
        ("BINH_TICH_DIEN", "BinhTichDien[]"), ("NHOM_KINH", "NhomKinh[]")]


def write_ts(d: dict) -> None:
    out = ["// MÁY SINH — đừng sửa tay. Nguồn: Enki/htp/catalog/export_web.py",
           "// Giá lấy từ product/htp-crm/pricing.py (bảng khách lẻ) + htp/gia_them.py, y như catalog PDF.",
           "// Đổi giá: sửa trong CRM rồi chạy lại export_web.py. Thông số: lib/bang-gia-specs.ts",
           TYPES]
    for name, ts_type in DECL:
        out.append(f"export const {name}: {ts_type} = "
                   f"{json.dumps(d[name], ensure_ascii=False, indent=2)};\n")
    DATA_TS.write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    if not SITE.is_dir():
        raise SystemExit(f"Không thấy repo website ở {SITE}")
    n = export_images()
    k = export_minh_hoa()
    d = data()
    write_ts(d)
    lien_he = sum(m["gia"] is None for m in d["NAN_DUC"])
    print(f"wrote {DATA_TS} ({len(d['NAN_DUC'])} mẫu nan, {lien_he} liên hệ; "
          f"{len(d['UC_SWATCHES'])} ảnh tole Úc; tole thêm: {', '.join(t['key'] for t in d['TOLE_THEM'])}; "
          f"song ngang: {', '.join(t['key'] for t in d['SONG_NGANG'])}; "
          f"bình {'/'.join(b['loai'] for b in d['BINH_TICH_DIEN'])} liên hệ)"
          f" + {n} ảnh → {NAN_DIR} + {k} ảnh minh họa AI → {MINH_HOA_DIR}")
