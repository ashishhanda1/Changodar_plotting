"""Affordable-housing plot brochure (A4, 4 pages) in English, Hindi and Gujarati.

Usage: python scripts/build_brochure.py [en|hi|gu ...]   (default: all three)
Reads plot data from inputs/Area_table_Option5.xlsx and the layout image from
the traced site map in assets/brochure/site_geometry.json. Writes output/brochure/Changodar_Plots_Brochure_<Lang>.pdf
(and the HTML next to it). Needs Playwright + Chromium and internet for Google Fonts
(Poppins, Hind, Hind Vadodara); Noto Sans Devanagari/Gujarati are the local fallback.
"""
import base64, html, os, sys
from collections import Counter
from openpyxl import load_workbook
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(__file__))
from brochure_strings import S
from sitemap_strings import M
import sitemap as SM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "brochure")
NAMES = {"en": "English", "hi": "Hindi", "gu": "Gujarati"}

# ---------- pricing inputs (same as Plotting_Sales_Plan_v2.xlsx) ----------
SELL, DPDISC, DPDAYS, RATE, TENURE, LOAD, CONV = 20000, 500, 14, 0.15, 4, 0.39, 1.196

ws = load_workbook(os.path.join(ROOT, "inputs/Area_table_Option5.xlsx"), data_only=True)["Opt 5 area table "]
land, road, cop = ws["C3"].value, ws["C4"].value, ws["C5"].value
AREAS = [r[2] for r in ws.iter_rows(min_row=10, values_only=True)
         if isinstance(r[0], int) and isinstance(r[1], int) and isinstance(r[2], (int, float))]
assert len(AREAS) == 172

def inr(x):
    s = str(int(round(x)))
    if len(s) <= 3: return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
    if head: parts.insert(0, head)
    return ",".join(parts) + "," + tail

pop_sqm, pop_count = Counter(AREAS).most_common(1)[0]
pop_yd = pop_sqm * CONV
sup = pop_sqm / (1 - LOAD) * CONV
reg = sup * SELL
start = min(AREAS) / (1 - LOAD) * CONV * SELL
V = dict(
    plots=len(AREAS), common=4, roadpct=f"{road / land * 100:.0f}",
    popular=f"{sup:.1f}", popular_sqm=f"{pop_sqm:g}", popcount=pop_count, popsqft=f"{pop_sqm * 10.764:,.0f}",
    sup=f"{sup:.1f}", sell=inr(SELL), reg=inr(reg), dp=inr(sup * (SELL - DPDISC)),
    emi=inr(reg * (1 + RATE * TENURE / 12) / TENURE), dpdays=DPDAYS, dpdisc=DPDISC, rate=f"{RATE * 100:g}",
    start=f"{start / 1e5:.1f}", cop=f"{cop:,.0f}",
)
FACTS = [f"{land:,.0f} SQM", f"{sum(AREAS):,.0f} SQM", f"{road:,.0f} SQM ({road/land*100:.1f}%)",
         f"{cop:,.0f} SQM ({cop/land*100:.1f}%)"]
yd = [a * CONV for a in AREAS]
import sitemap as _SM
SBU_YD = [_SM.sbu(a, CONV) for a in AREAS]          # plot sizes in sq yd SBU (super built-up)
BAND_ROWS = [(lab, sum(1 for y in SBU_YD if _SM.band(y) == k)) for k, (lo, hi, lab, c) in enumerate(_SM.BANDS)]
assert sum(n for _, n in BAND_ROWS) == 172

def f(s): return html.escape(s.format(**V))

def contact_box(t, w="70mm", color="currentColor", line="rgba(0,0,0,.35)", size="9pt"):
    """Blank rectangle where the seller writes their own name and mobile number."""
    row = lambda lab: (f'<div style="display:flex;align-items:flex-end;gap:2mm;margin-top:3.2mm">'
                       f'<span style="white-space:nowrap">{html.escape(lab)}:</span>'
                       f'<span style="flex:1;border-bottom:.3mm solid {line};height:5mm"></span></div>')
    return (f'<div class="cbox" style="width:{w};max-width:100%;border:.45mm solid {color};border-radius:1.5mm;'
            f'padding:2.6mm 4mm 3.4mm;text-align:left;font-size:{size};color:{color};background:transparent">'
            f'<div style="font-weight:700;letter-spacing:.02em">{html.escape(t["box_title"])}</div>'
            f'{row(t["box_name"])}{row(t["box_phone"])}</div>')


# ---------- icons (stroke SVG) ----------
ICON = {
 "road": '<path d="M9 3 5 21M15 3l4 18M12 4v3M12 10v3M12 16v3"/>',
 "water": '<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/><path d="M9.5 15a2.5 2.5 0 0 0 2.5 2.5"/>',
 "power": '<path d="M13 2 5 14h6l-1 8 8-12h-6l1-8z"/>',
 "gate": '<path d="M3 21V9M21 21V9M3 9a9 6 0 0 1 18 0M7 21v-8M11 21v-9M13 21v-9M17 21v-8M2 21h20"/>',
 "park": '<path d="M7 21v-5M7 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM17 21v-4M17 17a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM3 21h18"/>',
 "pin": '<path d="M12 21s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="9" r="2.5"/>',
 "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
}
def icon(name, size=22, color="currentColor", sw=1.8):
    return (f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{ICON[name]}</svg>')
AM_ICONS = ["road", "water", "power", "gate", "park"]

# ---------- cover illustration ----------
def house(x, base, w, h, wall, roof, door="#0E4D4A"):
    rh = w * 0.42
    return (f'<rect x="{x}" y="{base-h}" width="{w}" height="{h}" fill="{wall}"/>'
            f'<polygon points="{x-6},{base-h} {x+w/2},{base-h-rh} {x+w+6},{base-h}" fill="{roof}"/>'
            f'<rect x="{x+w*0.4}" y="{base-h*0.55}" width="{w*0.2}" height="{h*0.55}" fill="{door}"/>'
            f'<rect x="{x+w*0.12}" y="{base-h*0.75}" width="{w*0.18}" height="{w*0.16}" fill="#FFF6E0"/>'
            f'<rect x="{x+w*0.7}" y="{base-h*0.75}" width="{w*0.18}" height="{w*0.16}" fill="#FFF6E0"/>')

def tree(x, base, r, c="#4E9F6E"):
    return (f'<rect x="{x-2.5}" y="{base-r*1.6}" width="5" height="{r*1.6}" fill="#7A5A3A"/>'
            f'<circle cx="{x}" cy="{base-r*1.9}" r="{r}" fill="{c}"/>')

def cover_svg(brand):
    W, H, G = 700, 430, 330
    p = [f'<svg viewBox="0 30 {W} {H-30}" width="100%" role="img" aria-label="Illustration: entry gate, road and new homes">']
    p.append(f'<circle cx="560" cy="95" r="52" fill="#F6B940"/>')
    p.append(f'<path d="M0 {G} Q 175 {G-40} 350 {G-12} T 700 {G-30} V {H} H 0 Z" fill="#CFE6C9"/>')
    # back row of houses
    for x, w, h, wall, roof in [(28, 70, 54, "#F3E3C7", "#C8553D"), (118, 62, 48, "#E7EEF2", "#2F6F8F"),
                               (468, 66, 52, "#F3E3C7", "#2F6F8F"), (556, 74, 58, "#E7EEF2", "#C8553D")]:
        p.append(house(x, G - 6, w, h, wall, roof))
    for x, r in [(105, 14), (205, 17), (450, 15), (650, 18), (18, 12)]:
        p.append(tree(x, G - 4, r))
    # road
    p.append(f'<polygon points="300,{G-2} 400,{G-2} 520,{H} 180,{H}" fill="#9AA3A8"/>')
    for i in range(4):
        y0 = G + 10 + i * 24
        p.append(f'<rect x="{347 - i*1.5}" y="{y0}" width="{6 + i*3}" height="{12 + i*2}" fill="#FFFFFF"/>')
    # gate
    gx1, gx2, top = 255, 445, G - 150
    for gx in (gx1 - 30, gx2):
        p.append(f'<rect x="{gx}" y="{top+10}" width="30" height="{G-top-8}" fill="#EAD7B0"/>')
        p.append(f'<rect x="{gx+6}" y="{top+30}" width="18" height="{G-top-50}" fill="#D9BF8C"/>')
        p.append(f'<rect x="{gx-5}" y="{top}" width="40" height="14" fill="#C99A55"/>')
        p.append(f'<circle cx="{gx+15}" cy="{top-8}" r="8" fill="#F6B940"/>')
    p.append(f'<path d="M{gx1} {top+52} Q 350 {top-18} {gx2} {top+52}" fill="none" stroke="#EAD7B0" stroke-width="16"/>')
    p.append(f'<rect x="{gx1+25}" y="{top+30}" width="140" height="30" rx="4" fill="#F6B940"/>')
    p.append(f'<text x="350" y="{top+51}" text-anchor="middle" font-size="15" font-weight="700" fill="#0E4D4A">{html.escape(brand)}</text>')
    # front plots with boundary stones
    for x in (40, 120, 560, 640):
        p.append(f'<rect x="{x}" y="{G+40}" width="60" height="34" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-dasharray="6 5"/>')
    p.append(tree(160, H - 30, 20, "#3E8E5E"))
    p.append(tree(600, H - 26, 22, "#3E8E5E"))
    p.append("</svg>")
    return "".join(p)


CSS = """
@page { size: A4; margin: 0 }
* { box-sizing: border-box }
html, body { margin: 0; padding: 0 }
body { font-family: FONT, 'Noto Sans', sans-serif; color: #1C2B2A; -webkit-print-color-adjust: exact; print-color-adjust: exact }
.page { width: 210mm; height: 297mm; position: relative; overflow: hidden; page-break-after: always; background: #FBF7EF }
.page:last-child { page-break-after: auto }
.pad { padding: 14mm 15mm 12mm }
.kicker { font-size: 9.5pt; letter-spacing: .14em; font-weight: 700; color: #B5452F; margin: 0 0 2mm }
h2 { font-size: 23pt; line-height: 1.2; margin: 0 0 5mm; color: #0E4D4A; font-weight: 700 }
p { margin: 0 }
.lead { font-size: 11pt; line-height: 1.55; color: #33403F }
/* cover */
.cover { background: #0E4D4A; color: #FFF }
.cover .top { display: flex; justify-content: space-between; align-items: center; padding: 13mm 15mm 0; font-size: 10pt; letter-spacing: .12em; font-weight: 600; color: #F6B940 }
.cover .brand { font-size: 13pt; letter-spacing: .02em; color: #FFF; font-weight: 700 }
.cover h1 { margin: 12mm 15mm 0; font-size: 42pt; line-height: 1.12; font-weight: 800 }
.cover h1 span { color: #F6B940; display: block }
.cover .sub { margin: 5mm 15mm 0; font-size: 13pt; line-height: 1.5; color: #D7E7E4; max-width: 150mm }
.cover .art { position: absolute; left: 0; right: 0; top: 92mm; padding: 0 4mm }
.cover .bottom { position: absolute; left: 0; right: 0; bottom: 0; background: #FBF7EF; color: #1C2B2A; padding: 8mm 15mm 7mm }
.chips { display: grid; grid-template-columns: repeat(5, 1fr); gap: 2.5mm }
.chip { display: flex; align-items: center; gap: 2mm; font-size: 9pt; font-weight: 600; color: #0E4D4A; background: #FFF; border: 1px solid #E3DCCD; border-radius: 3mm; padding: 2.5mm 2.5mm; line-height: 1.25 }
.chip .ic { flex: none; width: 8mm; height: 8mm; border-radius: 50%; background: #0E4D4A; color: #F6B940; display: flex; align-items: center; justify-content: center }
.price-row { display: flex; justify-content: space-between; align-items: flex-end; margin-top: 6mm }
.price-row .lbl { font-size: 10pt; color: #5A6665 }
.price-row .val { font-size: 24pt; font-weight: 800; color: #B5452F; line-height: 1.1 }
.price-row .rate { font-size: 11pt; font-weight: 600; color: #0E4D4A; margin-top: 1mm }
.price-row .call { text-align: right; font-size: 10pt; color: #5A6665 }
.price-row .call b { display: block; font-size: 15pt; color: #0E4D4A }
.disc { font-size: 7.5pt; color: #6B7473; margin-top: 4mm; line-height: 1.45 }
/* stats */
.stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 3mm; margin: 5mm 0 6mm }
.stat { background: #0E4D4A; color: #FFF; border-radius: 3mm; padding: 5mm 4mm }
.stat b { display: block; font-size: 22pt; line-height: 1.1; color: #F6B940; font-weight: 800 }
.stat span { font-size: 9.5pt; line-height: 1.35; display: block; margin-top: 1.5mm; color: #E3EEEC }
h3 { font-size: 15pt; color: #0E4D4A; margin: 0 0 4mm; font-weight: 700 }
.am { display: grid; grid-template-columns: 1fr 1fr; gap: 3mm }
.facts td { padding: 1.6mm 3mm; font-size: 10pt }
.amc:nth-child(5) { grid-column: 1 / -1 }
.amc { background: #FFF; border: 1px solid #E3DCCD; border-radius: 3mm; padding: 4mm; display: flex; gap: 4mm; align-items: flex-start }
.amc .ic { flex: none; width: 14mm; height: 14mm; border-radius: 3mm; background: #FDEBC7; color: #B5452F; display: flex; align-items: center; justify-content: center }
.amc b { display: block; font-size: 12.5pt; color: #0E4D4A; margin-bottom: 1mm }
.amc span { font-size: 9.5pt; line-height: 1.45; color: #44504F }
.near { margin-top: 5mm; display: flex; gap: 4mm; align-items: center; background: #E6F0EE; border-radius: 3mm; padding: 4mm }
.near .ic { flex: none; color: #0E4D4A }
.near b { font-size: 12pt; color: #0E4D4A; display: block }
.near span { font-size: 10.5pt; line-height: 1.5; color: #33403F }
.foot { position: absolute; left: 15mm; right: 15mm; bottom: 6mm; font-size: 7.5pt; color: #7A8382; display: flex; justify-content: space-between }
/* layout page */
.mapbox { background: #FFF; border: 1px solid #E3DCCD; border-radius: 3mm; padding: 4mm }
.mapbox { padding: 2mm 3mm }
.mapbox.mp { padding: 0; overflow: hidden; background: #CFE5BE; display: flex; justify-content: center }
.mapbox.mp svg { width: auto !important; height: 126mm }
.akey { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1mm 3mm; margin-top: 2.5mm; font-size: 7.6pt; line-height: 1.2; color: #24302B }
.akey div { display: flex; gap: 1.6mm; align-items: center }
.akey i { flex: none; width: 4.2mm; height: 4.2mm; border-radius: 50%; background: #0E4D4A; color: #F6B940; font-style: normal; font-weight: 700; font-size: 6.4pt; display: flex; align-items: center; justify-content: center }
.anote { font-size: 7pt; color: #6B7473; margin: 1.6mm 0 0 }
.legend { display: flex; gap: 6mm; font-size: 9.5pt; margin-top: 3mm; color: #44504F; align-items: center; flex-wrap: wrap }
.sw { display: inline-block; width: 5mm; height: 3.5mm; border-radius: 1mm; vertical-align: -0.5mm; margin-right: 1.5mm }
.note { font-size: 8.5pt; color: #6B7473; margin-left: auto }
.sizes { display: grid; grid-template-columns: 1.15fr 1fr; gap: 6mm; margin-top: 3.5mm; align-items: start }
.sizes th, .sizes td { padding: 1.1mm 3mm; white-space: nowrap }
table { border-collapse: collapse; width: 100% }
th, td { padding: 2.2mm 3mm; font-size: 10.5pt; text-align: left; border-bottom: 1px solid #E3DCCD }
th { background: #0E4D4A; color: #FFF; font-weight: 600 }
td.n, th.n { text-align: right }
tr.tot td { font-weight: 700; background: #F3EDE0 }
.bar { height: 3mm; background: #F6B940; border-radius: 1mm; display: inline-block; vertical-align: middle; margin-right: 2mm }
.pop { background: #FDEBC7; border-radius: 3mm; padding: 5mm; font-size: 11pt; line-height: 1.55; color: #5A2A1E }
.pop b { font-size: 26pt; display: block; color: #B5452F; line-height: 1.1 }
/* pricing */
.plans { display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; margin-top: 4mm }
.eg td { padding: 3mm }
.plan { border-radius: 3mm; padding: 6mm 5mm; background: #FFF; border: 1px solid #E3DCCD }
.plan.dp { background: #0E4D4A; color: #FFF; border-color: #0E4D4A }
.plan h4 { margin: 0 0 3mm; font-size: 15pt; font-weight: 700 }
.plan.dp h4 { color: #F6B940 } .plan.emi h4 { color: #0E4D4A }
.plan ul { margin: 0; padding-left: 5mm; font-size: 10.5pt; line-height: 1.75 }
.eg { margin-top: 6mm }
.eg td:last-child { text-align: right; font-weight: 600; white-space: nowrap }
.eg caption { text-align: left; font-size: 12pt; font-weight: 700; color: #0E4D4A; padding-bottom: 2mm }
.steps { display: grid; grid-template-columns: repeat(4, 1fr); gap: 3mm; margin-top: 3mm }
.step { text-align: center; font-size: 10pt; font-weight: 600; color: #0E4D4A; line-height: 1.35 }
.step i { font-style: normal; display: flex; margin: 0 auto 2mm; width: 10mm; height: 10mm; border-radius: 50%; background: #F6B940; color: #0E4D4A; align-items: center; justify-content: center; font-size: 13pt; font-weight: 800 }
.contact { margin-top: 7mm; background: #B5452F; color: #FFF; border-radius: 3mm; padding: 5mm 6mm; display: flex; align-items: center; gap: 5mm }
.contact .ic { flex: none; width: 13mm; height: 13mm; border-radius: 50%; background: #FFF; color: #B5452F; display: flex; align-items: center; justify-content: center }
.contact small { display: block; font-size: 10pt; opacity: .9 }
.contact b { font-size: 19pt; letter-spacing: .02em }
.contact .who { margin-left: auto; text-align: right; font-size: 12pt; font-weight: 600 }
.fine { margin-top: 6mm; font-size: 7.8pt; line-height: 1.5; color: #6B7473 }
.fine p { margin-bottom: 1mm }
"""

def page_html(lang):
    import build_masterplan as MPL   # imported here: build_masterplan imports this module
    import amenities as AM
    t = S[lang]
    css = CSS.replace("FONT", t["font"])
    pg = lambda n: f'<div class="foot"><span>{html.escape(t["brand"])} · {html.escape(t["place"])}</span><span>{n} / 4</span></div>'
    chips = "".join(f'<div class="chip"><span class="ic">{icon(i, 18)}</span>{html.escape(c)}</div>' for i, c in zip(AM_ICONS, t["cover_chips"]))
    stats = "".join(f'<div class="stat"><b>{f(a)}</b><span>{f(b)}</span></div>' for a, b in t["stats"])
    ams = "".join(f'<div class="amc"><span class="ic">{icon(i, 28)}</span><div><b>{f(a)}</b><span>{f(b)}</span></div></div>' for i, (a, b) in zip(AM_ICONS, t["am"]))
    mx = max(n for _, n in BAND_ROWS)
    rows = "".join(f'<tr><td><i class="sw" style="background:{SM.BANDS[k][3]}"></i>{lab} {html.escape(t["size_unit"])}</td><td class="n"><span class="bar" style="width:{n / mx * 28:.1f}mm"></span>{n}</td></tr>' for k, (lab, n) in enumerate(BAND_ROWS))
    rows += f'<tr class="tot"><td>{html.escape(t["size_total"])}</td><td class="n">{V["plots"]}</td></tr>'
    eg = "".join(f"<tr><td>{f(a)}</td><td>{f(b)}</td></tr>" for a, b in t["eg_rows"])
    steps = "".join(f'<div class="step"><i>{k}</i>{html.escape(s)}</div>' for k, s in enumerate(t["steps"], 1))
    facts = "".join(f"<tr><td>{html.escape(a)}</td><td class='n'>{b.replace("SQM", html.escape(t["sqm"]))}</td></tr>" for a, b in zip(t["facts"], FACTS))
    fine = "".join(f"<p>{html.escape(x)}</p>" for x in t["fine"])
    hero_sub = f(t["hero_sub"])
    return f"""<!doctype html><html lang="{t['lang']}"><head><meta charset="utf-8"><title>{html.escape(t['brand'])}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;800&family=Hind:wght@400;600;700&family=Hind+Vadodara:wght@400;600;700&display=swap" rel="stylesheet">
<style>{css}</style></head><body>

<section class="page cover">
  <div class="top"><span class="brand">{html.escape(t['brand'])}</span><span>{html.escape(t['place'])}</span></div>
  <h1>{html.escape(t['hero1'])}<span>{html.escape(t['hero2'])}</span></h1>
  <p class="sub">{hero_sub}</p>
  <div class="art">{cover_svg(t["brand"])}</div>
  <div class="bottom">
    <div class="chips">{chips}</div>
    <div class="price-row">
      <div><div class="lbl">{html.escape(t['from'])}</div><div class="val">{f(t['from_val'])}</div><div class="rate">{f(t['rate'])}</div></div>
      <div class="call">{contact_box(t, "68mm", "#0E4D4A", "rgba(14,77,74,.45)", "9pt")}</div>
    </div>
    <p class="disc">{html.escape(t['disc_short'])}</p>
  </div>
</section>

<section class="page"><div class="pad">
  <p class="kicker">{html.escape(t['p2_kicker'])}</p>
  <h2>{html.escape(t['p2_title'])}</h2>
  <p class="lead">{html.escape(t['p2_intro'])}</p>
  <div class="stats">{stats}</div>
  <h3>{html.escape(t['am_title'])}</h3>
  <div class="am">{ams}</div>
  <h3 style="margin-top:6mm">{html.escape(t['facts_title'])}</h3>
  <table class="facts">{facts}</table>
  <div class="near"><span class="ic">{icon('pin', 34)}</span><div><b>{html.escape(t['near_title'])}</b><span>{html.escape(t['near'])}</span></div></div>
</div>{pg(2)}</section>

<section class="page"><div class="pad">
  <p class="kicker">{html.escape(t['p3_kicker'])}</p>
  <h2>{html.escape(t['p3_title'])}</h2>
  <div class="mapbox mp">{MPL.masterplan_svg({**t, **M[lang], **MPL.MP[lang]}, crop=(188, 35, 945, 835))}</div>
  <div class="akey">{''.join(f'<div><i>{n}</i><span>{html.escape(lab)}</span></div>' for n, lab in AM.items(lang))}</div>
  <p class="anote">{html.escape(MPL.MP[lang]['area_hint'])} {html.escape(t['layout_note'])}</p>
  <div class="sizes">
    <div><h3>{html.escape(t['size_title'])}</h3>
      <table><tr><th>{html.escape(t['size_head'][0])}</th><th class="n">{html.escape(t['size_head'][1])}</th></tr>{rows}</table></div>
    <div class="pop"><b>{V['popular']} {html.escape(t['size_unit'])}</b>{f(t['popular_note'])}</div>
  </div>
</div>{pg(3)}</section>

<section class="page"><div class="pad">
  <p class="kicker">{html.escape(t['p4_kicker'])}</p>
  <h2>{html.escape(t['p4_title'])}</h2>
  <p class="lead" style="font-weight:600;color:#B5452F">{f(t['rate']).rstrip('*')}</p>
  <div class="plans">
    <div class="plan dp"><h4>{html.escape(t['dp_name'])}</h4><ul>{''.join(f'<li>{f(x)}</li>' for x in t['dp_lines'])}</ul></div>
    <div class="plan emi"><h4>{html.escape(t['emi_name'])}</h4><ul>{''.join(f'<li>{f(x)}</li>' for x in t['emi_lines'])}</ul></div>
  </div>
  <table class="eg"><caption>{f(t['eg_title'])}</caption>{eg}</table>
  <h3 style="margin-top:7mm">{html.escape(t['steps_title'])}</h3>
  <div class="steps">{steps}</div>
  <div class="contact"><span class="ic">{icon('phone', 28)}</span>{contact_box(t, "100%", "#FFFFFF", "rgba(255,255,255,.7)", "10.5pt")}</div>
  <div class="fine">{fine}</div>
</div>{pg(4)}</section>
</body></html>"""

def main(langs):
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        exe = os.environ.get("CHROMIUM_PATH", "/opt/pw-browsers/chromium")
        b = p.chromium.launch(executable_path=exe) if os.path.exists(exe) else p.chromium.launch()
        for lang in langs:
            hp = os.path.join(OUT, f"Changodar_Plots_Brochure_{NAMES[lang]}.html")
            with open(hp, "w", encoding="utf-8") as fh: fh.write(page_html(lang))
            pg = b.new_page()
            pg.goto("file://" + hp, wait_until="networkidle")
            pg.evaluate("document.fonts.ready")
            pdf = hp[:-5] + ".pdf"
            import doc_control as DC
            DC.stamp(pg, "BR", lang)
            pg.pdf(path=pdf, format="A4", print_background=True, prefer_css_page_size=True)
            print("wrote", pdf)
        b.close()

if __name__ == "__main__":
    main(sys.argv[1:] or ["en", "hi", "gu"])
