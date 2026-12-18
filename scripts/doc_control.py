"""Document numbers and revisions for every Aashray Homes document (Ashish's standing rule:
every document carries a document number and a revision number, and the revision goes up on each change).

Bump REV (and add a HISTORY line) for a document whenever its content changes.
stamp(page, key, lang) writes the number on every <section> page before the PDF is printed.
"""
DOCS = {
    # key: (doc no, title)
    "BR": ("AH-BR-001", "Affordable housing brochure (4 pages, A4)"),
    "PB": ("AH-PB-001", "Premium brochure (A4 landscape)"),
    "MB": ("AH-MB-001", "4-fold marketing brochure"),
    "MP": ("AH-MP-001", "Master plan (A3)"),
    "SM": ("AH-SM-001", "Site map and plot directory (A3)"),
    "PS": ("AH-PS-001", "Plot schedule: plot numbers, sizes and prices (Excel)"),
    "PL": ("AH-PL-001", "Printable plot list: plot number and size in sq yd SBU (A4)"),
}
REV = {"BR": 3, "PB": 3, "MB": 3, "MP": 3, "SM": 3, "PS": 2, "PL": 1}
DATE = {"BR": "18-12-2026", "PB": "18-12-2026", "MB": "18-12-2026", "MP": "18-12-2026", "SM": "18-12-2026", "PS": "18-12-2026", "PL": "18-12-2026"}
HISTORY = [
    ("18-12-2026", "all", "Rev 01: first numbered issue. Master plan rebuilt from the Option 5 plot numbers and areas, "
                          "amenities added in every open space, plot areas printed on the maps."),
    ("18-12-2026", "all", "Rev 02: layout re1. Road towards Phase 3A and the black-top road along the nala "
                          "added to the master plan, site map and 3D views. Plots unchanged."),
    ("18-12-2026", "PS", "Rev 01: first issue of the plot schedule Excel, from area table r1 (same 172 plots and sizes)."),
    ("18-12-2026", "PS", "Rev 02: per Ashish, plot sizes shown only in sq yd SBU (super built-up) from his r1 table; net areas removed."),
    ("18-12-2026", "BR PB MB MP SM", "Rev 03: per Ashish, plot sizes on all maps, legends and size tables shown in sq yd SBU "
                                    "(super built-up) instead of net plot area."),
    ("18-12-2026", "PL", "Rev 01: first issue of the printable plot list (plot no. + size in sq yd SBU)."),
]
WORDS = {"en": ("Doc No.", "Rev"), "hi": ("दस्तावेज़ सं.", "संशोधन"), "gu": ("દસ્તાવેજ નં.", "સુધારો")}

def text(key, lang="en"):
    no, _ = DOCS[key]
    d, r = WORDS[lang]
    return f"{d} {no} · {r} {REV[key]:02d} · {DATE[key]}"

_JS = """([txt, css]) => {
  for (const s of document.querySelectorAll('section')) {
    if (getComputedStyle(s).position === 'static') s.style.position = 'relative';
    const d = document.createElement('div'); d.className = 'docno'; d.textContent = txt; d.style.cssText = css; s.appendChild(d);
  }
}"""
CSS = ("position:absolute;right:3mm;bottom:1.6mm;z-index:99;font-size:5.6pt;line-height:1;letter-spacing:.02em;"
       "padding:.6mm 1.4mm;border-radius:.8mm;background:rgba(255,255,255,.78);color:#3B4A48;font-weight:600;white-space:nowrap")

def stamp(page, key, lang="en", css=""):
    page.evaluate(_JS, [text(key, lang), CSS + ";" + css])
