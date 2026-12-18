"""Printable plot list: every plot number with its size in sq yd SBU, one A4 page, EN/HI/GU.

Large, easy-to-read type for customers and the sales team. Sizes come from the same Option 5
areas as everything else (identical to Ashish's area table r1). Doc no. AH-PL-001.
Usage: python scripts/build_plot_list.py [en|hi|gu ...]  -> output/brochure/Aashray_Homes_Plot_List_<Lang>.pdf
"""
import html, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import build_brochure as B
import doc_control as DC
from sitemap import BANDS, band
from playwright.sync_api import sync_playwright

T = {
 "en": {"title": "Plot list: plot number and size", "sub": "172 residential plots · sizes in sq yd SBU (super built-up)",
        "head": ["Plot no.", "Size (sq yd SBU)"], "key": "Colour key (sq yd SBU)", "plots": "plots",
        "note": "Rate: Rs {sell} per sq yd SBU. Price of a plot = size x rate. Sizes are as per the architect's area table and may change slightly on final measurement.",
        "disc": "* This project is conceptualised and should not be treated as a live or ready project. Layout, sizes and prices are indicative and may change."},
 "hi": {"title": "प्लॉट सूची: प्लॉट नंबर और साइज़", "sub": "172 रिहायशी प्लॉट · साइज़ वर्ग गज SBU (सुपर बिल्ट-अप) में",
        "head": ["प्लॉट नं.", "साइज़ (वर्ग गज SBU)"], "key": "रंग कुंजी (वर्ग गज SBU)", "plots": "प्लॉट",
        "note": "रेट: ₹{sell} प्रति वर्ग गज SBU। प्लॉट की कीमत = साइज़ x रेट। साइज़ आर्किटेक्ट की एरिया टेबल के अनुसार हैं और अंतिम माप पर थोड़े बदल सकते हैं।",
        "disc": "* यह प्रोजेक्ट एक परिकल्पना है और इसे चालू या तैयार प्रोजेक्ट न माना जाए। लेआउट, साइज़ और कीमतें सांकेतिक हैं और बदल सकती हैं।"},
 "gu": {"title": "પ્લોટ યાદી: પ્લોટ નંબર અને સાઇઝ", "sub": "172 રહેણાંક પ્લોટ · સાઇઝ ચો. વાર SBU (સુપર બિલ્ટ-અપ) માં",
        "head": ["પ્લોટ નં.", "સાઇઝ (ચો. વાર SBU)"], "key": "રંગ કી (ચો. વાર SBU)", "plots": "પ્લોટ",
        "note": "રેટ: ₹{sell} પ્રતિ ચો. વાર SBU. પ્લોટની કિંમત = સાઇઝ x રેટ. સાઇઝ આર્કિટેક્ટના એરિયા ટેબલ મુજબ છે અને અંતિમ માપણીમાં થોડી બદલાઈ શકે છે.",
        "disc": "* આ પ્રોજેક્ટ એક પરિકલ્પના છે અને તેને ચાલુ કે તૈયાર પ્રોજેક્ટ ન ગણવો. લેઆઉટ, સાઇઝ અને કિંમતો સૂચક છે અને બદલાઈ શકે છે."},
}
FONT = {"en": "'Poppins'", "hi": "'Hind'", "gu": "'Hind Vadodara'"}

CSS = """
@page { size: A4; margin: 0 }
* { box-sizing: border-box; margin: 0; padding: 0 }
body { font-family: FONT, sans-serif; color: #1C2B2A; -webkit-print-color-adjust: exact; print-color-adjust: exact }
section { width: 210mm; height: 297mm; padding: 9mm 10mm 8mm; display: flex; flex-direction: column; background: #FFFDF8 }
.top { background: #0E4D4A; color: #fff; border-radius: 3mm; padding: 4mm 6mm; display: flex; justify-content: space-between; align-items: center }
.brand { color: #F6B940; font-weight: 800; font-size: 20pt; line-height: 1 }
.place { color: #D7E7E4; font-size: 8pt; letter-spacing: .12em; margin-top: 1mm }
.ttl { text-align: right } .ttl b { display: block; font-size: 13pt } .ttl span { font-size: 8.5pt; color: #D7E7E4 }
.cols { display: grid; grid-template-columns: repeat(4, 1fr); gap: 3mm; margin-top: 4mm; flex: 1 }
table { width: 100%; border-collapse: collapse; font-size: 10pt }
th { background: #0E4D4A; color: #fff; font-size: 7.6pt; font-weight: 600; padding: 1.4mm 1.5mm; text-align: center; line-height: 1.2 }
td { padding: .38mm 1.5mm; border-bottom: .2mm solid #EAE3D3; text-align: center; line-height: 1.2 }
td.n { font-weight: 700; width: 42% }
td.s { font-weight: 600 }
tr:nth-child(even) td { background: #F7F2E7 }
td.n i { display: inline-block; width: 2.6mm; height: 2.6mm; border-radius: .6mm; margin-right: 1.4mm; vertical-align: -.2mm; border: .2mm solid rgba(0,0,0,.15) }
.key { display: flex; flex-wrap: wrap; gap: 1.5mm 5mm; font-size: 8pt; margin-top: 3mm; align-items: center }
.key b { color: #0E4D4A; margin-right: 1mm } .key i { display: inline-block; width: 4mm; height: 3mm; border-radius: .6mm; margin-right: 1.2mm; vertical-align: -.3mm }
.note { font-size: 7.6pt; color: #44504F; margin-top: 2mm; line-height: 1.4 }
.disc { font-size: 6.6pt; color: #6B7473; margin-top: 1mm; line-height: 1.35 }
"""

def page(lang):
    t = T[lang]; s = B.S[lang]
    sz = B.SBU_YD
    rows = [f'<tr><td class="n"><i style="background:{BANDS[band(y)][3]}"></i>{n}</td><td class="s">{y:.1f}</td></tr>'
            for n, y in enumerate(sz, 1)]
    head = f'<tr><th>{html.escape(t["head"][0])}</th><th>{html.escape(t["head"][1])}</th></tr>'
    per = 43
    cols = "".join(f"<table>{head}{''.join(rows[i:i + per])}</table>" for i in range(0, len(rows), per))
    key = f'<b>{html.escape(t["key"])}:</b>' + "".join(
        f'<span><i style="background:{c}"></i>{lab} ({sum(1 for y in sz if band(y) == k)} {html.escape(t["plots"])})</span>'
        for k, (_, _, lab, c) in enumerate(BANDS))
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;800&family=Hind:wght@400;600;700&family=Hind+Vadodara:wght@400;600;700&display=swap" rel="stylesheet">
<style>{CSS.replace('FONT', FONT[lang])}</style></head><body><section>
<div class="top"><div><div class="brand">{html.escape(s['brand'])}</div><div class="place">{html.escape(s['place'])}</div></div>
<div class="ttl"><b>{html.escape(t['title'])}</b><span>{html.escape(t['sub'])}</span></div></div>
<div class="cols">{cols}</div>
<div class="key">{key}</div>
<p class="note">{html.escape(t['note'].format(sell=B.inr(B.SELL)))}</p>
<p class="disc">{html.escape(t['disc'])}</p>
</section></body></html>"""

def main(langs):
    with sync_playwright() as p:
        exe = os.environ.get("CHROMIUM_PATH", "/opt/pw-browsers/chromium")
        b = p.chromium.launch(executable_path=exe) if os.path.exists(exe) else p.chromium.launch()
        for lang in langs:
            hp = os.path.join(B.OUT, f"Aashray_Homes_Plot_List_{B.NAMES[lang]}.html")
            open(hp, "w", encoding="utf-8").write(page(lang))
            pg = b.new_page(); pg.goto("file://" + hp, wait_until="networkidle"); pg.evaluate("document.fonts.ready")
            DC.stamp(pg, "PL", lang, "bottom:2.5mm;right:10mm")
            pg.pdf(path=hp[:-5] + ".pdf", format="A4", print_background=True, prefer_css_page_size=True)
            os.remove(hp); print("wrote", hp[:-5] + ".pdf")
        b.close()

if __name__ == "__main__":
    main(sys.argv[1:] or ["en", "hi", "gu"])
