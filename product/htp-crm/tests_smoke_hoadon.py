"""Smoke test: the hóa đơn nháp bot (hoadon.py).

1. Money: VAT taken out of a total (2.700.000 → 2.454.545 + 245.455, Hughie's own draft of
   11/12), VAT on top of "chưa thuế" money, a báo giá line, m² quantities, 8%, VAT-inclusive
   ×3, line taxes that add up to the invoice's exactly.
2. MST check digit (10 digits, branch -NNN, 12-digit CCCD).
3. What stops a draft.
4. Viettel: the code names only the two draft endpoints, and any other path is refused
   before a request leaves.
5. Telegram: only Hughie's chat is answered; a text becomes a saved draft + its PDF; a
   báo giá PDF missing its MST is asked about and the reply finishes it; a Viettel error
   sends no PDF; /start; a non-PDF file.

AI, Viettel and Telegram are stubbed. Run with:
PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_hoadon.py
"""
import base64
import os
import re
import types
from pathlib import Path

os.environ.update({"HOADON_TG_TOKEN": "123:secret", "TELEGRAM_CHAT_ID": "42", "OPENROUTER_API_KEY": "k",
                   "VINVOICE_USER": "bot-user", "VINVOICE_PASS": "bot-pass"})
import hoadon

SG = "CÔNG TY TNHH MTV THƯƠNG MẠI SÀI GÒN HẬU GIANG"


def req(**kw) -> dict:
    r = {"buyer": SG, "tax_code": "6300028342", "address": "319 TRẦN HƯNG ĐẠO, PHƯỜNG VỊ THANH, TP. CẦN THƠ",
         "items": [{"name": "Sửa chữa cửa cuốn", "unit": "", "quantity": 1, "unit_price": 2700000, "amount": 2700000}],
         "vat_included": True, "vat_rate": 10, "doc_subtotal": None, "doc_total": None}
    r.update(kw)
    return r


def line(name, unit, qty, price):
    return {"name": name, "unit": unit, "quantity": qty, "unit_price": price, "amount": round(qty * price)}


def sums(r) -> tuple:
    s = hoadon.invoice(r, "t")["summarizeInfo"]
    return s["totalAmountWithoutTax"], s["totalTaxAmount"], s["totalAmountWithTax"]


# 1. Money
assert sums(req()) == (2454545, 245455, 2700000), sums(req())
first = hoadon.invoice(req(), "t")["itemInfo"][0]
assert (first["unitName"], first["quantity"], first["unitPrice"], first["itemTotalAmountWithTax"]) == \
    ("việc làm", 1, 2454545, 2700000), first
assert sums(req(vat_included=False)) == (2700000, 270000, 2970000)
assert sums(req(vat_included=False, items=[line("Motor SH 600", "bộ", 1, 4200000)])) == (4200000, 420000, 4620000)
m2 = hoadon.invoice(req(vat_included=False, items=[line("Cửa cuốn", "m²", 12.6, 1150000),
                                                   line("Motor", "bộ", 1, 4200000)]), "t")
assert m2["itemInfo"][0]["quantity"] == 12.6 and m2["itemInfo"][0]["itemTotalAmountWithoutTax"] == 14490000
assert m2["summarizeInfo"]["totalAmountWithTax"] == 20559000, m2["summarizeInfo"]
odd = hoadon.invoice(req(vat_included=False, items=[line("A", "cái", 1, 1234565), line("B", "cái", 1, 2345675)]), "t")
assert odd["summarizeInfo"]["totalTaxAmount"] == 358024 == odd["taxBreakdowns"][0]["taxAmount"] \
    == sum(x["taxAmount"] for x in odd["itemInfo"]), odd["itemInfo"]
assert sums(req(vat_rate=8)) == (2500000, 200000, 2700000)
assert sums(req(items=[line("Remote", "cái", 3, 1000000)])) == (2727273, 272727, 3000000)
g = hoadon.invoice(req(), "abc")["generalInvoiceInfo"]
assert g["templateCode"] == "1/001" and re.fullmatch(r"C\d\dTTP", g["invoiceSeries"]) and g["transactionUuid"] == "abc"
print("1. money: VAT out of a total, on top of chưa thuế, m², 8%, line taxes add up OK")

# 2. MST
for good in ("6300028342", "1100793386", "1800711124", "0100109106", "0100109106-001", "079203001234"):
    assert hoadon.mst_ok(good), good
for bad in ("6300028341", "630002834", "MST 6300028342", "", "6300028342-01"):
    assert not hoadon.mst_ok(bad), bad
print("2. MST check digit OK")

# 3. What stops a draft
assert hoadon.problems(req()) == []
assert hoadon.problems(req(tax_code="", address=" ")) == ["thiếu địa chỉ", "thiếu MST"]
assert any("gõ nhầm" in p for p in hoadon.problems(req(tax_code="6300028341")))
assert any("thuế suất 7%" in p for p in hoadon.problems(req(vat_rate=7)))
assert any("không bằng" in p for p in hoadon.problems(req(items=[{**line("Motor", "bộ", 2, 4200000), "amount": 4200000}])))
assert hoadon.problems(req(items=[])) == ["thiếu nội dung và số tiền"]
assert any("không đọc được số" in p for p in hoadon.problems(req(items=[{"name": "X", "quantity": 1, "unit_price": "2.700.000"}])))
print("3. missing details, bad MST, bad rate, lines that don't add up stop the draft OK")

# 4. Only the two draft endpoints exist in the code, and nothing else gets out
src = Path(hoadon.__file__).read_text(encoding="utf-8")
assert set(re.findall(r"Invoice(?:Utils)?WS/\w+", src)) == \
    {"InvoiceWS/createOrUpdateInvoiceDraft", "InvoiceUtilsWS/createInvoiceDraftPreview"}, re.findall(r"Invoice\w*WS/\w+", src)


class R:
    def __init__(self, body=None, status=200, content=b""):
        self.status_code, self._body, self.content = status, body, content

    def json(self):
        return self._body


calls, viettel_said, next_id = [], {}, iter(range(1000, 2000))


def fake_post(url, **kw):
    calls.append((url, kw))
    if url.startswith(hoadon.API):
        return R(viettel_said.get(url.split("/")[-2], {"errorCode": None, "description": None, "result": {}}))
    method = url.rsplit("/", 1)[1]
    if method == "getFile":
        return R({"ok": True, "result": {"file_path": "documents/bg.pdf"}})
    return R({"ok": True, "result": {"message_id": next(next_id)}})


hoadon.requests = types.SimpleNamespace(post=fake_post, get=lambda url, **kw: R(content=b"%PDF-quote"))
try:
    hoadon.viettel("InvoiceWS/createInvoice/", {})
    raise AssertionError("an issuing path got through")
except ValueError:
    pass
assert calls == []
print("4. only createOrUpdateInvoiceDraft + createInvoiceDraftPreview; createInvoice refused before sending OK")

# 5. Telegram
reads = []


def fake_read(text, pdf):
    reads.append((text, pdf))
    return answers.pop(0)


hoadon.read = fake_read
viettel_said["createInvoiceDraftPreview"] = {"errorCode": None, "fileToBytes": base64.b64encode(b"%PDF-draft").decode()}


def msg(mid, text=None, chat=42, **kw):
    return {"message_id": mid, "chat": {"id": chat}, **({"text": text} if text else {}), **kw}


def sent(method):
    return [kw for url, kw in calls if url.endswith("/" + method)]


def vt_calls():
    return [(url, kw) for url, kw in calls if url.startswith(hoadon.API)]


# 5a. A stranger gets nothing, not even a read
answers = []
hoadon.handle(msg(1, "MST 6300028342 xuất hd 1tr", chat=99))
assert calls == [] and reads == []

# 5b. Hughie's text → draft saved, then its PDF, named after the buyer
answers = [req(vat_included=False)]
hoadon.handle(msg(2, "Em xuất hd sửa chữa cửa cuốn 2.700.000 chưa thuế ... MST: 6300028342"))
(save_url, save), (pv_url, pv) = vt_calls()
assert save_url == hoadon.API + "InvoiceWS/createOrUpdateInvoiceDraft/1800711124", save_url
assert pv_url == hoadon.API + "InvoiceUtilsWS/createInvoiceDraftPreview/1800711124", pv_url
assert save["auth"] == ("bot-user", "bot-pass") and save["json"] == pv["json"]
assert save["json"]["summarizeInfo"]["totalAmountWithTax"] == 2970000
doc = sent("sendDocument")[0]
assert doc["files"]["document"] == (SG + ".pdf", b"%PDF-draft", "application/pdf"), doc["files"]
assert doc["data"]["reply_to_message_id"] == 2 and "chưa phát hành" in doc["data"]["caption"] \
    and "2.700.000 + VAT 10% 270.000 = 2.970.000" in doc["data"]["caption"], doc["data"]["caption"]
print("5b. text → draft saved, then its PDF back, named after the buyer OK")

# 5c. A báo giá PDF without MST is asked about; the reply carries the PDF and finishes it
calls.clear()
answers = [req(tax_code=""), req(tax_code="1100793386", buyer="CÔNG TY CỔ PHẦN THIẾT BỊ ĐIỆN PHƯỚC THẠNH")]
hoadon.handle(msg(3, document={"file_id": "F1", "mime_type": "application/pdf"}))
ask = sent("sendMessage")[0]
assert "Chưa lập được nháp" in ask["json"]["text"] and "thiếu MST" in ask["json"]["text"] and not vt_calls()
asked_id = next(iter(hoadon.pending))
hoadon.handle(msg(4, "MST 1100793386", reply_to_message={"message_id": asked_id}))
assert reads[-1] == ("MST 1100793386", b"%PDF-quote"), reads[-1]
assert len(vt_calls()) == 2 and sent("sendDocument")[0]["files"]["document"][0] == "CÔNG TY CỔ PHẦN THIẾT BỊ ĐIỆN PHƯỚC THẠNH.pdf"
assert not hoadon.pending
print("5c. missing MST asked, reply with it finishes the draft from the same PDF OK")

# 5d. vInvoice refuses: the error goes back, no preview, no PDF
calls.clear()
viettel_said["createOrUpdateInvoiceDraft"] = {"errorCode": "INVOICE_TEMPLATE_NOT_FOUND", "description": "Không tìm thấy mẫu"}
answers = [req()]
hoadon.handle(msg(5, "xuất hd ..."))
assert len(vt_calls()) == 1 and not sent("sendDocument")
assert "INVOICE_TEMPLATE_NOT_FOUND Không tìm thấy mẫu" in sent("sendMessage")[0]["json"]["text"]
del viettel_said["createOrUpdateInvoiceDraft"]
print("5d. Viettel error reported, nothing else sent OK")

# 5e. /start, a non-PDF file; every Viettel call was one of the two draft endpoints
calls.clear()
hoadon.handle(msg(6, "/start"))
hoadon.handle(msg(7, document={"file_id": "F2", "mime_type": "image/jpeg"}))
texts = [kw["json"]["text"] for kw in sent("sendMessage")]
assert texts[0] == hoadon.HELP and texts[1] == "Chỉ đọc được file PDF.", texts
assert hoadon.hide(RuntimeError("url: /bot123:secret/getUpdates")) == "RuntimeError('url: /bot***/getUpdates')"
print("5e. /start help, non-PDF refused, bot token kept out of errors OK")

print("\nALL HÓA ĐƠN NHÁP SMOKE TESTS PASSED")
