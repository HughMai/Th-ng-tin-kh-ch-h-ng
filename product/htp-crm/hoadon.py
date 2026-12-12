"""Hóa đơn nháp bot (Hughie, 11/12/2026): Telegram → draft VAT invoice on Viettel vInvoice → PDF back.

Hughie sends the buyer's tên đơn vị, địa chỉ, MST and the money as a message, or an HTP
báo giá PDF (MST in the caption when the quote lacks it). Claude Haiku reads it into
fields; the code checks them (MST check digit, SL × đơn giá = thành tiền, the quote's
totals), saves a draft on vInvoice and sends the draft's PDF back to forward to the
customer. "chưa thuế" in a message adds VAT on top; otherwise the money is the total.

Never issues. The only Viettel calls are SAVE_DRAFT and PREVIEW (spec 7.8, 7.20): a draft
has no number and no signature until a person clicks Phát hành in the portal, and the
bot's own vInvoice login has no Phát hành right either.

Runs as the `hoadon` service in docker-compose.yml: long-polls its own Telegram bot, no
port, no public route. Env: HOADON_TG_TOKEN, TELEGRAM_CHAT_ID (the only chat it answers),
OPENROUTER_API_KEY, VINVOICE_USER, VINVOICE_PASS.
"""
import base64
import json
import os
import re
import time
import uuid
from datetime import datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal

import requests

SELLER_MST = "1800711124"
API = "https://api-vinvoice.viettel.vn/services/einvoiceapplication/api/InvoiceAPI/"
SAVE_DRAFT = "InvoiceWS/createOrUpdateInvoiceDraft/"   # stores a draft: no number, not signed
PREVIEW = "InvoiceUtilsWS/createInvoiceDraftPreview/"  # the same data as a PDF, stores nothing
AI_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "anthropic/claude-haiku-5.5"  # same model and key as messenger_ai.py
RATES = (0, 5, 8, 10)
VN = timezone(timedelta(hours=7))

TG_TOKEN = os.environ.get("HOADON_TG_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
AI_KEY = os.environ.get("OPENROUTER_API_KEY", "")
VT_AUTH = (os.environ.get("VINVOICE_USER", ""), os.environ.get("VINVOICE_PASS", ""))

PROMPT = """You turn one request from Hưng Thành Phát (HTP, the seller, MST 1800711124) into the \
fields of a draft VAT invoice (hóa đơn GTGT). The request is a forwarded chat message, an HTP báo \
giá PDF, or both. Answer with one JSON object and nothing else:

{"buyer": "", "tax_code": "", "address": "",
 "items": [{"name": "", "unit": "", "quantity": 0, "unit_price": 0, "amount": 0}],
 "vat_included": true, "vat_rate": null, "doc_subtotal": null, "doc_total": null}

- buyer, tax_code, address: the customer's tên đơn vị, mã số thuế and địa chỉ, copied as written \
(keep upper case, drop a trailing dot). Never HTP's own details. On a báo giá the customer follows \
"Kính gửi"; a 10-digit number in its "Điện thoại" field that does not start with 0 is the MST. \
tax_code is digits only (a branch keeps its "-001"). Leave a field "" when the request doesn't \
give it. Never guess.
- items: the invoice lines. Báo giá: one per product row (not section headings), name as in \
"Nội dung sản phẩm", unit = ĐVT, quantity = SL (for ĐVT m², the m² area), unit_price = Đơn giá, \
amount = Thành tiền. Message: usually one line naming the work or goods, obvious typos fixed \
("xửa chữa" → "sửa chữa"), unit "" unless the message gives one, quantity 1, \
unit_price = amount = the money given (unless it gives a quantity and a price).
- Money is whole đồng: "2.700.000", "2,7 triệu" and "2tr7" are all 2700000.
- vat_included: false when the money is before tax: the message says "chưa thuế", "chưa VAT", \
"chưa bao gồm thuế" or "trước thuế", or it is a báo giá that adds VAT under its subtotal. \
Otherwise true: the money is what the buyer pays in total.
- vat_rate: the VAT rate written (10, 8, 5 or 0), else null.
- doc_subtotal, doc_total: on a báo giá, "CỘNG TIỀN HÀNG" and "TỔNG CỘNG" as printed; else null.
"""

HELP = ("Gửi thông tin xuất hóa đơn: tên công ty, địa chỉ, MST, nội dung và số tiền. "
        "Hoặc gửi file báo giá PDF, ghi MST ở phần chú thích nếu báo giá chưa có.\n"
        "Có chữ \"chưa thuế\" thì bot cộng thêm VAT. Không có thì số tiền là tổng đã gồm VAT.\n"
        "Bot chỉ lưu nháp trên vInvoice rồi gửi lại file PDF. Phát hành thì anh tự bấm trên vInvoice.")


def half_up(d) -> int:
    return int(Decimal(d).quantize(Decimal(1), ROUND_HALF_UP))


def num(d: Decimal):
    return int(d) if d == d.to_integral_value() else float(d)


def vnd(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def mst_ok(mst: str) -> bool:
    """10 digits with a valid check digit (optionally "-NNN" for a branch), or a 12-digit
    CCCD, which hộ kinh doanh use as MST since 07/2025."""
    if re.fullmatch(r"\d{12}", mst):
        return True
    if not re.fullmatch(r"\d{10}(-\d{3})?", mst):
        return False
    check = 10 - sum(int(a) * w for a, w in zip(mst, (31, 29, 23, 19, 17, 13, 7, 5, 3))) % 11
    return check < 10 and check == int(mst[9])


def read(text: str, pdf: bytes | None) -> dict:
    """Claude Haiku reads the message and/or báo giá PDF into the invoice fields."""
    content = [{"type": "text", "text": text or "(chỉ có file báo giá)"}]
    if pdf:
        content.append({"type": "file", "file": {
            "filename": "bao-gia.pdf", "file_data": "data:application/pdf;base64," + base64.b64encode(pdf).decode()}})
    r = requests.post(AI_URL, headers={"Authorization": f"Bearer {AI_KEY}"}, timeout=120, json={
        "model": MODEL, "max_tokens": 4000, "reasoning": {"effort": "low"},
        "plugins": [{"id": "file-parser", "pdf": {"engine": "native"}}],
        "messages": [{"role": "system", "content": PROMPT}, {"role": "user", "content": content}]})
    r.raise_for_status()
    out = r.json()["choices"][0]["message"]["content"] or ""
    req = json.loads(out[out.find("{"):out.rfind("}") + 1])
    req["vat_rate"] = 10 if req.get("vat_rate") is None else req["vat_rate"]
    req["vat_included"] = req.get("vat_included") is not False  # not stated: the money is the total
    return req


def problems(req: dict) -> list[str]:
    """What stops a draft: missing buyer details, a bad MST, a line that doesn't add up."""
    out = [f"thiếu {name}" for key, name in (("buyer", "tên đơn vị"), ("address", "địa chỉ"), ("tax_code", "MST"))
           if not str(req.get(key) or "").strip()]
    mst = str(req.get("tax_code") or "").strip()
    if mst and not mst_ok(mst):
        out.append(f"MST {mst} không hợp lệ, có thể gõ nhầm một số")
    if req.get("vat_rate") not in RATES:
        out.append(f"thuế suất {req.get('vat_rate')}% không dùng được (chỉ 0, 5, 8, 10)")
    if not req.get("items"):
        out.append("thiếu nội dung và số tiền")
    for it in req.get("items") or []:
        name = it.get("name") or "?"
        try:
            q, p, a = (Decimal(str(it.get(k) or 0)) for k in ("quantity", "unit_price", "amount"))
        except ArithmeticError:
            out.append(f"dòng \"{name}\": không đọc được số")
            continue
        if not it.get("name") or q <= 0 or p <= 0:
            out.append(f"dòng \"{name}\" thiếu tên, số lượng hoặc đơn giá")
        elif a and abs(q * p - a) > 1:
            out.append(f"dòng \"{name}\": {num(q)} × {vnd(half_up(p))} không bằng {vnd(half_up(a))}")
    return out


def invoice(req: dict, txn: str) -> dict:
    """The vInvoice payload (spec 6.2–6.8) for a request with no problems. Whole đồng, VAT
    rounded half up; money that already includes VAT keeps its exact total."""
    rate, incl = int(req["vat_rate"]), req["vat_included"]
    rows, pre, gross = [], [], []
    for it in req["items"]:
        qty, price = Decimal(str(it["quantity"])), Decimal(str(it["unit_price"]))
        unit = Decimal(half_up(price * 100 / (100 + rate))) if incl else price
        rows.append((it, qty, unit))
        pre.append(half_up(qty * unit))
        gross.append(half_up(qty * price))
    total_pre = sum(pre)
    tax = sum(gross) - total_pre if incl else half_up(Decimal(total_pre) * rate / 100)
    taxes = [half_up(Decimal(p) * rate / 100) for p in pre]
    taxes[-1] += tax - sum(taxes)  # the lines add up to the invoice's VAT exactly
    return {
        "generalInvoiceInfo": {
            "transactionUuid": txn, "invoiceType": "1", "templateCode": "1/001",
            "invoiceSeries": f"C{datetime.now(VN):%y}TTP", "currencyCode": "VND", "exchangeRate": 1,
            "adjustmentType": "1", "paymentStatus": False, "cusGetInvoiceRight": True},
        "buyerInfo": {"buyerLegalName": req["buyer"].strip(), "buyerTaxCode": req["tax_code"].strip(),
                      "buyerAddressLine": req["address"].strip()},
        "payments": [{"paymentMethod": "3", "paymentMethodName": "TM/CK"}],
        "itemInfo": [{"lineNumber": i, "selection": 1, "itemName": it["name"], "unitName": it.get("unit") or "việc làm",
                      "quantity": num(qty), "unitPrice": num(unit), "itemTotalAmountWithoutTax": p,
                      "taxPercentage": rate, "taxAmount": t, "itemTotalAmountWithTax": p + t}
                     for i, ((it, qty, unit), p, t) in enumerate(zip(rows, pre, taxes), 1)],
        "taxBreakdowns": [{"taxPercentage": rate, "taxableAmount": total_pre, "taxAmount": tax}],
        "summarizeInfo": {"sumOfTotalLineAmountWithoutTax": total_pre, "totalAmountWithoutTax": total_pre,
                          "totalTaxAmount": tax, "totalAmountWithTax": total_pre + tax, "discountAmount": 0},
    }


def viettel(path: str, payload: dict) -> dict:
    """POST to one of the two draft endpoints. Raises with Viettel's own error text."""
    if path not in (SAVE_DRAFT, PREVIEW):
        raise ValueError(f"refused: {path} is not a draft endpoint")
    r = requests.post(API + path + SELLER_MST, json=payload, auth=VT_AUTH, timeout=90)
    try:
        j = r.json()
    except ValueError:
        raise RuntimeError(f"HTTP {r.status_code}") from None
    if r.status_code != 200 or j.get("errorCode"):
        raise RuntimeError(f"{j.get('errorCode') or r.status_code} {j.get('description') or j.get('message') or ''}".strip())
    return j


def caption(req: dict, inv: dict) -> str:
    s, rate = inv["summarizeInfo"], int(req["vat_rate"])
    pre, tax, total = s["totalAmountWithoutTax"], s["totalTaxAmount"], s["totalAmountWithTax"]
    lines = ["Đã lưu nháp trên vInvoice, chưa phát hành.",
             f"{req['buyer']} · MST {req['tax_code']}",
             f"Tiền hàng {vnd(pre)} + VAT {rate}% {vnd(tax)} = {vnd(total)}",
             "Số tiền trong tin là tổng đã gồm VAT." if req["vat_included"] else f"Giá chưa VAT, đã cộng VAT {rate}%."]
    for key, label, mine in (("doc_subtotal", "Tiền hàng", pre), ("doc_total", "Tổng", total)):
        if req.get(key) and half_up(Decimal(str(req[key]))) != mine:
            lines.insert(0, f"⚠️ {label} trên báo giá {vnd(half_up(Decimal(str(req[key]))))}, "
                            f"trên hóa đơn {vnd(mine)}. Xem lại trước khi gửi khách.")
    return "\n".join(lines)[:1024]


# --- Telegram -------------------------------------------------------------------------

def tg(method: str, timeout: int = 30, **kw) -> dict:
    return requests.post(f"https://api.telegram.org/bot{TG_TOKEN}/{method}", timeout=timeout, **kw).json()


def send(chat: int, text: str, reply_to: int | None = None) -> int | None:
    body = {"chat_id": chat, "text": text, **({"reply_to_message_id": reply_to} if reply_to else {})}
    return (tg("sendMessage", json=body).get("result") or {}).get("message_id")


def tg_file(file_id: str) -> bytes:
    path = tg("getFile", json={"file_id": file_id})["result"]["file_path"]
    return requests.get(f"https://api.telegram.org/file/bot{TG_TOKEN}/{path}", timeout=60).content


pending: dict[int, tuple[str, bytes | None]] = {}  # bot's "chưa lập được" message → the request it is about


def handle(msg: dict) -> None:
    chat, mid = msg["chat"]["id"], msg["message_id"]
    if str(chat) != CHAT_ID:
        return  # anyone else who finds the bot gets nothing
    text = (msg.get("text") or msg.get("caption") or "").strip()
    if text.startswith(("/start", "/help")):
        send(chat, HELP)
        return
    pdf, doc = None, msg.get("document")
    if doc:
        if doc.get("mime_type") != "application/pdf":
            send(chat, "Chỉ đọc được file PDF.", mid)
            return
        pdf = tg_file(doc["file_id"])
    earlier = pending.pop((msg.get("reply_to_message") or {}).get("message_id"), None)
    if earlier:  # a reply to "chưa lập được" adds to that request
        text, pdf = f"{earlier[0]}\n{text}".strip(), pdf or earlier[1]
    if not (text or pdf):
        send(chat, "Chưa đọc được ảnh. Gửi chữ hoặc file PDF.", mid)
        return
    tg("sendChatAction", json={"chat_id": chat, "action": "upload_document"})
    try:
        req = read(text, pdf)
    except Exception as e:
        send(chat, f"AI không đọc được tin này ({e}). Gửi lại sau ít phút.", mid)
        return
    bad = problems(req)
    if bad:
        m = send(chat, "Chưa lập được nháp:\n• " + "\n• ".join(bad) + "\nTrả lời tin này để bổ sung.", mid)
        if m:
            pending[m] = (text, pdf)
            while len(pending) > 20:
                pending.pop(next(iter(pending)))
        return
    inv = invoice(req, str(uuid.uuid5(uuid.NAMESPACE_URL, f"tg:{chat}:{mid}")))  # a redelivered update reuses it
    try:
        viettel(SAVE_DRAFT, inv)
    except Exception as e:
        send(chat, f"vInvoice không lưu được nháp: {e}", mid)
        return
    try:
        out = base64.b64decode(viettel(PREVIEW, inv)["fileToBytes"])
    except Exception as e:
        send(chat, f"Đã lưu nháp nhưng không lấy được PDF ({e}). Tải trong vInvoice, mục Hóa đơn chưa phát hành.", mid)
        return
    name = re.sub(r'[\\/:*?"<>|]+', " ", req["buyer"]).strip()[:120] + ".pdf"
    tg("sendDocument", timeout=60, data={"chat_id": chat, "caption": caption(req, inv), "reply_to_message_id": mid},
       files={"document": (name, out, "application/pdf")})
    print(f"draft saved: {req['tax_code']} {inv['summarizeInfo']['totalAmountWithTax']}", flush=True)


def main() -> None:
    missing = [k for k in ("HOADON_TG_TOKEN", "TELEGRAM_CHAT_ID", "OPENROUTER_API_KEY", "VINVOICE_USER",
                           "VINVOICE_PASS") if not os.environ.get(k)]
    if missing:
        raise SystemExit("hoadon: missing " + ", ".join(missing))
    print("hoadon bot up", flush=True)
    offset = None
    while True:
        try:
            updates = tg("getUpdates", timeout=60, json={"offset": offset, "timeout": 50,
                                                         "allowed_updates": ["message"]})["result"]
        except Exception as e:
            print("getUpdates:", hide(e), flush=True)
            time.sleep(5)
            continue
        for u in updates:
            offset = u["update_id"] + 1
            if "message" not in u:
                continue
            try:
                handle(u["message"])
            except Exception as e:
                print("handle:", hide(e), flush=True)
                if str(u["message"]["chat"]["id"]) == CHAT_ID:
                    send(CHAT_ID, f"Lỗi: {hide(e)}")


def hide(e: Exception) -> str:
    """requests puts the URL, and so the bot token, into its error text."""
    return repr(e).replace(TG_TOKEN, "***") if TG_TOKEN else repr(e)


if __name__ == "__main__":
    main()
