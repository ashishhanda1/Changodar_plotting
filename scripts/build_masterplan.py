"""Illustrated master plan (marketing site plan) in English, Hindi and Gujarati.

Keeps the Option 5 plot geometry and numbers (assets/brochure/site_geometry.json) and adds a grand
entry gate, tree-lined roads, a plantation belt along the compound wall and landscaped common plots.
Usage: python scripts/build_masterplan.py [en|hi|gu ...]
Writes output/brochure/Aashiyana_Homes_Master_Plan_<Lang>.pdf and .png (A3 landscape).
"""
import html, math, os, random, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import build_brochure as B
from sitemap import G, BANDS, band, GATE_XY
from sitemap_strings import M
from playwright.sync_api import sync_playwright

random.seed(7)
AREAS = dict(zip(range(1, 173), B.AREAS))
K = 2  # raster scale for placing trees
W, H = int(G["w"] * K), int(G["h"] * K)

def raster(polys, val, img):
    for p in polys:
        cv2.fillPoly(img, [np.array([[x * K, y * K] for x, y in p], np.int32)], val)

# ---------- masks ----------
site = np.zeros((H, W), np.uint8); raster([G["site"]], 255, site)
occupied = np.zeros((H, W), np.uint8)
raster([d["poly"] for d in G["plots"].values()] + [d["poly"] for d in G["cops"].values()] + G["other"], 255, occupied)
occupied = cv2.dilate(occupied, np.ones((5, 5), np.uint8))         # close the hairline gaps between plots
road = cv2.bitwise_and(site, cv2.bitwise_not(occupied))
road = cv2.morphologyEx(road, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))

def walk(mask, step, inset, skip=None):
    """Points every `step` units along the contours of `mask` eroded by `inset` units."""
    m = cv2.erode(mask, np.ones((int(inset * 2 * K) + 1,) * 2, np.uint8)) if inset > 0 else mask
    cs, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    pts = []
    for c in cs:
        if cv2.arcLength(c, True) < 30 * K: continue
        c = c[:, 0, :].astype(float); acc = step * K / 2
        for a, b2 in zip(c, np.roll(c, -1, 0)):
            d = np.hypot(*(b2 - a)); acc += d
            if acc >= step * K:
                acc = 0; x, y = b2 / K
                if skip and skip(x, y): continue
                pts.append((round(x, 1), round(y, 1)))
    return pts

gx, gy = GATE_XY
near_gate = lambda x, y: math.hypot(x - gx, y - gy) < 42
ROAD_TREES = walk(road, 17, 3.6, skip=near_gate)
belt = cv2.dilate(site, np.ones((int(15 * K),) * 2, np.uint8))
BELT_TREES = walk(belt, 13, 0, skip=lambda x, y: abs(x - gx) < 34 and y > gy - 20)
# trees inside the leftover open pieces
OPEN_TREES = []
for p in G["other"]:
    m = np.zeros((H, W), np.uint8); raster([p], 255, m); m = cv2.erode(m, np.ones((9, 9), np.uint8))
    ys, xs = np.nonzero(m)
    for _ in range(max(1, len(xs) // 900)):
        if len(xs): i = random.randrange(len(xs)); OPEN_TREES.append((xs[i] / K, ys[i] / K))

def ring_trees(poly, inset, step):
    m = np.zeros((H, W), np.uint8); raster([poly], 255, m)
    return walk(m, step, inset)

# ---------- drawing ----------
P = lambda pts: " ".join(f"{x},{y}" for x, y in pts)
DEFS = """<defs>
<pattern id="grass" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="#CFE5BE"/>
<path d="M3 10l1-3M9 5l1-3M11 12l1-3" stroke="#B9D7A4" stroke-width="1"/></pattern>
<pattern id="lawn" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#A9D79A"/>
<path d="M2 7l1-2M7 3l1-2" stroke="#93C884" stroke-width="0.8"/></pattern>
<radialGradient id="tg" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#8CCB7E"/><stop offset="1" stop-color="#3F8A4E"/></radialGradient>
<radialGradient id="tg2" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#A9D86A"/><stop offset="1" stop-color="#5E9A35"/></radialGradient>
<symbol id="tree" viewBox="-6 -6 12 12" overflow="visible"><circle cx="0.9" cy="1.2" r="5" fill="#000" opacity=".16"/><circle r="5" fill="url(#tg)"/></symbol>
<symbol id="tree2" viewBox="-6 -6 12 12" overflow="visible"><circle cx="0.9" cy="1.2" r="5" fill="#000" opacity=".16"/><circle r="5" fill="url(#tg2)"/></symbol>
<symbol id="palm" viewBox="-7 -7 14 14" overflow="visible"><circle cx="1" cy="1.2" r="5.5" fill="#000" opacity=".15"/>
<g stroke="#2F7A3E" stroke-width="2.2" stroke-linecap="round"><path d="M0 0L6 0M0 0L-6 0M0 0L0 6M0 0L0-6M0 0L4.2 4.2M0 0L-4.2-4.2M0 0L4.2-4.2M0 0L-4.2 4.2"/></g><circle r="1.6" fill="#7A5A3A"/></symbol>
</defs>"""

def tree(x, y, s=1.0, kind="tree"):
    r = 5 * s * random.uniform(0.85, 1.12)
    return f'<use href="#{kind}" x="{x - r:.1f}" y="{y - r:.1f}" width="{2 * r:.1f}" height="{2 * r:.1f}"/>'

def masterplan_svg(t, crop=(205, 28, 930, 860)):
    x0, y0, w, h = crop
    o = [f'<svg viewBox="{x0} {y0} {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{html.escape(t["mp_title"])}" style="display:block">', DEFS]
    o.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="url(#grass)"/>')
    # approach road from the gate to the bottom edge
    o.append(f'<path d="M{gx-16} {gy-6} L{gx-20} {y0+h} L{gx+20} {y0+h} L{gx+16} {gy-6} Z" fill="#6E767C"/>')
    o.append(f'<path d="M{gx} {gy+40} V{y0+h}" stroke="#F4F1E8" stroke-width="1.6" stroke-dasharray="6 6"/>')
    # site: compound wall + road surface
    o.append(f'<polygon points="{P(G["site"])}" fill="#7B848A" stroke="#C9B48A" stroke-width="5" stroke-linejoin="round"/>')
    o.append(f'<polygon points="{P(G["site"])}" fill="none" stroke="#A8915F" stroke-width="1" stroke-linejoin="round"/>')
    for p in G["other"]:
        o.append(f'<polygon points="{P(p)}" fill="url(#lawn)"/>')
    # plots
    for n, d in G["plots"].items():
        col = BANDS[band(AREAS[int(n)] * B.CONV)][3]
        o.append(f'<polygon points="{P(d["poly"])}" fill="{col}" stroke="#FFFDF6" stroke-width="1.2" stroke-linejoin="round"/>')
    # common plots: lawns with a walking path, trees round the edge and a centre feature
    feat = ["garden", "park", "play", "ground"]
    for k, (name, d) in enumerate(G["cops"].items()):
        o.append(f'<polygon points="{P(d["poly"])}" fill="url(#lawn)" stroke="#7DBB6E" stroke-width="2" stroke-linejoin="round"/>')
        m = np.zeros((H, W), np.uint8); raster([d["poly"]], 255, m)
        path = walk(m, 3, 9)
        if len(path) > 8:
            o.append(f'<polyline points="{P(path + path[:1])}" fill="none" stroke="#EBD9B4" stroke-width="3.2" stroke-linejoin="round"/>')
        for x, y in ring_trees(d["poly"], 4, 15):
            o.append(tree(x, y, 0.8, random.choice(["tree", "tree2"])))
        cx, cy = d["c"]
        f = feat[k]
        if f == "play":
            o.append(f'<g transform="translate({cx} {cy-16})"><rect x="-14" y="-9" width="28" height="18" rx="3" fill="#F2C14E"/><circle cx="-6" cy="0" r="4" fill="#E0723C"/><rect x="2" y="-5" width="8" height="10" fill="#3E8FB0"/></g>')
        elif f == "ground":
            o.append(f'<rect x="{cx-26}" y="{cy-34}" width="52" height="30" rx="3" fill="#B7DB9F" stroke="#FFFFFF" stroke-width="1.5"/><circle cx="{cx}" cy="{cy-19}" r="6" fill="none" stroke="#FFFFFF" stroke-width="1.2"/><path d="M{cx} {cy-34} V{cy-4}" stroke="#FFFFFF" stroke-width="1.2"/>')
        elif f == "garden":
            o.append(f'<g transform="translate({cx} {cy-16})"><circle r="9" fill="#EBD9B4"/><circle r="5" fill="#F29BB0"/><circle r="2" fill="#FFF3B0"/></g>')
        else:
            o.append(f'<g transform="translate({cx} {cy-16})"><polygon points="-9,2 0,-8 9,2" fill="#B5452F"/><rect x="-7" y="2" width="14" height="7" fill="#F6E7C8"/></g>')
    for x, y in OPEN_TREES:
        o.append(tree(x, y, 0.9, "tree2"))
    # tree-lined roads and the boundary plantation
    for x, y in ROAD_TREES:
        o.append(tree(x, y, 0.55))
    for i, (x, y) in enumerate(BELT_TREES):
        o.append(tree(x, y, 0.95, "palm" if i % 4 == 0 else "tree"))
    # plot numbers
    for n, d in G["plots"].items():
        cx, cy = d["c"]
        o.append(f'<text x="{cx}" y="{cy + 3.4}" font-size="9.5" font-weight="700" text-anchor="middle" fill="#1C2B2A">{n}</text>')
    # common plot labels
    for k, (name, d) in enumerate(G["cops"].items()):
        cx, cy = d["c"]
        if k == 2: cx, cy = cx + 22, cy + 34   # keep the COP 3 label off plots 90-91
        lab = t["cop_uses"][k]
        wpx = max(len(lab + d["sqm"].__str__()) * 4.6 + 22, len(t["cop_short"].format(n=k + 1)) * 5) + 12
        o.append(f'<rect x="{cx - wpx/2}" y="{cy - 2}" width="{wpx}" height="25" rx="4" fill="#FFFFFF" opacity=".92"/>'
                 f'<text x="{cx}" y="{cy + 8}" font-size="8.5" font-weight="700" text-anchor="middle" fill="#245A2B">{html.escape(t["cop_short"].format(n=k + 1))}</text>'
                 f'<text x="{cx}" y="{cy + 18.5}" font-size="7.6" text-anchor="middle" fill="#245A2B">{html.escape(lab)} · {d["sqm"]} {html.escape(t["sqm"])}</text>')
    for (x, y, a) in [(430, 536, 27.5), (790, 556, -22.5), (468, 410, 81)]:
        o.append(f'<text x="{x}" y="{y}" transform="rotate({a} {x} {y})" font-size="8" font-weight="700" letter-spacing="1.5" text-anchor="middle" fill="#FFFFFF" opacity=".95">{html.escape(t["road"])}</text>')
    # grand entry gate with guard room
    o.append(f'''<g transform="translate({gx} {gy+30}) scale(1.25)">
<rect x="-40" y="-2" width="80" height="10" fill="#6E767C"/>
<rect x="-34" y="-24" width="11" height="34" fill="#E9D6AE" stroke="#B08D57" stroke-width="1"/><rect x="23" y="-24" width="11" height="34" fill="#E9D6AE" stroke="#B08D57" stroke-width="1"/>
<rect x="-36" y="-28" width="15" height="5" fill="#B08D57"/><rect x="21" y="-28" width="15" height="5" fill="#B08D57"/>
<circle cx="-28.5" cy="-32" r="3.2" fill="#F6B940"/><circle cx="28.5" cy="-32" r="3.2" fill="#F6B940"/>
<path d="M-23 -14 Q0 -40 23 -14" fill="none" stroke="#E9D6AE" stroke-width="7"/><path d="M-23 -14 Q0 -40 23 -14" fill="none" stroke="#B08D57" stroke-width="1"/>
<rect x="-27" y="-31" width="54" height="11" rx="2" fill="#0E4D4A"/>
<text x="0" y="-23.4" font-size="5.6" font-weight="700" text-anchor="middle" fill="#F6B940">{html.escape(t["brand"])}</text>
<rect x="40" y="-6" width="16" height="14" fill="#F6E7C8" stroke="#B08D57" stroke-width="1"/><polygon points="38,-6 48,-13 58,-6" fill="#B5452F"/>
</g>''')
    o.append(f'<g transform="translate({gx} {gy+52})"><rect x="-42" y="0" width="84" height="17" rx="3" fill="#0E4D4A"/>'
             f'<text x="0" y="11.8" font-size="9" font-weight="700" text-anchor="middle" fill="#FFFFFF">{html.escape(t["gate"])}</text></g>')
    o.append(f'<text x="{gx + 28}" y="{y0 + h - 10}" font-size="8.5" font-weight="700" fill="#3B4A3E">{html.escape(t["to_main_road"])}</text>')
    o.append("</svg>")
    return "".join(o)

CSS = """
@page { size: 420mm 297mm; margin: 0 }
* { box-sizing: border-box }
body { margin: 0; font-family: FONT, 'Noto Sans', sans-serif; color: #1C2B2A; -webkit-print-color-adjust: exact; print-color-adjust: exact }
.page { width: 420mm; height: 297mm; overflow: hidden; display: grid; grid-template-columns: 1fr 96mm; grid-template-rows: 297mm; background: #FBF7EF }
.map { padding: 8mm 6mm 6mm 8mm; display: flex; flex-direction: column }
.map .box svg { width: 100%; height: 100% }
.map .box { flex: 1; min-height: 0; border-radius: 4mm; overflow: hidden; display: flex; align-items: center; background: #CFE5BE; border: 1px solid #B9D7A4 }
.map .note { font-size: 7.8pt; color: #6B7473; margin-top: 1.6mm }
.side { background: #0E4D4A; color: #FFF; padding: 10mm 9mm 8mm; display: flex; flex-direction: column; gap: 3.8mm }
.brand { color: #F6B940; font-weight: 800; font-size: 22pt; line-height: 1.1 }
.place { font-size: 9.5pt; letter-spacing: .1em; color: #F6B940; font-weight: 600; margin-top: 1mm }
h1 { margin: 2mm 0 0; font-size: 15pt; font-weight: 700; line-height: 1.25 }
.sub { font-size: 9.5pt; color: #D7E7E4; margin-top: 1.5mm; line-height: 1.45 }
h3 { margin: 0 0 2mm; font-size: 10.5pt; color: #F6B940; font-weight: 700 }
.leg { display: grid; grid-template-columns: 9mm 1fr auto; gap: 1.1mm 2.5mm; align-items: center; font-size: 9pt; line-height: 1.3 }
.sw { width: 9mm; height: 5mm; border-radius: 1mm; display: block }
.leg .n { color: #D7E7E4; font-size: 8.5pt }
.ic { display: flex; align-items: center; justify-content: center }
.am { display: grid; grid-template-columns: 1fr 1fr; gap: 1.2mm 3mm; font-size: 8.8pt; line-height: 1.3; color: #E3EEEC }
.am span::before { content: "\\2713  "; color: #F6B940; font-weight: 700 }
.contact { margin-top: auto; background: #FFF; color: #0E4D4A; border-radius: 3mm; padding: 3.5mm 5mm }
.contact small { display: block; font-size: 8.5pt; color: #5A6665 }
.contact b { font-size: 15pt }
.price { font-size: 10pt; color: #FFF; font-weight: 600 }
.price b { color: #F6B940; font-size: 14pt }
.disc { font-size: 7.2pt; line-height: 1.45; color: #B9D0CC }
"""

TREE_SVG = '<svg width="20" height="20" viewBox="-6 -6 12 12"><circle r="5" fill="#4E9A5B"/><circle cx="-1.5" cy="-1.5" r="2" fill="#8CCB7E"/></svg>'

def page(lang):
    t = dict(B.S[lang]); t.update(M[lang]); t.update(MP[lang])
    css = CSS.replace("FONT", t["font"])
    counts = [0] * len(BANDS)
    for a in AREAS.values(): counts[band(a * B.CONV)] += 1
    leg = "".join(f'<i class="sw" style="background:{c}"></i><span>{lab} {html.escape(t["size_unit"])}</span><span class="n">{counts[k]} {html.escape(t["legend_plots"])}</span>'
                  for k, (_, _, lab, c) in enumerate(BANDS))
    leg += (f'<i class="sw" style="background:#7B848A"></i><span>{html.escape(t["legend_road"])}</span><span></span>'
            f'<i class="sw" style="background:#A9D79A"></i><span>{html.escape(t["legend_cop"])}</span><span></span>'
            f'<span class="ic">{TREE_SVG}</span><span>{html.escape(t["legend_trees"])}</span><span></span>'
            f'<i class="sw" style="background:#E9D6AE;border:2px solid #B08D57"></i><span>{html.escape(t["legend_wall"])}</span><span></span>')
    am = "".join(f"<span>{html.escape(a)}</span>" for a in t["mp_amenities"])
    return f"""<!doctype html><html lang="{t['lang']}"><head><meta charset="utf-8"><title>{html.escape(t['brand'])}: {html.escape(t['mp_title'])}</title>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;800&family=Hind:wght@400;600;700&family=Hind+Vadodara:wght@400;600;700&display=swap" rel="stylesheet">
<style>{css}</style></head><body><section class="page">
<div class="map"><div class="box">{masterplan_svg(t)}</div><p class="note">{html.escape(t['mp_note'])}<br>{html.escape(t['disc_short'])}</p></div>
<aside class="side">
  <div><div class="brand">{html.escape(t['brand'])}</div><div class="place">{html.escape(t['place'])}</div>
  <h1>{html.escape(t['mp_title'])}</h1></div>
  <div><h3>{html.escape(t['legend_title'])}</h3><div class="leg">{leg}</div></div>
  <div><h3>{html.escape(t['am_title'])}</h3><div class="am">{am}</div></div>
  <p class="price">{html.escape(t['from'])} <b>{B.f(t['from_val'])}</b><br>{B.f(t['rate'])}</p>
  <div class="contact"><small>{html.escape(t['contact_title'])} · {html.escape(t['contact_name'])}</small><b>{html.escape(t['phone'])}</b></div>
</aside></section></body></html>"""

MP = {
 "en": {"mp_title": "Master plan", "to_main_road": "TO MAIN ROAD",
        "cop_uses": ["Garden", "Green park", "Kids play area", "Multipurpose ground"],
        "legend_trees": "Tree plantation", "legend_wall": "Compound wall",
        "mp_amenities": ["Grand entry gate", "Security cabin", "RCC internal roads", "Tree-lined roads", "Water to every plot",
                         "Power to every plot", "4 common plots", "Boundary plantation"],
        "mp_note": "Artist's impression based on the architect's layout. Not to scale. Plantation, landscaping and common plot uses are proposed and indicative."},
 "hi": {"mp_title": "मास्टर प्लान", "to_main_road": "मुख्य सड़क की ओर",
        "cop_uses": ["बगीचा", "हरा पार्क", "बच्चों के खेलने की जगह", "बहुउपयोगी मैदान"],
        "legend_trees": "पेड़ लगाए जाएँगे", "legend_wall": "कंपाउंड वॉल",
        "mp_amenities": ["भव्य एंट्री गेट", "सिक्योरिटी केबिन", "RCC अंदरूनी सड़कें", "पेड़ों से सजी सड़कें", "हर प्लॉट तक पानी",
                         "हर प्लॉट तक बिजली", "4 कॉमन प्लॉट", "चारों ओर पेड़"],
        "mp_note": "आर्किटेक्ट के लेआउट पर आधारित चित्रण। स्केल के अनुसार नहीं। पेड़, लैंडस्केपिंग और कॉमन प्लॉट के उपयोग प्रस्तावित और सांकेतिक हैं।"},
 "gu": {"mp_title": "માસ્ટર પ્લાન", "to_main_road": "મુખ્ય રસ્તા તરફ",
        "cop_uses": ["બગીચો", "ગ્રીન પાર્ક", "બાળકોને રમવાની જગ્યા", "બહુહેતુક મેદાન"],
        "legend_trees": "વૃક્ષારોપણ", "legend_wall": "કમ્પાઉન્ડ વોલ",
        "mp_amenities": ["ભવ્ય એન્ટ્રી ગેટ", "સિક્યુરિટી કેબિન", "RCC આંતરિક રસ્તા", "વૃક્ષોવાળા રસ્તા", "દરેક પ્લોટ સુધી પાણી",
                         "દરેક પ્લોટ સુધી વીજળી", "4 કોમન પ્લોટ", "ચારે બાજુ વૃક્ષો"],
        "mp_note": "આર્કિટેક્ટના લેઆઉટ પર આધારિત ચિત્રણ. સ્કેલ મુજબ નથી. વૃક્ષો, લેન્ડસ્કેપિંગ અને કોમન પ્લોટના ઉપયોગ સૂચિત અને સૂચક છે."},
}

def main(langs):
    os.makedirs(B.OUT, exist_ok=True)
    with sync_playwright() as p:
        exe = os.environ.get("CHROMIUM_PATH", "/opt/pw-browsers/chromium")
        b = p.chromium.launch(executable_path=exe) if os.path.exists(exe) else p.chromium.launch()
        for lang in langs:
            base = os.path.join(B.OUT, f"Aashiyana_Homes_Master_Plan_{B.NAMES[lang]}")
            open(base + ".html", "w", encoding="utf-8").write(page(lang))
            pg = b.new_page(viewport={"width": 1588, "height": 1123}, device_scale_factor=2)
            pg.goto("file://" + base + ".html", wait_until="networkidle"); pg.evaluate("document.fonts.ready")
            pg.pdf(path=base + ".pdf", width="420mm", height="297mm", print_background=True, prefer_css_page_size=True)
            pg.screenshot(path=base + ".png", full_page=False)
            print("wrote", base + ".pdf")
        b.close()

if __name__ == "__main__":
    main(sys.argv[1:] or ["en", "hi", "gu"])
