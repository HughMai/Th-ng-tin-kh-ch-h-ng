# 03 · Writer
**Brief followed:** 02-strategist.md ("Brief for Writer", Pieces 1–3) · voice from `.agents/product-marketing.md` (Brand Voice, Customer Language) · placeholders matched to `product/htp-crm/templates_vi.py`

Each piece is 4 lines (one Zalo line per row, paste with the line breaks). Nothing personal is in this file: names, prices and dates are all placeholders.

---

## Piece 1 — Zalo · KH whose cửa cuốn quote was lost (2 khách)

```text
Chào {ten}, em là {nguoi_gui} bên Hưng Thành Phát ạ. Cảm ơn nhà mình đã cho bên em báo giá bộ {san_pham} vừa rồi.
Em có tính thêm một phương án nữa cho mình tham khảo: {phuong_an_moi}, giá {gia_moi}.
Bảo hành {so_thang} tháng, CO/CQ đầy đủ và lắp xong mới thanh toán thì vẫn giữ y như cũ ạ.
Mình muốn coi báo giá chi tiết phương án này thì nhắn em một tiếng, em gửi liền nha.
```

**Placeholders:** `{ten}` customer name as stored · `{nguoi_gui}` who is sending · `{san_pham}` "cửa cuốn" · `{phuong_an_moi}` what changes, in a few plain words (e.g. "đổi qua lá tole Úc 5.2zem") · `{gia_moi}` the new price, written like the original báo giá · `{so_thang}` number only (e.g. 24).

**If the same person already talked to them on the phone:** start line 2 with "Như hồi nãy em có nói, em tính thêm…" instead of "Em có tính thêm…".

> EN gloss: Thanks them for letting HTP quote. Offers one alternative configuration and its price, and says the warranty, CO/CQ and pay-after-install stay the same. CTA: "message me if you want the detailed báo giá for this option, I'll send it right away."

---

## Piece 2 — Zalo · KH with a motorized cửa cuốn and no bình lưu điện (≤14)

```text
Chào {ten}, em là {nguoi_gui} bên Hưng Thành Phát ạ.
Bộ {san_pham} nhà mình lắp hồi tháng {thang_lap} chưa có bình lưu điện, lỡ cúp điện là cửa không chạy, xe không ra được, tiệm cũng không mở được.
Bên em lắp thêm bình trọn gói tận nơi {gia_binh_luu_dien}, bảo hành {bh_binh}, lúc qua lắp thợ kiểm tra và tra dầu cửa cho mình luôn, miễn phí.
Mình muốn lắp thì nhắn em ngày nào tiện, bên em xếp lịch qua nha.
```

**Placeholders:** `{ten}` · `{nguoi_gui}` · `{san_pham}` "cửa cuốn" · `{thang_lap}` month number only (e.g. 8) · `{gia_binh_luu_dien}` one installed price · `{bh_binh}` with the unit (e.g. "12 tháng").

**If the install month isn't known:** replace "lắp hồi tháng {thang_lap}" with "bên em lắp cho nhà mình".

> EN gloss: Your motorized shutter has no backup battery, so in a power cut the door won't run: the car can't get out and the shop can't open. One all-in installed price plus warranty, and a free check and oiling of the door during the visit. CTA: "reply with a day that suits and we'll book it."

---

## Piece 3 — Zalo · installed, fully-paid KH, never asked, 1–3 months after install (catch-up review batch)

```text
Chào {ten}, em bên Hưng Thành Phát ạ. Bộ {san_pham} nhà mình lắp cũng được một thời gian, giờ em mới hỏi thăm: mình dùng có êm không ạ?
Em xin nhờ mình viết giúp bên em vài dòng đánh giá trên Google nha: {link}
Chỉ cần ghi nhà mình lắp gì, bên em làm có đúng hẹn không là được rồi ạ.
Đánh giá thật của mình giúp bà con khác dễ chọn chỗ làm cửa hơn. Em cảm ơn nhiều ạ!
```

**Placeholders:** only `{ten}`, `{san_pham}` and `{link}`, the same set the CRM passes to `review_request` today. `{link}` defaults to `GOOGLE_REVIEW_LINK`, so the link is the same for everyone.

If the dev agent wants this inside the CRM, here it is as a `templates_vi.py` entry, written as a **new key** so the current one isn't overwritten (see Notes):

```python
    # Catch-up review ask, 1–3 months after install (KH only). Same link for everyone.
    "review_request_late": (
        "Chào {ten}, em bên Hưng Thành Phát ạ. Bộ {san_pham} nhà mình lắp cũng được "
        "một thời gian, giờ em mới hỏi thăm: mình dùng có êm không ạ?\n"
        "Em xin nhờ mình viết giúp bên em vài dòng đánh giá trên Google nha: {link}\n"
        "Chỉ cần ghi nhà mình lắp gì, bên em làm có đúng hẹn không là được rồi ạ.\n"
        "Đánh giá thật của mình giúp bà con khác dễ chọn chỗ làm cửa hơn. Em cảm ơn nhiều ạ!"
    ),
```

> EN gloss: Apologises lightly for asking late and checks the door is running smoothly. Asks for a few lines on Google at the link, suggesting they mention what was installed and whether it was on time. Says an honest review helps other people choose. No "if satisfied", no stars, no gift. One CTA.

---

## Notes for Strategist
- **Piece 3 must stay inside `{ten}`/`{san_pham}`/`{link}`.** `views.py:589` and `app.py:2030` call `render("review_request", ten=…, san_pham=…)` and pass nothing else. Adding `{nguoi_gui}` or `{thang_lap}` would make the CRM crash with a KeyError. That's why Piece 3 has no sender name.
- **New key, not a replacement.** Once Fix 1 ships, `review_request` serves the 14-day queue, and "lắp cũng được một thời gian, giờ em mới hỏi thăm" would be wrong for a door installed last week. The catch-up batch falls outside the 14-day window anyway, so it gets pasted by hand. If you'd rather keep one template, change line 1's middle to "Bộ {san_pham} nhà mình lắp xong mấy bữa nay, mình dùng có êm không ạ?" and keep the rest. It still renders with no code change.
- **`{ten}` is the raw `customer_name`.** If names are stored without an honorific ("A", not "anh A"), "Chào A" is rude to an older khách. That's already a problem in the live templates. Someone needs to check how names are stored before the batch goes out. In the body I wrote "mình" / "nhà mình" instead of the literal "anh/chị", so the copy fits any khách and doesn't read like a form letter.
- **Sender sits in the greeting.** In Pieces 1 and 2, `{nguoi_gui}` goes in line 1 ("em là … bên Hưng Thành Phát ạ") rather than a separate sign-off, which keeps them at 4 lines. "Em" is the shop register. If Dad sends from his own Zalo to a khách younger than him, the family may want to adjust it.
- **Piece 1, price format.** `{gia_moi}` has to be stated the same way as the original báo giá, with or without VAT. 86% of orders carry VAT, and a mismatch would make the new option look cheaper or dearer than it really is. "Em gửi liền" promises a fast turnaround, so Dad should have the new báo giá ready before this goes out. I didn't call the option cheaper, and nothing hints the first price was too high: the lower number speaks for itself.
- **Piece 2, check the claim with Dad.** "Cửa không chạy" is always true without power. "Xe không ra được" assumes there's no easy manual release. If HTP's motors have a hand chain (xích kéo tay), change that clause to "muốn mở phải kéo tay cực lắm". I used "cúp điện" rather than "mất điện" because it's the everyday Miền Tây word. If Dad doesn't approve the free kiểm tra + tra dầu, delete everything after "bảo hành {bh_binh}" on line 3 and end with a period.
- **`{san_pham}` on "khác" orders** renders as "bộ sản phẩm", which reads oddly. For the 8 khác orders, type the real product by hand.
- **Piece 3 reply handling.** "Dùng có êm không ạ?" will sometimes bring back a complaint. The family should fix the problem first and not send the link again. The "đúng hẹn không" prompt is neutral on purpose (it asks, it doesn't lead), so every khách gets the same ask.
