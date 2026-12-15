"""Booking Form cum Expression of Interest (EOI) for Aashray Homes, printable A4.

Usage: python scripts/build_eoi.py [en ...]   (default: en)
Writes output/booking_form/Aashray_Homes_Booking_Form_EOI_<Lang>.pdf (and the HTML).
Page 1: applicant, plot (tentative), rate and payment details. Page 2: terms and
conditions with the 90-day EOI validity, refund promise and artistic-presentation
disclaimer, plus signatures. Page 3: office use and a tear-off receipt.
Copy lives in eoi_strings.py so Hindi and Gujarati can be added as more keys.
Needs Playwright + Chromium; fonts come from Google Fonts (Noto as fallback).
"""
import html, os, sys
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(__file__))
from eoi_strings import E

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "booking_form")
NAMES = {"en": "English", "hi": "Hindi", "gu": "Gujarati"}
FONTS = {"en": "'Poppins'", "hi": "'Hind', 'Noto Sans Devanagari'", "gu": "'Hind Vadodara', 'Noto Sans Gujarati'"}

CSS = """
@page { size: A4; margin: 0 }
* { box-sizing: border-box }
html, body { margin: 0; padding: 0 }
body { font-family: FONT, 'Noto Sans', sans-serif; color: #1C2B2A; font-size: 9pt;
       -webkit-print-color-adjust: exact; print-color-adjust: exact }
.page { width: 210mm; height: 297mm; position: relative; overflow: hidden; page-break-after: always;
        background: #FFF; padding: 8mm 11mm 10mm }
.page:last-child { page-break-after: auto }
.hd { display: flex; align-items: stretch; gap: 4mm; background: #0E4D4A; color: #FFF; border-radius: 2.5mm;
      padding: 3.2mm 5mm; margin-bottom: 3mm }
.hd .logo { flex: none; width: 15mm; height: 15mm; border-radius: 50%; background: #F6B940; color: #0E4D4A;
            display: flex; align-items: center; justify-content: center }
.hd .t { flex: 1 }
.hd .brand { font-size: 16pt; font-weight: 800; line-height: 1.1 }
.hd .place { font-size: 8.5pt; color: #D7E7E4; margin-top: .6mm }
.hd h1 { margin: 1.4mm 0 0; font-size: 10.5pt; color: #F6B940; font-weight: 700; letter-spacing: .02em }
.hd .meta { flex: none; width: 52mm; font-size: 8.5pt; display: flex; flex-direction: column; justify-content: center; gap: 2mm }
.hd .meta .fl span:first-child { color: #FFF } .hd .meta .fl span:last-child { border-bottom-color: rgba(255,255,255,.7); color: #FFF }
.promoter { display: flex; justify-content: space-between; font-size: 8.3pt; color: #44504F; margin: 0 0 2.5mm;
            padding: 0 1mm }
.promoter b { color: #0E4D4A }
.sec { border: .3mm solid #CBD5D3; border-radius: 2mm; margin-bottom: 1.8mm; overflow: hidden }
.sec > .st { background: #E6F0EE; color: #0E4D4A; font-weight: 700; font-size: 9.3pt; padding: 1.4mm 3mm;
             display: flex; justify-content: space-between }
.sec > .st small { font-weight: 400; color: #5A6665; font-size: 7.8pt }
.sec > .bd { padding: 1mm 3mm 2.4mm }
.row { display: flex; gap: 4mm }
.row > * { flex: 1 }
.fl { display: flex; align-items: flex-end; gap: 1.6mm; margin-top: 1.9mm; min-width: 0 }
.fl > span:first-child { white-space: nowrap; color: #33403F }
.fl > span:last-child { flex: 1; border-bottom: .25mm solid #7A8382; height: 4.6mm; min-width: 6mm;
                         font-weight: 600; color: #0E4D4A; padding-left: 1mm }
.boxes { display: inline-flex; gap: .6mm; vertical-align: bottom }
.boxes i { display: inline-block; width: 4.2mm; height: 5mm; border: .25mm solid #7A8382; border-radius: .4mm }
.photo { flex: none !important; width: 28mm; height: 32mm; border: .3mm dashed #7A8382; border-radius: 1.5mm;
         display: flex; align-items: center; justify-content: center; text-align: center; font-size: 7.5pt;
         color: #7A8382; margin-top: 2mm; line-height: 1.4 }
.cb { display: inline-flex; align-items: center; gap: 1.4mm; margin-right: 4mm; white-space: nowrap }
.cb i { display: inline-block; width: 3.6mm; height: 3.6mm; border: .3mm solid #0E4D4A; border-radius: .5mm }
.opt { margin-top: 2.4mm; line-height: 1.5 }
.note { margin-top: 2.2mm; background: #FDEBC7; color: #5A2A1E; border-radius: 1.5mm; padding: 1.8mm 3mm;
        font-size: 8.3pt; line-height: 1.45 }
.note b { color: #B5452F }
.sig { display: flex; gap: 6mm; margin-top: 1mm }
.sig > div { flex: 1; text-align: center; font-size: 8pt; color: #44504F }
.sig .ln { height: 10mm; border-bottom: .3mm solid #33403F; margin-bottom: 1.2mm }
.foot { position: absolute; left: 11mm; right: 11mm; bottom: 5mm; font-size: 7pt; color: #7A8382;
        display: flex; justify-content: space-between; border-top: .2mm solid #E3DCCD; padding-top: 1.4mm }
.draft .dn { color: #0E4D4A; margin-right: 4mm; letter-spacing: .02em }
.foot .dn { color: #0E4D4A }
.draft { position: absolute; top: 3mm; right: 11mm; font-size: 7pt; color: #B5452F; font-weight: 700; letter-spacing: .1em }
/* T&C */
h2 { font-size: 12.5pt; color: #0E4D4A; margin: 0 0 2mm }
ol.tc { margin: 0; padding-left: 5.5mm; font-size: 8pt; line-height: 1.45; color: #1C2B2A }
ol.tc li { margin-bottom: 1.1mm; padding-left: 1mm }
ol.tc li b { color: #0E4D4A }
ol.tc li.key { background: #FFF6E2; border-left: 1mm solid #F6B940; margin-left: -1mm; padding: 1.4mm 2mm 1.4mm 2mm;
               border-radius: 0 1.5mm 1.5mm 0 }
.disc { border: .4mm solid #B5452F; border-radius: 2mm; padding: 2mm 3.4mm; margin: 2mm 0;
        font-size: 8pt; line-height: 1.45; color: #5A2A1E; background: #FCF3F0 }
.disc b { color: #B5452F } .disc .dt { display: block; font-weight: 700; color: #B5452F; font-size: 9pt; margin-bottom: .8mm }
.decl { font-size: 8.5pt; line-height: 1.5; margin-top: 2mm; color: #1C2B2A }
/* office / receipt */
.cut { margin: 5mm 0 4mm; border-top: .35mm dashed #7A8382; position: relative; text-align: center }
.cut span { position: relative; top: -2.3mm; background: #FFF; padding: 0 3mm; font-size: 7.5pt; color: #7A8382 }
.rc { border: .4mm solid #0E4D4A; border-radius: 2.5mm; overflow: hidden }
.rc .rh { background: #0E4D4A; color: #FFF; padding: 2.4mm 4mm; display: flex; justify-content: space-between; align-items: center }
.rc .rh b { font-size: 12pt } .rc .rh span { color: #F6B940; font-weight: 700; font-size: 10pt }
.rc .bd { padding: 1mm 4mm 3mm; font-size: 9pt }
table.chk { width: 100%; border-collapse: collapse; margin-top: 2mm; font-size: 8.5pt }
table.chk td { border: .25mm solid #CBD5D3; padding: 1.6mm 2.4mm; height: 7mm }
table.chk td:nth-child(2), table.chk td:nth-child(3) { width: 20mm; text-align: center }
table.chk tr:first-child td { background: #E6F0EE; font-weight: 700; color: #0E4D4A; height: auto }
"""

HOUSE = ('<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"'
         ' stroke-linecap="round" stroke-linejoin="round"><path d="M3 11 12 4l9 7"/><path d="M5 10v10h14V10"/>'
         '<path d="M10 20v-6h4v6"/></svg>')

e = html.escape

def fl(label, w=None, val=""):
    st = f' style="flex:0 0 {w}"' if w else ""
    return f'<div class="fl"{st}><span>{e(label)}</span><span>{e(val)}</span></div>'

def row(*cells): return '<div class="row">' + "".join(cells) + "</div>"
def cb(label): return f'<span class="cb"><i></i>{e(label)}</span>'
def sec(title, body, note=""):
    n = f"<small>{e(note)}</small>" if note else ""
    return f'<div class="sec"><div class="st"><span>{e(title)}</span>{n}</div><div class="bd">{body}</div></div>'

def header(t, sub=None):
    return f"""<div class="hd"><div class="logo">{HOUSE}</div><div class="t">
<div class="brand">{e(t['brand'])}</div><div class="place">{e(t['place'])}</div>
<h1>{e(sub or t['title'])}</h1></div>
<div class="meta">{fl(t['form_no'])}{fl(t['date'])}</div></div>"""

def foot(t, n): return (f'<div class="draft"><span class="dn">{e(t["doc"])}</span>{e(t["draft"])}</div>'
                        f'<div class="foot"><span>{e(t["brand"])} · {e(t["company"])}</span>'
                        f'<b class="dn">{e(t["doc"])}</b><span>{e(t["page"])} {n} / 3</span></div>')

def page_html(lang):
    t = E[lang]
    a = t["f"]
    # ---- page 1 ----
    applicant = '<div class="row"><div>' + \
        fl(a["name"]) + row(fl(a["rel"]), fl(a["dob"], "52mm")) + \
        row(fl(a["occ"]), fl(a["pan"], "62mm")) + fl(a["aadhaar"]) + \
        '</div><div class="photo">' + t["photo"] + '</div></div>' + \
        fl(a["addr"]) + fl("") + row(fl(a["city"]), fl(a["state"], "45mm"), fl(a["pin"], "38mm")) + \
        row(fl(a["mob"]), fl(a["alt"]), fl(a["email"], "70mm"))
    co = row(fl(a["co_name"]), fl(a["co_rel"], "60mm")) + row(fl(a["pan"]), fl(a["mob"]), fl(a["aadhaar"]))
    plot = row(fl(t["p"]["plot"]), fl(t["p"]["alt"]), fl(t["p"]["area"], "62mm")) + \
        row(fl(t["p"]["rate"]), fl(t["p"]["total"])) + \
        row(f'<div class="opt" style="flex:1.3"><b>{e(t["p"]["dev"])}</b></div>', fl(t["p"]["devamt"])) + \
        '<div class="opt"><b>' + e(t["p"]["plan"]) + "</b>&nbsp; " + "".join(cb(x) for x in t["p"]["plans"]) + \
        "&nbsp;&nbsp;<b>" + e(t["p"]["loan"]) + "</b>&nbsp; " + "".join(cb(x) for x in t["p"]["loans"]) + "</div>" + \
        f'<div class="note">{t["p"]["note"]}</div>'
    pay = row(fl(t["m"]["amt"], "60mm"), fl(t["m"]["words"])) + \
        '<div class="opt"><b>' + e(t["m"]["mode"]) + "</b>&nbsp; " + "".join(cb(x) for x in t["m"]["modes"]) + "</div>" + \
        row(fl(t["m"]["no"]), fl(t["m"]["dt"], "42mm"), fl(t["m"]["bank"])) + \
        f'<div class="note">{t["m"]["note"]}</div>'
    sp = row(fl(t["s"]["name"]), fl(t["s"]["mob"], "70mm")) + \
        '<div class="opt">' + e(t["s"]["src"]) + "&nbsp; " + "".join(cb(x) for x in t["s"]["srcs"]) + "</div>"
    p1 = f"""<section class="page">{header(t)}
<div class="promoter"><span>{e(t['promoter'])}: <b>{e(t['company'])}</b></span><span>{e(t['project'])}: <b>{e(t['brand'])}, {e(t['place_short'])}</b></span></div>
{sec(t['sec1'], applicant)}{sec(t['sec2'], co, t['optional'])}{sec(t['sec3'], plot)}{sec(t['sec4'], pay)}{sec(t['sec5'], sp)}
{foot(t, 1)}</section>"""
    # ---- page 2 ----
    tcs = "".join(f'<li class="{"key" if k else ""}">{x}</li>' for k, x in t["tc"])
    p2 = f"""<section class="page">{header(t, t['tc_title'])}
<h2>{e(t['tc_head'])}</h2><ol class="tc">{tcs}</ol>
<div class="disc"><span class="dt">{e(t['disc_title'])}</span>{t['disc']}</div>
<div class="decl">{t['decl']}</div>
<div class="sig"><div><div class="ln"></div>{e(t['sig1'])}</div><div><div class="ln"></div>{e(t['sig2'])}</div>
<div><div class="ln"></div>{e(t['sig3'])}</div></div>
<div class="row" style="margin-top:-1mm">{fl(t['place_lbl'])}{fl(t['date'])}</div>
{foot(t, 2)}</section>"""
    # ---- page 3 ----
    o = t["o"]
    chk = "<tr>" + "".join(f"<td>{e(x)}</td>" for x in o["chk_head"]) + "</tr>" + \
          "".join(f"<tr><td>{e(x)}</td><td></td><td></td></tr>" for x in o["chk"])
    office = row(fl(o["recv_by"]), fl(o["recv_on"], "55mm")) + \
        f'<table class="chk">{chk}</table>' + \
        row(fl(o["realised"]), fl(o["realised_on"], "55mm")) + \
        '<div class="opt"><b>' + e(o["status"]) + "</b>&nbsp; " + "".join(cb(x) for x in o["statuses"]) + "</div>" + \
        row(fl(o["remarks"])) + \
        f'<div class="sig"><div><div class="ln"></div>{e(o["sig_sales"])}</div><div><div class="ln"></div>{e(t["sig3"])}</div></div>'
    r = t["r"]
    receipt = f"""<div class="rc"><div class="rh"><b>{e(r['title'])}</b><span>{e(t['brand'])}</span></div><div class="bd">
{row(fl(t['form_no']), fl(t['date'], '55mm'))}
{fl(r['from'])}
{row(fl(r['sum'], '70mm'), fl(r['words']))}
{row(fl(r['by']), fl(t['m']['dt'], '45mm'), fl(t['m']['bank']))}
{row(fl(t['p']['plot']), fl(t['p']['rate']))}
<div class="note">{r['note']}</div>
<div class="sig"><div style="flex:2"></div><div><div class="ln"></div>{e(t['sig3'])}</div></div>
</div></div>"""
    p3 = f"""<section class="page">{header(t, o['title'])}
{sec(o['sec'], office)}
<div class="cut"><span>✂ {e(r['cut'])}</span></div>
{receipt}
{foot(t, 3)}</section>"""
    css = CSS.replace("FONT", FONTS[lang])
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{e(t['brand'])} {e(t['title'])}</title>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;800&family=Hind:wght@400;600;700&family=Hind+Vadodara:wght@400;600;700&display=swap" rel="stylesheet">
<style>{css}</style></head><body>{p1}{p2}{p3}</body></html>"""

def main(langs):
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        exe = os.environ.get("CHROMIUM_PATH", "/opt/pw-browsers/chromium")
        b = p.chromium.launch(executable_path=exe) if os.path.exists(exe) else p.chromium.launch()
        for lang in langs:
            hp = os.path.join(OUT, f"Aashray_Homes_Booking_Form_EOI_{NAMES[lang]}.html")
            with open(hp, "w", encoding="utf-8") as fh: fh.write(page_html(lang))
            pg = b.new_page()
            pg.goto("file://" + hp, wait_until="networkidle")
            pg.evaluate("document.fonts.ready")
            pdf = hp[:-5] + ".pdf"
            pg.pdf(path=pdf, format="A4", print_background=True, prefer_css_page_size=True)
            print("wrote", pdf)
        b.close()

if __name__ == "__main__":
    main(sys.argv[1:] or ["en"])
