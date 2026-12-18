"""Premium brochure (A4 landscape, 13 pages) and 4-fold marketing brochure (2 x 4 panels)
for Aashray Homes, in English, Hindi and Gujarati.

Usage: python scripts/build_premium.py [en hi gu]
Writes output/brochure/Aashray_Homes_Premium_Brochure_<Lang>.pdf
   and output/brochure/Aashray_Homes_Marketing_Brochure_<Lang>.pdf
Images: assets/brochure/premium/ (3D master plan from build_3d.py, AI artist's impressions,
and reference renders supplied by Ashish).
"""
import html, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import build_brochure as B
import sitemap as SM
import build_masterplan as MPL
import amenities as AM
import doc_control as DC
from sitemap_strings import M
from premium_strings import P
from playwright.sync_api import sync_playwright

ROOT, OUT, S, V = B.ROOT, B.OUT, B.S, B.V
IMG = os.path.join(ROOT, "assets/brochure/premium")
yd = B.SBU_YD   # plot sizes in sq yd SBU
import json as _json
_R = _json.load(open(os.path.join(ROOT, "assets/brochure/roadmap/route_osrm.json")))["routes"][0]
V2 = dict(V, minyd=f"{min(yd):.0f}", maxyd=f"{max(yd):.0f}", km=f"{_R['distance'] / 1000:.1f}")
NAMES = {"en": "English", "hi": "Hindi", "gu": "Gujarati"}

def f(s): return html.escape(s.format(**V2))
def e(s): return html.escape(s)
def img(n): return "file://" + os.path.join(IMG, n)
icon = B.icon
EXTRA = {
 "check": '<path d="M4 12.5 9.5 18 20 6"/>',
 "shield": '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6l-8-3z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
 "home": '<path d="M3 11 12 4l9 7M5 10v10h14V10M10 20v-6h4v6"/>',
 "tree": '<path d="M12 22v-6M12 16c-4 0-6-2.5-6-5.5S8.5 3 12 3s6 4.5 6 7.5-2 5.5-6 5.5z"/>',
 "light": '<path d="M12 21V8M12 8c0-3 2-5 5-5M17 3h3M17 3v3"/><circle cx="20" cy="7" r="1.5"/>',
 "kids": '<circle cx="12" cy="5" r="2"/><path d="M12 7v7M8 10h8M9 21l3-7 3 7"/>',
 "ground": '<rect x="3" y="6" width="18" height="12" rx="1"/><path d="M12 6v12"/><circle cx="12" cy="12" r="2.5"/>',
 "gym": '<path d="M6 8v8M18 8v8M3 10v4M21 10v4M6 12h12"/>',
 "yoga": '<circle cx="12" cy="5" r="2"/><path d="M12 8v6M6 11l6 2 6-2M5 19c3-2 11-2 14 0"/>',
 "temple": '<path d="M12 2v3M12 5l-5 7h10l-5-7zM6 12h12v9H6zM10 21v-4a2 2 0 0 1 4 0v4"/>',
 "walk": '<circle cx="13" cy="4" r="2"/><path d="M11 21l2-6-3-3 1-5 4 3 3 1M8 12l2-4"/>',
 "bench": '<path d="M4 10h16M4 14h16M6 14v5M18 14v5M6 10V7M18 10V7"/>',
}
B.ICON.update(EXTRA)
AM_IC = ["gate", "shield", "road", "tree", "light", "water", "power", "park", "yoga", "gym", "kids", "walk", "ground", "temple", "bench"]
USE_IC = ["park", "tree", "kids", "ground"]

FONTS = {
 "en": ("'Montserrat'", "'Montserrat'", "'Playfair Display'"),
 "hi": ("'Hind'", "'Hind'", "'Hind'"),
 "gu": ("'Hind Vadodara'", "'Hind Vadodara'", "'Hind Vadodara'"),
}
GF = ('<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700;800'
      '&family=Playfair+Display:ital,wght@1,500&family=Hind:wght@300;400;500;600;700'
      '&family=Hind+Vadodara:wght@300;400;500;600;700&display=swap" rel="stylesheet">')

BASE_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
:root{--g:#1D4A39;--g2:#2C6A51;--gold:#C49A4A;--gold2:#E3C27F;--cream:#FBF8F1;--ink:#24302B;--mut:#5F6B66}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:BODY,sans-serif;color:var(--ink);font-size:10pt;line-height:1.6}
.pg{position:relative;overflow:hidden;page-break-after:always;background:#fff}
.pg:last-child{page-break-after:auto}
.waves{position:absolute;inset:0;opacity:.5;pointer-events:none}
.ph{position:relative;overflow:hidden}
.ph img{width:100%;height:100%;object-fit:cover;display:block}
.tag{position:absolute;left:5mm;bottom:5mm;background:var(--g);color:#fff;font-size:5.6pt;letter-spacing:.14em;padding:1.2mm 2.6mm;font-weight:600;text-transform:uppercase;max-width:80%}
.hd{text-align:center;color:var(--g);margin-bottom:5mm}
.hd .s{font-size:12pt;letter-spacing:.16em;font-weight:400}
.hd .m{font-family:SCRIPT,serif;font-style:ITAL;font-size:9.5pt;color:var(--gold);line-height:1.1;margin:.4mm 0}
.hd .b{font-size:19pt;font-weight:700;letter-spacing:.07em;line-height:1.15}
.hd .wv{display:block;margin:2.5mm auto 0;width:12mm;height:4mm}
.lead{text-align:center;color:var(--mut);font-size:9.6pt;line-height:1.75}
.lst{list-style:none;margin-top:5mm}
.lst li{display:flex;gap:2.5mm;align-items:flex-start;padding:2mm 0;border-bottom:.3mm solid #E7E2D6;font-size:9.2pt}
.lst li svg{flex:none;margin-top:.6mm;color:var(--gold)}
.pn{position:absolute;right:8mm;bottom:5mm;font-size:6.5pt;color:#9AA49F;letter-spacing:.1em}
.brandmark{display:flex;flex-direction:column;align-items:center;gap:1mm}
.brandmark .nm{font-size:26pt;letter-spacing:.2em;font-weight:300;color:#fff}
.brandmark .pl{font-size:8pt;letter-spacing:.5em;color:var(--gold2)}
"""
# NB: in Hindi/Gujarati the letter-spacing on headings is removed (it breaks conjuncts)
INDIC_CSS = ".hd .s,.hd .b,.brandmark .nm,.brandmark .pl,.tag,.cl,.kick{letter-spacing:0 !important}"

def wave(color="#C49A4A"):
    return f'<svg class="wv" viewBox="0 0 48 16"><path d="M2 5c5-4 9 4 14 0s9-4 14 0 9 4 14 0M2 11c5-4 9 4 14 0s9-4 14 0 9 4 14 0" fill="none" stroke="{color}" stroke-width="1.6"/></svg>'

def bgwaves(color="#E9E3D3"):
    paths = "".join(f'<path d="M-20 {y} C 120 {y-30}, 260 {y+30}, 400 {y} S 680 {y-30}, 820 {y} S 1100 {y+30}, 1240 {y}" />' for y in range(40, 800, 46))
    return f'<svg class="waves" viewBox="0 0 1120 794" preserveAspectRatio="none"><g fill="none" stroke="{color}" stroke-width="1">{paths}</g></svg>'

def head(h, color=None):
    s, m, b = h
    st = f' style="color:{color}"' if color else ""
    return (f'<div class="hd"{st}>' + (f'<div class="s">{e(s)}</div>' if s else "") +
            (f'<div class="m">{e(m)}</div>' if m else "") + f'<div class="b">{e(b)}</div>{wave()}</div>')

def lst(items, ic="check"):
    return '<ul class="lst">' + "".join(f"<li>{icon(ic, 14)}<span>{f(x)}</span></li>" for x in items) + "</ul>"

def contact_block(t, s, w="95mm"):
    return (f'<div class="cb"><div class="kick">{e(t["book"])}</div>'
            f'<div style="margin-top:3mm;display:flex;justify-content:center">{B.contact_box(s, w, "#FFFFFF", "rgba(255,255,255,.75)", "11pt")}</div></div>')

def size_rows(s):
    mx = max(n for _, n in B.BAND_ROWS)
    r = "".join(f'<tr><td><i class="sw" style="background:{SM.BANDS[k][3]}"></i>{lab} {e(s["size_unit"])}</td><td class="n"><span class="bar" style="width:{n/mx*26:.1f}mm"></span>{n}</td></tr>' for k, (lab, n) in enumerate(B.BAND_ROWS))
    return r + f'<tr class="tot"><td>{e(s["size_total"])}</td><td class="n">{V["plots"]}</td></tr>'

def eg_rows(s):
    return "".join(f"<tr><td>{f(a)}</td><td>{f(b)}</td></tr>" for a, b in s["eg_rows"])

def fine(s, t):
    return "".join(f"<p>{e(x)}</p>" for x in s["fine"]) + f"<p>{e(t['img_note'])}</p>"

# ---------------------------------------------------------------- premium brochure
PREM_CSS = """
@page{size:297mm 210mm;margin:0}
.pg{width:297mm;height:210mm}
.split{display:grid;height:100%}
.txt{position:relative;display:flex;flex-direction:column;justify-content:center;padding:14mm 14mm}
.txt .lead{max-width:105mm;margin:0 auto}
.cover .ph{position:absolute;inset:0}
.cover .shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,38,29,.78) 0%,rgba(14,38,29,.15) 38%,rgba(14,38,29,0) 55%,rgba(14,38,29,.85) 100%)}
.cover .top{position:absolute;top:13mm;left:0;right:0}
.cover .tl{color:#fff;font-size:9pt;letter-spacing:.3em;margin-top:3mm;text-transform:uppercase}
.cover .bot{position:absolute;bottom:11mm;left:0;right:0;text-align:center;color:#fff}
.cover .tg{font-family:SCRIPT,serif;font-style:ITAL;font-size:17pt;color:#fff}
.cover .ln{font-size:7.5pt;letter-spacing:.32em;margin-top:2mm;color:#E9E4D6}
.cover .pr{display:inline-block;margin-top:4mm;border:.35mm solid var(--gold2);padding:1.8mm 6mm;font-size:10pt;letter-spacing:.08em;color:#fff;background:rgba(29,74,57,.55)}
.cover .disc{position:absolute;right:6mm;bottom:3mm;font-size:5.4pt;color:#D9D6CB;max-width:120mm;text-align:right}
.stats{display:grid;grid-template-columns:1fr 1fr;gap:3mm;margin:7mm auto 0;width:100%;max-width:110mm}
.stat{border:.3mm solid #D9D0BC;padding:3.5mm 2mm;text-align:center;background:rgba(255,255,255,.7)}
.stat b{display:block;font-size:17pt;color:var(--g);font-weight:700;line-height:1.1}
.stat span{font-size:6.6pt;letter-spacing:.12em;color:var(--mut)}
.mp .ph{position:absolute;inset:0}
.mp .card{position:absolute;right:7mm;top:6mm;width:80mm;background:rgba(255,255,255,.93);padding:7mm 7mm 6mm;box-shadow:0 2mm 6mm rgba(0,0,0,.12)}
.mp .card .lead{font-size:8.4pt;line-height:1.6}
.keys{display:flex;flex-wrap:wrap;gap:1.6mm;margin-top:4mm;justify-content:center}
.keys span{display:inline-flex;align-items:center;gap:1.2mm;font-size:7pt;background:var(--cream);border:.25mm solid #E2D7BE;padding:.8mm 2.2mm;border-radius:6mm;color:var(--g)}
.keys span svg{color:var(--gold)}
.green-grid{display:grid;grid-template-columns:1.25fr 1fr;grid-template-rows:1fr 1fr;gap:2mm;height:100%;padding:2mm 0 2mm 2mm}
.green-grid .ph:first-child{grid-row:1/3}
.uses{display:grid;grid-template-columns:1fr 1fr;gap:2.5mm;margin-top:5mm}
.use{background:var(--cream);border-left:.8mm solid var(--gold);padding:2.4mm 3mm}
.use b{display:flex;align-items:center;gap:1.5mm;color:var(--g);font-size:9pt}
.use span{font-size:7.4pt;color:var(--mut);line-height:1.4;display:block;margin-top:.5mm}
.note{font-size:6.4pt;color:#8B948F;text-align:center;margin-top:3mm}
.utl{display:flex;flex-direction:column;gap:3mm;margin-top:6mm}
.ut{display:flex;align-items:center;gap:4mm;background:var(--cream);padding:3mm 4mm}
.ut .ic{width:11mm;height:11mm;border-radius:50%;background:var(--g);color:#fff;display:flex;align-items:center;justify-content:center;flex:none}
.ut b{display:block;color:var(--g);font-size:10.5pt}
.ut span{font-size:8pt;color:var(--mut)}
.steps{display:grid;grid-template-columns:1fr 1fr;gap:3mm;margin-top:5mm}
.st{display:flex;gap:2.6mm;align-items:flex-start}
.st i{flex:none;width:7.5mm;height:7.5mm;border-radius:50%;background:var(--gold);color:#fff;font-style:normal;font-weight:700;display:flex;align-items:center;justify-content:center;font-size:9pt}
.st b{display:block;color:var(--g);font-size:9pt;line-height:1.3}
.st span{font-size:7.4pt;color:var(--mut);line-height:1.4}
.site{display:grid;grid-template-columns:150mm 1fr;height:100%}
.mpl{display:grid;grid-template-columns:214mm 1fr;height:100%}
.mpl .map{padding:4mm 0 4mm 4mm;display:flex;align-items:center;background:#CFE5BE}
.mpl .map svg{width:100%;height:auto}
.akey{display:grid;gap:1.1mm;margin-top:3mm;font-size:7.4pt;line-height:1.25;color:var(--ink)}
.akey div{display:flex;gap:2mm;align-items:center}
.akey i{flex:none;width:4.6mm;height:4.6mm;border-radius:50%;background:var(--g);color:#F6B940;font-style:normal;font-weight:700;font-size:6.6pt;display:flex;align-items:center;justify-content:center}
.site .map{padding:6mm 2mm 6mm 8mm;display:flex;align-items:center;justify-content:center;background:var(--cream)}
.site .map svg{width:100%;height:100%;max-height:198mm}
table.sz{width:100%;border-collapse:collapse;margin-top:5mm;font-size:8.6pt}
table.sz td{padding:1.6mm 1mm;border-bottom:.3mm solid #E7E2D6}
table.sz td.n{text-align:right;font-weight:600;color:var(--g);white-space:nowrap}
table.sz .sw{display:inline-block;width:3.2mm;height:3.2mm;border-radius:.6mm;margin-right:2mm;vertical-align:-0.4mm;border:.2mm solid rgba(0,0,0,.15)}
table.sz .bar{display:inline-block;height:2.4mm;background:var(--g2);opacity:.25;margin-right:2mm;vertical-align:middle;border-radius:1mm}
table.sz tr.tot td{border-bottom:none;font-weight:700}
.legend{display:flex;flex-wrap:wrap;gap:3mm;font-size:7.4pt;margin-top:4mm;justify-content:center;color:var(--mut)}
.legend i{display:inline-block;width:3.4mm;height:3.4mm;margin-right:1.2mm;vertical-align:-.5mm;border-radius:.6mm}
.price{display:grid;grid-template-columns:1fr 1fr;height:100%}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:4mm;margin-top:6mm}
.pc{border:.35mm solid #D9D0BC;padding:5mm 4.5mm;background:#fff}
.pc.hl{background:var(--g);color:#fff;border-color:var(--g)}
.pc h4{font-size:11pt;margin-bottom:2mm}
.pc ul{list-style:none;font-size:8.2pt;line-height:1.5}
.pc li::before{content:"✓ ";color:var(--gold)}
.ratebox{margin:0 auto;text-align:center;border:.4mm solid var(--gold);padding:3mm 7mm;display:inline-block}
.ratebox b{font-size:20pt;color:var(--g)}
.ratebox span{display:block;font-size:7.5pt;letter-spacing:.1em;color:var(--mut)}
table.eg{width:100%;border-collapse:collapse;font-size:8.6pt;margin-top:3mm}
table.eg td{padding:2mm 1mm;border-bottom:.3mm solid #E7E2D6}
table.eg td:last-child{text-align:right;font-weight:600;color:var(--g);white-space:nowrap;padding-left:3mm}
.eg-t{font-size:9.5pt;color:var(--g);font-weight:700;margin-top:2mm}
.bk{display:flex;gap:2mm;margin-top:5mm}
.bk div{flex:1;text-align:center;background:var(--cream);padding:2.5mm 1mm;font-size:7.6pt;color:var(--g);font-weight:600}
.bk div i{display:block;font-style:normal;color:var(--gold);font-size:12pt;font-weight:800}
.am-pg{display:grid;grid-template-columns:1.08fr 1fr;height:100%}
.am-side{background:var(--g);color:#fff;padding:14mm 12mm;position:relative;display:flex;flex-direction:column;justify-content:center}
.am-grid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:3mm;margin-top:6mm}
.am{border:.3mm solid rgba(227,194,127,.45);padding:3mm 2mm;text-align:center;font-size:7.6pt;line-height:1.35;color:#F1EEE4}
.am svg{display:block;margin:0 auto 1.4mm;color:var(--gold2)}
.back{background:var(--g);color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;height:100%;padding:12mm 20mm}
.back .tg{font-family:SCRIPT,serif;font-style:ITAL;font-size:13pt;color:var(--gold2);margin-top:4mm}
.cb{margin-top:9mm}
.cb .kick{font-size:8pt;letter-spacing:.3em;color:var(--gold2)}
.cb .ph1{font-size:30pt;font-weight:600;letter-spacing:.04em;margin-top:1mm}
.cb .who{font-size:11pt;opacity:.9}
.back .from{margin-top:7mm;font-size:10pt;letter-spacing:.12em}
.back .fine{margin-top:9mm;font-size:6pt;line-height:1.55;color:#BFCBC4;max-width:230mm}
.back .fine p{margin-bottom:.8mm}
"""

def premium_html(lang):
    s, t = S[lang], P[lang]
    body_f, head_f, script_f = FONTS[lang]
    css = (BASE_CSS + PREM_CSS + (INDIC_CSS if lang != "en" else "")).replace("BODY", body_f).replace("SCRIPT", script_f).replace("ITAL", "italic" if lang == "en" else "normal")
    brand = e(s["brand"]); pn = lambda n: f'<div class="pn">{brand.upper() if lang=="en" else brand} · {n:02d}</div>'
    stats = "".join(f'<div class="stat"><b>{f(a)}</b><span>{e(b)}</span></div>' for a, b in t["stats"])
    keys_ic = ["gate", "road", "tree", "park", "home"]
    keys = "".join(f'<span>{icon(i, 11)}{f(k)}</span>' for i, k in zip(keys_ic, t["mp_keys"]))
    uses = "".join(f'<div class="use"><b>{icon(i, 13)}{e(a)}</b><span>{e(b)}</span></div>' for i, (a, b) in zip(USE_IC, t["green_uses"]))
    uts = "".join(f'<div class="ut"><span class="ic">{icon(i, 20)}</span><div><b>{e(a)}</b><span>{e(b)}</span></div></div>' for i, (a, b) in zip(["water", "power", "home"], t["util_pts"]))
    steps = "".join(f'<div class="st"><i>{k}</i><div><b>{e(a)}</b><span>{e(b)}</span></div></div>' for k, (a, b) in enumerate(t["steps"], 1))
    ams = "".join(f'<div class="am">{icon(i, 18)}{e(a)}</div>' for i, a in zip(AM_IC, t["am_list"]))
    mm = M[lang]
    legend = (f'<div class="legend"><span><i style="background:{SM.BANDS[2][3]}"></i>{e(s["legend"][0])}</span>'
              f'<span><i style="background:{SM.COP}"></i>{e(s["legend"][1])}</span><span><i style="background:{SM.ROAD}"></i>{e(s["legend"][2])}</span></div>')
    mapsvg = SM.svg(dict(zip(range(1, 173), B.AREAS)), {**s, **mm})
    bk = "".join(f"<div><i>{k}</i>{e(x)}</div>" for k, x in enumerate(s["steps"], 1))
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">{GF}<style>{css}</style></head><body>

<section class="pg cover"><div class="ph"><img src="{img('gate.jpg')}"></div><div class="shade"></div>
 <div class="top"><div class="brandmark"><div class="nm">{brand.upper() if lang=='en' else brand}</div><div class="pl">{e(s['place'])}</div></div>
 <div class="tl" style="text-align:center">{e(t['cover_sub'])}</div></div>
 <div class="bot"><div class="tg">{e(t['tagline'])}</div><div class="ln">{e(t['cover_line'])}</div>
 <div class="pr">{f(t['from'])} &nbsp;·&nbsp; {f(t['rate'])}</div></div>
 <div class="disc">{e(s['disc_short'])}</div></section>

<section class="pg"><div class="split" style="grid-template-columns:155mm 1fr">
 <div class="ph"><img src="{img('garden.jpg')}"><div class="tag">{e(t['green_cap'])}</div></div>
 <div class="txt">{bgwaves()}{head(t['welcome_h'])}<p class="lead">{f(t['welcome_p'])}</p><div class="stats">{stats}</div></div>
</div>{pn(2)}</section>

<section class="pg mp"><div class="ph"><img src="{img('mp3d_page.jpg')}"></div>
 <div class="card">{head(t['mp_h'])}<p class="lead">{f(t['mp_p'])}</p><div class="keys">{keys}</div></div>
 <div class="tag">{e(t['mp_cap'])}</div>{pn(3)}</section>

<section class="pg"><div class="split" style="grid-template-columns:185mm 1fr">
 <div class="ph"><img src="{img('gate.jpg')}" style="object-position:45% 50%"><div class="tag">{e(t['gate_cap'])}</div></div>
 <div class="txt">{bgwaves()}{head(t['gate_h'])}<p class="lead">{f(t['gate_p'])}</p>{lst(t['gate_pts'])}</div>
</div>{pn(4)}</section>

<section class="pg"><div class="split" style="grid-template-columns:1fr 168mm">
 <div class="txt" style="padding:10mm 11mm">{bgwaves()}{head(t['green_h'])}<p class="lead" style="font-size:8.8pt">{f(t['green_p'])}</p><div class="uses">{uses}</div><div class="note">{e(t['uses_note'])}</div></div>
 <div class="green-grid"><div class="ph"><img src="{img('garden2.jpg')}"><div class="tag">{e(t['green_cap'])}</div></div>
  <div class="ph"><img src="{img('kids_gazebo.jpg')}"><div class="tag">{e(t['green_cap2'])}</div></div>
  <div class="ph"><img src="{img('landscape.jpg')}"><div class="tag">{e(t['green_cap3'])}</div></div></div>
</div>{pn(5)}</section>

<section class="pg"><div class="split" style="grid-template-columns:1fr 180mm">
 <div class="txt">{bgwaves()}{head(t['road_h'])}<p class="lead">{f(t['road_p'])}</p>{lst(t['road_pts'])}</div>
 <div class="ph"><img src="{img('road.jpg')}"><div class="tag">{e(t['road_cap'])}</div></div>
</div>{pn(6)}</section>

<section class="pg"><div class="split" style="grid-template-columns:170mm 1fr">
 <div class="ph"><img src="{img('util.jpg')}" style="object-position:35% 50%"><div class="tag">{e(t['util_cap'])}</div></div>
 <div class="txt">{bgwaves()}{head(t['util_h'])}<p class="lead">{f(t['util_p'])}</p><div class="utl">{uts}</div></div>
</div>{pn(7)}</section>

<section class="pg"><div class="split" style="grid-template-columns:1fr 182mm">
 <div class="txt">{bgwaves()}{head(t['home_h'])}<p class="lead">{f(t['home_p'])}</p>{lst(t['home_pts'], 'home')}</div>
 <div class="ph"><img src="{img('villa.jpg')}" style="object-position:50% 60%"><div class="tag">{e(t['home_cap'])}</div></div>
</div>{pn(8)}</section>

<section class="pg"><div class="split" style="grid-template-columns:128mm 1fr">
 <div class="txt" style="padding:10mm 10mm">{bgwaves()}{head(t['steps_h'])}<p class="lead">{f(t['steps_p'])}</p><div class="steps">{steps}</div></div>
 <div class="ph"><img src="{img('mp3d_page_homes.jpg')}" style="object-position:45% 60%"><div class="tag">{e(t['colony_cap'])}</div></div>
</div>{pn(9)}</section>

<section class="pg"><div class="mpl">
 <div class="map">{MPL.masterplan_svg({**s, **mm, **MPL.MP[lang]}, crop=(188, 35, 945, 835))}</div>
 <div class="txt" style="padding:9mm 9mm 8mm">{bgwaves()}{head(t['amen_h'])}<p class="lead" style="font-size:8pt">{f(t['amen_p'])}</p>
  <div class="akey">{''.join(f'<div><i>{n}</i><span>{e(lab)}</span></div>' for n, lab in AM.items(lang))}</div>
  <div class="note">{e(MPL.MP[lang]['area_hint'])}</div></div>
</div>{pn(10)}</section>

<section class="pg"><div class="site">
 <div class="map">{mapsvg}</div>
 <div class="txt" style="padding:10mm 12mm">{bgwaves()}{head(t['site_h'])}<p class="lead">{f(t['site_p'])}</p>{legend}
  <table class="sz">{size_rows(s)}</table><div class="note">{e(s['layout_note'])}</div></div>
</div>{pn(11)}</section>

<section class="pg"><div class="price">
 <div class="txt">{bgwaves()}{head(t['price_h'])}<p class="lead">{f(t['price_p'])}</p>
  <div style="text-align:center;margin-top:5mm"><div class="ratebox"><b>{f(t['rate'])}</b></div></div>
  <div class="cards"><div class="pc hl"><h4>{e(s['dp_name'])}</h4><ul>{''.join(f'<li>{f(x)}</li>' for x in s['dp_lines'])}</ul></div>
  <div class="pc"><h4 style="color:var(--g)">{e(s['emi_name'])}</h4><ul>{''.join(f'<li>{f(x)}</li>' for x in s['emi_lines'])}</ul></div></div></div>
 <div class="txt" style="background:var(--cream)"><div class="eg-t">{f(s['eg_title'])}</div><table class="eg">{eg_rows(s)}</table>
  <div class="eg-t" style="margin-top:7mm">{e(s['steps_title'])}</div><div class="bk">{bk}</div>
  <div class="note" style="text-align:left">{e(s['fine'][2])}</div></div>
</div>{pn(12)}</section>

<section class="pg"><div class="am-pg">
 <div class="am-side">{head(t['am_h'], '#fff')}<div class="am-grid">{ams}</div></div>
 <div class="txt">{bgwaves()}{head(t['why_h'])}<p class="lead">{f(t['why_p'])}</p>{lst(t['why_pts'], 'pin')}</div>
</div>{pn(13)}</section>



<section class="pg"><div class="back">
 <div class="brandmark"><div class="nm" style="font-size:30pt">{brand.upper() if lang=='en' else brand}</div><div class="pl">{e(s['place'])}</div></div>
 <div class="tg">{e(t['tagline'])}</div>
 {contact_block(t, s)}
 <div class="from">{f(t['from'])} · {f(t['rate'])}</div>
 <div class="fine">{fine(s, t)}</div>
</div></section>
<section class="pg"><div class="split" style="grid-template-columns:196mm 1fr">
 <div class="ph"><img src="{img('roadmap_' + lang + '.jpg')}" style="object-position:50% 50%"></div>
 <div class="txt">{bgwaves()}{head(t['reach_h'])}<p class="lead">{f(t['reach_p'])}</p>{lst(t['reach_pts'], 'pin')}</div>
</div>{pn(15)}</section>
</body></html>"""

# ---------------------------------------------------------------- 4-fold marketing brochure
MKT_CSS = """
@page{size:400mm 210mm;margin:0}
.pg{width:400mm;height:210mm;display:grid;grid-template-columns:repeat(4,100mm)}
.pnl{position:relative;overflow:hidden;height:210mm}
.pnl .txt{padding:8mm 8mm;display:flex;flex-direction:column;justify-content:center;position:relative}
.pnl .lead{font-size:8.2pt;line-height:1.6}
.hd .b{font-size:15pt}.hd .s{font-size:10pt}
.c1{background:var(--g);color:#fff}
.c1 .ph{position:absolute;inset:0}
.c1 .shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,38,29,.85) 0%,rgba(14,38,29,.1) 40%,rgba(14,38,29,.1) 55%,rgba(14,38,29,.92) 100%)}
.c1 .top{position:absolute;top:14mm;left:0;right:0}
.c1 .brandmark .nm{font-size:19pt}
.c1 .bot{position:absolute;bottom:12mm;left:6mm;right:6mm;text-align:center}
.c1 .sub{font-size:8pt;letter-spacing:.2em;color:var(--gold2);margin-top:3mm;text-align:center;text-transform:uppercase}
.c1 .tg{font-family:SCRIPT,serif;font-style:ITAL;font-size:13pt}
.c1 .pr{display:inline-block;margin-top:4mm;border:.35mm solid var(--gold2);padding:1.6mm 4mm;font-size:8.6pt;background:rgba(29,74,57,.6)}
.ph2{height:72mm}
.ph3{height:62mm}
.stats{display:grid;grid-template-columns:1fr 1fr;gap:2mm;margin-top:4mm}
.stat{border:.3mm solid #D9D0BC;padding:2.5mm 1mm;text-align:center}
.stat b{display:block;font-size:13pt;color:var(--g);font-weight:700;line-height:1.1}
.stat span{font-size:5.8pt;letter-spacing:.1em;color:var(--mut)}
.lst li{font-size:7.8pt;padding:1.4mm 0}
.amp{background:var(--g);color:#fff;padding:12mm 8mm}
.amp ul{list-style:none;columns:1;margin-top:4mm}
.amp li{display:flex;gap:2.4mm;align-items:center;font-size:8.6pt;padding:1.7mm 0;border-bottom:.25mm solid rgba(227,194,127,.3)}
.amp li svg{color:var(--gold2);flex:none}
.mini{display:grid;grid-template-columns:1fr auto;font-size:7.6pt;border-collapse:collapse;width:100%;margin-top:3mm}
table.eg{width:100%;border-collapse:collapse;font-size:7.4pt;margin-top:2mm}
table.eg td{padding:1.3mm .5mm;border-bottom:.3mm solid #E7E2D6}
table.eg td:last-child{text-align:right;font-weight:600;color:var(--g);white-space:nowrap;padding-left:2mm}
.eg-t{font-size:8.4pt;color:var(--g);font-weight:700;margin-top:3mm}
.pay{display:grid;grid-template-columns:1fr 1fr;gap:2mm;margin-top:3mm}
.pay div{background:var(--cream);padding:2mm 2.4mm;font-size:6.8pt;line-height:1.4;color:var(--mut)}
.pay b{display:block;color:var(--g);font-size:8pt}
.ctc{background:var(--g);color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:10mm 8mm}
.ctc .brandmark .nm{font-size:18pt}
.cb{margin-top:9mm}
.cb .kick{font-size:7pt;letter-spacing:.25em;color:var(--gold2)}
.cb .ph1{font-size:20pt;font-weight:600;margin-top:1mm}
.cb .who{font-size:10pt;opacity:.9}
.ctc .from{margin-top:6mm;font-size:8.4pt}
.ctc .cta{margin-top:3mm;font-family:SCRIPT,serif;font-style:ITAL;color:var(--gold2);font-size:11pt}
.ctc .fine{margin-top:7mm;font-size:5.2pt;line-height:1.5;color:#BFCBC4}
.ctc .fine p{margin-bottom:.6mm}
.mpimg{height:82mm}
.ctc .ratebox{margin-top:7mm;border:.4mm solid var(--gold2);padding:2.4mm 5mm}
.ctc .ratebox b{font-size:14pt;color:#fff}
.ctc .pay{width:100%;margin-top:4mm}
.ctc .pay div{background:rgba(255,255,255,.08);color:#DDE5E0;text-align:left}
.ctc .pay b{color:var(--gold2)}
.cap{font-size:6pt;color:var(--mut);text-align:center;margin-top:2mm}
"""

def marketing_html(lang):
    s, t = S[lang], P[lang]
    body_f, head_f, script_f = FONTS[lang]
    css = (BASE_CSS + MKT_CSS + (INDIC_CSS if lang != "en" else "")).replace("BODY", body_f).replace("SCRIPT", script_f).replace("ITAL", "italic" if lang == "en" else "normal")
    brand = e(s["brand"]); bu = brand.upper() if lang == "en" else brand
    stats = "".join(f'<div class="stat"><b>{f(a)}</b><span>{e(b)}</span></div>' for a, b in t["stats"])
    ams = "".join(f"<li>{icon(i, 14)}{e(a)}</li>" for i, a in zip(AM_IC, t["am_list"]))
    pay = (f'<div><b>{e(s["dp_name"])}</b>{f(s["dp_lines"][0])}. {f(s["dp_lines"][1])}.</div>'
           f'<div><b>{e(s["emi_name"])}</b>{f(s["emi_lines"][0])}. {f(s["emi_lines"][1])}.</div>')
    uses = " · ".join(e(a) for a, _ in t["green_uses"])
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">{GF}<style>{css}</style></head><body>

<section class="pg">
 <div class="pnl c1"><div class="ph"><img src="{img('garden2.jpg')}" style="object-position:40% 50%"></div><div class="shade"></div>
  <div class="top"><div class="brandmark"><div class="nm">{bu}</div><div class="pl">{e(s['place'])}</div></div><div class="sub">{e(t['cover_sub'])}</div></div>
  <div class="bot"><div class="tg">{e(t['tagline'])}</div><div class="pr">{f(t['from'])}</div></div></div>
 <div class="pnl"><div class="ph ph2"><img src="{img('gate.jpg')}" style="object-position:52% 50%"><div class="tag">{e(t['gate_cap'])}</div></div>
  <div class="txt" style="height:138mm">{bgwaves()}{head(t['welcome_h'])}<p class="lead">{f(t['welcome_p'])}</p><div class="stats">{stats}</div></div></div>
 <div class="pnl"><div class="ph ph2"><img src="{img('villa.jpg')}" style="object-position:50% 60%"><div class="tag">{e(t['home_cap'])}</div></div>
  <div class="txt" style="height:138mm">{bgwaves()}{head(t['home_h'])}<p class="lead">{f(t['home_p'])}</p>{lst(t['home_pts'], 'home')}</div></div>
 <div class="pnl"><div class="txt" style="height:84mm;padding-top:10mm">{bgwaves()}{head(t['green_h'])}<p class="lead" style="font-size:7.8pt">{f(t['green_p'])}</p></div>
  <div class="ph" style="height:63mm"><img src="{img('garden.jpg')}"><div class="tag">{e(t['green_cap'])}</div></div>
  <div class="ph" style="height:63mm;margin-top:0"><img src="{img('kids_gazebo.jpg')}"><div class="tag">{e(t['green_cap2'])}</div></div></div>
</section>

<section class="pg">
 <div class="pnl amp">{bgwaves('rgba(255,255,255,.06)')}{head(t['am_h'], '#fff')}<ul>{ams}</ul></div>
 <div class="pnl"><div class="ph mpimg"><img src="{img('mp3d_page.jpg')}" style="object-position:50% 70%"><div class="tag">{e(t['mp_cap'])}</div></div>
  <div class="txt" style="height:128mm">{bgwaves()}{head(t['mp_h'])}<p class="lead">{f(t['mp_p'])}</p>{lst(t['road_pts'][:2] + [t['util_pts'][0][0] + ' + ' + t['util_pts'][1][0] + ': ' + t['util_pts'][0][1]])}</div></div>
 <div class="pnl"><div class="ph" style="height:107mm"><img src="{img('roadmap_' + lang + '.jpg')}" style="object-position:50% 50%"></div>
  <div class="txt" style="height:103mm;justify-content:flex-start;padding-top:5mm">{bgwaves()}{head(t['reach_h'])}<p class="lead" style="font-size:7.6pt">{f(t['reach_p'])}</p>{lst(t['reach_pts'], 'pin')}</div></div>
 <div class="pnl ctc"><div class="brandmark"><div class="nm">{bu}</div><div class="pl">{e(s['place'])}</div></div>
  <div class="ratebox"><b>{f(t['rate'])}</b></div>
  <div class="pay">{pay}</div>
  {contact_block(t, s, '80mm')}<div class="from">{f(t['from'])}</div><div class="cta">{e(t['cta'])}</div>
  <div class="fine">{fine(s, t)}</div></div>
</section>
</body></html>"""

def main(langs):
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        exe = os.environ.get("CHROMIUM_PATH", "/opt/pw-browsers/chromium")
        b = p.chromium.launch(executable_path=exe, args=["--allow-file-access-from-files"])
        for lang in langs:
            for kind, fn in (("Premium", premium_html), ("Marketing", marketing_html)):
                hp = os.path.join(OUT, f"Aashray_Homes_{kind}_Brochure_{NAMES[lang]}.html")
                with open(hp, "w", encoding="utf-8") as fh: fh.write(fn(lang))
                pg = b.new_page()
                pg.goto("file://" + hp, wait_until="networkidle")
                pg.evaluate("document.fonts.ready")
                pdf = hp[:-5] + ".pdf"
                DC.stamp(pg, "PB" if kind == "Premium" else "MB", lang)
                pg.pdf(path=pdf, print_background=True, prefer_css_page_size=True)
                pg.close(); os.remove(hp)
                print("wrote", pdf, f"{os.path.getsize(pdf)/1e6:.1f} MB")
        b.close()

if __name__ == "__main__":
    main(sys.argv[1:] or ["en", "hi", "gu"])
