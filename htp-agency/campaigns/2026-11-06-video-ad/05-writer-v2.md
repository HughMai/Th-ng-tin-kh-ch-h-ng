# 05 — Writer v2 (Gemini 4 Argon via agy, 2026-11-06)

> Author: Argon (writer slot), revising per 04-strategist-review.md. Strategist v2 check: **APPROVED** (Claude) — all 8 fixes applied, banned-word grep clean.

## Changes from v1

- **Fix #1 (Brand name in VO):** Added `"Hưng Thành Phát"` to the End VO in both the 28s master (`23–28s`), the 15s cut-down (`9–15s`), and `TTS-ready VO` (`end`, `cut15_end`).
- **Fix #2 (End VO sentence structure):** Replaced `"Từ 2005, nhắn hoặc gọi 0945 042 345 nha."` with two distinct sentences: `"Hưng Thành Phát, làm cửa ở Cần Thơ từ 2005. Nhắn tin hoặc gọi 0945 042 345 nha."` (and spelled out in TTS as `"Hưng Thành Phát, làm cửa ở Cần Thơ từ hai ngàn lẻ năm. Nhắn tin hoặc gọi, không chín bốn năm, không bốn hai, ba bốn năm nha."`), keeping `"Lắp xong mới trả tiền."` before them.
- **Fix #3 (Separate "từ 2005" from payment policy in FB copy A & C):**
  - **FB Primary Text A (para 2):** Split into `"Bên em làm cửa ở Cần Thơ từ năm 2005. Cửa bên em lắp xong, chạy thử, anh chị nghiệm thu rồi mới trả tiền."`
  - **FB Primary Text C (para 1):** Split into `"Lắp xong, chạy thử, nghiệm thu rồi mới trả tiền. Hưng Thành Phát bên em làm cửa cho bà con ở Cần Thơ từ năm 2005."` (113 chars).
- **Fix #4 (Job recency in FB copy C):** Changed `"vừa bàn giao"` to `"đã bàn giao"` in FB Primary Text C (para 3).
- **Fix #5 (Scope photo/Timemark claim to the video in FB copy A, B, C):** Replaced `"Mỗi công trình… đều có ảnh thật"` (A) and `"Hình công trình bên em đăng đều là ảnh thật"` (B) with `"Ảnh trong video là ảnh thật chụp tại công trình…"`, and scoped timestamp/GPS mentions to `"có ảnh"` (`"có ảnh hiện rõ ngày giờ và định vị"` / `"có ảnh ghi rõ giờ và định vị"`) across A, B, and C.
- **Fix #6 (Remove unapproved subcontractor claim in FB copy A):** Deleted `"chứ không giao lại cho thầu phụ"` from FB Primary Text A (para 3).
- **Fix #7 (Remove quality claim over still photo in Beat 4):** Changed 28s Beat 4 (`14–17s`) VO from `"Cửa cuốn lắp xong, chạy thử êm ru."` to `"Cửa cuốn lắp xong, bấm chạy thử trước mặt chủ nhà."` and caption to `"Lắp xong, chạy thử<br>trước mặt chủ nhà"`.
- **Fix #8 (Natural phrasing & caption for Hook C + clean hook captions):** Changed Hook C VO to `"Ở Cần Thơ, cửa bên em lắp xong, nghiệm thu rồi anh chị mới trả tiền."` and Hook C caption to `"Lắp xong, nghiệm thu<br>rồi mới trả tiền"`; dropped the trailing colon on Hook A and Hook B captions (`"Làm cửa ở Cần Thơ"`).

---

## Hooks

| Variant | Spoken VO line (Vietnamese) | Syllable count | On-screen caption (≤2 lines × ≤28 chars) |
|---|---|---:|---|
| **A** (Deposit fear) | Làm cửa ở Cần Thơ, sợ nhất cọc tiền xong thợ lặn mất. | 13 | Làm cửa ở Cần Thơ<br>Sợ cọc xong thợ lặn mất |
| **B** (Material swap) | Làm cửa ở Cần Thơ, sợ nhất báo nhôm dày, lắp nhôm mỏng. | 13 | Làm cửa ở Cần Thơ<br>Sợ báo nhôm dày, lắp mỏng |
| **C** (Promise first) | Ở Cần Thơ, cửa bên em lắp xong, nghiệm thu rồi anh chị mới trả tiền. | 16 | Lắp xong, nghiệm thu<br>rồi mới trả tiền |

---

## 28s master script

| t | Visual file | Spoken VO | On-screen caption (≤2 lines × ≤28 chars) |
|---|---|---|---|
| **0–3s** | **A:** `htp/video/veo/omni-shutter-up.mp4` (AI mood clip, ≤3s)<br>**B:** `nk07…/n014.jpg` (tight crop of frame/handle)<br>**C:** `p42…/m095.jpg` (crop rubble) | **A:** Làm cửa ở Cần Thơ, sợ nhất cọc tiền xong thợ lặn mất.<br>**B:** Làm cửa ở Cần Thơ, sợ nhất báo nhôm dày, lắp nhôm mỏng.<br>**C:** Ở Cần Thơ, cửa bên em lắp xong, nghiệm thu rồi anh chị mới trả tiền. | **A:** Làm cửa ở Cần Thơ<br>Sợ cọc xong thợ lặn mất<br>**B:** Làm cửa ở Cần Thơ<br>Sợ báo nhôm dày, lắp mỏng<br>**C:** Lắp xong, nghiệm thu<br>rồi mới trả tiền |
| **3–7s** | `nk01…/n001.jpg` glass facade (cover Timemark card) | Công trình bên em ở Cần Thơ, anh chị coi nè. | Công trình thật ở Cần Thơ<br>Anh chị cứ coi tận mắt |
| **7–11s** | `p42…/m095.jpg` shutter inside aluminium-glass frame (crop rubble) | Cửa cuốn, nhôm kính một đầu mối từ đo tới lắp. | Cửa cuốn + cửa nhôm kính<br>Một đầu mối từ đo tới lắp |
| **11–14s** | `nk06…/n008.jpg` 4-panel glass doors, Cái Răng | Bộ nhôm kính bốn cánh bên Cái Răng. | Cửa nhôm kính 4 cánh<br>Lắp thực tế bên Cái Răng |
| **14–17s** | `p45…/m100.jpg` clean shutter | Cửa cuốn lắp xong, bấm chạy thử trước mặt chủ nhà. | Lắp xong, chạy thử<br>trước mặt chủ nhà |
| **17–20s** | `nk07…/n014.jpg` **Timemark visible** (ward-level Ô Môn) | Ảnh thật tại chỗ, có giờ, có định vị. | Ảnh thật tại công trình<br>Có ngày giờ, định vị Ô Môn |
| **20–23s** | `p46…/m102.jpg` crew carrying frames (crop old watermark) | Xưởng nhà gia công, thợ nhà tự lắp luôn. | Xưởng nhà tự gia công<br>Thợ nhà tự đi lắp luôn |
| **23–28s** | Brand card: navy `#0A2540` / amber `#FBBF24`, logo | Lắp xong mới trả tiền. Hưng Thành Phát, làm cửa ở Cần Thơ từ 2005. Nhắn tin hoặc gọi 0945 042 345 nha. | Lắp xong mới trả tiền<br>Gọi/Nhắn: 0945 042 345 |

*(Word/syllable count check: Hook [13–16] + Beats 1–6 [59] = 72–75 spoken words in Hook+Beats; including End Card = 85–88 words without optional "Lắp xong mới trả tiền" prefix [90–93 words with it as written]. If the 5s end card runs tight in TTS, drop the opening "Lắp xong mới trả tiền" per Fix #2 since it stays on-screen.)*

---

## 15s cut-down script

| t | Visual file | Spoken VO | On-screen caption (≤2 lines × ≤28 chars) |
|---|---|---|---|
| **0–3s** | **A:** `htp/video/veo/omni-shutter-up.mp4`<br>**B:** `nk07…/n014.jpg` (tight crop)<br>**C:** `p42…/m095.jpg` (crop rubble) | **A:** Làm cửa ở Cần Thơ, sợ nhất cọc tiền xong thợ lặn mất.<br>**B:** Làm cửa ở Cần Thơ, sợ nhất báo nhôm dày, lắp nhôm mỏng.<br>**C:** Ở Cần Thơ, cửa bên em lắp xong, nghiệm thu rồi anh chị mới trả tiền. | **A:** Làm cửa ở Cần Thơ<br>Sợ cọc xong thợ lặn mất<br>**B:** Làm cửa ở Cần Thơ<br>Sợ báo nhôm dày, lắp mỏng<br>**C:** Lắp xong, nghiệm thu<br>rồi mới trả tiền |
| **3–6s** | `p42…/m095.jpg` shutter inside aluminium-glass frame (crop rubble) | Cửa cuốn, nhôm kính một đầu mối từ đo tới lắp. | Cửa cuốn + cửa nhôm kính<br>Một đầu mối từ đo tới lắp |
| **6–9s** | `nk01…/n001.jpg` glass facade (cover Timemark card) | Công trình bên em ở Cần Thơ, thợ nhà tự lắp luôn. | Công trình thật ở Cần Thơ<br>Xưởng nhà làm, thợ nhà lắp |
| **9–15s** | Brand card: navy `#0A2540` / amber `#FBBF24`, logo | Lắp xong mới trả tiền. Hưng Thành Phát, làm cửa ở Cần Thơ từ 2005. Nhắn tin hoặc gọi 0945 042 345 nha. | Lắp xong mới trả tiền<br>Gọi/Nhắn: 0945 042 345 |

---

## End card

```text
Hưng Thành Phát
Cửa cuốn · Cửa nhôm kính · Cần Thơ từ 2005
Lắp xong, chạy thử, nghiệm thu rồi mới trả tiền
Nhắn tin hoặc gọi 0945 042 345
235–237 Võ Văn Kiệt, Bình Thủy, Cần Thơ · hungthanhphat.vn
```

---

## TTS-ready VO

### 28s master segments
- **`hookA`**: `Làm cửa ở Cần Thơ, sợ nhất cọc tiền xong, thợ lặn mất.`
- **`hookB`**: `Làm cửa ở Cần Thơ, sợ nhất báo nhôm dày, lắp nhôm mỏng.`
- **`hookC`**: `Ở Cần Thơ, cửa bên em lắp xong, nghiệm thu rồi anh chị mới trả tiền.`
- **`beat1`**: `Công trình bên em ở Cần Thơ, anh chị coi nè.`
- **`beat2`**: `Cửa cuốn, nhôm kính, một đầu mối từ đo tới lắp.`
- **`beat3`**: `Bộ nhôm kính bốn cánh, bên Cái Răng.`
- **`beat4`**: `Cửa cuốn lắp xong, bấm chạy thử trước mặt chủ nhà.`
- **`beat5`**: `Ảnh thật tại chỗ, có giờ, có định vị.`
- **`beat6`**: `Xưởng nhà gia công, thợ nhà tự lắp luôn.`
- **`end`**: `Lắp xong mới trả tiền. Hưng Thành Phát, làm cửa ở Cần Thơ từ hai ngàn lẻ năm. Nhắn tin hoặc gọi, không chín bốn năm, không bốn hai, ba bốn năm nha.`

### 15s cut-down segments
- **`cut15_hookA`**: `Làm cửa ở Cần Thơ, sợ nhất cọc tiền xong, thợ lặn mất.`
- **`cut15_hookB`**: `Làm cửa ở Cần Thơ, sợ nhất báo nhôm dày, lắp nhôm mỏng.`
- **`cut15_hookC`**: `Ở Cần Thơ, cửa bên em lắp xong, nghiệm thu rồi anh chị mới trả tiền.`
- **`cut15_beat1`**: `Cửa cuốn, nhôm kính, một đầu mối từ đo tới lắp.`
- **`cut15_beat2`**: `Công trình bên em ở Cần Thơ, thợ nhà tự lắp luôn.`
- **`cut15_end`**: `Lắp xong mới trả tiền. Hưng Thành Phát, làm cửa ở Cần Thơ từ hai ngàn lẻ năm. Nhắn tin hoặc gọi, không chín bốn năm, không bốn hai, ba bốn năm nha.`

---

## Facebook ad copy

### Primary Text — Variant A (Deposit fear)
Làm cửa nhà ở Cần Thơ, anh chị sợ nhất là đưa tiền cọc xong rồi thợ hẹn lần hẹn lựa, lặn mất tăm.

Bên em làm cửa ở Cần Thơ từ năm 2005. Cửa bên em lắp xong, chạy thử, anh chị nghiệm thu rồi mới trả tiền.

Từ bộ cửa cuốn tới dàn cửa nhôm kính mặt tiền, bên em nhận trọn một đầu mối từ đo đạc tới lắp đặt. Xưởng nhà tự gia công, thợ nhà tự đi lắp luôn.

Ảnh trong video là ảnh thật chụp tại công trình bên Cái Răng, Ô Môn và nội ô Cần Thơ, có ảnh hiện rõ ngày giờ và định vị. Anh chị đang hoàn thiện nhà cứ nhắn tin kích thước hoặc gọi cho bên em nha.

📞 0945 042 345 · 235–237 Võ Văn Kiệt, Bình Thủy, Cần Thơ · hungthanhphat.vn

### Primary Text — Variant B (Material swap)
Hoàn thiện nhà ở Cần Thơ, chuyện anh chị hay ngán nhất là lúc đặt cửa báo nhôm dày, tới khi đem lại lắp thì nhôm mỏng.

Ở Hưng Thành Phát, bên em giải quyết nỗi lo đó bằng cách làm rõ từ đầu: cửa lắp xong, bấm chạy thử, anh chị kiểm tra tận tay và nghiệm thu rồi mới trả tiền.

Bên em làm nghề ở Cần Thơ từ năm 2005. Cả cửa cuốn lẫn cửa nhôm kính đều do xưởng nhà tự gia công, thợ nhà tự chở tới lắp luôn — chung một đầu mối từ khâu đo tới khâu lắp.

Ảnh trong video là ảnh thật chụp tại công trình ở Cần Thơ, có ảnh ghi rõ giờ và định vị trên ảnh. Anh chị cần làm cửa mặt tiền cứ nhắn tin hoặc gọi bên em nha.

📞 0945 042 345 · 235–237 Võ Văn Kiệt, Bình Thủy, Cần Thơ · hungthanhphat.vn

### Primary Text — Variant C (Promise first)
Lắp xong, chạy thử, nghiệm thu rồi mới trả tiền. Hưng Thành Phát bên em làm cửa cho bà con ở Cần Thơ từ năm 2005.

Nhà phố làm mặt tiền thường phải kêu hai đội: một đội làm cửa cuốn, một đội làm cửa nhôm kính. Bên em gom về một đầu mối từ đo tới lắp luôn cho anh chị đỡ cực.

Toàn bộ khung nhôm kính và cửa cuốn đều do xưởng nhà tự gia công, thợ nhà tự lắp đặt. Trong video là các bộ cửa thực tế bên em đã bàn giao ở Cái Răng, Ô Môn — ảnh thật chụp tại công trình, có ảnh ghi rõ giờ và định vị.

Anh chị đang xây sửa nhà ở Cần Thơ cứ nhắn tin hoặc gọi trực tiếp cho bên em nha.

📞 0945 042 345 · 235–237 Võ Văn Kiệt, Bình Thủy, Cần Thơ · hungthanhphat.vn

---

- **Headline (37/40 chars):** `Lắp xong, nghiệm thu rồi mới trả tiền`
- **CTA:** `Gửi tin nhắn`
- **Footer:** `📞 0945 042 345 · 235–237 Võ Văn Kiệt, Bình Thủy, Cần Thơ · hungthanhphat.vn`

---

## Self-check

### 1. Claim mapping (all claims used → approved claim #1–5 from `02-strategist.md`)

| Claim used in script / ad copy | Where used | Approved claim # from `02` |
|---|---|---|
| "Ở Cần Thơ, cửa bên em lắp xong, nghiệm thu rồi anh chị mới trả tiền" / "Cửa cuốn lắp xong, bấm chạy thử trước mặt chủ nhà" / "Lắp xong mới trả tiền" / "cửa bên em lắp xong, chạy thử, anh chị nghiệm thu rồi mới trả tiền" | Hook C, 28s Beat 4, 28s/15s End card, Headline, FB Primary Texts A/B/C | **#1** — Lắp xong, chạy thử, nghiệm thu rồi mới trả tiền ✅ |
| "Hưng Thành Phát, làm cửa ở Cần Thơ từ 2005" / "từ hai ngàn lẻ năm" / "làm cửa ở Cần Thơ từ năm 2005" (kept separate from payment policy) | 28s/15s End card, End card text, FB Primary Texts A/B/C | **#2** — Làm cửa ở Cần Thơ từ 2005 ✅ |
| "Xưởng nhà gia công, thợ nhà tự lắp luôn" / "Xưởng nhà tự gia công, thợ nhà tự đi lắp luôn" | 28s Beat 6, 15s Beat 2, FB Primary Texts A/B/C | **#3** — Xưởng nhà tự gia công, thợ nhà tự lắp ✅ |
| "Cửa cuốn, nhôm kính một đầu mối từ đo tới lắp" / "chung một đầu mối từ khâu đo tới khâu lắp" | 28s Beat 2, 15s Beat 1, FB Primary Texts A/B/C | **#4** — Cửa cuốn + cửa nhôm kính, một đầu mối từ đo tới lắp ✅ |
| "Công trình bên em ở Cần Thơ" / "Bộ nhôm kính bốn cánh bên Cái Răng" / "Ảnh thật tại chỗ, có giờ, có định vị" / "Ảnh trong video là ảnh thật chụp tại công trình… có ảnh hiện rõ ngày giờ và định vị" | 28s Beats 1, 3, 5; 15s Beat 2; FB Primary Texts A/B/C | **#5** — Ảnh thật tại công trình (Timemark: có giờ, có định vị) ✅ |

*(Note: Hook A and Hook B state buyer fears only; Hook A uses the AI mood clip with zero HTP claim on the footage per `01b` and `02`.)*

### 2. Explicit negative confirmations

- **No `"200%"`:** ✔ absent
- **No `"đầu tiên"`:** ✔ absent
- **No `"500"` / `"500+"`:** ✔ absent
- **No warranty years:** ✔ absent
- **No prices:** ✔ absent
- **No discount / offer:** ✔ absent

### 3. Banned words & superlatives check (`copy-rubric.md` §2)

- `chắc chắn`: ✔ absent
- `bền đẹp`: ✔ absent
- `kín nước kín gió`: ✔ absent
- `thẩm mỹ cao`: ✔ absent
- `uy tín chất lượng` / `uy tín`: ✔ absent
- `giá cả hợp lý`: ✔ absent
- `tận tâm`: ✔ absent
- `chuyên nghiệp`: ✔ absent
- `đội ngũ giàu kinh nghiệm`: ✔ absent
- `cam kết hài lòng`: ✔ absent
- `sang trọng`: ✔ absent
- `hiện đại`: ✔ absent
- `an toàn tuyệt đối`: ✔ absent
- `không cong vênh mối mọt`: ✔ absent
- `đa dạng mẫu mã`: ✔ absent
- `số 1`: ✔ absent
- `top 1`: ✔ absent
- `hàng đầu`: ✔ absent
- `tốt nhất`: ✔ absent
- `rẻ nhất`: ✔ absent
- `uy tín nhất`: ✔ absent
- `lớn nhất`: ✔ absent
- `giá rẻ`: ✔ absent
