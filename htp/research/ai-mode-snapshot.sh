#!/usr/bin/env bash
# Monthly AI-answer snapshot: when people ask Google's AI Mode where to order a door
# in Cần Thơ / miền Tây, does it name HTP — and who does it name instead?
# Writes htp/research/ai-mode-YYYY-MM-DD.txt (summary + score) and keeps the raw
# answers in htp/research/ai-mode-raw/YYYY-MM-DD/.
#
# Run:  bash htp/research/ai-mode-snapshot.sh
# Needs playwright-cli + msedge (headed, per CLAUDE.md). If Google shows a captcha the
# script stops; solve it in the open window and re-run. It never clicks it for you.
# Compare two months:  diff htp/research/ai-mode-<old>.txt htp/research/ai-mode-<new>.txt
# Baseline: ai-mode-2026-11-07.txt (HTP named in 0 of 8 non-brand answers).
set -u
here="$(cd "$(dirname "$0")" && pwd)"
day="$(date +%F)"
raw="$here/ai-mode-raw/$day"
mkdir -p "$raw"
S=aimode
# Waits until the answer stops growing (max ~30s), then returns its text as JSON.
EXTRACT='async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  if (/sorry|captcha/i.test(location.href) || /unusual traffic|không bình thường/i.test(document.body.innerText)) return JSON.stringify({captcha: true});
  let last = -1, stable = 0;
  for (let i = 0; i < 30 && stable < 3; i++) { await sleep(1000); const n = document.body.innerText.length; stable = (n === last) ? stable + 1 : 0; last = n; }
  const main = document.querySelector("main") || document.body;
  return JSON.stringify({captcha: false, text: main.innerText.slice(0, 8000)});
}'
playwright-cli -s=$S open "https://www.google.com/?hl=vi&gl=vn" --browser=msedge --headed >/dev/null 2>&1
i=0
# Keep the order: the score counts q1–q8; q9 is the brand check.
while IFS= read -r q; do
  [ -z "$q" ] && continue
  i=$((i+1))
  enc=$(python -c "import urllib.parse,sys; print(urllib.parse.quote_plus(sys.argv[1]))" "$q")
  playwright-cli -s=$S goto "https://www.google.com/search?q=${enc}&udm=50&hl=vi&gl=vn" >/dev/null 2>&1
  { echo "QUERY: $q"; playwright-cli -s=$S eval "$EXTRACT" 2>&1; } > "$raw/q${i}-aimode.txt"
  if grep -q '\\"captcha\\":true' "$raw/q${i}-aimode.txt"; then echo "CAPTCHA at q$i — solve it in the window, then re-run"; exit 2; fi
  echo "done q$i: $q"
done <<'EOF'
nên đặt làm cửa cuốn ở đâu uy tín tại Cần Thơ
chỗ nào làm cửa kéo uy tín giá tốt ở Cần Thơ
đơn vị thi công cửa nhôm kính uy tín tại Cần Thơ
sửa cửa cuốn ở Cần Thơ gọi ai nhanh và uy tín
báo giá cửa cuốn Cần Thơ 2026
công ty cửa cuốn uy tín ở miền Tây đồng bằng sông Cửu Long
lắp cửa cuốn ở Vĩnh Long đặt ở đâu uy tín
làm cửa nhôm kính ở Sóc Trăng chỗ nào uy tín
Hưng Thành Phát Door Cần Thơ có uy tín không
EOF
playwright-cli -s=$S close >/dev/null 2>&1
python "$here/ai_mode_summary.py" "$raw" > "$here/ai-mode-$day.txt"
head -3 "$here/ai-mode-$day.txt"
echo "Full summary: $here/ai-mode-$day.txt"
