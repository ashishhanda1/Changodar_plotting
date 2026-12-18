"""Customer site map and plot directory (A3 landscape, 2 pages) in English, Hindi and Gujarati.

Usage: python scripts/build_sitemap.py [en|hi|gu ...]
Writes output/brochure/Aashray_Homes_Site_Map_<Lang>.pdf
"""
import html, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import build_brochure as B
from sitemap import svg, BANDS, band, ROAD, COP, OPEN, G
from sitemap_strings import M
import amenities as AM
import doc_control as DC
from playwright.sync_api import sync_playwright

AREAS = {int(n): a for n, a in zip(range(1, 173), B.AREAS)}

CSS = """
@page { size: 420mm 297mm; margin: 0 }
* { box-sizing: border-box }
body { margin: 0; font-family: FONT, 'Noto Sans', sans-serif; color: #1C2B2A; -webkit-print-color-adjust: exact; print-color-adjust: exact }
.page { width: 420mm; height: 297mm; overflow: hidden; position: relative; background: #FBF7EF; page-break-after: always }
.page:last-child { page-break-after: auto }
.wrap { display: grid; grid-template-columns: 1fr 100mm; height: 100% }
.map { padding: 10mm 6mm 10mm 12mm; display: flex; flex-direction: column }
.map .box { flex: 1; background: #FFF; border: 1px solid #E3DCCD; border-radius: 4mm; padding: 4mm; display: flex; align-items: center }
.map .note { font-size: 8pt; color: #6B7473; margin-top: 2mm }
.side { background: #0E4D4A; color: #FFF; padding: 12mm 10mm 10mm; display: flex; flex-direction: column; gap: 6mm }
.brand { color: #F6B940; font-weight: 700; font-size: 12pt; letter-spacing: .04em }
h1 { margin: 1mm 0 0; font-size: 24pt; line-height: 1.15; font-weight: 800 }
.sub { font-size: 10.5pt; color: #D7E7E4; margin-top: 2mm; line-height: 1.45 }
h3 { margin: 0 0 2.5mm; font-size: 11.5pt; color: #F6B940; font-weight: 700 }
.leg { display: grid; grid-template-columns: 8mm 1fr auto; gap: 1.6mm 3mm; align-items: center; font-size: 10pt }
.sw { width: 8mm; height: 5mm; border-radius: 1mm; display: block }
.leg .n { color: #D7E7E4; font-size: 9pt }
.cops { font-size: 8pt; line-height: 1.45; color: #B9D0CC; margin: 1.5mm 0 0 }
.key { display: grid; gap: .5mm; font-size: 8.4pt; line-height: 1.2; color: #E3EEEC }
.key div { display: flex; gap: 2mm; align-items: center }
.key i { flex: none; width: 4.6mm; height: 4.6mm; border-radius: 50%; background: #F6B940; color: #0E4D4A; font-style: normal; font-weight: 800; font-size: 7pt; display: flex; align-items: center; justify-content: center }
.how ol { margin: 0; padding-left: 5mm; font-size: 9.5pt; line-height: 1.55; color: #E3EEEC }
.contact { margin-top: auto; background: #FFF; color: #0E4D4A; border-radius: 3mm; padding: 4mm 5mm }
.contact small { display: block; font-size: 9pt; color: #5A6665 }
.contact b { font-size: 16pt }
.disc { font-size: 7.5pt; line-height: 1.45; color: #B9D0CC }
/* directory */
.dir { padding: 10mm 12mm 10mm }
.dir h2 { margin: 0; font-size: 20pt; color: #0E4D4A }
.dir .top { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 5mm }
.dir .top .brand { color: #B5452F }
.cols { display: grid; grid-template-columns: repeat(4, 1fr); gap: 5mm }
table { border-collapse: collapse; width: 100% }
th { background: #0E4D4A; color: #FFF; font-size: 8pt; font-weight: 600; padding: 1.6mm 1.5mm; text-align: right; line-height: 1.2 }
th:first-child, td:first-child { text-align: left }
td { font-size: 8.4pt; line-height: 1.25; padding: 0.55mm 1.5mm; text-align: right; border-bottom: 1px solid #E8E1D2 }
td .chip { display: inline-block; width: 2.6mm; height: 2.6mm; border-radius: .6mm; margin-right: 1.4mm; vertical-align: 0 }
td.pn { font-weight: 700 }
.dnote { margin-top: 4mm; font-size: 8.5pt; color: #44504F; line-height: 1.5 }
.dleg { display: flex; gap: 5mm; font-size: 8.5pt; color: #44504F; margin-top: 2mm; align-items: center }
.dleg i { display: inline-block; width: 4mm; height: 3mm; border-radius: .6mm; margin-right: 1.2mm; vertical-align: -.3mm }
.fine { position: absolute; left: 12mm; right: 12mm; bottom: 7mm; font-size: 7.5pt; color: #6B7473 }
"""

def build(lang):
    t = dict(B.S[lang]); t.update(M[lang])
    f = B.f
    css = CSS.replace("FONT", t["font"])
    counts = [0] * len(BANDS)
    for a in AREAS.values(): counts[band(a * B.CONV)] += 1
    leg = "".join(f'<i class="sw" style="background:{c}"></i><span>{lab} {html.escape(t["size_unit"])}</span><span class="n">{counts[k]} {html.escape(t["legend_plots"])}</span>'
                  for k, (_, _, lab, c) in enumerate(BANDS))
    leg += (f'<i class="sw" style="background:{ROAD}"></i><span>{html.escape(t["legend_road"])}</span><span></span>'
            f'<i class="sw" style="background:{COP}"></i><span>{html.escape(t["legend_cop"])}</span><span></span>'
            f'<i class="sw" style="background:{OPEN}"></i><span>{html.escape(t["legend_open"])}</span><span></span>')
    cops = "<br>".join(f'{html.escape(t["cop_short"].format(n=k))}: {d["sqm"]} {html.escape(t["sqm"])}' for k, d in enumerate(G["cops"].values(), 1))
    key = "".join(f'<div><i>{n}</i><span>{html.escape(lab)}</span></div>' for n, lab in AM.items(lang))
    how = "".join(f"<li>{html.escape(x)}</li>" for x in t["how"])
    page1 = f"""<section class="page"><div class="wrap">
  <div class="map"><div class="box">{svg(AREAS, t)}</div><p class="note">{html.escape(t['map_note'])} {html.escape(t['layout_note'])}</p></div>
  <aside class="side">
    <div><div class="brand">{html.escape(t['brand'])}</div><h1>{html.escape(t['sm_title'])}</h1><p class="sub">{f(t['sm_sub'])}</p></div>
    <div><h3>{html.escape(t['legend_title'])}</h3><div class="leg">{leg}</div></div>
    <div><h3>{html.escape(AM.LABELS[lang]['title'])}</h3><div class="key">{key}</div></div>
    <div class="how"><h3>{html.escape(t['how_title'])}</h3><ol>{how}</ol></div>
    <div class="contact">{B.contact_box(t, "100%", "currentColor", "currentColor", "10pt")}</div>
    <p class="disc">{html.escape(t['disc_short'])}</p>
  </aside></div></section>"""
    rows = []
    for n in range(1, 173):
        a = AREAS[n]; yd = a * B.CONV; sbu = a / (1 - B.LOAD) * B.CONV
        c = BANDS[band(yd)][3]
        rows.append(f'<tr><td class="pn"><span class="chip" style="background:{c}"></span>{n}</td><td>{a:.2f}</td><td>{yd:.1f}</td><td>{sbu:.1f}</td><td>{sbu * B.SELL / 1e5:.2f}</td></tr>')
    head = "<tr>" + "".join(f"<th>{html.escape(h)}</th>" for h in t["dir_head"]) + "</tr>"
    per = 43
    cols = "".join(f'<table>{head}{"".join(rows[i:i + per])}</table>' for i in range(0, 172, per))
    dleg = "".join(f'<span><i style="background:{c}"></i>{lab} {html.escape(t["size_unit"])}</span>' for _, _, lab, c in BANDS)
    page2 = f"""<section class="page"><div class="dir">
  <div class="top"><h2>{html.escape(t['dir_title'])}</h2><span class="brand">{html.escape(t['brand'])} · {html.escape(t['place'])}</span></div>
  <div class="cols">{cols}</div>
  <div class="dleg">{dleg}</div>
  <p class="dnote">{f(t['dir_note'])}</p>
</div><p class="fine">{html.escape(' '.join(t['fine']))}</p></section>"""
    return f"""<!doctype html><html lang="{t['lang']}"><head><meta charset="utf-8"><title>{html.escape(t['brand'])}: {html.escape(t['sm_title'])}</title>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;800&family=Hind:wght@400;600;700&family=Hind+Vadodara:wght@400;600;700&display=swap" rel="stylesheet">
<style>{css}</style></head><body>{page1}{page2}</body></html>"""

def main(langs):
    os.makedirs(B.OUT, exist_ok=True)
    with sync_playwright() as p:
        exe = os.environ.get("CHROMIUM_PATH", "/opt/pw-browsers/chromium")
        b = p.chromium.launch(executable_path=exe) if os.path.exists(exe) else p.chromium.launch()
        for lang in langs:
            hp = os.path.join(B.OUT, f"Aashray_Homes_Site_Map_{B.NAMES[lang]}.html")
            open(hp, "w", encoding="utf-8").write(build(lang))
            pg = b.new_page(); pg.goto("file://" + hp, wait_until="networkidle"); pg.evaluate("document.fonts.ready")
            DC.stamp(pg, "SM", lang, "bottom:auto;top:2.5mm")
            pg.pdf(path=hp[:-5] + ".pdf", width="420mm", height="297mm", print_background=True, prefer_css_page_size=True)
            print("wrote", hp[:-5] + ".pdf")
        b.close()

if __name__ == "__main__":
    main(sys.argv[1:] or ["en", "hi", "gu"])
