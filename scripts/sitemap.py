"""Draw the customer site map (SVG) from assets/brochure/site_geometry.json.

Plots are coloured by plot-area band, numbered, with roads, common plots and the entry gate.
Used by build_brochure.py and build_sitemap.py.
"""
import html, json, os
import amenities as AM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = json.load(open(os.path.join(ROOT, "assets/brochure/site_geometry.json")))

# plot-area bands in sq yd (net plot area), light to dark
# plot-size bands in sq yd SBU (super built-up), the bands Ashish uses in his area table, light to dark
BANDS = [(0, 140, "Up to 140", "#FFF1D0"), (140, 150, "141 – 150", "#FBDDA0"), (150, 160, "151 – 160", "#F6C16E"),
         (160, 170, "161 – 170", "#EEA157"), (170, 180, "171 – 180", "#E58A4C"), (180, 9999, "Above 180", "#C9642E")]
SBU_FACTOR = 0.61   # plot area / SBU area

def sbu(sqm, conv=1.196):
    """Plot size in sq yd SBU from net plot area in sq m (matches Ashish's r1 table exactly)."""
    return sqm / SBU_FACTOR * conv
ROAD, COP, OPEN, INK = "#C7CCD1", "#B9E0AE", "#E2EEDB", "#1C2B2A"
GATE_XY = (641, 790)   # bottom road opening, next to plot 129 (to be confirmed)

def band(sbu_yd):
    for i, (lo, hi, lab, col) in enumerate(BANDS):
        if lo < sbu_yd <= hi or (i == 0 and sbu_yd <= hi): return i
    return len(BANDS) - 1

def _pts(p): return " ".join(f"{x},{y}" for x, y in p)

def svg(areas_sqm, t, conv=1.196, highlight=None, show_labels=True, crop=(188, 45, 945, 800), show_areas=True, amenities=True):
    """areas_sqm: {plot_no: sqm}. t: strings with road, cop_label, gate keys."""
    x0, y0, w, h = crop
    o = [f'<svg viewBox="{x0} {y0} {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" '
         f'aria-label="{html.escape(t["map_aria"])}" style="display:block">']
    ctx_under, ctx_over = AM.context_svg(t.get("lang", "en"), road=ROAD, blacktop="#5A6066")
    if show_labels: o.append(ctx_under)
    o.append(f'<polygon points="{_pts(G["site"])}" fill="{ROAD}" stroke="{ROAD}" stroke-width="3" stroke-linejoin="round"/>')
    if show_labels: o.append(ctx_over)
    for p in G["other"]:
        o.append(f'<polygon points="{_pts(p)}" fill="{OPEN}"/>')
    for name, d in G["cops"].items():
        o.append(f'<polygon points="{_pts(d["poly"])}" fill="{COP}" stroke="{COP}" stroke-width="2.5" stroke-linejoin="round"/>')
    for n, d in G["plots"].items():
        col = BANDS[band(sbu(areas_sqm[int(n)], conv))][3]
        stroke = ' stroke="#B5452F" stroke-width="2.5"' if highlight and int(n) in highlight else ""
        o.append(f'<polygon points="{_pts(d["poly"])}" fill="{col}"{stroke}/>')
    for n, d in G["plots"].items():
        cx, cy = d["c"]
        if show_areas:
            o.append(f'<text x="{cx}" y="{cy + 0.6}" font-size="8.6" font-weight="700" text-anchor="middle" fill="{INK}">{n}</text>'
                     f'<text x="{cx}" y="{cy + 7.6}" font-size="5.6" font-weight="600" text-anchor="middle" fill="#6A4A2A">{sbu(areas_sqm[int(n)], conv):.1f}</text>')
        else:
            o.append(f'<text x="{cx}" y="{cy + 3.4}" font-size="9.5" font-weight="600" text-anchor="middle" fill="{INK}">{n}</text>')
    if show_labels:
        for k, (name, d) in enumerate(G["cops"].items(), 1):
            cx, cy = d["c"]
            o.append(f'<text x="{cx}" y="{cy - 2}" font-size="10" font-weight="700" text-anchor="middle" fill="#245A2B">{html.escape(t["cop_short"].format(n=k))}</text>'
                     f'<text x="{cx}" y="{cy + 10}" font-size="8.5" text-anchor="middle" fill="#245A2B">{d["sqm"]} {html.escape(t["sqm"])}</text>')
        for (x, y, a) in [(430, 536, 27.5), (790, 556, -22.5), (468, 410, 81)]:
            o.append(f'<text x="{x}" y="{y}" transform="rotate({a} {x} {y})" font-size="8.5" font-weight="700" letter-spacing="1.5" '
                     f'text-anchor="middle" fill="#FFFFFF">{html.escape(t["road"])}</text>')
        gx, gy = GATE_XY
        o.append(f'<g transform="translate({gx} {gy})">'
                 f'<rect x="-21" y="-4" width="6" height="22" fill="#0E4D4A"/><rect x="15" y="-4" width="6" height="22" fill="#0E4D4A"/>'
                 f'<path d="M-18 0 Q0 -16 18 0" fill="none" stroke="#0E4D4A" stroke-width="4"/>'
                 f'<circle cx="-18" cy="-7" r="3" fill="#F6B940"/><circle cx="18" cy="-7" r="3" fill="#F6B940"/>'
                 f'<rect x="-36" y="21" width="72" height="16" rx="3" fill="#0E4D4A"/>'
                 f'<text x="0" y="32.5" font-size="9" font-weight="700" text-anchor="middle" fill="#FFFFFF">{html.escape(t["gate"])}</text></g>')
    if amenities:
        o.append(AM.markers_svg(7, skip=("gate",) if show_labels else (), flat=True))
    o.append("</svg>")
    return "".join(o)
