#!/usr/bin/env bash
# Weekly Cần Thơ visibility snapshot: Google ads, map pack top 3 and organic page 1
# for the money queries. Writes htp/research/serp-YYYY-MM-DD.txt.
#
# Run:  bash htp/research/serp-snapshot.sh
# Needs playwright-cli + msedge (headed, per CLAUDE.md). If Google shows a captcha,
# solve it in the open window and re-run; the script never clicks it for you.
# Compare two weeks:  diff htp/research/serp-<old>.txt htp/research/serp-<new>.txt
set -u
out="$(dirname "$0")/serp-$(date +%F).txt"
S=serptrack
playwright-cli -s=$S open "https://www.google.com/?hl=vi&gl=vn" --browser=msedge --headed >/dev/null 2>&1
: > "$out"
for q in "cửa cuốn cần thơ" "cửa kéo cần thơ" "cửa cuốn đài loan cần thơ" "sửa cửa cuốn cần thơ" \
         "lắp đặt cửa cuốn cần thơ" "cửa nhôm kính cần thơ" "cửa kéo đài loan cần thơ" \
         "phát minh châu cửa cuốn" "hưng thành phát cửa cuốn"; do
  enc=$(python -c "import urllib.parse,sys; print(urllib.parse.quote_plus(sys.argv[1]))" "$q")
  playwright-cli -s=$S goto "https://www.google.com/search?q=${enc}&hl=vi&gl=vn&pws=0" >/dev/null 2>&1
  echo "######## $q" >> "$out"
  playwright-cli -s=$S eval "() => {
    const org = [];
    document.querySelectorAll('#rso h3').forEach(h => {
      let box = h, cite = null;
      for (let i = 0; i < 8 && box && !cite; i++) { box = box.parentElement; cite = box && box.querySelector('cite'); }
      org.push((cite ? cite.innerText.replace(/\s*\n\s*/g, ' ').slice(0, 45) : '?') + '  |  ' + h.innerText.slice(0, 70));
    });
    const ads = [...new Set([...document.querySelectorAll('[data-dtld]')].map(e => e.getAttribute('data-dtld')))];
    const lp = [...document.querySelectorAll('h2, [role=heading]')].find(e => /Địa điểm|Doanh nghiệp|Places/i.test(e.innerText));
    let pack = '';
    if (lp) { let b = lp; for (let i = 0; i < 6 && b.innerText.length < 300; i++) b = b.parentElement; pack = b.innerText.replace(/\s*\n\s*/g, ' / ').slice(0, 700); }
    const cap = !!document.querySelector('#captcha-form, form[action*=sorry]');
    return JSON.stringify({captcha: cap, ads, org, pack});
  }" 2>&1 | sed -n '/### Result/{n;p}' | python -c "
import sys, json
d = json.loads(json.loads(sys.stdin.read()))
print('captcha:', d['captcha']); print('ADS:', d['ads'])
for i, o in enumerate(d['org']): print(f'{i+1:>2}. {o}')
print('PACK:', d['pack'])" >> "$out" 2>&1
  sleep 4
done
playwright-cli -s=$S close >/dev/null 2>&1
echo "wrote $out"
