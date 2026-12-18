"""Amenities placed in the common plots and the leftover open pieces of the Option 5 layout.

Shared by the illustrated master plan (build_masterplan.py), the flat site map (sitemap.py) and the
3D render (build_3d.py), so every drawing numbers the amenities the same way.
All positions are in site_geometry.json map units (about 3.56 units = 1 m).
Uses are proposed and indicative; final use of each common plot is decided with residents.
"""
import html

# n: number shown on the maps. at: where the numbered marker sits. where: the space it uses.
AMEN = [
    {"n": 1, "key": "gate", "where": "gate", "at": [(672, 806)]},
    {"n": 2, "key": "garden", "where": "COP 1", "at": [(352, 462)], "flat": [(385, 441)]},
    {"n": 3, "key": "yoga", "where": "COP 2", "at": [(915, 395)], "flat": [(938, 392)]},
    {"n": 4, "key": "gym", "where": "open 0", "at": [(1003, 486)]},
    {"n": 5, "key": "play", "where": "COP 3", "at": [(1060, 548)], "flat": [(1034, 529)]},
    {"n": 6, "key": "track", "where": "open 1", "at": [(1014, 560)], "flat": [(1031, 603)]},
    {"n": 7, "key": "ground", "where": "COP 4", "at": [(598, 668)]},
    {"n": 8, "key": "temple", "where": "COP 4", "at": [(548, 768)]},
    {"n": 9, "key": "sitout", "where": "open 2", "at": [(484, 540)]},
    {"n": 10, "key": "corner", "where": "open 3, open 4", "at": [(359, 552), (481, 612)]},
    {"n": 11, "key": "lights", "where": "roads", "at": []},
]

LABELS = {
 "en": {"gate": "Grand entry gate and security cabin", "garden": "Garden with gazebo and fountain", "yoga": "Green park with yoga lawn",
        "gym": "Open-air gym", "play": "Kids' play area", "track": "Walking track with flower beds",
        "ground": "Multipurpose ground for festivals and functions", "temple": "Temple", "sitout": "Senior citizens' sit-out",
        "corner": "Landscaped corners with benches", "lights": "Street lights on every road",
        "title": "Amenities", "short": {"garden": "Garden", "yoga": "Yoga lawn", "gym": "Open gym", "play": "Kids' play",
        "ground": "Multipurpose ground", "temple": "Temple"}},
 "hi": {"gate": "भव्य एंट्री गेट और सिक्योरिटी केबिन", "garden": "गज़ेबो और फव्वारे वाला बगीचा", "yoga": "योग लॉन वाला ग्रीन पार्क",
        "gym": "ओपन एयर जिम", "play": "बच्चों का खेल क्षेत्र", "track": "फूलों की क्यारियों के साथ वॉकिंग ट्रैक",
        "ground": "त्योहारों और समारोहों के लिए बहुउपयोगी मैदान", "temple": "मंदिर", "sitout": "वरिष्ठ नागरिकों के लिए बैठक",
        "corner": "बेंच वाले हरे-भरे कोने", "lights": "हर सड़क पर स्ट्रीट लाइट",
        "title": "सुविधाएँ", "short": {"garden": "बगीचा", "yoga": "योग लॉन", "gym": "ओपन जिम", "play": "बच्चों का खेल",
        "ground": "बहुउपयोगी मैदान", "temple": "मंदिर"}},
 "gu": {"gate": "ભવ્ય એન્ટ્રી ગેટ અને સિક્યુરિટી કેબિન", "garden": "ગઝેબો અને ફુવારા સાથે બગીચો", "yoga": "યોગ લોન સાથે ગ્રીન પાર્ક",
        "gym": "ઓપન એર જિમ", "play": "બાળકોનો રમત વિસ્તાર", "track": "ફૂલોના ક્યારા સાથે વોકિંગ ટ્રેક",
        "ground": "તહેવારો અને પ્રસંગો માટે બહુહેતુક મેદાન", "temple": "મંદિર", "sitout": "વરિષ્ઠ નાગરિકો માટે બેઠક",
        "corner": "બેન્ચ સાથે હરિયાળા ખૂણા", "lights": "દરેક રસ્તા પર સ્ટ્રીટ લાઇટ",
        "title": "સુવિધાઓ", "short": {"garden": "બગીચો", "yoga": "યોગ લોન", "gym": "ઓપન જિમ", "play": "બાળકોની રમત",
        "ground": "બહુહેતુક મેદાન", "temple": "મંદિર"}},
}

def label(lang, key): return LABELS[lang][key]

def items(lang):
    """[(n, label)] for the amenity key."""
    return [(a["n"], LABELS[lang][a["key"]]) for a in AMEN]

def marker(n, x, y, r=7.5, fill="#0E4D4A", ring="#F6B940", ink="#FFFFFF"):
    return (f'<g><circle cx="{x}" cy="{y}" r="{r + 1.6}" fill="{ring}"/><circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'
            f'<text x="{x}" y="{y + r * 0.42}" font-size="{r * 1.25:.1f}" font-weight="800" text-anchor="middle" fill="{ink}">{n}</text></g>')

def markers_svg(r=7.5, skip=(), flat=False):
    """flat=True uses the positions for the flat site map, where the common plot labels sit at the centre."""
    return "".join(marker(a["n"], x, y, r) for a in AMEN if a["key"] not in skip
                   for (x, y) in (a.get("flat", a["at"]) if flat else a["at"]))

# ---------- illustrated features (top-down, for the master plan) ----------
def _g(x, y, a, body): return f'<g transform="translate({x} {y}) rotate({a})">{body}</g>'

def bench(x, y, a=0):
    return _g(x, y, a, '<rect x="-5" y="-1.4" width="10" height="2.8" rx=".8" fill="#8A5A36"/><rect x="-5" y="-2.6" width="10" height="1" fill="#6B4428"/>')

def flowerbed(x, y, r=5, c="#F29BB0"):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#6DAA55"/><circle cx="{x - r*.35}" cy="{y - r*.3}" r="{r*.32}" fill="{c}"/>'
            f'<circle cx="{x + r*.4}" cy="{y}" r="{r*.3}" fill="#F6D04D"/><circle cx="{x - r*.1}" cy="{y + r*.42}" r="{r*.28}" fill="#FFFFFF"/>')

def gazebo(x, y, r=8):
    pts = " ".join(f"{x + r * __import__('math').cos(k * 0.785 + .39):.1f},{y + r * __import__('math').sin(k * 0.785 + .39):.1f}" for k in range(8))
    return (f'<circle cx="{x + 1.2}" cy="{y + 1.6}" r="{r}" fill="#000" opacity=".18"/><polygon points="{pts}" fill="#B5452F" stroke="#8E3422" stroke-width=".8"/>'
            f'<circle cx="{x}" cy="{y}" r="{r * .28}" fill="#D9694B"/>')

def features_svg():
    o = []
    # 2 garden (COP 1): fountain, radial paths, flower beds, gazebo, benches
    cx, cy = 372, 470
    o.append(_g(cx, cy, 26, '<ellipse rx="46" ry="22" fill="none" stroke="#EBD9B4" stroke-width="4"/>'
             '<path d="M-46 0H46M0 -22V22" stroke="#EBD9B4" stroke-width="3"/>'
             '<circle r="9" fill="#EBD9B4"/><circle r="6.5" fill="#6EC1E4"/><circle r="2.6" fill="#DFF4FB"/>'))
    for dx, dy, c in [(-22, -10, "#F29BB0"), (22, -10, "#F6D04D"), (-22, 10, "#F6D04D"), (22, 10, "#E8743B")]:
        o.append(_g(cx, cy, 26, f'<ellipse cx="{dx}" cy="{dy}" rx="13" ry="5.5" fill="#6DAA55"/><ellipse cx="{dx}" cy="{dy}" rx="9" ry="2.6" fill="{c}"/>'))
    o.append(gazebo(404, 452, 8))
    o += [bench(334, 452, 26), bench(392, 494, 26), bench(418, 478, 26 + 90)]
    # 3 yoga lawn (COP 2): wooden deck with mats + small gazebo
    o.append(_g(944, 414, 31, '<rect x="-26" y="-14" width="52" height="28" rx="2" fill="#D9B48A" stroke="#B08D57" stroke-width="1"/>'
             + "".join(f'<rect x="{-21 + i * 11}" y="{-10 + j * 11}" width="7" height="9" rx="1" fill="{c}"/>'
                       for i, c in enumerate(["#7FB3D5", "#F29BB0", "#9BCB7E", "#F6D04D"]) for j in (0, 1))))
    # 4 open-air gym (open 0): rubber floor and equipment
    o.append(f'<polygon points="986,446 948,462 968,491 1007,475" fill="#D9825B" stroke="#B8643F" stroke-width="1"/>')
    for (x, y, a) in [(963, 462, -23), (980, 457, -23), (972, 478, -23), (989, 471, -23)]:
        o.append(_g(x, y, a, '<rect x="-6" y="-1" width="12" height="2" fill="#3B4A55"/><circle cx="-6" cy="0" r="2.4" fill="#3B4A55"/><circle cx="6" cy="0" r="2.4" fill="#3B4A55"/>'))
    # 5 kids' play (COP 3): soft-floor pads with slide, swings, see-saw, sand pit
    o.append(_g(1042, 555, 48,
             '<rect x="-52" y="-14" width="104" height="28" rx="14" fill="#F5D48A"/>'
             '<circle cx="-34" cy="0" r="10" fill="#E0723C"/><rect x="-38" y="-3" width="14" height="6" rx="2" fill="#3E8FB0"/>'
             '<rect x="-14" y="-9" width="22" height="18" rx="3" fill="#7FB3D5"/><path d="M-10 -6V6M-3 -6V6M4 -6V6" stroke="#2E5E7E" stroke-width="1.6"/>'
             '<circle cx="24" cy="0" r="9" fill="#E8D3A6" stroke="#C9A96B"/><path d="M36 -6L46 6" stroke="#E07A9A" stroke-width="3" stroke-linecap="round"/>'))
    # 6 walking track along the strip behind plots 89-93 (open 1)
    o.append('<path d="M992 541 L1016 579 L1041 619" fill="none" stroke="#C9A96B" stroke-width="7" stroke-linecap="round"/>'
             '<path d="M992 541 L1016 579 L1041 619" fill="none" stroke="#EBD9B4" stroke-width="5" stroke-linecap="round"/>')
    for t in (0.1, 0.35, 0.6, 0.85):
        x, y = 992 + 49 * t, 541 + 78 * t
        o.append(flowerbed(x + 6, y - 3, 3.2, ["#F29BB0", "#F6D04D"][int(t * 4) % 2]))
    # 7 multipurpose ground (COP 4): turf field with stage; 8 temple in the corner
    o.append(_g(582, 690, 60, '<rect x="-50" y="-26" width="100" height="52" rx="3" fill="#B7DB9F" stroke="#FFFFFF" stroke-width="1.8"/>'
             '<circle r="9" fill="none" stroke="#FFFFFF" stroke-width="1.3"/><path d="M0 -26V26" stroke="#FFFFFF" stroke-width="1.3"/>'))
    o.append(_g(612, 738, 60, '<rect x="-14" y="-6" width="28" height="12" rx="1.5" fill="#C9A96B" stroke="#8A6A48"/><rect x="-11" y="-3" width="22" height="3" fill="#B5452F"/>'))
    o.append('<g transform="translate(548 752)"><rect x="-13" y="-6" width="26" height="20" rx="1" fill="#F3E4C4" stroke="#C9A96B"/>'
             '<path d="M-7 -6 L0 -22 L7 -6 Z" fill="#E8743B" stroke="#B5452F" stroke-width=".8"/><path d="M0 -22V-29" stroke="#B5452F" stroke-width="1.2"/>'
             '<path d="M0 -29 L6 -26.5 L0 -24 Z" fill="#E8743B"/><rect x="-4" y="3" width="8" height="11" rx="4" fill="#8E3422"/></g>')
    # 9 senior citizens' sit-out (open 2) and 10 landscaped corners (open 3, open 4)
    o += [flowerbed(481, 537, 4.2), bench(472, 544, 29), bench(489, 528, 114)]
    o += [flowerbed(358, 548, 4), bench(363, 556, 30)]
    o += [flowerbed(483, 619, 4, "#F6D04D"), bench(476, 609, -30)]
    return "".join(o)

def lamp(x, y):
    return f'<circle cx="{x}" cy="{y}" r="2.6" fill="#FFF4C2" opacity=".55"/><circle cx="{x}" cy="{y}" r="1.3" fill="#F6B940" stroke="#5E5A4A" stroke-width=".5"/>'

# ---------- surroundings shown on layout re1 (2026-12-18) ----------
# The main RCC road continues north-west out of the site "towards Phase 3A", and a black-top road
# runs along the nala just outside the building control line on the east side.
import math as _m
_U = (0.887, 0.462)                                   # direction of the main diagonal RCC road
_E1, _E2 = (283.0, 447.8), (269.2, 480.8)              # the road's open end on the site boundary
def phase3a_road(length=90):
    dx, dy = -_U[0] * length, -_U[1] * length
    a, b = (_E1[0] + _U[0] * 4, _E1[1] + _U[1] * 4), (_E2[0] + _U[0] * 4, _E2[1] + _U[1] * 4)
    return [a, b, (_E2[0] + dx, _E2[1] + dy), (_E1[0] + dx, _E1[1] + dy)]
PHASE3A_ARROW = ((238, 452), (196, 430))              # tail, head
PHASE3A_LABEL = (262, 401, 27.5)                      # x, y, rotation
_A, _B = (965.0, 349.0), (1133.0, 587.0)               # black-top road line from the layout
_L = _m.hypot(_B[0] - _A[0], _B[1] - _A[1]); _u = ((_B[0] - _A[0]) / _L, (_B[1] - _A[1]) / _L); _n = (-_u[1], _u[0])
def _band(d0, d1, t0=-120, t1=None):
    t1 = _L + 160 if t1 is None else t1
    P = lambda t, d: (round(_A[0] + _u[0] * t + _n[0] * d, 1), round(_A[1] + _u[1] * t + _n[1] * d, 1))
    return [P(t0, d0), P(t1, d0), P(t1, d1), P(t0, d1)]
BLACKTOP = _band(-11, 11)                              # about 6 m wide, centred on the layout line
NALA = _band(-34, -17)
BLACKTOP_LABEL = (1078, 508, _m.degrees(_m.atan2(_u[1], _u[0])))
CTX = {"en": {"phase3a": "TOWARDS PHASE 3A", "blacktop": "BLACK-TOP ROAD ALONG NALA"},
       "hi": {"phase3a": "फेज़ 3A की ओर", "blacktop": "नाले के किनारे डामर सड़क"},
       "gu": {"phase3a": "ફેઝ 3A તરફ", "blacktop": "નાળા કિનારે ડામર રોડ"}}

def _head(tx, ty, hx, hy, L=10, W=6):
    l = _m.hypot(hx - tx, hy - ty); ux, uy = (hx - tx) / l, (hy - ty) / l
    bx, by = hx - ux * L, hy - uy * L
    return [(hx + ux * 2, hy + uy * 2), (round(bx - uy * W, 1), round(by + ux * W, 1)), (round(bx + uy * W, 1), round(by - ux * W, 1))]

def near_blacktop(x, y, pad=3):
    d = (x - _A[0]) * _n[0] + (y - _A[1]) * _n[1]
    return -34 - pad < d < 11 + pad

def _pts(p): return " ".join(f"{x},{y}" for x, y in p)

def context_svg(lang, road="#7B848A", blacktop="#3E4448"):
    """Black-top road + nala (drawn under the site) and the road stub towards Phase 3A (drawn over the wall)."""
    under = (f'<polygon points="{_pts(NALA)}" fill="#8EC5E0" stroke="#6AAED0" stroke-width="1"/>'
             f'<polygon points="{_pts(BLACKTOP)}" fill="{blacktop}"/>'
             f'<path d="M{_pts([_band(0, 0)[0], _band(0, 0)[1]]).replace(" ", " L")}" stroke="#F4F1E8" stroke-width="1.2" stroke-dasharray="7 7"/>')
    x, y, a = BLACKTOP_LABEL
    bw = len(CTX[lang]["blacktop"]) * (6.2 if lang == "en" else 5) + 10
    under += (f'<g transform="rotate({a:.1f} {x} {y})"><rect x="{x - bw / 2}" y="{y - 7}" width="{bw}" height="14" fill="{blacktop}"/>'
              f'<text x="{x}" y="{y + 2.8}" font-size="8" font-weight="700" letter-spacing="1" '
              f'text-anchor="middle" fill="#FFFFFF">{html.escape(CTX[lang]["blacktop"])}</text></g>')
    (tx, ty), (hx, hy) = PHASE3A_ARROW
    over = (f'<polygon points="{_pts(phase3a_road())}" fill="{road}"/>'
            f'<path d="M{tx} {ty} L{hx} {hy}" stroke="#F6B940" stroke-width="3.2" stroke-linecap="round"/>'
            f'<polygon points="{_pts(_head(tx, ty, hx, hy))}" fill="#F6B940"/>')
    lx, ly, la = PHASE3A_LABEL
    w = len(CTX[lang]["phase3a"]) * (5.4 if lang == "en" else 4.6) + 12
    over += (f'<g transform="rotate({la} {lx} {ly})"><rect x="{lx - w / 2}" y="{ly - 9}" width="{w}" height="14" rx="3" fill="#0E4D4A"/>'
             f'<text x="{lx}" y="{ly + 1.6}" font-size="7.6" font-weight="700" text-anchor="middle" fill="#F6B940">{html.escape(CTX[lang]["phase3a"])}</text></g>')
    return under, over
