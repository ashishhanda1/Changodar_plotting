"""One-off: trace the architect's Option 5 layout PDF into vector geometry for the site map.

Usage: python scripts/extract_site_geometry.py
Needs: pdftoppm (poppler), opencv-python-headless, numpy, openpyxl, tesseract-ocr.
Writes assets/brochure/site_geometry.json: plot polygons keyed by plot number, common plots,
other open pieces and the site outline, in a 1240-wide coordinate space.
Plot numbers are read by OCR inside each closed plot, then checked against the area table.
"""
import json, os, subprocess, tempfile
from collections import Counter, defaultdict
import cv2, numpy as np
from openpyxl import load_workbook

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = os.path.join(ROOT, "inputs/Layout_Option5_2026-12-04.pdf")
OUT = os.path.join(ROOT, "assets/brochure/site_geometry.json")
SCALE = 4  # 300 dpi pixels -> output units

tmp = tempfile.mkdtemp()
subprocess.run(["pdftoppm", "-r", "300", "-png", "-singlefile", PDF, f"{tmp}/hi"], check=True)
im = cv2.imread(f"{tmp}/hi.png")
b, g, r = [im[:, :, i].astype(int) for i in range(3)]
wall = (((r < 140) & (g < 140) & (b < 140)) | ((r > 150) & (g < 130) & (b < 130))).astype(np.uint8)
wall = cv2.dilate(wall, np.ones((3, 3), np.uint8))
n, lab, S, C = cv2.connectedComponentsWithStats((1 - wall).astype(np.uint8), connectivity=4)

ws = load_workbook(os.path.join(ROOT, "inputs/Area_table_Option5.xlsx"), data_only=True)["Opt 5 area table "]
AREA = {r[1]: r[2] for r in ws.iter_rows(min_row=10, values_only=True)
        if isinstance(r[0], int) and isinstance(r[1], int) and isinstance(r[2], (int, float))}
gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)

def read_number(i):
    x, y, w, h, _ = S[i]
    reg = np.pad((lab[y:y+h, x:x+w] == i).astype(np.uint8), 2)
    inv = (1 - reg).copy()
    cv2.floodFill(inv, np.zeros((inv.shape[0]+2, inv.shape[1]+2), np.uint8), (0, 0), 0)
    holes = inv[2:-2, 2:-2]
    out = np.full((h, w), 255, np.uint8)
    out[(holes == 1) & (gray[y:y+h, x:x+w] < 160)] = 0
    ys, xs = np.where(out == 0)
    if not len(xs): return None
    t = out[max(ys.min()-8, 0):ys.max()+8, max(xs.min()-8, 0):xs.max()+8]
    t = cv2.copyMakeBorder(t, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
    p = f"{tmp}/c{i}.png"; cv2.imwrite(p, t)
    o = subprocess.run(["tesseract", p, "-", "--psm", "7", "-c", "tessedit_char_whitelist=0123456789"],
                       capture_output=True, text=True).stdout.strip()
    return int(o) if o.isdigit() else None

cand = [i for i in range(n) if 9000 <= S[i, 4] < 60000]
ocr = {i: read_number(i) for i in cand}
good = {i: v for i, v in ocr.items() if v and 1 <= v <= 172}
cnt = Counter(good.values())
assign = {i: v for i, v in good.items() if cnt[v] == 1}
# OCR drops a leading 5 on plots 51-59 and reads 25 as 20: split duplicates by position
dup = defaultdict(list)
for i, v in good.items():
    if cnt[v] > 1: dup[v].append(i)
for v, ii in dup.items():
    if v < 10:
        ii.sort(key=lambda i: C[i][1]); assign[ii[0]] = v; assign[ii[1]] = 50 + v
    elif v == 20:
        ii.sort(key=lambda i: C[i][0]); assign[ii[0]] = 25; assign[ii[1]] = 20
assert sorted(assign.values()) == list(range(1, 173)), "plot numbering incomplete"
k = np.median([S[i, 4] / AREA[v] for i, v in assign.items()])
bad = [v for i, v in assign.items() if abs(S[i, 4] / k / AREA[v] - 1) > 0.10]
assert not bad, f"area check failed for plots {bad}"

def poly(mask, eps=1.5):
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    c = max(cs, key=cv2.contourArea)
    c = cv2.approxPolyDP(c, eps, True)[:, 0, :] / SCALE
    return [[round(float(x), 1), round(float(y), 1)] for x, y in c]

outside = set(int(i) for i in np.argsort(-S[:, 4])[:6] if S[i, 4] > 500000 and (S[i, 2] > 4000 or S[i, 0] == 0 or S[i, 0] + S[i, 2] >= im.shape[1]-2))
roads = int(max((i for i in range(n) if i not in outside), key=lambda i: S[i, 4]))
site = ~np.isin(lab, list(outside))
site = cv2.morphologyEx(site.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
plots = {str(v): {"poly": poly(lab == i), "c": [round(C[i][0]/SCALE, 1), round(C[i][1]/SCALE, 1)]} for i, v in assign.items()}
rest = [i for i in range(n) if i not in outside and i != roads and i not in assign and S[i, 4] > 3000]
COPS = {"COP 1": 491, "COP 2": 312, "COP 3": 642, "COP 4": 815}
cops, other = {}, []
by_area = sorted(rest, key=lambda i: -S[i, 4])
# the four largest leftover pieces are the common plots; match them to labels by position
four = by_area[:4]
# COP1 left-middle, COP4 bottom-middle, COP2 top-right, COP3 right
cop1 = min(four, key=lambda i: C[i][0])
cop4 = max(four, key=lambda i: C[i][1])
r2 = [i for i in four if i not in (cop1, cop4)]
cop2 = min(r2, key=lambda i: C[i][1]); cop3 = max(r2, key=lambda i: C[i][1])
for name, i in zip(COPS, (cop1, cop2, cop3, cop4)):
    m = cv2.morphologyEx((lab == i).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    cops[name] = {"poly": poly(m), "c": [round(C[i][0]/SCALE, 1), round(C[i][1]/SCALE, 1)], "sqm": COPS[name]}
for i in by_area[4:]:
    other.append(poly(lab == i))
H, W = im.shape[:2]
json.dump({"w": W/SCALE, "h": H/SCALE, "site": poly(site, 2.5), "plots": plots, "cops": cops, "other": other},
          open(OUT, "w"))
print("wrote", OUT, len(plots), "plots", len(other), "other pieces")
