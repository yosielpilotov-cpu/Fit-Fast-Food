// Label Decoder in 3D (own code + three.js). Every frame comes from t alone: window.frame(shot, t) -> jpeg data URL
import * as T from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { TTFLoader } from 'three/addons/loaders/TTFLoader.js';
import { Font } from 'three/addons/loaders/FontLoader.js';
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js';
const W = 1080, H = 1920, PINK = '#e59fa2', DEEP = '#db858f', INK = '#383335', RED = '#e03833';
const data = await (await fetch('data.json')).json(); const KEYS = new Set(data.keys);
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
const outC = document.createElement('canvas'); outC.width = W; outC.height = H; const G = outC.getContext('2d');
const rr = (x, y, w, h, r) => { G.beginPath(); G.roundRect(x, y, w, h, r); G.fill(); };
function pill(s, x, y, size, col, p = 1, fg = '#fff', rot = 0) { if (p <= 0) return; G.save(); G.translate(x, y); G.rotate(rot); G.scale(p, p); G.font = `700 ${size}px Pop`; const w = G.measureText(s).width; G.shadowColor = 'rgba(90,30,40,.35)'; G.shadowBlur = 26; G.shadowOffsetY = 10; G.fillStyle = col; rr(-w / 2 - size * .55, -size * .85, w + size * 1.1, size * 1.7, size * .85); G.shadowColor = 'transparent'; G.fillStyle = fg; G.textAlign = 'center'; G.fillText(s, 0, size * .35); G.restore(); }
function captions(i, t) {
  let cur; for (const pg of data.pages[i] || []) if (t >= pg[1][0]) cur = pg; if (!cur) return;
  const [s, ts] = cur, size = 80; G.font = `700 ${size}px Pop`; G.textAlign = 'left'; const lines = [[]]; let w0 = 0; const sp = G.measureText(' ').width;
  for (const w of s.split(' ')) { const w1 = G.measureText(w).width; if (w0 + w1 > (s.length > 40 ? 880 : 1000) && lines.at(-1).length) { lines.push([]); w0 = 0; } lines.at(-1).push([w, w1]); w0 += w1 + sp; }
  const lh = size * 1.28, y0 = 1430 - (lines.length - 1) * lh / 2; let k = 0;
  lines.forEach((ln, i) => { let x = W / 2 - (ln.reduce((a, w) => a + w[1] + sp, 0) - sp) / 2; const y = y0 + i * lh;
    for (const [w, ww] of ln) { if (t >= ts[k]) { const p = .6 + .4 * back((t - ts[k] + .03) / .15), key = KEYS.has(w.replace(/[?.,"!:]/g, '').toUpperCase()); G.save(); G.translate(x + ww / 2, y - size * .35); G.scale(p, p);
      if (key) { G.shadowColor = 'rgba(90,30,40,.3)'; G.shadowBlur = 16; G.shadowOffsetY = 6; G.fillStyle = DEEP; rr(-ww / 2 - 12, -size * .6, ww + 24, size * 1.22, 18); G.shadowColor = 'transparent'; G.fillStyle = '#fff'; } else { G.lineWidth = 14; G.lineJoin = 'round'; G.strokeStyle = 'rgba(255,248,246,.95)'; G.strokeText(w, -ww / 2, size * .35); G.fillStyle = INK; }
      G.fillText(w, -ww / 2, size * .35); G.restore(); } x += ww + sp; k++; } });
}
const cam = new T.PerspectiveCamera(26, W / H, .1, 60); cam.setViewOffset(W, H, 0, 265, W, H);
function shoot(keys, t) {   // keys: [t, look, dir, wide]
  let a = keys[0], b = a, p = 0; for (let i = 0; i < keys.length - 1; i++) if (t >= keys[i][0]) { a = keys[i]; b = keys[i + 1]; p = io((t - a[0]) / (b[0] - a[0])); }
  const L = a[1].map((v, i) => mix(v, b[1][i], p)), D = new T.Vector3(...a[2].map((v, i) => mix(v, b[2][i], p))).normalize(), w = mix(a[3], b[3], p), dist = w / 2 / (Math.tan(cam.fov * Math.PI / 360) * W / H);
  cam.position.set(L[0], L[1], L[2]).addScaledVector(D, dist); cam.lookAt(...L); cam.updateMatrixWorld();
}
const proj = (x, y, z) => { const v = new T.Vector3(x, y, z).project(cam); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; };

// ---------- shots ----------
const S = [];
{ // 0 hook: the pour
  const s = set(), m = mug(), b = new T.Group(), bt = bottle(true); s.add(m, b); b.add(bt); face(bt, 0); bt.rotation.y += -.0; drawLabel();
  const crm = mat('#fff4e4', { roughness: .18, clearcoat: 1 }), st = mesh(new T.BufferGeometry(), crm, [0, 0, 0], s), rip = [0, 1, 2].map(() => { const r = mesh(new T.TorusGeometry(1, .012, 8, 60), crm.clone(), [0, .826, 0], s, false); r.rotation.x = Math.PI / 2; r.material.transparent = true; return r; });
  const saucer = mesh(lathe([[0, .02], [.5, .02], [.75, .06], [.98, .12], [1.0, .135], [.97, .14], [.74, .085], [.5, .05], [0, .05]]), mat('#fff6f2', { roughness: .25, clearcoat: 1 }), [0, -.0, 0], s); m.position.y = .04; contact(1.35, s);
  const spoon = new T.Group(); s.add(spoon); const metal = mat('#e9d9cf', { metalness: 1, roughness: .18 }); const bowl = mesh(new T.SphereGeometry(.13, 32, 20), metal, [0, 0, 0], spoon); bowl.scale.set(1, .3, 1.45); const hd = mesh(new T.CapsuleGeometry(.022, .75, 6, 14), metal, [0, .02, .55], spoon); hd.rotation.x = Math.PI / 2; spoon.position.set(-.72, .17, .15); spoon.rotation.y = .35;
  S.push({ s, cam: [[0, [-.12, 1.42, 0], [.12, .42, 1], 3.25], [3.4, [-.02, 1.2, 0], [.2, .56, 1], 2.72]], f(t) {
    const wob = .015 * Math.sin(t * 2.6), p = P(t, -.4, 2.9); b.position.set(-1.02, 2.62, 0); b.rotation.z = 0; bt.position.set(0, -1.05, 0); b.rotation.z = -2.02 + wob; bt.rotation.y = -Math.PI / 2 - .25;
    b.updateMatrixWorld(); const tip = new T.Vector3(0, 2.22 - 1.05, 0).applyMatrix4(b.matrixWorld), e = [tip.x + .13, .86];
    const c = new T.CatmullRomCurve3([[tip.x - .05, tip.y + .025], [tip.x + .05, tip.y - .06], [tip.x + .105, tip.y - .28], [tip.x + .125 + .006 * Math.sin(t * 15), mix(tip.y, e[1], .6)], [e[0], e[1] - .05]].map(([x, y]) => new T.Vector3(x, y, .0)));
    const g = new T.TubeGeometry(c, 60, .05, 18), q = g.attributes.position, v = new T.Vector3(); for (let i = 0; i < q.count; i++) { const ri = Math.floor(i / 19) / 60, o = c.getPointAt(ri), k = mix(1.05, .62, Math.sqrt(ri)) * (1 + .07 * Math.sin(ri * 26 - t * 24)) + (ri > .95 ? (ri - .95) * 14 : 0); v.fromBufferAttribute(q, i).sub(o).multiplyScalar(k).add(o); q.setXYZ(i, v.x, v.y, v.z); } g.computeVertexNormals(); st.geometry.dispose(); st.geometry = g;
    coffee(m, t, Math.max(.05, p), [e[0] / .525, 0]); rip.forEach((r, i) => { const k = (t * 1.1 + i / 3) % 1; r.position.set(e[0], .866, 0); r.scale.set(.06 + .2 * k, .06 + .2 * k, 1); r.material.opacity = .7 * (1 - k); r.visible = e[0] + .28 < .56; });
  }, o(t) { if (t > 2.05) pill('CREAM?', 800, 470, 92, RED, .7 + .3 * back((t - 2.05) / .25), '#fff', -.1); } });
}
{ // 1 the CREAM sign gets struck and topples; water, sugar, oil land
  const s = set(), sg = new T.Group(); s.add(sg); const tx = canvasTex(1024, 512);
  const side = mat('#fffaf6', { roughness: .4, clearcoat: .4 }); mesh(new RoundedBoxGeometry(1.9, .98, .14, 6, .06), side, [0, .49, 0], sg); const fc = mesh(new T.PlaneGeometry(1.78, .86), mat('#fff', { map: tx.x, roughness: .5 }), [0, .49, .0712], sg, false); const cs = contact(1.2, s, [0, 0, -.45]);
  const items = [new T.Group(), new T.Group(), new T.Group()]; items.forEach((g) => s.add(g)); const [wa, su, oi] = items;
  const gm = glassMat(); mesh(lathe([[0, .0], [.26, 0], [.28, .02], [.33, .82], [.318, .82], [.268, .05], [0, .05]]), gm, [0, 0, 0], wa, false); mesh(lathe([[0, .052], [.262, .052], [.302, .64], [0, .64]]), mat('#8fcdf0', { transparent: true, opacity: .72, roughness: .05, clearcoat: 1 }), [0, 0, 0], wa); 
  [[-.3, .2], [.3, .2], [.08, .3]].forEach(([x, z], i) => 0); const ice = mat('#e9f8ff', { transparent: true, opacity: .75, roughness: .08, clearcoat: 1 }); [[-.09, .58, .05, .4], [.1, .6, -.04, .9]].forEach(([x, y, z, r]) => { const c = mesh(new RoundedBoxGeometry(.18, .18, .18, 4, .03), ice, [x, y, z], wa); c.rotation.set(r, r * 2, .3); });
  mesh(lathe([[0, .01], [.26, .01], [.4, .07], [.42, .085], [.4, .09], [.25, .035], [0, .035]]), mat('#fff', { roughness: .2, clearcoat: 1 }), [0, 0, 0], su); const n = canvasTex(128, 128), nd = n.g.createImageData(128, 128); for (let i = 0; i < 16384; i++) { const v = 150 + 105 * rnd(i); nd.data.set([v, v, v, 255], i * 4); } n.g.putImageData(nd, 0, 0); n.x.colorSpace = T.NoColorSpace;
  const sm = mat('#fffdf9', { roughness: .85, bumpMap: n.x, bumpScale: 1.6, sheen: 1 }); [[-.13, .14, .08, .1], [.13, .14, .1, -.15], [0, .14, -.14, .3], [-.02, .35, .03, .5], [.0, .56, .0, .2]].forEach(([x, y, z, r]) => { mesh(new RoundedBoxGeometry(.215, .2, .215, 4, .022), sm, [x, y - .0, z], su).rotation.y = r; });
  mesh(lathe([[0, 0], [.24, 0], [.27, .03], ...smooth([[.27, .5], [.25, .6], [.13, .74], [.095, .8], [.095, .9]], 24), [.11, .9], [.11, .94], [.085, .94]]), gm, [0, 0, 0], oi, false); mesh(lathe([[0, .02], [.235, .02], [.257, .05], [.257, .49], [.236, .57], [0, .575]]), mat('#f2b526', { transparent: true, opacity: .9, roughness: .04, clearcoat: 1, emissive: '#7a4a00', emissiveIntensity: .35 }), [0, 0, 0], oi); mesh(lathe([[0, 1.06], [.07, 1.05], [.085, 1.02], [.08, .86], [0, .86]]), mat('#b07a4c', { roughness: .9 }), [0, 0, 0], oi);
  const X = [-.92, 0, .92], L = [3.05, 3.68, 4.4], cb = X.map((x) => contact(.52, s, [x, 0, .62]));
  S.push({ s, cam: [[0, [0, .62, 0], [-.12, .16, 1], 2.5], [1.4, [0, .6, 0], [-.06, .18, 1], 2.35], [3.1, [0, .48, .35], [.04, .32, 1], 2.95], [5.6, [0, .42, .4], [.12, .36, 1], 2.72]], f(t) {
    const g = tx.g; g.fillStyle = '#fffaf6'; g.fillRect(0, 0, 1024, 512); g.fillStyle = INK; g.textAlign = 'center'; g.font = '700 250px Pop'; g.fillText('CREAM', 512, 345); const p = P(t, 1.02, 1.26, out); if (p > 0) { g.strokeStyle = RED; g.lineWidth = 46; g.lineCap = 'round'; g.beginPath(); g.moveTo(70, 340); g.lineTo(70 + 884 * p, 340 - 170 * p); g.stroke(); } tx.x.needsUpdate = true;
    const w = P(t, 1.3, 1.55), f = cl((t - 1.55) / .42) ** 2, r = t > 1.97 ? .05 * Math.exp(-(t - 1.97) * 9) * Math.abs(Math.sin((t - 1.97) * 17)) : 0; sg.rotation.x = .1 * w * (1 - f) - (Math.PI / 2) * f + r; sg.position.set(0, f * .07, -.25 - .1 * f); cs.material.opacity = .4 + .6 * f;
    items.forEach((o, i) => { const q = cl((t - L[i] + .3) / .3), k = t - L[i]; o.visible = q > 0; const sq = k > 0 ? .1 * Math.exp(-k * 9) * Math.cos(k * 24) : 0; o.position.set(X[i], 2.6 * (1 - q * q), .62); o.scale.set(1 + sq * .5, 1 - sq, 1 + sq * .5); o.rotation.y = .4 * (1 - q); cb[i].material.opacity = q * q; cb[i].visible = q > 0; });
  }, o(t) { ['WATER', 'SUGAR', 'VEG. OIL'].forEach((n, i) => { const [x, y] = proj(X[i], 0, 1.12); pill(n, x, y + 12, 46, '#fff', back((t - L[i] - .02) / .25) * (t > L[i] ? 1 : 0), INK); }); if (t > 4.0) { pill('≈ 1 tsp added sugar per tbsp', W / 2, 330, 52, RED, back((t - 4.0) / .3)); G.globalAlpha = cl((t - 4.1) / .3); G.font = '700 34px Pop'; G.textAlign = 'center'; G.fillStyle = INK; G.fillText('typical flavored liquid creamer', W / 2, 425); G.globalAlpha = 1; } } });
}
// label close-ups share a set: bottle, magnifier with a real enlarged view
function labelShot() {
  const s = set(), b = bottle(); s.add(b); contact(.95, s); const mg = new T.Group(); s.add(mg); const lens = canvasTex(512, 512);
  const met = mat('#3a3437', { metalness: .6, roughness: .25, clearcoat: 1 }), gold = mat('#e7b7a0', { metalness: 1, roughness: .2 }); mesh(new T.TorusGeometry(.235, .026, 20, 80), gold, [0, 0, 0], mg);
  const h = new T.Group(); h.rotation.z = Math.PI / 4; mg.add(h); mesh(new T.CylinderGeometry(.02, .02, .1, 20), gold, [0, -.3, 0], h); mesh(new T.CapsuleGeometry(.038, .3, 8, 20), met, [0, -.52, 0], h);
  mesh(new T.CircleGeometry(.23, 64), new T.MeshBasicMaterial({ map: lens.x, toneMapped: false }), [0, 0, 0], mg, false); const gl = mesh(new T.SphereGeometry(.6, 48, 24, 0, Math.PI * 2, 0, .392), mat('#fff', { transparent: true, opacity: .1, roughness: .02, clearcoat: 1, envMapIntensity: 1.6, depthWrite: false }), [0, 0, -.55], mg, false); gl.rotation.x = Math.PI / 2;
  const extra = mug('#fff6f2'); extra.position.set(-1.7, 0, -2.0); s.add(extra); extra.rotation.y = 2.6; coffee(extra, 0, 0);
  return { s, b, place(x, y, z, on) { mg.visible = on; mg.position.set(x, y, z); const px = LW / (2 * Math.PI * RB), cx = BX + Math.asin(cl(x / RB, -1, 1)) * RB * px, cy = LH / 2 - (y - .72) * (LH / 1.05), r = .23 * px / 1.45; lens.g.fillStyle = '#e59fa2'; lens.g.fillRect(0, 0, 512, 512); lens.g.drawImage(LAB.c, cx - r, cy - r, 2 * r, 2 * r, 0, 0, 512, 512); lens.x.needsUpdate = true; } };
}
const rowY = (py) => .72 + (LH / 2 - py + 28) * (1.05 / LH);
{ // 2 sodium caseinate; then the bottle turns: NON-DAIRY
  const L = labelShot(), y = rowY(500);
  S.push({ s: L.s, cam: [[0, [0, 1.05, 0], [-.3, .14, 1], 2.9], [1.5, [0, .68, .2], [-.08, .1, 1], 1.42], [4.7, [0, .66, .2], [.08, .06, 1], 1.32], [6.1, [0, .98, 0], [.1, .1, 1], 2.35], [7.8, [0, .95, 0], [.02, .1, 1], 2.1]], f(t) {
    drawLabel(P(t, 1.6, 2.7), 0); const tw = P(t, 5.0, 6.15), pull = -.09 * P(t, 4.7, 5.0) * (1 - tw); face(L.b, 1 + pull + tw); L.b.rotation.y += .0;
    const p = P(t, 1.55, 2.75), q = P(t, 3.0, 3.6), e = P(t, 4.5, 5.0); const ent = P(t, .7, 1.5); L.place(mix(mix(1.3, -.36, ent), .36, p) + .02 * Math.sin(t * 1.7) + q * 1.0, y - .02 * Math.sin(t * 2.1) - q * .25 - (1 - ent) * .3, .66 + .0, t > .6 && t < 5.1);
  }, o(t) { if (t < 5.0) pill('= a milk protein', W / 2, 1200, 78, DEEP, back((t - 3.55) / .3) * (1 - P(t, 4.75, 5.0)) * (t > 3.55 ? 1 : 0)); } });
}
{ // 3 dipotassium phosphate; then two mugs
  const L = labelShot(), y = rowY(700), s2 = set(), A = mug(), B = mug(); s2.add(A, B); A.position.x = -.78; B.position.x = .78; A.rotation.y = Math.PI + .5; B.rotation.y = -.5;
  const cur = new T.InstancedMesh(new T.IcosahedronGeometry(1, 2), mat('#fbf0dc', { roughness: .6 }), 90), o = new T.Object3D(); cur.castShadow = true; A.add(cur); const cl2 = [...Array(90)].map((_, i) => { const c = Math.floor(i / 6), a = rnd(c) * 6.28, r = Math.sqrt(rnd(c + 50)) * .4; return [r * Math.cos(a) + (rnd(i + 9) - .5) * .1, r * Math.sin(a) + (rnd(i + 77) - .5) * .1, .014 + .026 * rnd(i + 200)]; });
  const CUT = 4.0;
  S.push({ s: L.s, alt: s2, cut: CUT, cam: [[0, [0, .64, .2], [.1, .1, 1], 1.55], [1.2, [0, .6, .2], [.04, .08, 1], 1.4], [4.0, [0, .58, .2], [-.08, .05, 1], 1.32]], cam2: [[4.0, [0, .5, 0], [.1, 1.0, 1], 3.95], [6.1, [0, .5, 0], [-.05, .92, 1], 3.6]], f(t) {
    if (t < CUT) { drawLabel(1, P(t, .6, 1.8)); face(L.b, 1); const p = P(t, .5, 1.85), q = P(t, 2.1, 2.7), ent = P(t, -.3, .5); L.place(mix(mix(.9, -.38, ent), .38, p) + .02 * Math.sin(t * 1.7) + q * 1.0, y - q * .25, .66, true); return; }
    coffee(A, t * .15, .28); coffee(B, t * .5, .82); const g = P(t, CUT + .05, CUT + .75, out); cl2.forEach(([x, z, r], i) => { o.position.set(x + .008 * Math.sin(t * 2 + i), .825, z); o.scale.set(r * g, r * .5 * g, r * g); o.rotation.y = i; o.updateMatrix(); cur.setMatrixAt(i, o.matrix); }); cur.instanceMatrix.needsUpdate = true;
  }, o(t) { if (t < CUT) pill('= a mineral salt', W / 2, 1200, 78, DEEP, t > 2.62 ? back((t - 2.62) / .3) : 0); else { pill('without', 285, 440, 56, INK, back((t - 4.1) / .25)); pill('with ✓', 795, 440, 56, '#4d9e57', t > 4.75 ? back((t - 4.75) / .25) : 0); } } });
}
{ // 4 the rule
  const s = set('#db858f', '#dd8a93', { key: 120, env: .5 }), wm = mat('#fffaf8', { roughness: .3, clearcoat: .8 }), a = new T.Group(); s.add(a); text3("DON'T KNOW", .3, .16, wm, a, 1.56); text3('WHAT IT IS?', .3, .16, wm, a, 1.13);
  const sl = new T.Group(); s.add(sl); mesh(new RoundedBoxGeometry(2.62, .66, .24, 6, .1), wm, [0, .33, 0], sl); text3("DON'T EAT IT.", .275, .07, mat(RED, { roughness: .35, clearcoat: .6 }), sl, .235, .11); const c = contact(1.7, s, [0, 0, .3]);
  S.push({ s, cam: [[0, [0, 1.25, 0], [-.22, .1, 1], 3.0], [1.3, [0, 1.2, 0], [-.12, .1, 1], 2.95], [2.7, [0, 1.05, 0], [.1, .14, 1], 3.05]], f(t) {
    const p = P(t, .0, .4, out); a.position.set(0, -.12 * (1 - p), 0); a.rotation.x = -.5 * (1 - p); a.scale.setScalar(.9 + .1 * p); const q = cl((t - 1.25) / .27), k = t - 1.52, sh = k > 0 ? Math.exp(-k * 10) * Math.cos(k * 30) : 0; sl.visible = q > 0; sl.position.set(0, 3.4 * (1 - q * q), .32); sl.scale.set(1 + .03 * sh, 1 - .07 * sh, 1); a.position.y += k > 0 ? .02 * sh : 0; c.material.opacity = q * q;
  }, o() {} });
}
window.frame = (i, t, q = .95) => { const x = S[i], two = x.cut && t >= x.cut; x.f(t); shoot(two ? x.cam2 : x.cam, t); R.render(two ? x.alt : x.s, cam);
  G.globalAlpha = 1; G.drawImage(R.domElement, 0, 0); const v = G.createRadialGradient(W / 2, 820, 700, W / 2, 900, 1350); v.addColorStop(0, 'rgba(150,50,65,0)'); v.addColorStop(1, 'rgba(150,50,65,.16)'); G.fillStyle = v; G.fillRect(0, 0, W, H);
  if (i !== 4) pill('LABEL DECODER  #4', W / 2, 175, 42, DEEP); x.o(t); captions(i, t); return outC.toDataURL('image/jpeg', q); };
window.ready = true;
