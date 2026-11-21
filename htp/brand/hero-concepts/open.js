// The one live thing: is the shop at 235–237 Võ Văn Kiệt open right now, in Cần Thơ time.
// Hours from SITE.workingHours: 08:00–17:30, Monday to Saturday. Without script the
// line keeps its plain fallback ("Mở cửa 08:00–17:30, thứ Hai đến thứ Bảy").
(function () {
  const OPEN = 8 * 60, CLOSE = 17 * 60 + 30;
  const parts = new Intl.DateTimeFormat("en-GB", {
    timeZone: "Asia/Ho_Chi_Minh",
    weekday: "short",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  }).formatToParts(new Date());
  const get = (t) => parts.find((p) => p.type === t).value;
  const day = get("weekday"); // Mon … Sun
  const mins = +get("hour") * 60 + +get("minute");
  const workday = day !== "Sun";
  const isOpen = workday && mins >= OPEN && mins < CLOSE;

  let text;
  if (isOpen) {
    const left = CLOSE - mins;
    text = left <= 60 ? `Đang mở cửa · còn ${left} phút nữa đóng cửa` : "Đang mở cửa · đến 17:30 hôm nay";
  } else if (workday && mins < OPEN) {
    text = "Đã đóng cửa · mở lại 08:00 sáng nay";
  } else if (day === "Sat" || day === "Sun") {
    text = "Đã đóng cửa · mở lại 08:00 thứ Hai";
  } else {
    text = "Đã đóng cửa · mở lại 08:00 sáng mai";
  }

  document.querySelectorAll("[data-open]").forEach((el) => {
    el.dataset.state = isOpen ? "open" : "closed";
    const s = el.querySelector(".state");
    if (s) s.textContent = text;
  });
})();
