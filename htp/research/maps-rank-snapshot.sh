#!/usr/bin/env bash
# Google Maps rank snapshot for HTP's GBP: where the listing sits in the Maps result list
# for each money query, seen from 3 points in Cần Thơ (proximity changes the order).
# Writes htp/research/maps-rank-YYYY-MM-DD.txt. Tracking log: htp/gbp-maps-ranking.md.
#
# Run:  bash htp/research/maps-rank-snapshot.sh
# Needs playwright-cli + msedge (headed, per CLAUDE.md). If Google shows a captcha,
# solve it in the open window and re-run; the script never clicks it for you.
# Compare two runs:  diff htp/research/maps-rank-<old>.txt htp/research/maps-rank-<new>.txt
#
# "org" = rank among non-sponsored results (what to track). "raw" = position in the list incl. ads.
# The list is scrolled to ~40 results; "–" means HTP was not in the first ~40.
set -u
export PYTHONIOENCODING=utf-8    # Windows Python otherwise writes cp1252 and dies on Vietnamese
MATCH="Hưng Thành Phát"          # substring of HTP's GBP name; keep it if the name changes again
out="$(dirname "$0")/maps-rank-$(date +%F).txt"
S=mapsrank
POINTS=("Showroom-BinhThuy|10.0485,105.7574" "NinhKieu-center|10.0340,105.7860" "CaiRang|10.0000,105.7750")
QUERIES=("cửa cuốn cần thơ" "cửa kéo cần thơ" "cửa nhôm kính cần thơ" "nhôm kính cần thơ"
         "sửa cửa cuốn cần thơ" "lắp đặt cửa cuốn cần thơ" "cửa cuốn đài loan cần thơ"
         "cửa kéo đài loan cần thơ" "cửa cuốn" "cửa kéo" "nhôm kính" "cửa cuốn bình thủy")
read -r -d '' JS <<'EOF'
async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const cap = !!document.querySelector('form[action*=sorry], #captcha-form');
  const feed = document.querySelector('div[role=feed]');
  if (!feed) return JSON.stringify({captcha: cap, single: [...document.querySelectorAll('h1')].map(h => h.innerText).join(' | ')});
  for (let i = 0; i < 15 && feed.querySelectorAll('a.hfpxzc').length < 40; i++) { feed.scrollTop = feed.scrollHeight; await sleep(1500); }
  const items = [...feed.querySelectorAll('a.hfpxzc')].map(a => {
    const t = a.parentElement ? a.parentElement.innerText : '';
    const r = t.match(/(\d[,.]\d)\s*\(([\d.,]+)\)/);
    return {name: a.getAttribute('aria-label'), rating: r ? r[1] : '', reviews: r ? r[2] : '', ad: /Được tài trợ|Sponsored/i.test(t)};
  });
  return JSON.stringify({captcha: cap, items});
}
EOF
playwright-cli -s=$S open "https://www.google.com/maps?hl=vi&gl=vn" --browser=msedge --headed >/dev/null 2>&1
sleep 4
# Every write appends (>>): on Windows, bash and native python don't share one file offset,
# so a single `{ ...; } > file` redirect lets bash's echoes overwrite python's output.
echo "# Maps rank snapshot $(date '+%F %H:%M') · match: \"$MATCH\" · hl=vi gl=vn zoom 14" > "$out"
  for p in "${POINTS[@]}"; do
    label=${p%%|*}; ll=${p##*|}
    printf '\n================ POINT %s @ %s\n' "$label" "$ll" >> "$out"
    for q in "${QUERIES[@]}"; do
      enc=$(python -c "import urllib.parse,sys; print(urllib.parse.quote_plus(sys.argv[1]))" "$q")
      playwright-cli -s=$S goto "https://www.google.com/maps/search/${enc}/@${ll},14z?hl=vi&gl=vn" >/dev/null 2>&1
      sleep 5
      playwright-cli -s=$S eval "$JS" 2>&1 | sed -n '/### Result/{n;p}' | MATCH="$MATCH" Q="$q" python -c "
import sys, json, os
q, m = os.environ['Q'], os.environ['MATCH'].lower()
try: d = json.loads(json.loads(sys.stdin.read()))
except Exception as e: print(f'## {q}\n   ERROR parsing result: {e}'); sys.exit()
if d.get('captcha'): print(f'## {q}\n   CAPTCHA — solve it in the window and re-run'); sys.exit()
if 'single' in d: print(f'## {q}\n   (Maps jumped straight to one place: {d[\"single\"]})'); sys.exit()
items, org, rows, hit = d['items'], 0, [], None
for raw, x in enumerate(items, 1):
    if not x['ad']: org += 1
    tag = 'AD ' if x['ad'] else f'{org:>2}.'
    rows.append(f'   {tag} {x[\"name\"]}  {x[\"rating\"]}({x[\"reviews\"]})')
    if hit is None and not x['ad'] and m in (x['name'] or '').lower(): hit = (org, raw)
ads = sum(1 for x in items if x['ad'])
res = f'org #{hit[0]} (raw #{hit[1]})' if hit else '–'
print(f'## {q}  →  HTP {res}  · {len(items)} results, {ads} ads')
print('\n'.join(rows[:10]))
" | tr -d '\r' >> "$out"
      sleep 3
    done
  done
playwright-cli -s=$S close >/dev/null 2>&1
echo "wrote $out"
grep -E '^(=|##)' "$out"
