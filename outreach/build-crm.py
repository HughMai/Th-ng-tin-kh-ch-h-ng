#!/usr/bin/env python3
"""Generate outreach/crm.html — a visual pipeline dashboard — from outreach/leads.md.

Run after editing leads.md or finishing an /outreach session:
    python outreach/build-crm.py

crm.html is a generated artifact. Don't hand-edit it — edit leads.md (the data)
or this script (the layout). Pure standard library, no dependencies.
"""
import re
import json
import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LEADS_MD = ROOT / "leads.md"
OUT_HTML = ROOT / "crm.html"


def clean(cell):
    """Strip markdown emphasis and parenthetical asides from a cell."""
    s = cell.strip()
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
    s = re.sub(r"_(.+?)_", r"\1", s)
    return s.strip()


def parse_table(text):
    """Parse the markdown leads table into a list of dicts keyed by header."""
    lines = text.splitlines()
    hdr = None
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith("|") and "Business" in s and "Status" in s:
            hdr = i
            break
    if hdr is None:
        return []
    headers = [c.strip() for c in lines[hdr].strip().strip("|").split("|")]
    rows = []
    for ln in lines[hdr + 2:]:
        s = ln.strip()
        if not s.startswith("|"):
            break
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) != len(headers):
            continue
        rows.append({h: clean(c) for h, c in zip(headers, cells)})
    return rows


def parse_intel(text):
    """Parse the '## Lead intel' section into {business_lower: {field: value}}."""
    out = {}
    m = re.search(r"## Lead intel(.+?)(?:\n## |\Z)", text, re.S)
    if not m:
        return out
    for blk in re.split(r"\n### ", m.group(1))[1:]:
        bl = blk.splitlines()
        business = bl[0].split(" — ")[0].strip()
        fields = {}
        for ln in bl[1:]:
            bm = re.match(r"\s*-\s*\*\*(.+?):\*\*\s*(.+)", ln)
            if bm:
                fields[bm.group(1).strip().lower()] = clean(bm.group(2))
        out[business.lower()] = fields
    return out


def build():
    text = LEADS_MD.read_text(encoding="utf-8")
    table = parse_table(text)
    intel = parse_intel(text)

    leads = []
    for r in table:
        business = r.get("Business", "")
        notes = r.get("Notes", "")
        tm = re.search(r"\[Tier ([ABC])", notes)
        tier = tm.group(1) if tm else ""
        hook = re.sub(r"^\[Tier [ABC][^\]]*\]\s*", "", notes).strip()
        name = re.sub(r"\(.*?\)", "", r.get("Name", "")).strip()
        if re.search(r"find name", r.get("Name", ""), re.I):
            name = ""
        info = intel.get(business.lower(), {})
        leads.append({
            "business": business,
            "name": name,
            "channel": r.get("Channel", ""),
            "contact": r.get("Email / Handle", "") or r.get("Email/Handle", ""),
            "status": (r.get("Status", "") or "new").lower(),
            "touches": int(re.sub(r"\D", "", r.get("Touches", "0") or "0") or 0),
            "last_touch": r.get("Last touch", ""),
            "replied": r.get("Replied?", "N"),
            "tier": tier,
            "hook": hook,
            "signals": info.get("signals", ""),
            "pain": info.get("likely pain", ""),
            "angle": info.get("angle", ""),
            "opener": info.get("opener", ""),
        })

    generated = datetime.date.today().isoformat()
    payload = json.dumps(leads, ensure_ascii=False).replace("<", "\\u003c")
    html_out = (TEMPLATE
                .replace("__LEADS_JSON__", payload)
                .replace("__GENERATED__", generated))
    OUT_HTML.write_text(html_out, encoding="utf-8")
    print(f"crm.html generated - {len(leads)} leads - {OUT_HTML}")


TEMPLATE = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Outreach Pipeline - Wollongong electricians</title>
<style>
:root{
  --bg:#0c0e13; --surface:#14171f; --surface2:#1a1e28; --line:#262b38;
  --text:#e7e9ee; --dim:#8b92a4; --faint:#5b6273; --accent:#7c9cff;
  --a:#f0b429; --b:#5b9bf3; --c:#7a8290;
  --new:#7c9cff; --contacted:#c08cf0; --replied:#46d39a;
  --booked:#f0b429; --closed:#3ddc97; --dead:#5b6273;
}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--text);padding:34px 26px 70px;
  font-family:"Inter",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
  -webkit-font-smoothing:antialiased;line-height:1.5}
.wrap{max-width:1320px;margin:0 auto}
header{display:flex;justify-content:space-between;align-items:flex-end;
  gap:14px;flex-wrap:wrap;padding-bottom:18px;border-bottom:1px solid var(--line)}
h1{font-size:25px;font-weight:700;letter-spacing:-.02em}
.sub{color:var(--dim);font-size:13.5px;margin-top:5px}
.gen{color:var(--faint);font-size:12px;text-align:right}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));
  gap:14px;margin:24px 0}
.stat{background:var(--surface);border:1px solid var(--line);border-radius:14px;
  padding:17px 19px}
.stat .num{font-size:30px;font-weight:700;letter-spacing:-.02em}
.stat .lbl{color:var(--dim);font-size:11.5px;margin-top:3px;
  text-transform:uppercase;letter-spacing:.05em;font-weight:600}
.stat .hint{color:var(--faint);font-size:11.5px;margin-top:6px}
.toolbar{display:flex;justify-content:space-between;align-items:center;
  gap:14px;margin-bottom:20px;flex-wrap:wrap}
#search{background:var(--surface);border:1px solid var(--line);border-radius:10px;
  color:var(--text);padding:9px 14px;font-size:13.5px;width:248px;outline:none}
#search:focus{border-color:var(--accent)}
#search::placeholder{color:var(--faint)}
.filters{display:flex;gap:8px;flex-wrap:wrap}
.pill{background:var(--surface);border:1px solid var(--line);color:var(--dim);
  padding:7px 14px;border-radius:999px;font-size:12.5px;cursor:pointer;
  font-weight:500;transition:.12s}
.pill:hover{color:var(--text);border-color:#39414f}
.pill.on{background:var(--accent);border-color:var(--accent);
  color:#0c0e13;font-weight:600}
.board{display:flex;gap:16px;overflow-x:auto;padding-bottom:14px}
.col{flex:0 0 304px;min-width:304px}
.col-head{display:flex;align-items:center;gap:8px;margin-bottom:13px;padding:0 3px}
.dot{width:9px;height:9px;border-radius:50%;flex:none}
.col-name{font-size:12px;font-weight:700;text-transform:uppercase;
  letter-spacing:.06em;color:var(--dim)}
.col-count{margin-left:auto;background:var(--surface2);color:var(--dim);
  font-size:11.5px;padding:2px 9px;border-radius:999px;font-weight:700}
.col-body{display:flex;flex-direction:column;gap:10px;min-height:46px}
.empty{color:var(--faint);font-size:12px;text-align:center;padding:22px 0;
  border:1px dashed var(--line);border-radius:12px}
.card{background:var(--surface);border:1px solid var(--line);
  border-left:3px solid var(--ct);border-radius:13px;padding:14px 15px;
  cursor:pointer;transition:transform .13s,border-color .13s,box-shadow .13s}
.card:hover{transform:translateY(-2px);border-color:#3a4250;
  box-shadow:0 10px 26px rgba(0,0,0,.4)}
.card-top{display:flex;justify-content:space-between;gap:10px;align-items:flex-start}
.biz{font-size:14.5px;font-weight:650;letter-spacing:-.01em}
.who{color:var(--faint);font-size:11.5px;margin-top:2px}
.tier{font-size:10px;font-weight:800;padding:3px 8px;border-radius:6px;
  white-space:nowrap;letter-spacing:.03em}
.tier.A{background:rgba(240,180,41,.16);color:#f4c44e}
.tier.B{background:rgba(91,155,243,.17);color:#7eb0f6}
.tier.C{background:rgba(122,130,144,.2);color:#a2a9b7}
.meta{display:flex;flex-wrap:wrap;gap:6px;margin:11px 0 9px}
.chip{background:var(--surface2);color:var(--dim);font-size:11px;
  padding:3px 9px;border-radius:7px;text-decoration:none;display:inline-block}
a.chip:hover{color:var(--text);background:#222838}
.hook{color:var(--dim);font-size:12.6px;line-height:1.55}
.detail{display:none;margin-top:13px;border-top:1px solid var(--line);
  padding-top:12px;flex-direction:column;gap:11px}
.card.open .detail{display:flex}
.card.open .expand{display:none}
.fld .k{font-size:9.5px;font-weight:800;text-transform:uppercase;
  letter-spacing:.07em;color:var(--faint);margin-bottom:3px}
.fld .v{font-size:12.6px;line-height:1.56}
.fld.angle .v{color:#f4c44e}
.expand{color:var(--faint);font-size:11px;margin-top:10px;font-weight:500}
footer{margin-top:30px;padding-top:16px;border-top:1px solid var(--line);
  color:var(--faint);font-size:12px}
footer code{background:var(--surface2);padding:2px 7px;border-radius:5px;
  font-size:11.5px}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>Outreach Pipeline</h1>
      <div class="sub">Central Wollongong electricians &middot; landing client #1</div>
    </div>
    <div class="gen">updated __GENERATED__</div>
  </header>
  <section class="stats" id="stats"></section>
  <div class="toolbar">
    <input id="search" placeholder="Search leads...">
    <div class="filters" id="tierFilters"></div>
  </div>
  <section class="board" id="board"></section>
  <footer>
    Generated from <code>outreach/leads.md</code> &middot; edit there, then
    regenerate: <code>python outreach/build-crm.py</code>. Tap any card for pain,
    angle and opener.
  </footer>
</div>
<script>
const LEADS = __LEADS_JSON__;

const STATUS = [
  {key:"new",label:"New",color:"var(--new)"},
  {key:"contacted",label:"Contacted",color:"var(--contacted)"},
  {key:"replied",label:"Replied",color:"var(--replied)"},
  {key:"call booked",label:"Call booked",color:"var(--booked)"},
  {key:"closed",label:"Closed - won",color:"var(--closed)"},
  {key:"dead",label:"Dead",color:"var(--dead)"},
];
const TIER_COLOR = {A:"var(--a)",B:"var(--b)",C:"var(--c)"};
let tierFilter = "all", q = "";

function esc(s){const d=document.createElement("div");d.textContent=s||"";return d.innerHTML;}
function daysSince(d){
  if(!/^\d{4}-\d{2}-\d{2}$/.test(d)) return null;
  return Math.floor((Date.now()-new Date(d).getTime())/86400000);
}
function isDue(l){
  if(l.status==="new") return true;
  if(l.status==="contacted"){const d=daysSince(l.last_touch);return d===null||d>=4;}
  return false;
}
function visible(){
  return LEADS.filter(l=>{
    if(tierFilter!=="all" && l.tier!==tierFilter) return false;
    if(q && !((l.business+" "+l.hook+" "+l.channel+" "+l.pain).toLowerCase().includes(q)))
      return false;
    return true;
  });
}

function renderStats(){
  const v=visible();
  const touched=v.filter(l=>l.touches>0);
  const replied=v.filter(l=>l.replied==="Y");
  const rate=touched.length?Math.round(replied.length/touched.length*100)+"%":"-";
  const cards=[
    {num:v.length,lbl:"Leads",hint:"in this view"},
    {num:rate,lbl:"Reply rate",hint:touched.length+" contacted so far"},
    {num:v.filter(isDue).length,lbl:"Due for a touch",hint:"ready to action now",
      color:"var(--accent)"},
    {num:v.filter(l=>l.tier==="A").length,lbl:"Tier A - hot",
      hint:"work these first",color:"var(--a)"},
  ];
  document.getElementById("stats").innerHTML=cards.map(c=>
    `<div class="stat"><div class="num" ${c.color?`style="color:${c.color}"`:""}>`
    +`${c.num}</div><div class="lbl">${c.lbl}</div>`
    +`<div class="hint">${c.hint}</div></div>`).join("");
}

function renderFilters(){
  const opts=[["all","All"],["A","Tier A"],["B","Tier B"],["C","Tier C"]];
  document.getElementById("tierFilters").innerHTML=opts.map(([k,lab])=>{
    const n=k==="all"?LEADS.length:LEADS.filter(l=>l.tier===k).length;
    return `<button class="pill ${tierFilter===k?"on":""}" data-t="${k}">`
      +`${lab} &middot; ${n}</button>`;
  }).join("");
  document.querySelectorAll("#tierFilters .pill").forEach(b=>
    b.onclick=()=>{tierFilter=b.dataset.t;renderAll();});
}

function contactChips(s){
  if(!s) return "";
  return s.split("·").map(p=>p.trim()).filter(Boolean).map(p=>{
    if(p.includes("@")&&p.includes("."))
      return `<a class="chip" href="mailto:${esc(p)}">&#9993; ${esc(p)}</a>`;
    if(p.startsWith("@"))
      return `<a class="chip" target="_blank" href="https://instagram.com/`
        +`${esc(p.slice(1))}">&#9678; ${esc(p)}</a>`;
    if(p.toLowerCase().startsWith("fb.com"))
      return `<a class="chip" target="_blank" href="https://${esc(p)}">`
        +`f &middot; ${esc(p.replace(/fb\.com\//i,""))}</a>`;
    if(/^[0-9(+]/.test(p))
      return `<a class="chip" href="tel:${esc(p.replace(/[^0-9+]/g,""))}">`
        +`&#9742; ${esc(p)}</a>`;
    return `<span class="chip">${esc(p)}</span>`;
  }).join("");
}

function card(l){
  const ct=TIER_COLOR[l.tier]||"var(--c)";
  const fld=(k,v,cls="")=>v?`<div class="fld ${cls}"><div class="k">${k}</div>`
    +`<div class="v">${esc(v)}</div></div>`:"";
  return `<div class="card" style="--ct:${ct}">
    <div class="card-top">
      <div><div class="biz">${esc(l.business)}</div>`
      +(l.name?`<div class="who">${esc(l.name)}</div>`:"")+`</div>
      ${l.tier?`<span class="tier ${l.tier}">TIER ${l.tier}</span>`:""}
    </div>
    <div class="meta" onclick="event.stopPropagation()">
      ${l.channel?`<span class="chip">${esc(l.channel)}</span>`:""}
      ${contactChips(l.contact)}
    </div>
    ${l.hook?`<div class="hook">${esc(l.hook)}</div>`:""}
    <div class="detail">
      ${fld("Likely pain",l.pain)}
      ${fld("Best angle",l.angle,"angle")}
      ${fld("Opener",l.opener)}
      ${fld("Signals seen",l.signals)}
    </div>
    <div class="expand">&#9662; tap for pain &middot; angle &middot; opener</div>
  </div>`;
}

function renderBoard(){
  const v=visible();
  document.getElementById("board").innerHTML=STATUS.map(s=>{
    const items=v.filter(l=>l.status===s.key);
    return `<div class="col">
      <div class="col-head">
        <span class="dot" style="background:${s.color}"></span>
        <span class="col-name">${s.label}</span>
        <span class="col-count">${items.length}</span>
      </div>
      <div class="col-body">
        ${items.length?items.map(card).join(""):'<div class="empty">-</div>'}
      </div></div>`;
  }).join("");
  document.querySelectorAll(".card").forEach(c=>
    c.onclick=()=>c.classList.toggle("open"));
}

function renderAll(){renderStats();renderFilters();renderBoard();}
document.getElementById("search").addEventListener("input",e=>{
  q=e.target.value.trim().toLowerCase();renderStats();renderBoard();});
renderAll();
</script>
</body>
</html>
'''

if __name__ == "__main__":
    build()
