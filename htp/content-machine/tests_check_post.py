"""Smoke test for check_post.py: one good post passes, each broken copy is caught.

    python htp/content-machine/tests_check_post.py

The facts in GOOD are invented for the test. It is never queued or published.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_post import problems_of  # noqa: E402

GOOD = """# DRAFT — công trình — cửa kéo Long Hòa (TEST)
project: p99-test
crm: 9999
media: 01.jpg 02.jpg

## Facts
- [CRM #9999] cửa kéo Đài Loan không lá 1.2ly, 4.4m x 2.9m, U xám, nhíp ghi
- [CRM #9999] lắp ngày 09/12/2026
- [khách · Hughie kể, 10/12] cửa sắt cũ gỉ chân, kéo phải hai người

## Facebook Page
Cửa sắt cũ gỉ chân, sáng nào cũng phải hai người mới kéo nổi. Nhà anh ở Long Hòa, Bình Thủy gọi bên em hôm thứ Hai.

Bên em đo xong trong một buổi sáng. Thứ Tư ráp xong cửa kéo Đài Loan không lá, ngang 4,4 mét, cao 2,9 mét. Khung xám, nhíp ghi cho hợp mặt tiền.

Giờ một người kéo một tay là chạy. Anh chạy thử ba lần, ký nghiệm thu xong mới trả tiền.

Cửa kéo kêu rít thì lau ray dưới rồi xịt chút dầu, tháng một lần là đủ. Đừng đợi gỉ mới làm.

Nhà mình cửa cũng kẹt thì chụp cửa gửi Zalo, 30 phút bên em báo giá.

📞 0974 387 181 · 235–237 Võ Văn Kiệt, Bình Thủy, Cần Thơ · hungthanhphat.vn
#cuacuoncantho #nhomkinhcantho #hungthanhphatdoor

## Zalo (Nhật ký)
Cửa sắt cũ gỉ chân, hai người mới kéo nổi. Bên em thay cửa kéo Đài Loan cho nhà anh ở Long Hòa, Bình Thủy. Giờ một tay là kéo được. Anh chạy thử xong mới trả tiền.
Chụp cửa nhà mình gửi Zalo 0974 387 181, 30 phút có giá.

## Google
Cửa kéo Đài Loan không lá cho một nhà ở Long Hòa, Bình Thủy. Cửa sắt cũ gỉ chân, hai người mới kéo nổi. Bên em đo buổi sáng, hai ngày sau lắp xong. Ngang 4,4 mét, cao 2,9 mét, khung xám, nhíp ghi. Chủ nhà chạy thử ba lần rồi mới trả tiền. Xem ảnh công trình: hungthanhphat.vn/cong-trinh/p99-test

## Website
title: Cửa kéo Đài Loan thay cửa sắt gỉ ở Long Hòa, Bình Thủy

Nhà anh ở Long Hòa, Bình Thủy có bộ cửa sắt cũ đã gỉ chân. Mỗi sáng phải hai người mới kéo nổi. Anh gọi bên em hôm thứ Hai, nhờ thay bộ khác nhẹ hơn.

Bên em đo trong buổi sáng. Cửa ngang 4,4 mét, cao 2,9 mét. Anh chọn cửa kéo Đài Loan không lá, dày 1,2 ly. Khung màu xám, nhíp màu ghi cho hợp mặt tiền. Cửa làm ở xưởng bên em tại Bình Thủy.

Thứ Tư thợ qua lắp. Giờ một người kéo một tay là chạy. Anh chạy thử ba lần rồi mới ký nghiệm thu. Lắp xong, chạy êm thì anh mới trả tiền.

Cửa kéo kêu rít thường do ray dưới khô dầu và bám bụi. Mỗi tháng lau ray rồi xịt một ít dầu là đủ. Đừng đợi gỉ mới làm, lúc đó phải thay ray.

Nhà anh chị cũng đang dùng cửa sắt cũ? Chụp cửa gửi Zalo 0974 387 181, bên em báo giá trong 30 phút.
"""


def caught(old, new, expect, count=1):
    text = GOOD.replace(old, new, count)
    assert text != GOOD, "fixture text not found: " + old
    probs = problems_of(text)
    assert any(expect in p for p in probs), "expected '%s' in %s" % (expect, probs)


probs = problems_of(GOOD)
assert probs == [], probs

caught("báo giá.\n", "báo giá, chỉ từ 5tr.\n", "có giá/tiền")
caught("📞 0974 387 181", "📞 0945 042 345", "số điện thoại sai")
caught("Khung màu xám, nhíp", "Cửa bền đẹp. Khung màu xám, nhíp", "cụm bị cấm")
caught("Chủ nhà chạy thử", "Gọi 0974 387 181. Chủ nhà chạy thử", "google: bài Google không được có số điện thoại")
caught("Nhà anh ở Long Hòa, Bình Thủy gọi", "Nhà anh ở Hẻm 220 gọi", "có số nhà/hẻm")
caught("Bên em đo xong trong một buổi sáng.", "Bên em đo xong trong buổi sáng và về xưởng cắt sắt ngay "
       "trong ngày để kịp ráp cho anh vào sáng thứ Tư như đã hẹn từ đầu tuần với cả nhà anh luôn.",
       "câu dài")
caught("[khách · Hughie kể, 10/12]", "[Hughie, 10/12]", "từ phía khách")
caught("Giờ một người kéo", "Giờ — một người kéo", "gạch dài")
caught("Giờ một người kéo", "Cửa không chỉ nhẹ mà còn êm. Giờ một người kéo", "giọng máy")
caught("Xem ảnh công trình: hungthanhphat.vn/cong-trinh/p99-test", "Xem ảnh ở trang web.", "thiếu link")
print("ALL CHECK_POST TESTS PASSED")
