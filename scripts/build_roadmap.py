"""Road map from Prahladnagar to the Aashray Homes site, drawn on OpenStreetMap tiles.

Route: OSRM driving route (assets/brochure/roadmap/route_osrm.json), base map: stitched OSM tiles
at zoom 15 (osm_base_z15.png + .json). Both were fetched once from tile.openstreetmap.org and
router.project-osrm.org; re-fetch with --fetch if the points change.

Usage: python scripts/build_roadmap.py [en hi gu]
Writes assets/brochure/premium/roadmap_<lang>.jpg and output/brochure/Aashray_Homes_Road_Map_<Lang>.png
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
L = {
 "en": {"start": "PRAHLADNAGAR", "site": "AASHRAY HOMES", "site2": "Project site", "sg": "SG Highway",
        "sarkhej": "Sarkhej", "nh": "Sarkhej–Bavla Highway (NH 47)", "badge": "{km} km from Prahladnagar", "badge2": "about 25 minutes by car",
        "credit": "Map data © OpenStreetMap contributors · Route indicative, not to scale"},
 "hi": {"start": "प्रह्लादनगर", "site": "आश्रय होम्स", "site2": "प्रोजेक्ट साइट", "sg": "एसजी हाईवे",
        "sarkhej": "सरखेज", "nh": "सरखेज–बावला हाईवे", "badge": "प्रह्लादनगर से {km} कि.मी.", "badge2": "कार से लगभग 25 मिनट",
        "credit": "Map data © OpenStreetMap contributors · Route indicative"},
 "gu": {"start": "પ્રહલાદનગર", "site": "આશ્રય હોમ્સ", "site2": "પ્રોજેક્ટ સાઇટ", "sg": "એસજી હાઇવે",
        "sarkhej": "સરખેજ", "nh": "સરખેજ–બાવળા હાઇવે", "badge": "પ્રહલાદનગરથી {km} કિ.મી.", "badge2": "કારમાં આશરે 25 મિનિટ",
        "credit": "Map data © OpenStreetMap contributors · Route indicative"},
}
G, GOLD, INK = (29, 74, 57), (196, 154, 74), (36, 48, 43)

def fetch():
    import urllib.request, time
    ua = {"User-Agent": "aashray-brochure-builder/1.0"}
    u = (f"https://router.project-osrm.org/route/v1/driving/{START[1]},{START[0]};{SITE[1]},{SITE[0]}"
         "?overview=full&geometries=geojson&steps=true")
    open(os.path.join(D, "route_osrm.json"), "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers=ua), timeout=30).read())
    Z = 15; lat0, lat1, lon0, lon1 = 22.900, 23.020, 72.405, 72.525
    x0, y0 = tile_xy(lat1, lon0, Z); x1, y1 = tile_xy(lat0, lon1, Z)
    X0, Y0, X1, Y1 = int(x0), int(y0), int(x1), int(y1)
    im = Image.new("RGB", ((X1 - X0 + 1) * 256, (Y1 - Y0 + 1) * 256))
    for tx in range(X0, X1 + 1):
        for ty in range(Y0, Y1 + 1):
            rq = urllib.request.Request(f"https://tile.openstreetmap.org/{Z}/{tx}/{ty}.png", headers=ua)
            import io; im.paste(Image.open(io.BytesIO(urllib.request.urlopen(rq, timeout=30).read())).convert("RGB"), ((tx - X0) * 256, (ty - Y0) * 256))
            time.sleep(0.05)
    im.save(os.path.join(D, "osm_base_z15.png"))
    json.dump(dict(Z=Z, X0=X0, Y0=Y0, W=im.width, H=im.height), open(os.path.join(D, "osm_base_z15.json"), "w"))

def tile_xy(lat, lon, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n

def font(lang, bold, size):
    return ImageFont.truetype("/usr/share/fonts/truetype/noto/" + FONT[lang][0 if bold else 1], size)

def label(d, xy, text, f, fill=(255, 255, 255), bg=G, pad=(22, 12), anchor="mm", border=None):
    x, y = xy
    b = d.textbbox((0, 0), text, font=f)
    w, h = b[2] - b[0], b[3] - b[1]
    if anchor == "mm": x0, y0 = x - w / 2 - pad[0], y - h / 2 - pad[1]
    elif anchor == "lm": x0, y0 = x, y - h / 2 - pad[1]
    else: x0, y0 = x - w - 2 * pad[0], y - h / 2 - pad[1]
    box = (x0, y0, x0 + w + 2 * pad[0], y0 + h + 2 * pad[1])
    d.rounded_rectangle(box, 8, fill=bg, outline=border, width=3 if border else 0)
    d.text((box[0] + pad[0] - b[0], box[1] + pad[1] - b[1]), text, font=f, fill=fill)
    return box

def build(lang):
    meta = json.load(open(os.path.join(D, "osm_base_z15.json")))
    route = json.load(open(os.path.join(D, "route_osrm.json")))["routes"][0]
    km = f"{route['distance'] / 1000:.1f}"
    Z, X0, Y0 = meta["Z"], meta["X0"], meta["Y0"]
    px = lambda lat, lon: ((tile_xy(lat, lon, Z)[0] - X0) * 256, (tile_xy(lat, lon, Z)[1] - Y0) * 256)
    base = Image.open(os.path.join(D, "osm_base_z15.png")).convert("RGB")
    # soften the base map so the route stands out
    base = ImageEnhance.Color(base).enhance(0.55)
    base = Image.blend(base, Image.new("RGB", base.size, (250, 247, 240)), 0.22)
    pts = [px(lat, lon) for lon, lat in route["geometry"]["coordinates"]]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    # crop: full stitched width, route height + margin (about square)
    y0c = max(0, int(min(ys) - 330)); y1c = min(base.height, int(max(ys) + 260))
    x0c = max(0, int((min(xs) + max(xs)) / 2 - (y1c - y0c) * 0.55)); x1c = min(base.width, x0c + int((y1c - y0c) * 1.1))
    box = (x0c, y0c, x1c, y1c)
    im = base.crop(box)
    ox, oy = box[0], box[1]
    P = [(x - ox, y - oy) for x, y in pts]
    over = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(over)
    d.line(P, fill=(0, 0, 0, 70), width=44, joint="curve")
    im.paste(over.filter(ImageFilter.GaussianBlur(6)), (0, 0), over.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im)
    d.line(P, fill=G, width=34, joint="curve")
    d.line(P, fill=GOLD, width=18, joint="curve")
    t = L[lang]; fb, fr = font(lang, True, 64), font(lang, False, 50)
    # road labels along the route
    steps = route["legs"][0]["steps"]
    def at(lat, lon): x, y = px(lat, lon); return x - ox, y - oy
    sg = at(22.9815, 72.4885); label(d, (sg[0] + 40, sg[1]), t["sg"], fr, fill=INK, bg=(255, 255, 255), anchor="lm", border=G)
    sj = at(*steps[2]["maneuver"]["location"][::-1]); d.ellipse((sj[0] - 12, sj[1] - 12, sj[0] + 12, sj[1] + 12), fill=G, outline=(255, 255, 255), width=4)
    label(d, (sj[0] + 30, sj[1]), t["sarkhej"], fr, fill=INK, bg=(255, 255, 255), anchor="lm", border=G)
    nh = at(22.9345, 72.4520); label(d, (nh[0] + 34, nh[1] + 6), t["nh"], fr, fill=INK, bg=(255, 255, 255), anchor="lm", border=G)
    # start and site markers
    s = at(*START); d.ellipse((s[0] - 20, s[1] - 20, s[0] + 20, s[1] + 20), fill=(255, 255, 255), outline=G, width=9)
    label(d, (s[0] - 36, s[1] - 4), t["start"], fb, anchor="rm")
    e = at(*SITE)
    pin = [(e[0], e[1]), (e[0] - 26, e[1] - 44), (e[0] + 26, e[1] - 44)]
    d.ellipse((e[0] - 34, e[1] - 104, e[0] + 34, e[1] - 36), fill=GOLD, outline=G, width=7); d.polygon(pin, fill=G)
    d.ellipse((e[0] - 12, e[1] - 82, e[0] + 12, e[1] - 58), fill=(255, 255, 255))
    b = label(d, (e[0] + 48, e[1] - 80), t["site"], font(lang, True, 72), bg=G, anchor="lm", border=GOLD)
    label(d, ((b[0] + b[2]) / 2, b[3] + 26), t["site2"], fr, fill=INK, bg=(255, 255, 255), border=G)
    # distance badge (top-left) and credit (bottom-right)
    bf = font(lang, True, 76)
    b1 = label(d, (190, 110), t["badge"].format(km=km), bf, bg=G, anchor="lm", pad=(24, 14), border=GOLD)
    label(d, (190, b1[3] + 56), t["badge2"], font(lang, False, 56), fill=INK, bg=(255, 255, 255), anchor="lm", border=G)
    cf = font("en", False, 30)
    label(d, (im.width - 170, im.height - 30), t["credit"], cf, fill=INK, bg=(255, 255, 255), anchor="rm", pad=(10, 5))
    out = os.path.join(ROOT, "assets/brochure/premium", f"roadmap_{lang}.jpg")
    png = os.path.join(ROOT, "output/brochure", f"Aashray_Homes_Road_Map_{NAMES[lang]}.png")
    im.save(png)
    im.resize((2200, round(im.height * 2200 / im.width)), Image.LANCZOS).save(out, quality=78, optimize=True, progressive=True)
    print("wrote", out, im.size, km, "km")

if __name__ == "__main__":
    if "--fetch" in sys.argv: fetch()
    for lang in [a for a in sys.argv[1:] if not a.startswith("-")] or ["en", "hi", "gu"]:
        build(lang)
