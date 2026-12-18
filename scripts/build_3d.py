"""3D master plan render (three.js in headless Chromium) from the traced Option 5 layout.

Usage: python scripts/build_3d.py [en|hi|gu] [--homes]
Writes assets/brochure/masterplan_3d_<lang>[_homes].png
--homes puts an indicative house on every plot (artist's impression of the finished colony).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import build_masterplan as MPL
import build_brochure as B
from sitemap import G, BANDS, band, sbu, GATE_XY
from playwright.sync_api import sync_playwright

ROOT = B.ROOT
lang = next((a for a in sys.argv[1:] if not a.startswith("-")), "en")
homes = "--homes" in sys.argv

cop_paths = []
for d in G["cops"].values():
    import numpy as np
    m = np.zeros((MPL.H, MPL.W), np.uint8); MPL.raster([d["poly"]], 255, m)
    cop_paths.append(MPL.walk(m, 3, 9))
cop_trees = [p for d in G["cops"].values() for p in MPL.ring_trees(d["poly"], 4, 15)]
data = {
    "site": G["site"], "other": G["other"],
    "plots": {n: {"poly": d["poly"], "c": d["c"], "col": BANDS[band(sbu(MPL.AREAS[int(n)]))][3]} for n, d in G["plots"].items()},
    "cops": [{"poly": d["poly"], "c": d["c"]} for d in G["cops"].values()],
    "copPaths": cop_paths,
    "roadTrees": MPL.ROAD_TREES, "beltTrees": MPL.BELT_TREES, "copTrees": cop_trees, "openTrees": MPL.OPEN_TREES,
    "gate": GATE_XY, "lights": MPL.LIGHTS, "p3a": MPL.AM.phase3a_road(200), "blacktop": MPL.AM.BLACKTOP, "nala": MPL.AM.NALA, "brand": B.S[lang]["brand"], "homes": homes,
}

HTML = r"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@700&family=Hind:wght@700&family=Hind+Vadodara:wght@700&display=swap" rel="stylesheet">
<style>html,body{margin:0;background:#cfe5be;overflow:hidden}</style></head><body>
<script type="importmap">{"imports":{"three":"THREE_URL"}}</script>
<script type="module">
import * as THREE from 'three';
const D = DATA;
await document.fonts.load('700 40px Poppins'); await document.fonts.load('700 40px Hind'); await document.fonts.load('700 40px "Hind Vadodara"');
const W = innerWidth, H = innerHeight;
const r = new THREE.WebGLRenderer({antialias:true, preserveDrawingBuffer:true});
r.setSize(W, H); r.setPixelRatio(1); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.NoToneMapping;
document.body.appendChild(r.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color('#dfeff6'); scene.fog = new THREE.Fog('#dfeff6', 900, 1900);
const CX = 575, CZ = 430;                     // centre of the site in map units (1 m = 3.56 units)
const v = (x, y) => new THREE.Vector2(x - CX, y - CZ);
function shape(poly){ const s = new THREE.Shape(poly.map(p => v(p[0], p[1]))); return s; }
function slab(poly, h, color, y0=0, rough=0.9){
  const g = new THREE.ExtrudeGeometry(shape(poly), {depth:h, bevelEnabled:false});
  g.rotateX(Math.PI/2); g.translate(0, y0 + h, 0); g.scale(1, 1, 1);
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({color, roughness:rough}));
  m.castShadow = m.receiveShadow = true; scene.add(m); return m;
}
// note: ExtrudeGeometry in XY, rotated so y (map) -> z (world). Flip z sign handled by rotateX(+90deg).
// ground
const ground = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), new THREE.MeshStandardMaterial({color:'#9fcf86', roughness:1}));
ground.rotation.x = -Math.PI/2; ground.receiveShadow = true; scene.add(ground);
// approach road
const [gx, gy] = D.gate;
slab([[gx-17, gy-6],[gx-22, gy+400],[gx+22, gy+400],[gx+17, gy-6]], 0.4, '#5f676d');
// site road surface, compound wall
slab(D.site, 0.6, '#6c747a');
const wallMat = new THREE.MeshStandardMaterial({color:'#e8d6b0', roughness:.8});
for (let i = 0; i < D.site.length; i++){
  const a = D.site[i], b = D.site[(i+1) % D.site.length];
  const mx = (a[0]+b[0])/2, my = (a[1]+b[1])/2, len = Math.hypot(b[0]-a[0], b[1]-a[1]);
  if (Math.hypot(mx-gx, my-gy) < 26 || Math.hypot(mx-276, my-464) < 22) continue;
  const w = new THREE.Mesh(new THREE.BoxGeometry(len + 1.2, 6.5, 1.4), wallMat);
  w.position.set(mx - CX, 3.25, my - CZ); w.rotation.y = -Math.atan2(b[1]-a[1], b[0]-a[0]);
  w.castShadow = w.receiveShadow = true; scene.add(w);
}
// road towards Phase 3A, black-top road and nala outside the east boundary
slab(D.p3a, 0.6, '#6c747a'); slab(D.blacktop, 0.5, '#3e4448'); slab(D.nala, 0.2, '#7fb8d6', -0.1, 0.3);
// open pieces and common plots
for (const p of D.other) slab(p, 1.0, '#8cc56f');
for (const c of D.cops) slab(c.poly, 1.2, '#7cc062');
for (const path of D.copPaths){
  if (path.length < 8) continue;
  const pts = path.concat([path[0]]).map(p => new THREE.Vector3(p[0]-CX, 1.35, p[1]-CZ));
  const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, true), 400, 1.4, 6, true),
    new THREE.MeshStandardMaterial({color:'#ead8b2', roughness:1}));
  tube.scale.y = 0.25; tube.position.y = 1.0; tube.receiveShadow = true; scene.add(tube);
}
// plots: raised earth plinths with a kerb colour by size band
for (const [n, d] of Object.entries(D.plots)){
  slab(d.poly, 1.6, D.homes ? '#d9cdb2' : d.col, 0.6, 1);
}
// plot numbers lying flat on each plot
function label(text, x, z, size, color='#1c2b2a', y=2.3, bg=null, font='Poppins'){
  const c = document.createElement('canvas'); const ctx = c.getContext('2d');
  ctx.font = `700 64px ${font}`; const tw = ctx.measureText(text).width;
  c.width = Math.ceil(tw + 40); c.height = 96;
  const x2 = c.getContext('2d'); if (bg){ x2.fillStyle = bg; x2.fillRect(0,0,c.width,c.height); }
  x2.font = `700 64px ${font}`; x2.fillStyle = color; x2.textAlign = 'center'; x2.textBaseline = 'middle'; x2.fillText(text, c.width/2, 52);
  const t = new THREE.CanvasTexture(c); t.anisotropy = 8; t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size * c.width / c.height, size), new THREE.MeshBasicMaterial({map:t, transparent:true}));
  m.rotation.x = -Math.PI/2; m.position.set(x - CX, y, z - CZ); scene.add(m); return m;
}
if (!D.homes) for (const [n, d] of Object.entries(D.plots)) label(n, d.c[0], d.c[1], 9);
// indicative homes
if (D.homes){
  const wallC = ['#f4efe6','#efe4d2','#f6f1ea','#eadfcb'], roofC = ['#b5452f','#8a8f94','#c9733f','#5c6b73'];
  for (const [n, d] of Object.entries(D.plots)){
    const xs = d.poly.map(p=>p[0]), ys = d.poly.map(p=>p[1]);
    const w = Math.min(Math.max(...xs)-Math.min(...xs), Math.max(...ys)-Math.min(...ys)) * 0.62;
    const k = parseInt(n);
    const g = new THREE.Group();
    const body = new THREE.Mesh(new THREE.BoxGeometry(w, 20, w*0.9), new THREE.MeshStandardMaterial({color:wallC[k%4], roughness:.7}));
    body.position.y = 12.2; body.castShadow = body.receiveShadow = true; g.add(body);
    const roof = new THREE.Mesh(new THREE.BoxGeometry(w*1.08, 1.4, w*0.98), new THREE.MeshStandardMaterial({color:roofC[k%4], roughness:.6}));
    roof.position.y = 22.9; roof.castShadow = true; g.add(roof);
    const win = new THREE.Mesh(new THREE.BoxGeometry(w*0.5, 3.6, w*0.92), new THREE.MeshStandardMaterial({color:'#4f6f80', roughness:.2, metalness:.3}));
    win.position.y = 16; g.add(win);
    g.position.set(d.c[0]-CX, 0, d.c[1]-CZ); g.rotation.y = (k % 3) * 0.0; scene.add(g);
  }
}
// trees
function trees(list, s, colors){
  const n = list.length; if (!n) return;
  const trunk = new THREE.InstancedMesh(new THREE.CylinderGeometry(.5, .7, 7*s, 6), new THREE.MeshStandardMaterial({color:'#7a5a3a'}), n);
  const crown = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(5.2*s, 1), new THREE.MeshStandardMaterial({roughness:.95, flatShading:true}), n);
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), col = new THREE.Color();
  list.forEach((p, i) => {
    const k = 0.8 + ((p[0]*7 + p[1]*13) % 10) / 22;
    M.compose(new THREE.Vector3(p[0]-CX, 3.5*s*k + 0.6, p[1]-CZ), q, new THREE.Vector3(k,k,k)); trunk.setMatrixAt(i, M);
    M.compose(new THREE.Vector3(p[0]-CX, 9*s*k + 0.6, p[1]-CZ), q, new THREE.Vector3(k,k*1.1,k)); crown.setMatrixAt(i, M);
    crown.setColorAt(i, col.set(colors[i % colors.length]));
  });
  trunk.castShadow = crown.castShadow = true; crown.receiveShadow = true; scene.add(trunk, crown);
}
const G1 = ['#3f8a4e','#4f9b55','#2f7a43','#5aa65a'], G2 = ['#6aa63c','#4f9b55','#e07a9a','#3f8a4e'];
trees(D.roadTrees, 0.5, G1); trees(D.beltTrees, 1.0, G1); trees(D.copTrees, 0.85, G2); trees(D.openTrees, 0.9, G1);
// common plot features: gazebo + play equipment
const cps = D.cops.map(c => c.c);
function gazebo(x, z){ const g = new THREE.Group();
  const base = new THREE.Mesh(new THREE.CylinderGeometry(7, 7, 1, 8), new THREE.MeshStandardMaterial({color:'#e8d6b0'})); base.position.y = 1.8; g.add(base);
  for (let i=0;i<6;i++){ const p = new THREE.Mesh(new THREE.CylinderGeometry(.4,.4,8,6), new THREE.MeshStandardMaterial({color:'#f6f1ea'})); p.position.set(6*Math.cos(i*Math.PI/3), 6, 6*Math.sin(i*Math.PI/3)); p.castShadow = true; g.add(p); }
  const roof = new THREE.Mesh(new THREE.ConeGeometry(9, 5, 8), new THREE.MeshStandardMaterial({color:'#b5452f'})); roof.position.y = 12.5; roof.castShadow = true; g.add(roof);
  g.position.set(x-CX, 0, z-CZ); scene.add(g); }
function play(x, z){ const cols = ['#f2c14e','#e0723c','#3e8fb0','#e07a9a'];
  cols.forEach((c, i) => { const b = new THREE.Mesh(new THREE.BoxGeometry(4, 3 + i*1.5, 4), new THREE.MeshStandardMaterial({color:c})); b.position.set(x-CX + (i%2)*8 - 4, 3 + i*.75, z-CZ + Math.floor(i/2)*8 - 4); b.castShadow = true; scene.add(b); }); }
// amenities in every open space (same places as amenities.py / the 2D master plan)
const mat = c => new THREE.MeshStandardMaterial({color:c, roughness:.85});
function box(x, z, w, h, d, c, y=1.4, rot=0){ const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(c)); m.position.set(x-CX, y + h/2, z-CZ); m.rotation.y = -rot*Math.PI/180; m.castShadow = m.receiveShadow = true; scene.add(m); return m; }
function disc(x, z, r, c, y=1.45, h=.3){ const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 32), mat(c)); m.position.set(x-CX, y + h/2, z-CZ); m.receiveShadow = true; scene.add(m); return m; }
function bench(x, z, rot){ box(x, z, 10, 1.2, 3, '#8a5a36', 2.4, rot); box(x, z, 10, 3, .8, '#6b4428', 3.4, rot); }
function flowers(x, z, r){ disc(x, z, r, '#6daa55', 1.5, .8); ['#f29bb0','#f6d04d','#ffffff','#e8743b'].forEach((c,i)=>{ const a=i*1.57; disc(x+Math.cos(a)*r*.45, z+Math.sin(a)*r*.45, r*.3, c, 2.3, .6); }); }
// 2 garden: fountain, flower beds, gazebo, benches
disc(372, 470, 9, '#ebd9b4'); disc(372, 470, 6.5, '#6ec1e4', 1.8, .4); disc(372, 470, 1.6, '#dff4fb', 1.8, 5);
[[-22,-10],[22,-10],[-22,10],[22,10]].forEach(([dx,dz]) => { const a = 26*Math.PI/180; flowers(372 + dx*Math.cos(a) - dz*Math.sin(a), 470 + dx*Math.sin(a) + dz*Math.cos(a), 6); });
gazebo(404, 452); bench(334, 452, 26); bench(392, 494, 26); bench(418, 478, 116);
// 3 yoga deck with mats
box(944, 414, 52, .8, 28, '#d9b48a', 1.4, 31);
['#7fb3d5','#f29bb0','#9bcb7e','#f6d04d'].forEach((c,i) => { for (const j of [-1,1]){ const lx = -16.5 + i*11, lz = j*5.5, a = 31*Math.PI/180;
  box(944 + lx*Math.cos(a) - lz*Math.sin(a), 414 + lx*Math.sin(a) + lz*Math.cos(a), 7, .3, 9, c, 2.2, 31); } });
// 4 open-air gym: rubber floor and equipment
slab([[986,446],[948,462],[968,491],[1007,475]], .5, '#d9825b', 1.4);
[[963,462],[980,457],[972,478],[989,471]].forEach(([x,z]) => { box(x, z, 2, 9, 2, '#3b4a55', 1.9); box(x, z, 12, 1.2, 1.2, '#3b4a55', 9, -23); });
// 5 kids' play: soft floor, slide, swings, sand pit, see-saw
play(1030, 540); disc(1060, 572, 8, '#e8d3a6'); box(1015, 522, 14, 6, 4, '#3e8fb0', 1.4, 48); box(1070, 586, 12, 1.2, 2, '#e07a9a', 2.4, 48);
// 6 walking track
for (let i = 0; i < 12; i++){ const t = i/11; box(992 + 49*t, 541 + 78*t, 9, .3, 5, '#ebd9b4', 1.4, 57); }
[0.1,0.35,0.6,0.85].forEach(t => flowers(998 + 49*t, 538 + 78*t, 3.5));
// 7 multipurpose ground with stage, 8 temple
box(582, 690, 100, .3, 52, '#b7db9f', 1.4, 60); box(612, 738, 28, 3, 12, '#c9a96b', 1.4, 60);
{ const tx = 548, tz = 752; box(tx, tz, 22, 12, 18, '#f3e4c4', 1.4); const sh = new THREE.Mesh(new THREE.ConeGeometry(8, 18, 4), mat('#e8743b')); sh.position.set(tx-CX, 22.4, tz-CZ); sh.rotation.y = Math.PI/4; sh.castShadow = true; scene.add(sh);
  const fl = new THREE.Mesh(new THREE.ConeGeometry(1.4, 4, 3), mat('#e8743b')); fl.position.set(tx-CX+2, 34, tz-CZ); fl.rotation.z = -Math.PI/2; scene.add(fl); box(tx, tz, .5, 6, .5, '#8e3422', 30); }
// 9 sit-out and 10 landscaped corners
flowers(481, 537, 4.5); bench(472, 544, 29); bench(489, 528, 114);
flowers(358, 548, 4.2); bench(363, 556, 30); flowers(483, 619, 4.2); bench(476, 609, -30);
// 11 street lights
for (const [x, z] of D.lights){ box(x, z, .7, 14, .7, '#4a4f55', .6); const l = new THREE.Mesh(new THREE.SphereGeometry(1.3, 8, 6), new THREE.MeshStandardMaterial({color:'#fff4c2', emissive:'#f6b940', emissiveIntensity:.7})); l.position.set(x-CX, 15.4, z-CZ); scene.add(l); }
// grand entry gate
{ const g = new THREE.Group(); const stone = new THREE.MeshStandardMaterial({color:'#ead7ae', roughness:.7}), bronze = new THREE.MeshStandardMaterial({color:'#b08d57', roughness:.5, metalness:.3});
  for (const sx of [-1, 1]){
    const p = new THREE.Mesh(new THREE.BoxGeometry(7, 30, 7), stone); p.position.set(sx*21, 15, 0); p.castShadow = true; g.add(p);
    const cap = new THREE.Mesh(new THREE.BoxGeometry(9, 2.5, 9), bronze); cap.position.set(sx*21, 31, 0); g.add(cap);
    const lamp = new THREE.Mesh(new THREE.SphereGeometry(2.4, 12, 8), new THREE.MeshStandardMaterial({color:'#f6b940', emissive:'#f6b940', emissiveIntensity:.6})); lamp.position.set(sx*21, 34.5, 0); g.add(lamp); }
  const beam = new THREE.Mesh(new THREE.BoxGeometry(50, 5, 5), stone); beam.position.set(0, 26, 0); beam.castShadow = true; g.add(beam);
  const arch = new THREE.Mesh(new THREE.TorusGeometry(17.5, 1.6, 8, 32, Math.PI), stone); arch.position.set(0, 14, 0); g.add(arch);
  // sign board with project name, facing outward (towards +z)
  const c = document.createElement('canvas'); c.width = 1024; c.height = 200; const x = c.getContext('2d');
  x.fillStyle = '#0e4d4a'; x.fillRect(0,0,1024,200); x.strokeStyle = '#b08d57'; x.lineWidth = 10; x.strokeRect(5,5,1014,190);
  x.font = '700 110px FONTFAM'; x.fillStyle = '#f6b940'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(D.brand, 512, 108);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const sign = new THREE.Mesh(new THREE.BoxGeometry(34, 6.6, 1), [stone, stone, stone, stone, new THREE.MeshBasicMaterial({map:t}), stone]);
  sign.position.set(0, 26, 3); g.add(sign);
  const cabin = new THREE.Mesh(new THREE.BoxGeometry(10, 9, 10), new THREE.MeshStandardMaterial({color:'#f6efe0'})); cabin.position.set(36, 5, 4); cabin.castShadow = true; g.add(cabin);
  const croof = new THREE.Mesh(new THREE.ConeGeometry(9, 5, 4), new THREE.MeshStandardMaterial({color:'#b5452f'})); croof.position.set(36, 12, 4); croof.rotation.y = Math.PI/4; g.add(croof);
  g.position.set(gx - CX, 0, gy - CZ + 8); scene.add(g);
  for (const sx of [-1, 1]) for (let i = 0; i < 6; i++){ // palms along the approach road
    const tr = new THREE.Mesh(new THREE.CylinderGeometry(.6, .9, 18, 6), new THREE.MeshStandardMaterial({color:'#8a6a48'})); tr.position.set(gx - CX + sx*32, 9, gy - CZ + 30 + i*26); tr.castShadow = true; scene.add(tr);
    const cr = new THREE.Mesh(new THREE.IcosahedronGeometry(6, 0), new THREE.MeshStandardMaterial({color:'#3f8a4e', flatShading:true})); cr.position.set(gx - CX + sx*32, 19, gy - CZ + 30 + i*26); cr.scale.y = .55; cr.castShadow = true; scene.add(cr); }
}
// lights and camera
scene.add(new THREE.HemisphereLight('#ffffff', '#7da36a', 0.9));
const sun = new THREE.DirectionalLight('#fff2dc', 2.4); sun.position.set(-420, 620, 380); sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096); Object.assign(sun.shadow.camera, {left:-650, right:650, top:650, bottom:-650, near:10, far:2000}); sun.shadow.bias = -0.0004;
scene.add(sun);
const cam = new THREE.PerspectiveCamera(32, W/H, 5, 5000);
cam.position.set(CAMX, CAMY, CAMZ); cam.lookAt(LOOKX, 0, LOOKZ);
r.render(scene, cam);
window.__done = true;
</script></body></html>"""

FONT = {"en": "Poppins", "hi": "Hind", "gu": "'Hind Vadodara'"}[lang]

def render(out, cam=(90, 610, 1050), look=(60, 95), size=(2400, 1500)):
    html = (HTML.replace("THREE_URL", "file://" + os.path.join(ROOT, "assets/vendor/three.module.js"))
                .replace("DATA", json.dumps(data)).replace("FONTFAM", FONT)
                .replace("CAMX", str(cam[0])).replace("CAMY", str(cam[1])).replace("CAMZ", str(cam[2]))
                .replace("LOOKX", str(look[0])).replace("LOOKZ", str(look[1])))
    hp = "/tmp/scene3d.html"; open(hp, "w").write(html)
    with sync_playwright() as p:
        exe = os.environ.get("CHROMIUM_PATH", "/opt/pw-browsers/chromium")
        b = p.chromium.launch(executable_path=exe, args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": size[0], "height": size[1]})
        pg.on("console", lambda m: print("console:", m.text) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: print("pageerror:", e))
        pg.goto("file://" + hp); pg.wait_for_function("window.__done === true", timeout=300000)
        pg.screenshot(path=out); b.close()
    print("wrote", out)

if __name__ == "__main__":
    name = f"masterplan_3d_{lang}{'_homes' if homes else ''}.png"
    render(os.path.join(ROOT, "assets/brochure", name))
