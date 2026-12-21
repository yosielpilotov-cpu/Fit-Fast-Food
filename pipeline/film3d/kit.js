// Label Decoder in 3D (own code + three.js). Every frame comes from t alone: window.frame(shot, t) -> jpeg data URL
import * as T from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { TTFLoader } from 'three/addons/loaders/TTFLoader.js';
import { Font } from 'three/addons/loaders/FontLoader.js';
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js';
const B = 60 / 110, W = 1080, H = 1920, PINK = '#e59fa2', DEEP = '#db858f', INK = '#383335', RED = '#e03833';
const data = await (await fetch('data_k.json')).json(); const KEYS = new Set(data.keys);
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


export { T, W, H, PINK, DEEP, INK, RED, B, data, font, cl, io, out, back, P, mix, rnd, R, mat, canvasTex, mesh, lathe, smooth, set, contact, mug, coffee, LW, LH, RB, LAB, FX, BX, drawLabel, bottle, face, glassMat, text3, outC, G, rr, pill, captions, cam, shoot, proj, RoundedBoxGeometry };
