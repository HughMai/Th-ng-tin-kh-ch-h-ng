// <a data-share-pdf> (hóa đơn / biên nhận): on a phone, a PDF download opens a bare
// viewer with no Share button (iPhone, above all from the Home Screen). So fetch
// the PDF when the page loads, and the tap opens the share sheet with the named
// file (Lưu vào Tệp, Zalo, …). Desktop, or no file sharing: the link just downloads.
document.querySelectorAll("a[data-share-pdf]").forEach(function (a) {
  var probe = window.File && new File([""], "x.pdf", { type: "application/pdf" });
  if (!probe || !navigator.canShare || !matchMedia("(pointer: coarse)").matches) return;
  try { if (!navigator.canShare({ files: [probe] })) return; } catch (e) { return; }
  var file = null, failed = false, label = a.textContent;
  a.textContent = "Đang tạo PDF…";
  fetch(a.href).then(function (r) {
    if (!r.ok) throw new Error("pdf " + r.status);
    var m = /filename="([^"]+)"/.exec(r.headers.get("content-disposition") || "");
    return r.blob().then(function (b) {
      file = new File([b], m ? m[1] : "HTP.pdf", { type: "application/pdf" });
    });
  }).catch(function () { failed = true; }).finally(function () { a.textContent = label; });
  a.addEventListener("click", function (e) {
    if (failed) return; // plain download
    e.preventDefault();
    if (!file) return; // still "Đang tạo PDF…"
    // share() must run straight from the tap, so the file is fetched beforehand.
    navigator.share({ files: [file] }).catch(function (err) {
      if (err.name !== "AbortError") location.href = a.href;
    });
  });
});

// Progressive enhancement for <form data-ajax="remove|reload|swap">. JS off, or any
// fetch failure -> falls back to the normal POST + server redirect (the form
// still works exactly as before). Applied only where views.py opts in.
//
// swap: data-swap="id1 id2" — fetch follows the server's redirect, and each listed
// element is replaced by its fresh copy from that page (removed if it's gone). The
// server stays the only thing that renders HTML; the page just doesn't navigate,
// so a tick halfway down a đơn doesn't throw you back to the top.
document.addEventListener("submit", function (e) {
  var form = e.target;
  var mode = form.getAttribute("data-ajax");
  if (!mode || e.defaultPrevented) return; // e.g. onsubmit="return confirm()" said no
  e.preventDefault();
  if (form.dataset.busy) return; // double-tap on a slow connection
  form.dataset.busy = "1";
  var btn = form.querySelector("button");
  if (btn) btn.disabled = true;
  fetch(form.action, {
    method: form.method || "POST",
    body: new FormData(form),
  }).then(function (resp) {
    if (!resp.ok) throw new Error("request failed");
    if (mode === "remove") {
      var card = form.closest(".board-card, .card");
      if (card) card.remove();
    } else if (mode === "reload") {
      location.reload();
    } else if (mode === "swap") {
      return resp.text().then(function (html) {
        var fresh = new DOMParser().parseFromString(html, "text/html");
        (form.getAttribute("data-swap") || "").split(" ").forEach(function (id) {
          var old = id && document.getElementById(id);
          if (!old) return;
          var neu = fresh.getElementById(id);
          if (neu) old.replaceWith(document.importNode(neu, true));
          else old.remove();
        });
      });
    }
  }).catch(function () {
    form.submit();
  }).finally(function () {
    delete form.dataset.busy;
    if (btn && btn.isConnected) btn.disabled = false;
  });
});

// Every other save posts the page and the server sends it back from the top, so a
// "Lưu" halfway down a đơn meant scrolling down again. Remember the spot and land
// back on it when the save comes back to this same page.
document.addEventListener("submit", function (e) {
  var form = e.target;
  if (e.defaultPrevented || form.method !== "post" || form.getAttribute("data-ajax")) return;
  sessionStorage.setItem("keepY", JSON.stringify({ p: location.pathname, y: scrollY, t: Date.now() }));
});
try {
  var keep = JSON.parse(sessionStorage.getItem("keepY") || "null");
  sessionStorage.removeItem("keepY");
  if (keep && keep.p === location.pathname && Date.now() - keep.t < 15000) scrollTo(0, keep.y);
} catch (e) {}

// <button data-copy="…"> (Chép cho thợ, copilot draft): copy the text. Zalo's in-app
// browser and plain http have no navigator.clipboard, so copy the old way inside the
// same tap first; if both ways fail, leave the text selected under the button so a
// long-press copies it by hand.
document.addEventListener("click", function (e) {
  var b = e.target.closest && e.target.closest("button[data-copy]");
  if (!b) return;
  var old = b.nextElementSibling;
  if (old && old.hasAttribute("data-copy-box")) old.remove(); // second tap after a failure
  var text = b.dataset.copy, t = document.createElement("textarea");
  t.setAttribute("data-copy-box", "");
  t.readOnly = true; // no keyboard popping up on phones
  t.value = text;
  t.rows = text.split("\n").length;
  b.after(t);
  t.select();
  t.setSelectionRange(0, text.length); // iOS ignores select() alone
  var copied = function () { t.remove(); b.textContent = "Đã chép ✓"; };
  var ok = false;
  try { ok = document.execCommand("copy"); } catch (err) {}
  if (ok) return copied();
  if (navigator.clipboard) navigator.clipboard.writeText(text).then(copied, function () {});
});
