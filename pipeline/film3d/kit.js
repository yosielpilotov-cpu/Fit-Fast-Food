// Label Decoder in 3D (own code + three.js). Every frame comes from t alone: window.frame(shot, t) -> jpeg data URL
import * as T from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { TTFLoader } from 'three/addons/loaders/TTFLoader.js';
import { Font } from 'three/addons/loaders/FontLoader.js';
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js';
const B = 60 / 110, W = 1080, H = 1920, PINK = '#e59fa2', DEEP = '#db858f', INK = '#383335', RED = '#e03833';
// extended palette (owner, 2026-12-21): [wall, floor] pairs for set(...PAL.x); brand pink stays the anchor
const PAL = { pink: ['#f6c3c4', '#f8cfcd'], mint: ['#a5dcc6', '#b5e4d1'], lilac: ['#c6b3ec', '#d2c2f1'], peach: ['#ffb08a', '#ffbf9d'], sky: ['#8fc9ec', '#a4d5f1'], mango: ['#efb93a', '#f4c552'], cream: ['#fff1df', '#fff5e8'], berry: ['#b8365c', '#c4466a'], plum: ['#3d2434', '#4a2c3e'] };
const data = await (await fetch(window.DATA || 'data_k.json')).json(); const KEYS = new Set(data.keys);   // per-episode captions: window.DATA set in the episode's html
await document.fonts.load('700 60px Pop');
const font = new Font(await new TTFLoader().loadAsync('Poppins-Bold.ttf'));
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), io = (x) => (x = cl(x), x * x * x * (x * (6 * x - 15) + 10)), out = (x) => 1 - (1 - cl(x)) ** 3;
const back = (x) => (x = cl(x), 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2), P = (t, a, b, e = io) => e((t - a) / (b - a)), mix = (a, b, p) => a + (b - a) * p;
const rnd = (n) => { const s = Math.sin(n * 127.1 + 3.3) * 43758.5453; return s - Math.floor(s); };
const R = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(W, H, false);
R.shadowMap.enabled = true; R.shadowMap.type = T.VSMShadowMap; R.toneMapping = T.NeutralToneMapping; R.toneMappingExposure = 1.12;
const env = new T.PMREMGenerator(R).fromScene(new RoomEnvironment(), .04).texture;
const mat = (c, o = {}) => new T.MeshPhysicalMaterial({ color: c, roughness: .5, ...o });
const canvasTex = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = new T.CanvasTexture(c); x.colorSpace = T.SRGBColorSpace; x.anisotropy = 8; return { c, g: c.getContext('2d'), x }; };
const mesh = (g, m, p = [0, 0, 0], par, cast = true) => { const o = new T.Mesh(g, m); o.position.set(...p); o.castShadow = cast; o.receiveShadow = true; par?.add(o); return o; };
const lathe = (pts, n = 96) => new T.LatheGeometry(pts.map((p) => new T.Vector2(...p)), n);
const smooth = (pts, n = 60) => new T.SplineCurve(pts.map((p) => new T.Vector2(...p))).getPoints(n).map((p) => [Math.max(0, p.x), p.y]);

function set(bg = '#f6c3c4', floor = '#f8cfcd', o = {}) {   // seamless studio: floor curves up into the wall
  const s = new T.Scene(); s.background = new T.Color(bg); s.environment = env; s.environmentIntensity = o.env ?? .42;
  const pts = []; for (let i = 0; i <= 24; i++) { const a = i / 24 * Math.PI / 2; pts.push([-3 - 2.2 * Math.sin(a), 2.2 - 2.2 * Math.cos(a)]); }
  const prof = [[7, 0], ...pts, [-5.2, 12]], v = [], ix = [];
  prof.forEach(([z, y]) => v.push(-14, y, z, 14, y, z)); for (let i = 0; i < prof.length - 1; i++) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(v, 3)); g.setIndex(ix); g.computeVertexNormals();
  mesh(g, mat(floor, { roughness: .75, side: T.DoubleSide }), [0, 0, 0], s, false);
  const k = new T.SpotLight('#fff1e0', o.key ?? 95, 0, .55, .7, 2); k.position.set(-3.2, 5.4, 4.2); k.target.position.set(0, .5, 0); k.castShadow = true;
  k.shadow.mapSize.set(1536, 1536); k.shadow.radius = 7; k.shadow.blurSamples = 16; k.shadow.bias = -.0004; k.shadow.camera.near = 2; k.shadow.camera.far = 14; s.add(k, k.target);
  const r = new T.DirectionalLight('#ffd9e0', .9); r.position.set(4, 3, -3); s.add(r); s.key = k; return s;
}
const blob = (() => { const { g, x } = canvasTex(256, 256), q = g.createRadialGradient(128, 128, 10, 128, 128, 128); q.addColorStop(0, 'rgba(90,30,35,.62)'); q.addColorStop(.55, 'rgba(90,30,35,.25)'); q.addColorStop(1, 'rgba(90,30,35,0)'); g.fillStyle = q; g.fillRect(0, 0, 256, 256); return x; })();
const contact = (r, par, p = [0, 0, 0]) => { const m = new T.Mesh(new T.PlaneGeometry(r * 2, r * 2), new T.MeshBasicMaterial({ map: blob, transparent: true, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.position.set(p[0], p[1] + .004, p[2]); par.add(m); return m; };

// ---------- props ----------
function mug(color = PINK) {
  const g = new T.Group(), m = mat(color, { roughness: .22, clearcoat: 1, clearcoatRoughness: .08 });
  mesh(lathe([...smooth([[.02, .015], [.34, .015], [.44, .05], [.52, .22], [.56, .55], [.58, .93]], 40), [.578, .955], [.565, .967], [.545, .965], [.532, .95], ...smooth([[.53, .92], [.51, .5], [.45, .16], [.3, .08], [0, .08]], 30)]), Object.assign(m, { side: T.DoubleSide }), [0, 0, 0], g);
  const c = new T.CatmullRomCurve3([[.5, .78], [.68, .82], [.86, .74], [.9, .52], [.8, .32], [.62, .23], [.46, .24]].map(([x, y]) => new T.Vector3(x, y, 0)));
  const h = mesh(new T.TubeGeometry(c, 60, .068, 20), m, [0, 0, 0], g); h.scale.z = 1.35;
  const tx = canvasTex(256, 256); g.tx = tx; g.top = mesh(new T.CircleGeometry(.525, 64), mat('#fff', { map: tx.x, roughness: .16, clearcoat: .6 }), [0, .82, 0], g, false); g.top.rotation.x = -Math.PI / 2;
  // meniscus / foam line
  g.ring = mesh(new T.TorusGeometry(.517, .012, 10, 80), mat('#b98a63', { roughness: .4 }), [0, .822, 0], g, false); g.ring.rotation.x = Math.PI / 2; contact(.86, g); return g;
}
const DARK = [44, 22, 12], LAT = [198, 150, 108], CRE = [250, 238, 218];
function coffee(m, t, p, src = [0, 0]) {   // p 0..1 how much creamer is in; swirling arms spread from the pour point
  const { c, g, x } = m.tx, n = c.width, im = g.createImageData(n, n), d = im.data;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const u = i / n * 2 - 1, v = j / n * 2 - 1, dx = u - src[0], dy = v - src[1], r = Math.hypot(dx, dy), a = Math.atan2(dy, dx) + 3.4 * r - t * 1.5;
    const w = .5 + .5 * Math.sin(a * 3 + 2.2 * Math.sin(r * 9 - t * 2.3) + 1.4 * Math.sin(a * 5 + r * 4)), front = cl((p * 1.9 - r) * 2.6 + .15);
    const arm = front * w * w * (1 - .75 * p) * (p > 0 ? 1 : 0), core = p > 0 && p < 1 ? Math.exp(-r * r * 40) : 0, base = cl(p * 1.05), k = (j * n + i) * 4;
    for (let q = 0; q < 3; q++) { let z = mix(DARK[q], LAT[q], base); z = mix(z, CRE[q], cl(arm * .85 + core * .8)); d[k + q] = z * (1 - .16 * cl((Math.hypot(u, v) - .75) * 4)); } d[k + 3] = 255;
  }
  g.putImageData(im, 0, 0); x.needsUpdate = true;
}
const LW = 3072, LH = 1050, RB = .5, LAB = canvasTex(LW, LH); const FX = LW * .25, BX = LW * .75;   // front / back panel centres
const ROWS = [['Water, sugar,', 292, 0], ['vegetable oil,', 382, 0], ['Sodium caseinate', 500, 1], ['(a milk derivative),', 582, 0], ['Dipotassium phosphate,', 700, 1], ['natural flavor, salt.', 790, 0]];
function drawLabel(h1 = 0, h2 = 0) {
  const { g, x } = LAB; g.fillStyle = '#e59fa2'; g.fillRect(0, 0, LW, LH); g.fillStyle = '#fff6ef'; g.fillRect(0, 0, LW, 26); g.fillRect(0, LH - 26, LW, 26); g.textAlign = 'center';
  g.fillStyle = '#fff'; g.font = '700 200px Pop'; g.fillText('COFFEE', FX, 270); g.fillText('CREAMER', FX, 460); g.font = '700 92px Pop'; g.fillStyle = '#8f4a52'; g.fillText('vanilla', FX, 575);
  g.fillStyle = '#4d9e57'; g.beginPath(); g.roundRect(FX - 430, 665, 860, 230, 115); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 12; g.stroke(); g.fillStyle = '#fff'; g.font = '700 132px Pop'; g.fillText('NON-DAIRY', FX, 828);
  g.fillStyle = '#fffdfa'; g.beginPath(); g.roundRect(BX - 560, 80, 1120, 890, 40); g.fill(); g.strokeStyle = INK; g.lineWidth = 9; g.stroke();
  g.fillStyle = INK; g.font = '700 88px Pop'; g.fillText('INGREDIENTS', BX, 182); g.fillRect(BX - 500, 208, 1000, 8);
  for (const [s, y, k] of ROWS) { g.font = `700 ${y === 700 ? 76 : k ? 86 : 68}px Pop`; const w = g.measureText(s).width, p = y === 500 ? h1 : y === 700 ? h2 : 0;
    if (p > 0) { g.fillStyle = '#f3b0b5'; g.beginPath(); g.roundRect(BX - w / 2 - 22, y - 78, (w + 44) * p, 104, 20); g.fill(); } g.fillStyle = k ? INK : '#8d8587'; g.fillText(s, BX, y); }
  x.needsUpdate = true;
}
function bottle(open = false) {
  const g = new T.Group(), body = mat('#fff3e2', { roughness: .3, clearcoat: .7, clearcoatRoughness: .2 });
  mesh(lathe([[0, .01], [.42, .01], ...smooth([[.455, .02], [.49, .05], [.497, .1], [.497, 1.25], [.49, 1.42], [.42, 1.62], [.27, 1.78], [.205, 1.88], [.2, 2.0]], 60), [.16, 2.0], [.15, 1.9]]), body, [0, 0, 0], g);
  const l = mesh(new T.CylinderGeometry(RB, RB, 1.05, 128, 1, true), mat('#fff', { map: LAB.x, roughness: .42, clearcoat: .35 }), [0, .72, 0], g); l.rotation.y = 0;
  const cap = mat(DEEP, { roughness: .35, clearcoat: .5 }); mesh(lathe([[.15, 1.93], [.245, 1.93], [.255, 1.95], [.255, 2.13], [.24, 2.15], [.1, 2.16], [.085, 2.23], [.06, 2.23], [.06, 2.1]]), cap, [0, 0, 0], g);
  for (let i = 0; i < 40; i++) { const a = i / 40 * Math.PI * 2, r = mesh(new T.BoxGeometry(.012, .15, .016), cap, [.256 * Math.cos(a), 2.04, .256 * Math.sin(a)], g, false); r.rotation.y = -a; }
  const lid = new T.Group(); lid.position.set(-.235, 2.15, 0); g.add(lid); mesh(lathe([[0, .1], [.21, .1], [.245, .07], [.245, 0], [.235, 0]]), Object.assign(cap.clone(), { side: T.DoubleSide }), [.235, 0, 0], lid); lid.rotation.z = open ? 2.2 : 0;
  g.lab = l; return g;   // front of the label faces +z after face(g, 0), the ingredient panel after face(g, 1)
}
const face = (b, p) => { b.rotation.y = (p * Math.PI) - Math.PI / 2; };   // CylinderGeometry u=.25 sits at +x
function glassMat() { return mat('#ffffff', { transparent: true, opacity: .2, roughness: .03, clearcoat: 1, side: T.DoubleSide, depthWrite: false, envMapIntensity: 2.2 }); }
function text3(s, size, depth, m, par, y = 0, z = 0) { const g = new TextGeometry(s, { font, size, depth, curveSegments: 10, bevelEnabled: true, bevelThickness: .018, bevelSize: .012, bevelSegments: 4 }); g.computeBoundingBox(); const b = g.boundingBox; g.translate(-(b.min.x + b.max.x) / 2, 0, 0); return mesh(g, m, [0, y, z], par); }

// ---------- overlay ----------
const outC = document.createElement('canvas'); outC.width = W; outC.height = H; const G = outC.getContext('2d', { willReadFrequently: false });
const rr = (x, y, w, h, r) => { G.beginPath(); G.roundRect(x, y, w, h, r); G.fill(); };
function pill(s, x, y, size, col, p = 1, fg = '#fff', rot = 0) { if (p <= 0) return; G.save(); G.translate(x, y); G.rotate(rot); G.scale(p, p); G.font = `700 ${size}px Pop`; const w = G.measureText(s).width; G.shadowColor = 'rgba(90,30,40,.35)'; G.shadowBlur = 26; G.shadowOffsetY = 10; G.fillStyle = col; rr(-w / 2 - size * .55, -size * .85, w + size * 1.1, size * 1.7, size * .85); G.shadowColor = 'transparent'; G.fillStyle = fg; G.textAlign = 'center'; G.fillText(s, 0, size * .35); G.restore(); }
function captions(t) {
  let cur; for (const pg of data.pages) if (t >= pg[1][0]) cur = pg; if (!cur || t > cur[2]) return;
  const [s, ts] = cur, size = 84; G.font = `700 ${size}px Pop`; G.textAlign = 'left'; const lines = [[]]; let w0 = 0; const sp = G.measureText(' ').width;
  for (const w of s.split(' ')) { const w1 = G.measureText(w).width; if (w0 + w1 > (s.length > 40 ? 880 : 1000) && lines.at(-1).length) { lines.push([]); w0 = 0; } lines.at(-1).push([w, w1]); w0 += w1 + sp; }
  const lh = size * 1.28, y0 = 1450 - (lines.length - 1) * lh / 2; let k = 0;
  lines.forEach((ln, i) => { let x = W / 2 - (ln.reduce((a, w) => a + w[1] + sp, 0) - sp) / 2; const y = y0 + i * lh;
    for (const [w, ww] of ln) { if (t >= ts[k]) { const p = .6 + .4 * back((t - ts[k] + .03) / .15), key = KEYS.has(w.replace(/[?.,"!:]/g, '').toUpperCase()); G.save(); G.translate(x + ww / 2, y - size * .35); G.scale(p, p);
      if (key) { G.shadowColor = 'rgba(90,30,40,.3)'; G.shadowBlur = 16; G.shadowOffsetY = 6; G.fillStyle = DEEP; rr(-ww / 2 - 12, -size * .6, ww + 24, size * 1.22, 18); G.shadowColor = 'transparent'; G.fillStyle = '#fff'; } else { G.lineWidth = 14; G.lineJoin = 'round'; G.strokeStyle = 'rgba(255,248,246,.95)'; G.strokeText(w, -ww / 2, size * .35); G.fillStyle = INK; }
      G.fillText(w, -ww / 2, size * .35); G.restore(); } x += ww + sp; k++; } });
}
const cam = new T.PerspectiveCamera(26, W / H, .1, 60); cam.setViewOffset(W, H, 0, 90, W, H);
function shoot(keys, t) {   // keys: [t, look, dir, wide]
  let a = keys[0], b = a, p = 0; for (let i = 0; i < keys.length - 1; i++) if (t >= keys[i][0]) { a = keys[i]; b = keys[i + 1]; p = io((t - a[0]) / (b[0] - a[0])); }
  const L = a[1].map((v, i) => mix(v, b[1][i], p)), D = new T.Vector3(...a[2].map((v, i) => mix(v, b[2][i], p))).normalize(), w = mix(a[3], b[3], p), dist = w / 2 / (Math.tan(cam.fov * Math.PI / 360) * W / H);
  const ro = mix(a[4] || 0, b[4] || 0, p); cam.up.set(Math.sin(ro), Math.cos(ro), Math.abs(D.y) > .95 ? -1 : 0); cam.position.set(L[0], L[1], L[2]).addScaledVector(D, dist); cam.lookAt(...L); cam.updateMatrixWorld();
}
const proj = (x, y, z) => { const v = new T.Vector3(x, y, z).project(cam); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; };



// ---------- situational places (owner, 2026-12-21): a 3D room rendered once, blurred like a real lens, behind a real 3D table ----------
function woodTex(base = [186, 126, 78], planks = 5) {
  const { c, g, x } = canvasTex(1024, 1024), im = g.createImageData(1024, 1024), d = im.data, ph = 1024 / planks;
  for (let j = 0; j < 1024; j++) for (let i = 0; i < 1024; i++) { const p = Math.floor(j / ph), e = (j % ph) / ph, o = rnd(p + 3) * 900, u = i + o, w = 5 * Math.sin(u * .006 + p) + 3 * Math.sin(u * .017 + p * 2.1), gr = .5 + .5 * Math.sin((j + w * 2.2) * .42 + Math.sin(u * .01) * 1.6), fine = rnd(Math.floor((j + w) * 1.7) + p * 977) , gap = e < .012 || e > .988 ? .55 : 1, t = (.86 + .11 * gr + .07 * fine + .1 * (rnd(p + 41) - .5)) * gap, q = (j * 1024 + i) * 4; d[q] = base[0] * t; d[q + 1] = base[1] * t; d[q + 2] = base[2] * t; d[q + 3] = 255; }
  g.putImageData(im, 0, 0); x.wrapS = x.wrapT = T.RepeatWrapping; return x;
}
const WOOD = woodTex();
function backdrop(room, bulbs, { w = 2700, h = 1900, blur = 8, from = [0, 2.5, 10], look = [0, 2.1, -3], fov = 40 } = {}) {   // room -> blurred canvas texture with bokeh discs on the light bulbs
  const c2 = new T.PerspectiveCamera(fov, w / h, .1, 80); c2.position.set(...from); c2.lookAt(...look); c2.updateMatrixWorld(); R.setSize(w, h, false); R.render(room, c2);
  const a = document.createElement('canvas'); a.width = w; a.height = h; a.getContext('2d').drawImage(R.domElement, 0, 0); R.setSize(W, H, false);
  const { g, x } = canvasTex(w, h); g.filter = `blur(${blur}px)`; g.drawImage(a, -30, -30, w + 60, h + 60); g.filter = 'none'; g.globalCompositeOperation = 'screen';
  for (const [px, py, pz, r, col] of bulbs) { const v = new T.Vector3(px, py, pz).project(c2), X = (v.x + 1) / 2 * w, Y = (1 - v.y) / 2 * h, q = g.createRadialGradient(X, Y, r * .2, X, Y, r); q.addColorStop(0, col + 'dd'); q.addColorStop(.86, col + 'bb'); q.addColorStop(1, col + '00'); g.fillStyle = q; g.beginPath(); g.arc(X, Y, r, 0, 7); g.fill(); const z = g.createRadialGradient(X, Y, r, X, Y, r * 5); z.addColorStop(0, col + '44'); z.addColorStop(1, col + '00'); g.fillStyle = z; g.fillRect(X - r * 5, Y - r * 5, r * 10, r * 10); }
  g.globalCompositeOperation = 'source-over'; return x;
}
let CAFE = null;
function cafeRoom() {
  if (CAFE) return CAFE; const s = new T.Scene(); s.background = new T.Color('#2f5f57'); s.environment = env; s.environmentIntensity = .5; const M = (c, o) => mat(c, { roughness: .7, ...o }), bx = (w, h, d, m, p) => mesh(new T.BoxGeometry(w, h, d), m, p, s);
  const teal = M('#4f9c8d'), cream = M('#ffeeda'), wd = M('#f3dcc4', { map: WOOD }), dark = M('#5b3420'), pink = M('#eb9fa6'), steel = M('#d9dde0', { metalness: .85, roughness: .25 }), green = M('#3f8f57'), mango = M('#f2b13c');
  bx(30, 14, .3, teal, [0, 7, -7]); bx(30, .1, 14, M('#d9a679'), [0, -.05, 0]);
  for (let i = 0; i < 40; i++) for (let j = 0; j < 5; j++) bx(.6, .28, .06, (i * 7 + j * 3) % 9 === 0 ? pink : cream, [-12.6 + i * .64 + (j % 2) * .32, 1.75 + j * .32, -6.8]);   // tiles
  bx(8.6, 1.5, 1.2, wd, [-1.2, .75, -5]); bx(8.9, .13, 1.4, cream, [-1.2, 1.55, -5]); bx(4.6, 4.6, .1, new T.MeshBasicMaterial({ color: '#ffeecb' }), [-9, 3.6, -6.6]); bx(.12, 4.6, .16, cream, [-9, 3.6, -6.5]); bx(4.6, .12, .16, cream, [-9, 4, -6.5]); for (let i = 0; i < 9; i++) bx(.05, 1.3, .05, dark, [-5.2 + i * 1, .72, -4.38]);
  // espresso machine and grinder
  bx(1.9, 1.05, .9, steel, [-2.3, 2.2, -5.1]); bx(2.05, .16, 1, pink, [-2.3, 2.78, -5.1]); bx(1.5, .1, .8, dark, [-2.3, 1.72, -4.8]); for (const x of [-2.8, -1.9]) { mesh(new T.CylinderGeometry(.13, .1, .3, 20), dark, [x, 2.2, -4.55], s); mesh(new T.CylinderGeometry(.13, .1, .2, 20), cream, [x, 1.88, -4.55], s); } for (let i = 0; i < 6; i++) mesh(new T.CylinderGeometry(.13, .1, .2, 20), i % 2 ? pink : cream, [-3 + i * .29, 2.97, -5.1], s);
  mesh(new T.CylinderGeometry(.3, .16, .5, 20), M('#7a4a28', { transparent: true, opacity: .85 }), [-.6, 2.75, -5.1], s); bx(.45, .9, .45, dark, [-.6, 2.05, -5.1]);
  // pastry case, plants, shelves
  bx(1.9, .85, .8, M('#fff6ea', { emissive: '#ffd9a0', emissiveIntensity: .5 }), [1.7, 2.05, -5]); for (let i = 0; i < 5; i++) mesh(new T.SphereGeometry(.15, 16, 12), i % 2 ? mango : M('#b56a35'), [1.05 + i * .33, 1.95, -4.5], s);
  for (const [y, x0] of [[3.95, -4.6], [4.95, -4.6]]) { bx(5.6, .1, .55, wd, [-2.4, y, -6.55]); for (let i = 0; i < 12; i++) { const m = [cream, pink, mango, M('#c6b3ec'), green, M('#ffb08a')][Math.floor(rnd(i + y * 9) * 6)], h = .28 + .34 * rnd(i * 3 + y); mesh(new T.CylinderGeometry(.14, .14, h, 18), m, [x0 - .25 + i * .44, y + .05 + h / 2, -6.5], s); } }
  bx(2.9, 2.2, .1, M('#2c2a2b'), [2.6, 4.6, -6.75]); bx(3.1, 2.4, .06, wd, [2.6, 4.6, -6.8]); for (let i = 0; i < 5; i++) { bx(1.1 + .5 * rnd(i), .07, .02, cream, [2.1, 5.2 - i * .34, -6.68]); bx(.3, .07, .02, mango, [3.6, 5.2 - i * .34, -6.68]); } bx(1.5, .16, .02, pink, [2.6, 5.5, -6.68]);
  // window with daylight on the right, plants
  bx(2.3, 4.6, .1, new T.MeshBasicMaterial({ color: '#fff3d8' }), [6.1, 3.5, -6.6]); bx(.1, 4.6, .16, cream, [6.1, 3.5, -6.5]); bx(2.3, .1, .16, cream, [6.1, 3.9, -6.5]);
  for (const [x, y, z, n] of [[4.5, 0, -5.4, 26], [-6.2, 0, -5, 26], [3.4, 1.6, -5, 10], [-4.6, 5.6, -6.4, 12]]) { mesh(new T.CylinderGeometry(.3 * (n > 20 ? 1.3 : .8), .22, .5, 20), pink, [x, y + .25, z], s); for (let i = 0; i < n; i++) { const l = mesh(new T.SphereGeometry(.2, 10, 8), green, [x + (rnd(i + x) - .5) * n * .055, y + .6 + rnd(i + 9 + x) * n * .075, z + (rnd(i + 5) - .5) * .7], s); l.scale.set(.5 + rnd(i), 1.5, .4); l.rotation.z = (rnd(i + 2) - .5) * 2.4; } }
  for (const x of [-3.6, -.9, 1.9]) { mesh(new T.CylinderGeometry(.32, .32, .1, 24), x < -2 ? mango : pink, [x, 1.05, -3.1], s); mesh(new T.CylinderGeometry(.04, .04, 1, 10), dark, [x, .5, -3.1], s); mesh(new T.CylinderGeometry(.3, .3, .05, 24), dark, [x, .03, -3.1], s); }
  const lamps = [-4.3, -1.7, .9, 3.5]; lamps.forEach((x, i) => { mesh(new T.CylinderGeometry(.015, .015, 3, 6), dark, [x, 7.7, -4], s); mesh(lathe([[.06, .5], [.14, .46], [.48, 0], [.45, 0]], 30), Object.assign((i % 2 ? pink : cream).clone(), { side: T.DoubleSide }), [x, 5.75, -4], s); const l = new T.PointLight('#ffc98a', 9, 0, 1.7); l.position.set(x, 5.6, -3.9); s.add(l); });
  const sun = new T.DirectionalLight('#fff0d6', 1.5); sun.position.set(5, 7, 4); s.add(sun);
  return (CAFE = backdrop(s, [...lamps.map((x) => [x, 5.72, -3.9, 46, '#ffd9a0']), [-6, 6.2, -6, 26, '#ffc98a'], [5.2, 5.9, -6, 30, '#fff0cf'], [6.7, 4.6, -6, 34, '#fff0cf'], [6.0, 2.6, -6, 28, '#ffe3b0']]));
}
function place(tex, o = {}) {   // the table everything stands on, with the blurred room behind it
  const s = new T.Scene(); s.background = new T.Color(o.far || '#d3a57c'); s.environment = env; s.environmentIntensity = o.env ?? .42;
  const bg = mesh(new T.PlaneGeometry(o.bw || 16.3, (o.bw || 16.3) * 1900 / 2700), new T.MeshBasicMaterial({ map: tex, toneMapped: false }), [o.bx || 0, o.by ?? 1.1, -9], s, false); bg.receiveShadow = false; s.bg = bg;
  const wt = WOOD.clone(); wt.repeat.set(.5, .5); wt.needsUpdate = true; const top = mesh(new RoundedBoxGeometry(11, .3, 8.6, 5, .09), mat('#ffffff', { map: wt, roughness: .42, clearcoat: .35, clearcoatRoughness: .35 }), [0, -.15, 2.3], s, false); { const p = top.geometry.attributes.position, uv = top.geometry.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) * .42, p.getZ(i) * .42 + p.getY(i) * .42); }
  const k = new T.SpotLight('#ffe9cf', o.key ?? 105, 0, .55, .7, 2); k.position.set(-3.2, 5.4, 4.2); k.target.position.set(0, .5, 0); k.castShadow = true; k.shadow.mapSize.set(1536, 1536); k.shadow.radius = 7; k.shadow.blurSamples = 16; k.shadow.bias = -.0004; k.shadow.camera.near = 2; k.shadow.camera.far = 14; s.add(k, k.target);
  const r = new T.DirectionalLight('#ffd2a0', 1.5); r.position.set(4, 3, -4); s.add(r); return s;
}
const cafe = (o) => place(cafeRoom(), o);

// ---------- reusable from LD#5 on (dressing episode, 2026-12-22) ----------
function stream(col = '#fff4e4') {   // liquid ribbon along a curve, with travelling thickness ripples (moved here from film_k.js)
  const m = mesh(new T.BufferGeometry(), mat(col, { roughness: .18, clearcoat: 1 })); m.pour = (pts, t, r0 = .052, r1 = .032, flare = 14) => { const c = new T.CatmullRomCurve3(pts.map((p) => new T.Vector3(...p))), N = 80, K = 22, g = new T.TubeGeometry(c, N, 1, K), q = g.attributes.position, v = new T.Vector3(), o = [...Array(N + 1)].map((_, i) => c.getPointAt(i / N));
    for (let i = 0; i < q.count; i++) { const ri = Math.floor(i / (K + 1)), f = ri / N, k = mix(r0, r1, Math.sqrt(f)) * (1 + .09 * Math.sin(f * 24 - t * 26) + .05 * Math.sin(f * 41 - t * 37)) * (1 + (f > .95 ? (f - .95) * flare : 0)); v.fromBufferAttribute(q, i).sub(o[ri]).multiplyScalar(k).add(o[ri]); q.setXYZ(i, v.x, v.y, v.z); } g.computeVertexNormals(); m.geometry.dispose(); m.geometry = g; }; return m;
}
// generic wrap-around label: front panel at u=.25, ingredient panel at u=.75 (same layout as the creamer label)
// rows: [text, y, key]; draw(hl) highlights key rows, hl = {rowIndex: progress 0..1}
function makeLabel({ lw = 3072, lh = 1050, bg = PINK, front, rows, size = 74, keySize = 84 }) {
  const L = canvasTex(lw, lh), fx = lw * .25, bx = lw * .75; L.lw = lw; L.lh = lh; L.bx = bx; L.rows = rows;
  L.draw = (hl = {}) => { const g = L.g; g.fillStyle = bg; g.fillRect(0, 0, lw, lh); g.fillStyle = '#fff6ef'; g.fillRect(0, 0, lw, 24); g.fillRect(0, lh - 24, lw, 24); g.textAlign = 'center'; front(g, fx, lw, lh);
    g.fillStyle = '#fffdfa'; g.beginPath(); g.roundRect(bx - 600, 70, 1200, 910, 40); g.fill(); g.strokeStyle = INK; g.lineWidth = 9; g.stroke(); g.fillStyle = INK; g.font = '700 86px Pop'; g.fillText('INGREDIENTS', bx, 170); g.fillRect(bx - 520, 196, 1040, 8);
    rows.forEach(([s, y, k], i) => { g.font = `700 ${k ? keySize : size}px Pop`; const w = g.measureText(s).width, p = hl[i] || 0; if (p > 0) { g.fillStyle = '#f3b0b5'; g.beginPath(); g.roundRect(bx - w / 2 - 22, y - 76, (w + 44) * p, 102, 20); g.fill(); } g.fillStyle = k ? INK : '#8d8587'; g.fillText(s, bx, y); }); L.x.needsUpdate = true; };
  return L;
}
// tall salad-dressing bottle: clear plastic, amber dressing with herb flecks, wrap label, pink flip cap
function dressingBottle(L, { fill = '#e9a23b' } = {}) {
  const g = new T.Group(), R0 = .43, H0 = .92, CY = .74, fl = canvasTex(512, 512); fl.g.fillStyle = fill; fl.g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 900; i++) { fl.g.fillStyle = ['#7c8f2c', '#5d6b1f', '#b5341f', '#f7e6c0'][i % 4]; const r = 1 + 3 * rnd(i + 3); fl.g.beginPath(); fl.g.ellipse(512 * rnd(i), 512 * rnd(i + 700), r * 1.8, r, rnd(i + 9) * 3, 0, 7); fl.g.fill(); }
  const prof = [[0, .01], [.4, .01], ...smooth([[.425, .02], [.44, .06], [.445, .12], [.445, 1.3], [.43, 1.48], [.33, 1.72], [.2, 1.95], [.17, 2.1], [.17, 2.22]], 60), [.14, 2.22]];
  mesh(lathe(prof), glassMat(), [0, 0, 0], g, false);
  mesh(lathe([[0, .04], [.42, .04], [.425, 1.28], [.41, 1.46], [.31, 1.68], [.24, 1.78], [0, 1.78]]), mat('#ffffff', { map: fl.x, roughness: .12, clearcoat: 1, transparent: true, opacity: .93 }), [0, 0, 0], g);
  g.lab = mesh(new T.CylinderGeometry(R0 + .012, R0 + .012, H0, 128, 1, true), mat('#fff', { map: L.x, roughness: .42, clearcoat: .35 }), [0, CY, 0], g);
  const cap = mat(DEEP, { roughness: .35, clearcoat: .5 }); mesh(lathe([[.16, 2.16], [.205, 2.16], [.215, 2.19], [.215, 2.42], [.19, 2.45], [.07, 2.47], [.06, 2.55], [.035, 2.55], [.035, 2.4]]), cap, [0, 0, 0], g);
  for (let i = 0; i < 32; i++) { const a = i / 32 * Math.PI * 2, r = mesh(new T.BoxGeometry(.012, .16, .016), cap, [.216 * Math.cos(a), 2.3, .216 * Math.sin(a)], g, false); r.rotation.y = -a; }
  contact(.8, g); g.R = R0 + .012; g.H = H0; g.CY = CY; g.L = L; g.spout = 2.55; return g;   // face(g, 1) shows the ingredient panel
}
const labelY = (b, py) => b.CY + (b.L.lh / 2 - py + 28) * (b.H / b.L.lh);   // world y of a label text row
function magnifier() {   // brass loupe with a live zoom of the label behind it: aim(x, y, z, bottle) after shoot()
  const mg = new T.Group(), lens = canvasTex(512, 512), met = mat('#3a3437', { metalness: .6, roughness: .25, clearcoat: 1 }), gold = mat('#e7b7a0', { metalness: 1, roughness: .2 });
  mesh(new T.TorusGeometry(.235, .026, 20, 80), gold, [0, 0, 0], mg); const h = new T.Group(); h.rotation.z = Math.PI / 4; mg.add(h); mesh(new T.CylinderGeometry(.02, .02, .1, 20), gold, [0, -.3, 0], h); mesh(new T.CapsuleGeometry(.038, .3, 8, 20), met, [0, -.52, 0], h);
  mesh(new T.CircleGeometry(.23, 64), new T.MeshBasicMaterial({ map: lens.x, toneMapped: false }), [0, 0, 0], mg, false); mesh(new T.RingGeometry(.17, .2, 40, 1, 1.9, .9), new T.MeshBasicMaterial({ color: '#fff', transparent: true, opacity: .75 }), [0, 0, .004], mg, false);
  mg.aim = (x, y, z, b) => { mg.visible = true; mg.position.set(x, y, z); const L = b.L, o = cam.position.clone().sub(b.position), d = new T.Vector3(x, y, z).sub(cam.position), RB = b.R, A = d.x * d.x + d.z * d.z, BB = 2 * (o.x * d.x + o.z * d.z), C = o.x * o.x + o.z * o.z - RB * RB, D = BB * BB - 4 * A * C, k = D > 0 ? (-BB - Math.sqrt(D)) / (2 * A) : 1, hx = o.x + d.x * k, hy = o.y + d.y * k, hz = o.z + d.z * k, px = L.lw / (2 * Math.PI), cx = L.lw * (.25 + (b.rotation.y + Math.PI / 2) / (2 * Math.PI)) + Math.atan2(hx, hz) * px, cy = L.lh / 2 - (hy - b.CY) * (L.lh / b.H), r = .23 * (L.lw / (2 * Math.PI * RB)) / 1.5;
    const g = lens.g; g.fillStyle = '#fff3e2'; g.fillRect(0, 0, 512, 512); const sx = ((cx - r) % L.lw + L.lw) % L.lw; g.drawImage(L.c, sx, cy - r, 2 * r, 2 * r, 0, 0, 512, 512); lens.x.needsUpdate = true; };
  return mg;
}
function saladBowl() {   // white bowl of greens, tomatoes and cucumber
  const g = new T.Group(); mesh(lathe([[0, .02], [.55, .02], ...smooth([[.62, .05], [.9, .22], [1.12, .5], [1.2, .62]], 20), [1.16, .63], ...smooth([[1.08, .52], [.85, .26], [.55, .12], [0, .1]], 20)]), mat('#fffaf6', { roughness: .2, clearcoat: 1, side: T.DoubleSide }), [0, 0, 0], g); contact(1.4, g);
  const greens = [mat('#6aa84f', { roughness: .55, sheen: .6 }), mat('#93c45c', { roughness: .55 }), mat('#4d8a3a', { roughness: .55 })], leaf = new T.SphereGeometry(.26, 18, 12);
  for (let i = 0; i < 46; i++) { const a = rnd(i) * 6.283, r = Math.sqrt(rnd(i + 50)) * .92, l = mesh(leaf, greens[i % 3], [r * Math.cos(a), .42 + .22 * (1 - r) + .12 * rnd(i + 7), r * Math.sin(a)], g); l.scale.set(1.1, .22, .75); l.rotation.set((rnd(i + 2) - .5) * 1.4, a, (rnd(i + 4) - .5) * 1.2); }
  for (let i = 0; i < 7; i++) { const a = i * 2.4 + .4, r = .25 + .5 * rnd(i + 30); mesh(new T.SphereGeometry(.1, 20, 14), mat('#e0402f', { roughness: .18, clearcoat: 1 }), [r * Math.cos(a), .66 + .05 * rnd(i), r * Math.sin(a)], g); }
  for (let i = 0; i < 6; i++) { const a = i * 1.9 + 1, r = .2 + .55 * rnd(i + 60), c = mesh(new T.CylinderGeometry(.11, .11, .035, 24), mat('#cfe8a8', { roughness: .4 }), [r * Math.cos(a), .66, r * Math.sin(a)], g); c.rotation.set(.4 * rnd(i), 0, .5 * rnd(i + 1)); mesh(new T.TorusGeometry(.11, .012, 6, 30), mat('#3f7a2c'), [0, 0, 0], c, false).rotation.x = Math.PI / 2; }
  return g;
}
function vial() {   // small glass medicine vial with an aluminium crimp cap and a plain label (no real product)
  const g = new T.Group(); mesh(lathe([[0, .005], [.27, .005], ...smooth([[.29, .03], [.3, .1], [.3, .78], [.27, .88], [.16, .95], [.15, 1.0]], 30), [.13, 1.0]]), glassMat(), [0, 0, 0], g, false);
  mesh(lathe([[0, .03], [.285, .03], [.285, .7], [0, .7]]), mat('#eef7ff', { transparent: true, opacity: .5, roughness: .05, clearcoat: 1 }), [0, 0, 0], g);
  const l = canvasTex(512, 256); l.g.fillStyle = '#fff'; l.g.fillRect(0, 0, 512, 256); l.g.fillStyle = PINK; l.g.fillRect(0, 30, 512, 50); l.g.fillStyle = INK; for (let i = 0; i < 4; i++) l.g.fillRect(90, 115 + i * 30, 200 + 120 * rnd(i), 12);
  mesh(new T.CylinderGeometry(.305, .305, .38, 64, 1, true), mat('#fff', { map: l.x, roughness: .5 }), [0, .38, 0], g);
  mesh(new T.CylinderGeometry(.19, .19, .16, 48), mat('#cfd5da', { metalness: .9, roughness: .25 }), [0, 1.04, 0], g); mesh(new T.CylinderGeometry(.15, .15, .05, 48), mat('#8fc9ec', { roughness: .4 }), [0, 1.14, 0], g); contact(.45, g); return g;
}
function bacterium(col = '#b7e3a1') {   // friendly rod-shaped microbe (cartoon, not to scale) with eyes and a wavy tail
  const g = new T.Group(), m = mat(col, { roughness: .35, clearcoat: .6, sheen: 1 }); g.body = mesh(new T.CapsuleGeometry(.16, .42, 10, 24), m, [0, 0, 0], g); g.body.rotation.z = Math.PI / 2;
  for (const z of [-.06, .06]) { mesh(new T.SphereGeometry(.045, 16, 12), mat('#fff', { roughness: .2 }), [.27, .06, z + .1], g); mesh(new T.SphereGeometry(.024, 12, 8), mat('#2b2426', { roughness: .2 }), [.3, .065, z + .12], g); }
  const c = new T.CatmullRomCurve3([...Array(8)].map((_, i) => new T.Vector3(-.36 - i * .07, .04 * Math.sin(i * 1.6), 0))); g.tail = mesh(new T.TubeGeometry(c, 30, .014, 8), m, [0, 0, 0], g); return g;
}
let KITCHEN = null;
function kitchenRoom() {   // home kitchen: mint cabinets, subway tiles, window, hood, open shelf, plants, lamps
  if (KITCHEN) return KITCHEN; const s = new T.Scene(); s.background = new T.Color('#e9efe9'); s.environment = env; s.environmentIntensity = .55; const M = (c, o) => mat(c, { roughness: .6, ...o }), bx = (w, h, d, m, p) => mesh(new T.BoxGeometry(w, h, d), m, p, s);
  const mint = M('#8fcfb5'), cream = M('#fff6ea'), tile = M('#fbfbf7', { roughness: .3, clearcoat: .5 }), wd = M('#f3dcc4', { map: WOOD }), steel = M('#d9dde0', { metalness: .85, roughness: .25 }), pink = M('#eb9fa6'), green = M('#4f9a5a'), mango = M('#f2c23c'), dark = M('#4a3a33');
  bx(30, 14, .3, M('#f4efe6'), [0, 7, -7]); bx(30, .1, 14, M('#cfa57d'), [0, -.05, 0]);
  for (let i = 0; i < 44; i++) for (let j = 0; j < 7; j++) bx(.56, .26, .06, (i * 5 + j * 7) % 13 === 0 ? mint : tile, [-12.3 + i * .6 + (j % 2) * .3, 1.75 + j * .3, -6.8]);
  bx(14, 1.5, 1.3, mint, [-1, .75, -5.6]); bx(14.2, .14, 1.45, cream, [-1, 1.57, -5.6]); for (let i = 0; i < 7; i++) { bx(.04, 1.2, .04, cream, [-7.4 + i * 2, .75, -4.93]); bx(.4, .05, .05, dark, [-7 + i * 2, 1.2, -4.9]); }
  for (let i = 0; i < 4; i++) { bx(1.9, 1.7, .7, mint, [-6.6 + i * 2, 5.3, -6.4]); bx(.05, .4, .05, dark, [-5.8 + i * 2, 4.7, -6.03]); }
  bx(2.2, .9, 1.1, steel, [1.9, 5.0, -6.2]); bx(.9, 1.8, .6, steel, [1.9, 6.3, -6.4]); bx(1.9, .08, 1, M('#2b2b2b'), [1.9, 1.66, -5.6]); for (const x of [1.45, 2.35]) mesh(new T.CylinderGeometry(.26, .26, .03, 24), M('#555'), [x, 1.71, -5.6], s);
  mesh(new T.CylinderGeometry(.42, .38, .5, 30), steel, [1.5, 1.95, -5.6], s);   // pot
  bx(2.6, 3.2, .1, new T.MeshBasicMaterial({ color: '#fff6dc' }), [5.6, 3.8, -6.7]); bx(.1, 3.2, .16, cream, [5.6, 3.8, -6.6]); bx(2.6, .1, .16, cream, [5.6, 3.8, -6.6]); bx(2.9, .14, .4, cream, [5.6, 2.15, -6.55]);
  for (const [x, n] of [[4.8, 14], [6.3, 10]]) { mesh(new T.CylinderGeometry(.22, .17, .35, 20), pink, [x, 2.4, -6.45], s); for (let i = 0; i < n; i++) { const l = mesh(new T.SphereGeometry(.15, 10, 8), green, [x + (rnd(i + x) - .5) * .7, 2.7 + rnd(i + 9 + x) * .8, -6.45 + (rnd(i + 5) - .5) * .3], s); l.scale.set(.5 + rnd(i), 1.4, .4); l.rotation.z = (rnd(i + 2) - .5) * 2.4; } }
  bx(4.2, .1, .5, wd, [-2.2, 3.95, -6.55]); for (let i = 0; i < 9; i++) { const m = [cream, pink, mango, M('#c6b3ec'), M('#ffb08a')][i % 5], h = .3 + .3 * rnd(i * 3); mesh(new T.CylinderGeometry(.16, .16, h, 18), m, [-3.9 + i * .42, 4.0 + h / 2, -6.5], s); }
  const cb = bx(1.6, .08, 1, wd, [-3.6, 1.68, -5.5]); cb.rotation.y = .2; for (let i = 0; i < 4; i++) mesh(new T.SphereGeometry(.16, 18, 12), mango, [-4.1 + i * .33, 1.86, -5.4 + (i % 2) * .2], s);
  mesh(lathe([[0, 0], [.5, 0], [.62, .3], [.6, .3], [.48, .03], [0, .03]], 40), M('#ffffff', { roughness: .2, side: T.DoubleSide }), [-.6, 1.64, -5.6], s); for (let i = 0; i < 6; i++) mesh(new T.SphereGeometry(.17, 18, 12), i % 2 ? M('#e0402f') : M('#9ccf55'), [-.85 + (i % 3) * .25, 1.9 + Math.floor(i / 3) * .15, -5.6 + (i % 2) * .15], s);
  bx(.5, .8, .4, wd, [-5.6, 2.04, -5.8]); for (let i = 0; i < 4; i++) bx(.04, .4, .12, M('#2b2b2b'), [-5.75 + i * .1, 2.6, -5.8]);
  const lamps = [-3.4, -.6, 2.6]; lamps.forEach((x, i) => { mesh(new T.CylinderGeometry(.015, .015, 2, 6), dark, [x, 8.2, -3.6], s); mesh(lathe([[.06, .5], [.14, .46], [.42, 0], [.39, 0]], 30), Object.assign((i % 2 ? pink : mint).clone(), { side: T.DoubleSide }), [x, 6.7, -3.6], s); const l = new T.PointLight('#ffd9a8', 8, 0, 1.7); l.position.set(x, 6.6, -3.5); s.add(l); });
  const sun = new T.DirectionalLight('#fff4de', 1.7); sun.position.set(6, 7, 4); s.add(sun);
  return (KITCHEN = backdrop(s, [...lamps.map((x) => [x, 6.72, -3.5, 44, '#ffe0b0']), [5.0, 4.6, -6.6, 34, '#fff3d6'], [6.2, 3.2, -6.6, 30, '#fff3d6'], [5.4, 2.6, -6.6, 24, '#fff0cc']]));
}
const kitchen = (o) => place(kitchenRoom(), { far: '#e6dccb', ...o });

export { stream, makeLabel, dressingBottle, labelY, magnifier, saladBowl, vial, bacterium, kitchen, kitchenRoom, PAL, cafe, place, backdrop, WOOD, T, W, H, PINK, DEEP, INK, RED, B, data, font, cl, io, out, back, P, mix, rnd, R, mat, canvasTex, mesh, lathe, smooth, set, contact, mug, coffee, LW, LH, RB, LAB, FX, BX, drawLabel, bottle, face, glassMat, text3, outC, G, rr, pill, captions, cam, shoot, proj, RoundedBoxGeometry };
