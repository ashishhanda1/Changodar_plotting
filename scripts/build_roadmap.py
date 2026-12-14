"""Brochure road map: Prahladnagar to the Aashray Homes site, with landmarks along the way.

Base map: OpenStreetMap zoom-16 tiles (assets/brochure/roadmap/osm_z16_half.jpg, stitched and scaled 0.5),
restyled in the brochure palette. Route: OSRM driving route (route_osrm.json). Landmark positions were read
off the OSM map. A large inset of the entry gate marks the arrival at Aashray Homes.

Usage: python scripts/build_roadmap.py [en hi gu]
Writes assets/brochure/premium/roadmap_<lang>.jpg (used by build_premium.py)
   and output/brochure/Aashray_Homes_Road_Map_<Lang>.png
Map data (c) OpenStreetMap contributors, ODbL.
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "assets/brochure/roadmap")
START = (23.00356679018852, 72.5001759652538)   # Prahladnagar (given by Ashish)
SITE = (22.919680478829243, 72.43044622218899)  # Aashray Homes site (given by Ashish)
NAMES = {"en": "English", "hi": "Hindi", "gu": "Gujarati"}
FONT = {"en": ("NotoSans-Bold.ttf", "NotoSans-Regular.ttf"),
        "hi": ("NotoSansDevanagari-Bold.ttf", "NotoSansDevanagari-Regular.ttf"),
        "gu": ("NotoSansGujarati-Bold.ttf", "NotoSansGujarati-Regular.ttf")}
# landmark: (lat, lon, label side, {lang: name})
LANDMARKS = [
    (22.99636, 72.50361, "r", {"en": "Makarba", "hi": "मकरबा", "gu": "મકરબા"}),
    (22.99190, 72.50483, "r", {"en": "Sarkhej Roza", "hi": "सरखेज रोज़ा", "gu": "સરખેજ રોઝા"}),
    (22.98706, 72.49485, "l", {"en": "Sanand Chokdi", "hi": "साणंद चौकड़ी", "gu": "સાણંદ ચોકડી"}),
    (22.98178, 72.49753, "r", {"en": "Sarkhej", "hi": "सरखेज", "gu": "સરખેજ"}),
    (22.96189, 72.47524, "r", {"en": "Sanathal Circle · SP Ring Road", "hi": "सनाथल सर्कल, एसपी रिंग रोड", "gu": "સનાથલ સર્કલ, એસપી રિંગ રોડ"}),
    (22.93063, 72.44071, "l", {"en": "Moraiya", "hi": "मोरैया", "gu": "મોરૈયા"}),
    (22.90936, 72.43190, "r", {"en": "Changodar industrial area", "hi": "चांगोदर औद्योगिक क्षेत्र", "gu": "ચાંગોદર ઔદ્યોગિક વિસ્તાર"}),
]
L = {
 "en": {"title": "ROUTE TO AASHRAY HOMES", "start": "PRAHLADNAGAR", "start2": "Start", "site": "AASHRAY HOMES",
        "arrive": "You have arrived", "arrive2": "172 plots · Changodar", "sg": "SG Highway", "nh": "Sarkhej–Bavla Highway",
        "badge": "{km} km", "badge2": "from Prahladnagar · about 25 min by car", "km": "km"},
 "hi": {"title": "आश्रय होम्स का रास्ता", "start": "प्रह्लादनगर", "start2": "शुरुआत", "site": "आश्रय होम्स",
        "arrive": "आप पहुँच गए", "arrive2": "172 प्लॉट, चांगोदर", "sg": "एसजी हाईवे", "nh": "सरखेज–बावला हाईवे",
        "badge": "{km} कि.मी.", "badge2": "प्रह्लादनगर से, कार से लगभग 25 मिनट", "km": "कि.मी."},
 "gu": {"title": "આશ્રય હોમ્સનો રસ્તો", "start": "પ્રહલાદનગર", "start2": "શરૂઆત", "site": "આશ્રય હોમ્સ",
        "arrive": "તમે પહોંચી ગયા", "arrive2": "172 પ્લોટ, ચાંગોદર", "sg": "એસજી હાઇવે", "nh": "સરખેજ–બાવળા હાઇવે",
        "badge": "{km} કિ.મી.", "badge2": "પ્રહલાદનગરથી, કારમાં આશરે 25 મિનિટ", "km": "કિ.મી."},
}
G, GOLD, GOLD2, INK, CREAM, WHITE = (29, 74, 57), (196, 154, 74), (227, 194, 127), (36, 48, 43), (251, 248, 241), (255, 255, 255)
CREDIT = "Map data © OpenStreetMap contributors · Route indicative, not to scale"

def font(lang, bold, size):
    return ImageFont.truetype("/usr/share/fonts/truetype/noto/" + FONT[lang][0 if bold else 1], size)

def tsize(d, text, f):
    b = d.textbbox((0, 0), text, font=f); return b, b[2] - b[0], b[3] - b[1]

def label(d, xy, text, f, fill=WHITE, bg=G, pad=(14, 8), anchor="mm", border=None, r=8, bw=3):
    """Text in a rounded box. anchor: 2 letters, horizontal l/m/r + vertical t/m/b."""
    x, y = xy
    b, w, h = tsize(d, text, f)
    W, H = w + 2 * pad[0], h + 2 * pad[1]
    x0 = {"l": x, "m": x - W / 2, "r": x - W}[anchor[0]]
    y0 = {"t": y, "m": y - H / 2, "b": y - H}[anchor[1]]
    box = (x0, y0, x0 + W, y0 + H)
    d.rounded_rectangle(box, r, fill=bg, outline=border, width=bw if border else 0)
    d.text((x0 + pad[0] - b[0], y0 + pad[1] - b[1]), text, font=f, fill=fill)
    return box

def shadow(im, draw_fn, blur=8, offset=(0, 4), alpha=90):
    m = Image.new("L", im.size, 0); draw_fn(ImageDraw.Draw(m))
    m = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * alpha // 255)
    im.paste(Image.new("RGB", im.size, (0, 0, 0)), offset, m)

def build(lang):
    meta = json.load(open(os.path.join(D, "osm_z16_half.json")))
    route = json.load(open(os.path.join(D, "route_osrm.json")))["routes"][0]
    coords = route["geometry"]["coordinates"]
    dist = route["distance"] / 1000
    Z, X0, Y0, sc = meta["Z"], meta["X0"], meta["Y0"], meta["scale"]
    def px(lat, lon):
        n = 2 ** Z
        x = (lon + 180) / 360 * n; y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
        return (x - X0) * 256 * sc, (y - Y0) * 256 * sc
    base = Image.open(os.path.join(D, "osm_z16_half.jpg")).convert("RGB")
    # restyle: soft, warm, low-saturation base in the brochure palette
    base = ImageEnhance.Color(base).enhance(0.35)
    base = Image.blend(base, Image.new("RGB", base.size, (247, 243, 233)), 0.30)
    pts = [px(lat, lon) for lon, lat in coords]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    # frame: route plus room for the title (top left) and the arrival inset (bottom right); aspect 0.93
    top, bot = min(ys) - 190, max(ys) + 160
    H = bot - top; W = min(H * 0.93, base.width)
    left = (min(xs) + max(xs)) / 2 - W * 0.47
    left = max(0, min(left, base.width - W)); top = max(0, min(top, base.height - H))
    box = (int(left), int(top), int(left + W), int(top + H))
    S = 1
    im = base.crop(box).resize((int(W) * S, int(H) * S), Image.LANCZOS)
    P = lambda lat, lon: ((px(lat, lon)[0] - box[0]) * S, (px(lat, lon)[1] - box[1]) * S)
    R = [((x - box[0]) * S, (y - box[1]) * S) for x, y in pts]
    t = L[lang]
    # soft cream edge
    vg = Image.new("L", im.size, 0); ImageDraw.Draw(vg).rectangle((0, 0) + im.size, outline=255, width=40)
    im.paste(Image.new("RGB", im.size, CREAM), (0, 0), vg.filter(ImageFilter.GaussianBlur(30)))
    # route: shadow, white casing, green body, gold centre line
    shadow(im, lambda d: d.line(R, fill=255, width=40, joint="curve"), blur=10, offset=(0, 6), alpha=110)
    d = ImageDraw.Draw(im)
    d.line(R, fill=WHITE, width=36, joint="curve")
    d.line(R, fill=G, width=26, joint="curve")
    d.line(R, fill=GOLD2, width=7, joint="curve")
    # km markers every 5 km
    acc, nxt = 0.0, 5.0
    for (a, b), (ga, gb) in zip(zip(R, R[1:]), zip(coords, coords[1:])):
        seg = math.hypot((gb[0] - ga[0]) * 102.3, (gb[1] - ga[1]) * 111.0)
        while seg > 0 and acc + seg >= nxt and nxt < dist - 1:
            f = (nxt - acc) / seg; x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            d.ellipse((x - 28, y - 28, x + 28, y + 28), fill=GOLD, outline=WHITE, width=6)
            right = nxt >= 10
            label(d, (x + 44 if right else x - 44, y), f"{nxt:g} {t['km']}", font(lang, True, 38), fill=G, bg=WHITE, anchor="lm" if right else "rm", border=GOLD, pad=(14, 6))
            nxt += 5
        acc += seg
    # road names
    fb = font(lang, True, 50); fr = font(lang, False, 46)
    x, y = P(22.9935, 72.4962); label(d, (x - 60, y), t["sg"], fb, fill=G, bg=WHITE, anchor="rm", border=G)
    x, y = P(22.9440, 72.4575); label(d, (x - 70, y), t["nh"], fb, fill=G, bg=WHITE, anchor="rm", border=G)
    # landmarks: numbered pins with name tags
    for k, (lat, lon, side, nm) in enumerate(LANDMARKS, 1):
        x, y = P(lat, lon)
        shadow(im, lambda dd: dd.ellipse((x - 30, y - 30, x + 30, y + 30), fill=255), blur=6, alpha=90)
        d = ImageDraw.Draw(im)
        d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=WHITE, outline=G, width=7)
        n = str(k); fn = font("en", True, 34); bb, w, h = tsize(d, n, fn)
        d.text((x - w / 2 - bb[0], y - h / 2 - bb[1]), n, font=fn, fill=G)
        if side == "r": label(d, (x + 44, y), nm[lang], fr, fill=INK, bg=WHITE, anchor="lm", border=(200, 190, 165), bw=2)
        else: label(d, (x - 44, y), nm[lang], fr, fill=INK, bg=WHITE, anchor="rm", border=(200, 190, 165), bw=2)
    # start marker
    x, y = P(*START)
    d.ellipse((x - 40, y - 40, x + 40, y + 40), fill=WHITE, outline=G, width=14)
    d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=GOLD)
    b1 = label(d, (x - 62, y - 10), t["start"], font(lang, True, 60), anchor="rm", border=GOLD, pad=(22, 12))
    label(d, (b1[2], b1[3] + 10), t["start2"], font(lang, False, 40), fill=G, bg=WHITE, anchor="rt", border=G, pad=(14, 6))
    # site: glow and a big pin with a house
    sx, sy = P(*SITE)
    for r_, a_ in ((180, 50), (125, 80), (80, 120)):
        ring = Image.new("L", im.size, 0); ImageDraw.Draw(ring).ellipse((sx - r_, sy - r_ * .55, sx + r_, sy + r_ * .55), fill=a_)
        im.paste(Image.new("RGB", im.size, GOLD), (0, 0), ring.filter(ImageFilter.GaussianBlur(6)))
    pw, ph = 66, 175
    shadow(im, lambda dd: (dd.ellipse((sx - pw, sy - ph - pw, sx + pw, sy - ph + pw), fill=255),
                           dd.polygon([(sx, sy), (sx - pw * .8, sy - ph + 20), (sx + pw * .8, sy - ph + 20)], fill=255)), blur=10, alpha=120)
    d = ImageDraw.Draw(im)
    d.polygon([(sx, sy), (sx - pw * .82, sy - ph + 22), (sx + pw * .82, sy - ph + 22)], fill=G)
    d.ellipse((sx - pw, sy - ph - pw, sx + pw, sy - ph + pw), fill=G, outline=GOLD, width=10)
    hx, hy = sx, sy - ph
    d.polygon([(hx - 32, hy + 2), (hx, hy - 30), (hx + 32, hy + 2)], fill=GOLD2)
    d.rectangle((hx - 22, hy + 2, hx + 22, hy + 32), fill=GOLD2); d.rectangle((hx - 7, hy + 13, hx + 7, hy + 32), fill=G)
    # big arrival inset: the entry gate in a gold-ringed circle, bottom right, joined to the pin
    ir = int(im.width * 0.205)
    ix, iy = im.width - ir - 70, im.height - ir - 190
    ax, ay = ix - ir * 0.74, iy - ir * 0.67  # point on the ring facing the pin
    d.line([(sx + 60, sy - ph), (ax, ay)], fill=G, width=10)
    d.ellipse((ax - 18, ay - 18, ax + 18, ay + 18), fill=GOLD, outline=G, width=4)
    gate = Image.open(os.path.join(ROOT, "assets/brochure/premium/gate.jpg")).convert("RGB")
    gs = 2 * ir
    g2 = gate.resize((int(gate.width * gs * 1.0 / gate.height), int(gs * 1.0)), Image.LANCZOS)
    cx0 = int(g2.width * 0.56 - ir); cy0 = 0
    g2 = g2.crop((cx0, cy0, cx0 + gs, cy0 + gs))
    mask = Image.new("L", (gs, gs), 0); ImageDraw.Draw(mask).ellipse((0, 0, gs - 1, gs - 1), fill=255)
    shadow(im, lambda dd: dd.ellipse((ix - ir - 22, iy - ir - 22, ix + ir + 22, iy + ir + 22), fill=255), blur=24, offset=(0, 16), alpha=140)
    d = ImageDraw.Draw(im)
    d.ellipse((ix - ir - 28, iy - ir - 28, ix + ir + 28, iy + ir + 28), fill=G)
    d.ellipse((ix - ir - 16, iy - ir - 16, ix + ir + 16, iy + ir + 16), fill=GOLD)
    im.paste(g2, (ix - ir, iy - ir), mask)
    d = ImageDraw.Draw(im)
    b = label(d, (ix, iy + ir + 4), t["site"], font(lang, True, 88), anchor="mm", border=GOLD, pad=(44, 18), r=14, bw=6)
    label(d, (ix, b[3] + 10), t["arrive"] + (" · " if lang == "en" else ", ") + t["arrive2"], font(lang, False, 46), fill=G, bg=WHITE, anchor="mt", border=G, pad=(24, 10))
    # title and distance badge (top left)
    tb = label(d, (80, 80), t["title"], font(lang, True, 66), bg=G, anchor="lt", border=GOLD, pad=(36, 18), r=10, bw=5)
    kb = label(d, (80, tb[3] + 24), t["badge"].format(km=f"{dist:.1f}"), font(lang, True, 100), fill=G, bg=WHITE, anchor="lt", border=GOLD, pad=(32, 10), r=10, bw=5)
    label(d, (80, kb[3] + 18), t["badge2"], font(lang, False, 46), fill=INK, bg=WHITE, anchor="lt", border=G, pad=(18, 10))
    # north arrow (top right)
    nx, ny = im.width - 160, 180
    d.polygon([(nx, ny - 80), (nx - 40, ny + 40), (nx, ny + 15)], fill=G); d.polygon([(nx, ny - 80), (nx + 40, ny + 40), (nx, ny + 15)], fill=GOLD)
    fn = font("en", True, 50); bb, w, h = tsize(d, "N", fn); d.text((nx - w / 2 - bb[0], ny + 52 - bb[1]), "N", font=fn, fill=G)
    label(d, (34, im.height - 34), CREDIT, font("en", False, 28), fill=INK, bg=WHITE, anchor="lb", pad=(12, 6), r=4)
    png = os.path.join(ROOT, "output/brochure", f"Aashray_Homes_Road_Map_{NAMES[lang]}.png")
    im.save(png)
    out = os.path.join(ROOT, "assets/brochure/premium", f"roadmap_{lang}.jpg")
    im.resize((2400, round(im.height * 2400 / im.width)), Image.LANCZOS).save(out, quality=80, optimize=True, progressive=True)
    print("wrote", out, im.size, f"{dist:.1f} km")

if __name__ == "__main__":
    for lang in [a for a in sys.argv[1:] if not a.startswith("-")] or ["en", "hi", "gu"]:
        build(lang)
