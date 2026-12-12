// Money fields. Ported from htp-crm/views.py's fmtMoney, including the hard-won
// rule: nothing is rewritten while typing. Rewriting .value mid-keystroke makes
// phone keyboards (GBoard) re-commit the digit just typed, which multiplied
// "3000000" into "3333000000" on the CRM's price fields. On blur the amount is
// read the way people mean it ('500k', '1tr5', '1.500.000') and grouped
// 3.000.000; anything unclear blocks Lưu with a message instead.
// '' -> ''; unclear (a minus, '1.500.000,50', other letters, over 10 tỷ) -> null.
// Same rules as app._parse_vnd, which refuses whatever gets past this.
function vnd(s) {
  var t = s.toLowerCase().replace(/\s+/g, "").replace(/(vn)?[đd]$/, ""), m, v;
  if (!t) return "";
  if ((m = /^(\d+)(?:[.,](\d+))?(k|tr)(\d*)$/.exec(t))) {
    var n = m[3] === "k" ? 3 : 6, f = m[2] || m[4];
    if ((m[2] && m[4]) || f.length > n) return null;
    v = Number(m[1]) * Math.pow(10, n) + Number((f + "000000").slice(0, n));
  } else if (/^\d+([.,]\d+)*$/.test(t) && !/[.,]\d{1,2}$/.test(t)) {
    v = Number(t.replace(/\D/g, ""));
  } else return null;
  return v <= 1e10 ? v : null;
}

document.addEventListener("input", function (e) {
  var inp = e.target;
  if (inp.classList && inp.classList.contains("money")) inp.setCustomValidity("");
});

document.addEventListener(
  "blur",
  function (e) {
    var inp = e.target;
    if (!inp.classList || !inp.classList.contains("money")) return;
    var v = vnd(inp.value);
    inp.setCustomValidity(v === null ? "Số tiền không rõ: gõ như 1.500.000, 500k hoặc 1tr5" : "");
    if (v !== null) inp.value = v === "" ? "" : String(v).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  },
  true
);

// Nói để nhập. Speech becomes text, the server parses it (app._parse_noi) and
// sends the form back filled in. Nothing is saved until Lưu is tapped — "13
// triệu" heard as "30 triệu" has to get a human glance first.
// With data-stt the page records and the server's Deepgram listens (Apple's
// recognizer on the family's iPhone garbled the short "Chi"); without it, the
// phone's own recognizer does.
(function () {
  var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  var btn = document.getElementById("mic");
  if (!btn) return;
  var server = btn.hasAttribute("data-stt") && window.MediaRecorder &&
    navigator.mediaDevices && navigator.mediaDevices.getUserMedia;
  if (!SR && !server) return;
  var msg = document.getElementById("mic-msg");
  var fail = "Chưa nghe rõ — bấm micro rồi nói lại nhé.";
  var listening = "Đang nghe — nói đi: thu hoặc chi, số tiền, rồi nội dung.";
  function say(t) { msg.hidden = false; msg.textContent = t; }
  function go(said) {
    var p = new URLSearchParams({ ngay: btn.form.ngay.value });
    said.forEach(function (s) { p.append("noi", s); });
    location.href = "/ngay?" + p;
  }
  btn.hidden = false;
  if (server) { record(); return; }

  function record() {
    var stop = null;
    btn.addEventListener("click", function () {
      if (stop) { stop(); return; } // second tap = done talking
      // Made inside the tap: iOS only lets an AudioContext run if a tap started it.
      var AC = window.AudioContext || window.webkitAudioContext;
      var ctx = AC ? new AC() : null;
      say("Đợi một chút…");
      navigator.mediaDevices.getUserMedia({ audio: true }).then(function (stream) {
        var chunks = [], mr = new MediaRecorder(stream), timer, t0 = Date.now(), quiet = 0, talked = false;
        stop = function () {
          stop = null;
          clearInterval(timer);
          if (mr.state !== "inactive") mr.stop();
        };
        mr.ondataavailable = function (e) { if (e.data.size) chunks.push(e.data); };
        mr.onstop = function () {
          stream.getTracks().forEach(function (t) { t.stop(); }); // the iPhone's mic light goes off
          if (ctx) ctx.close();
          btn.classList.remove("on");
          say("Đợi chút, đang nghe lại…");
          var blob = new Blob(chunks, { type: mr.mimeType || "audio/mp4" });
          fetch("/nghe", { method: "POST", body: blob, headers: { "Content-Type": blob.type.split(";")[0] } })
            .then(function (r) { if (!r.ok) throw r; return r.json(); })
            .then(function (j) { if ((j.noi || []).join("").trim()) go(j.noi); else say(fail); })
            .catch(function () { say("Chưa nghe được — bấm micro nói lại, hoặc gõ tay nhé."); });
        };
        // Stops by itself 1.5 s after you stop talking, or at 20 s; a tap stops it sooner.
        var an = null, buf;
        try {
          an = ctx.createAnalyser();
          buf = new Uint8Array(an.fftSize);
          ctx.createMediaStreamSource(stream).connect(an);
          if (ctx.resume) ctx.resume();
        } catch (err) { an = null; }
        timer = setInterval(function () {
          var now = Date.now(), peak = 0;
          if (an) {
            an.getByteTimeDomainData(buf);
            for (var i = 0; i < buf.length; i++) peak = Math.max(peak, Math.abs(buf[i] - 128));
            if (peak > 12) { talked = true; quiet = now; }
          }
          if ((talked && now - quiet > 1500) || now - t0 > 20000) stop && stop();
        }, 100);
        mr.start();
        btn.classList.add("on");
        say(listening);
      }).catch(function () {
        if (ctx) ctx.close();
        say("Máy chưa cho dùng micro — bật quyền micro cho trang này nhé.");
      });
    });
  }

  var rec = null;
  btn.addEventListener("click", function () {
    if (rec) { rec.stop(); return; } // second tap = done talking
    var said = [], why = fail;
    rec = new SR();
    rec.lang = "vi-VN";
    // The engine garbles short words ("Chi" came back "Thi" and "Chị chỉ"), and its
    // other readings often have the right one: send them all, the server picks.
    rec.maxAlternatives = 5;
    rec.onresult = function (e) {
      var n = 0, k;
      for (k = 0; k < e.results.length; k++) n = Math.max(n, e.results[k].length);
      said = [];
      for (k = 0; k < n; k++)
        said.push(Array.prototype.map.call(e.results, function (r) { return (r[k] || r[0]).transcript; }).join(" "));
    };
    // The mic opens a moment after the tap and words said before that are lost —
    // and the first word is the thu/chi. So don't say "nói đi" until it is open.
    rec.onaudiostart = function () {
      btn.classList.add("on");
      say(listening);
    };
    rec.onerror = function (e) {
      if (/not-allowed/.test(e.error)) why = "Máy chưa cho dùng micro — bật quyền micro cho trang này nhé.";
    };
    // Navigate on end, not on result: Safari can report partial results first.
    rec.onend = function () {
      rec = null;
      btn.classList.remove("on");
      if (said.join("").trim()) go(said);
      else say(why);
    };
    say("Đợi một chút…");
    try { rec.start(); } catch (err) { rec.onend(); }
  });
})();

// Xoá and "Trừ nợ" move real money and the family taps fast on phones — make
// them deliberate. A button's own data-confirm (one per person on the trừ nợ
// list) wins over its form's.
document.addEventListener("submit", function (e) {
  // The mic leaves Thu/Chi unchosen when it can't tell which was said (never a
  // guess): a radio group with nothing checked posts nothing, and the server
  // would quietly file it as chi.
  var f = e.target;
  if (f.querySelector("input[type=radio][name=kind]") && !f.querySelector("input[type=radio][name=kind]:checked")) {
    e.preventDefault();
    alert("Chọn Thu hay Chi trước khi lưu nhé.");
    return;
  }
  var b = e.submitter;
  var ask = (b && b.getAttribute("data-confirm")) || e.target.getAttribute("data-confirm");
  if (ask !== null && !confirm(ask)) e.preventDefault();
});

// Ảnh biên nhận. A phone photo is 3–8 MB and the sổ only needs it readable, so it
// is redrawn at most 2000 px on its long side as a JPEG (~300 KB) before it leaves
// the phone: quick on 4G, and the nightly Telegram backup stays under its 50 MB cap.
// The browser applies the photo's EXIF rotation when drawing it. If anything here
// fails, the original goes up as it is (the server takes up to 15 MB).
function shrinkPhoto(file) {
  return new Promise(function (done) {
    if (!/^image\//.test(file.type) || !window.URL) return done(file);
    var img = new Image(), url = URL.createObjectURL(file);
    img.onload = function () {
      URL.revokeObjectURL(url);
      try {
        var k = Math.min(1, 2000 / Math.max(img.naturalWidth, img.naturalHeight));
        var c = document.createElement("canvas");
        c.width = Math.round(img.naturalWidth * k);
        c.height = Math.round(img.naturalHeight * k);
        c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
        c.toBlob(function (b) {
          try { done(b && b.size < file.size ? new File([b], "bien-nhan.jpg", { type: "image/jpeg" }) : file); }
          catch (err) { done(file); }
        }, "image/jpeg", 0.8);
      } catch (err) { done(file); }
    };
    img.onerror = function () { URL.revokeObjectURL(url); done(file); };
    img.src = url;
  });
}

// data-auto (Sửa page) sends the moment a photo is picked; the quick form waits for Lưu.
document.addEventListener("change", function (e) {
  var inp = e.target;
  if (inp.name !== "anh" || inp.type !== "file" || inp.busy) return;
  var label = inp.closest("label"), text = label.querySelector("span");
  text.dataset.text = text.dataset.text || text.textContent;
  if (!inp.files.length) { text.textContent = text.dataset.text; label.classList.remove("has"); return; }
  inp.busy = true; // swapping in the small files must not count as a new pick
  text.textContent = "Đang thu nhỏ ảnh…";
  Promise.all(Array.prototype.map.call(inp.files, shrinkPhoto)).then(function (files) {
    try {
      var dt = new DataTransfer();
      files.forEach(function (f) { dt.items.add(f); });
      inp.files = dt.files;
    } catch (err) {} // an older phone: the originals go up as they are
    setTimeout(function () { inp.busy = false; }, 0);
    if (inp.hasAttribute("data-auto")) {
      text.textContent = "Đang gửi ảnh…";
      inp.form.submit();
    } else {
      text.textContent = "Đã chọn " + files.length + " ảnh — bấm Lưu";
      label.classList.add("has");
    }
  });
});
