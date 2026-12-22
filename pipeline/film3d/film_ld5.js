// Label Decoder #5 (bottled salad dressing): 9 calmer shots on the 110 BPM grid. window.at(T) -> jpeg of global second T
import { stream, makeLabel, dressingBottle, labelY, magnifier, saladBowl, vial, bacterium, kitchen, PAL, T, W, H, PINK, DEEP, INK, RED, B, data, cl, io, out, back, P, mix, rnd, R, mat, mesh, lathe, set, contact, face, glassMat, text3, outC, G, rr, pill, captions, cam, shoot, RoundedBoxGeometry } from './kit.js';
const S = [], shot = (a, b, name, o) => S.push({ a: a * B, b: b * B, name, ...o });   // o: s, cam, f(u), over(u), n(u) = motion-blur samples
const logo = new Image(); logo.src = 'logo.png'; await logo.decode();
const land = (u, at, h = 3) => { const q = cl((u - at + .24) / .24), k = u - at, sq = k > 0 ? .13 * Math.exp(-k * 10) * Math.cos(k * 26) : 0; return { on: q > 0, y: h * (1 - q * q), sq, q }; };
const put = (o, x, z, L) => { o.visible = L.on; o.position.set(x, L.y, z); o.scale.set(1 + L.sq * .5, 1 - L.sq, 1 + L.sq * .5); };
function headline(lines, y, size, cols, p = 1) { lines.forEach((s, i) => { const q = back(cl(p * 1.6 - i * .25)); if (q <= 0) return; G.save(); G.translate(W / 2, y + i * size * 1.24); G.scale(q, q); G.font = `700 ${size}px Pop`; const w = G.measureText(s).width; G.textAlign = 'center'; G.shadowColor = 'rgba(90,30,40,.35)'; G.shadowBlur = 24; G.shadowOffsetY = 9; G.fillStyle = cols[i][0]; rr(-w / 2 - 30, -size * .62, w + 60, size * 1.24, 26); G.shadowColor = 'transparent'; G.fillStyle = cols[i][1]; G.fillText(s, 0, size * .35); G.restore(); }); }
const tag = () => pill('LABEL DECODER  #5', W / 2, 300, 40, DEEP);

// the dressing label (shared texture; every bottle uses it)
const ROWS = [['Water, soybean oil,', 300, 0], ['vinegar, sugar, salt,', 395, 0], ['garlic, onion, spices,', 490, 0], ['xanthan gum,', 630, 1], ['calcium disodium EDTA', 770, 1], ['(to protect flavor).', 870, 0]];
const L = makeLabel({ rows: ROWS, front(g, fx) { g.fillStyle = '#fff'; g.font = '700 205px Pop'; g.fillText('ITALIAN', fx, 300); g.font = '700 150px Pop'; g.fillText('DRESSING', fx, 465);
  g.fillStyle = '#8f4a52'; g.font = '700 84px Pop'; g.fillText('zesty herb', fx, 590); g.fillStyle = '#4d9e57'; g.beginPath(); g.roundRect(fx - 300, 660, 600, 200, 100); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 12; g.stroke(); g.fillStyle = '#fff'; g.font = '700 120px Pop'; g.fillText('LIGHT', fx, 802); } });
L.draw();

{ // hook: on the kitchen counter
  const s = kitchen({ bx: 1.3 }), b = dressingBottle(L), bowl = saladBowl(); s.add(b, bowl); b.position.set(-.5, 0, .35); bowl.position.set(.85, 0, -.45); bowl.scale.setScalar(.85);
  const fork = mesh(new RoundedBoxGeometry(.09, .03, 1.6, 3, .012), mat('#d9dde0', { metalness: .9, roughness: .22 }), [1.55, .02, .75], s); fork.rotation.y = .5;
  shot(0, 7, 'hook', { s, cam: [[0, [.05, 1.62, 0], [.26, .2, 1], 3.25, .02], [3.82, [-.25, 1.92, .2], [.06, .16, 1], 2.75, -.01]], f(u) { L.draw(); face(b, -.06 + .03 * Math.sin(u * .8)); },
    over() { headline(['THIS DRESSING', 'INGREDIENT IS', 'ALSO A MEDICINE.'], 330, 78, [[INK, '#fff'], [INK, '#fff'], [DEEP, '#fff']]); } });
}
let labelSet; { // label shots share one kitchen set
  const s = kitchen({ bx: -.5 }), b = dressingBottle(L), mg = magnifier(); s.add(b, mg); labelSet = { s, b };
  const yE = labelY(b, 770), yX = labelY(b, 630), z = b.R + .02;
  shot(7, 11, 'flip', { s, cam: [[0, [0, 1.25, 0], [-.05, .12, 1], 3.4], [.35, [0, 1.22, 0], [-.05, .12, 1], 3.35], [2.18, [0, yE + .12, .3], [-.12, .08, 1], 1.9, .03]],
    f(u) { L.draw(); mg.visible = false; const p = u < .35 ? -.06 * io(u / .35) : mix(-.06, 1, out((u - .35) / .85)); face(b, p); const j = cl((u - .35) / .6); b.position.y = .5 * 4 * j * (1 - j); b.rotation.z = .12 * Math.sin(Math.PI * j); }, end() { b.position.y = b.rotation.z = 0; }, n: (u) => u > .33 && u < 1.1 ? 7 : 1, over: tag });
  shot(11, 17, 'edta', { s, cam: [[0, [-.16, yE + .02, z], [-.3, .08, 1], 1.35, .09], [3.27, [.1, yE, z], [.12, .05, 1], 1.22, .04]],
    f(u) { L.draw({ 4: P(u, .15, 1.6) }); face(b, 1); const p = P(u, .05, 2.2); mg.aim(mix(-.42, .36, p) + .012 * Math.sin(u * 3), yE - .01 + .015 * Math.sin(u * 2.1) - .3 * P(u, 2.5, 3.1), b.R + .26, b); }, n: (u) => u < .25 ? 3 : 1, over: tag });
  shot(36, 39, 'xanthan', { s, cam: [[0, [-.22, yX + .02, z], [-.35, .04, 1], 1.15, -.08], [1.64, [.08, yX + .01, z], [.15, .05, 1], 1.1, -.04]],
    f(u) { L.draw({ 3: P(u, .05, 1.0), 4: 1 }); face(b, 1); mg.visible = false; }, over: tag });
}
{ // oil + metals: mango
  const s = set(...PAL.mango, { key: 110 }), drop = mesh(new T.SphereGeometry(.62, 64, 48), mat('#f0a90c', { transparent: true, opacity: .92, roughness: .03, clearcoat: 1, emissive: '#8a4e00', emissiveIntensity: .35 }), [0, 1.05, 0], s); drop.scale.set(1, .9, 1);
  const hl = mesh(new T.SphereGeometry(.12, 24, 16), new T.MeshBasicMaterial({ color: '#fff7d6', transparent: true, opacity: .8 }), [-.24, 1.38, .48], s); hl.scale.set(1, .6, .3); contact(.9, s, [0, 0, 0]);
  const metal = mat('#8d9399', { metalness: 1, roughness: .28 }), pk = mat(DEEP, { roughness: .3, clearcoat: .8 }), N = 5;
  const ions = [...Array(N)].map((_, i) => { const g = new T.Group(); s.add(g); mesh(new T.SphereGeometry(.1, 32, 24), metal, [0, 0, 0], g); const sp = [...Array(6)].map((_, k) => mesh(new T.SphereGeometry(.018, 8, 6), new T.MeshBasicMaterial({ color: '#ff6a3d' }), [0, 0, 0], g, false));
    const cw = new T.Group(); s.add(cw); mesh(new T.TorusGeometry(.17, .022, 12, 48), pk, [0, 0, 0], cw); for (let k = 0; k < 6; k++) { const a = k / 6 * 6.283, pr = mesh(new T.CapsuleGeometry(.018, .14, 6, 12), pk, [.17 * Math.cos(a), .06, .17 * Math.sin(a)], cw); pr.rotation.set(Math.sin(a) * .7, 0, -Math.cos(a) * .7); }
    return { g, sp, cw, a: i / N * 6.283 + .4, r: .92 + .08 * (i % 2), y: 1.05 + .45 * Math.sin(i * 2.1), at: .55 + i * .14 }; });
  ions.forEach((q) => { q.g.scale.setScalar(1.5); q.cw.userData.k = 1.5; });
  shot(17, 23, 'metal', { s, cam: [[0, [0, 1.05, .2], [-.18, .14, 1], 2.75, .02], [3.27, [0, 1.05, .2], [.16, .18, 1], 2.45, -.02]],
    f(u) { drop.rotation.y = u * .3; ions.forEach((q, i) => { const k = P(u, q.at, q.at + .35, out), a = q.a + u * .35, r = q.r + .18 * P(u, q.at + .4, 2.6), x = r * Math.cos(a), z = .3 + r * Math.sin(a) * .55, y = q.y + .03 * Math.sin(u * 4 + i);
      q.g.position.set(x, y, z); q.sp.forEach((d, j) => { const t = (u * 1.7 + j / 6) % 1, w = j * 1.05 + i; d.visible = k < .9; d.position.set(-Math.cos(a) * .12 * (1 + t * 2) + .05 * Math.cos(w), .05 * Math.sin(w) + t * .12, -Math.sin(a) * .12 * (1 + t * 2)); d.scale.setScalar(1 - t); });
      q.cw.visible = k > 0; q.cw.position.set(mix(x * 3.2, x, k), mix(y + 2.2, y, k), mix(z + 1, z, k)); q.cw.rotation.set(.3 + (1 - k) * 4, u * 2 + i, .2); const sq = 1.5 * (1 - .25 * k); q.cw.scale.set(sq, 1.5, sq); }); drop.material.emissiveIntensity = .35 + .25 * P(u, 1.2, 2.2); },
    n: (u) => u > .5 && u < 1.3 ? 3 : 1, over(u) { if (u > 1.55) pill('= A PRESERVATIVE', W / 2, 330, 64, DEEP, back((u - 1.55) / .3)); } });
}
{ // the same compound is a medicine: sky
  const s = set(...PAL.sky, { env: .55 }), v = vial(); s.add(v); v.scale.setScalar(1.25); const wm = mat('#ffffff', { roughness: .3, clearcoat: .7 }), m1 = text3('MEDICINE', .36, .16, wm, s, 0, -1.0), a1 = text3('ALSO A', .2, .08, mat(INK, { roughness: .4 }), s, 0, -.9);
  const tabs = [...Array(7)].map((_, i) => { const c = mesh(new T.CapsuleGeometry(.07, .16, 8, 20), mat(i % 2 ? '#ffffff' : PINK, { roughness: .25, clearcoat: 1 }), [0, 0, 0], s); return c; });
  shot(23, 29, 'medicine', { s, cam: [[0, [0, 1.15, 0], [-.25, .06, 1], 3.1, .03], [3.27, [0, 1.1, 0], [.12, .1, 1], 2.85, -.01]],
    f(u) { const Lq = land(u, .08, 2.6); put(v, 0, .2, Lq); v.scale.multiplyScalar(1.25); m1.position.y = mix(4.2, 1.6, out((u - .15) / .4)); a1.position.y = mix(4.2, 2.12, out((u - .3) / .4));
      tabs.forEach((c, i) => { const k = u - .1, ang = i * .9 + 1; c.visible = k > 0; const yy = Math.max(.07, .4 + 2.2 * k - 5 * k * k); c.position.set((.75 + .5 * rnd(i)) * Math.cos(ang) * (k < .6 ? k / .6 : 1), yy, .5 + .45 * Math.sin(ang) * (k < .6 ? k / .6 : 1)); c.rotation.set(1.57, i, yy > .08 ? k * 6 : .3 * i); }); },
    n: (u) => u < .35 ? 5 : 1, over(u) { if (u > 1.15) pill('TREATS LEAD POISONING', W / 2, 330, 58, INK, back((u - 1.15) / .3)); } });
}
{ // tiny amount: cream
  const s = set(...PAL.cream, { env: .6 }), b = dressingBottle(L); s.add(b); b.position.set(-.62, 0, 0); const dropM = mat(DEEP, { roughness: .1, clearcoat: 1 }), d = mesh(new T.SphereGeometry(.05, 24, 16), dropM, [0, 0, 0], s);
  const n75 = text3('75', .62, .22, mat(DEEP, { roughness: .3, clearcoat: .8 }), s, 0, .1), ppm = text3('PPM MAX', .2, .08, mat(INK, { roughness: .4 }), s, 0, .1);
  shot(29, 36, 'tiny', { s, cam: [[0, [0, 1.6, 0], [.1, .12, 1], 3.5], [3.82, [0, 1.55, 0], [-.1, .14, 1], 3.25]],
    f(u) { L.draw(); face(b, -.04 + .02 * Math.sin(u)); const k = P(u, .6, 1.5, (x) => x * x); d.visible = u > .6 && k < 1; d.position.set(-.62, mix(3.6, 2.5, k), 0); d.scale.set(1, 1 + .5 * k, 1);
      n75.position.set(.6, mix(-1, 1.28, out((u - .2) / .5)), .1); ppm.position.set(.6, mix(-1, .95, out((u - .45) / .5)), .4); },
    over(u) { pill('FDA LIMIT IN DRESSINGS', W / 2, 330, 56, INK, back(u / .3)); } });
}
{ // bacteria ferment sugar into gum: lilac
  const s = set(...PAL.lilac, { env: .5 }), sm = mat('#fffdfa', { roughness: .85, sheen: 1 }), geo = new RoundedBoxGeometry(.22, .22, .22, 4, .025), cubes = [...Array(14)].map((_, i) => { const c = mesh(geo, sm, [0, 0, 0], s); c.p = [(i % 5 - 2) * .25 + (rnd(i) - .5) * .06, .11 + Math.floor(i / 5) * .22, .55 + (Math.floor(i / 5) % 2) * .1 - .1 * (i % 2)]; return c; });
  cubes.forEach((c, i) => { c.p[0] *= 1 - Math.floor(i / 5) * .2; });
  const bugs = [['#b7e3a1', -1.0, .9, .3], ['#ffd27a', 1.0, .75, 2.8], ['#9fd8f0', -.75, .4, 1.3], ['#ffb3a6', .85, .35, 4.2]].map(([c, x, z, ph]) => { const g = bacterium(c); s.add(g); g.x0 = x; g.z0 = z; g.ph = ph; return g; });
  const gel = stream('#f3ead6'); gel.material.transparent = true; gel.material.opacity = .82; s.add(gel); const th = text3('THICKENER', .22, .12, mat('#fff', { roughness: .3, clearcoat: .7 }), s, 0, -.6);
  shot(39, 45, 'bacteria', { s, cam: [[0, [0, .62, .3], [0, .5, 1], 2.6, .03], [3.27, [0, .62, .3], [.1, .42, 1], 2.35, -.02]],
    f(u) { cubes.forEach((c, i) => { const e = P(u, .8 + i * .12, 1.2 + i * .12); c.position.set(...c.p); c.scale.setScalar(Math.max(.001, 1 - e)); c.rotation.y = i; });
      bugs.forEach((g, i) => { const w = u * 2.2 + g.ph, tx = mix(g.x0, g.x0 * .55, P(u, .2, 1)); g.position.set(tx + .05 * Math.sin(w * 2), .2 + .04 * Math.abs(Math.sin(w * 3)), g.z0 + .05 * Math.cos(w)); g.rotation.y = tx > 0 ? Math.PI : 0; g.body.scale.set(1 + .06 * Math.sin(w * 5), 1, 1); g.tail.rotation.x = .4 * Math.sin(w * 6); });
      const gp = P(u, .9, 3.1, (x) => x), n = 40, pts = []; for (let i = 0; i <= n; i++) { const f = i / n * gp, a = f * 16, r = .32 * (1 - f * .55); pts.push([r * Math.cos(a), .06 + f * .62, .05 + r * Math.sin(a) * .8]); } gel.visible = gp > .03; if (gel.visible) gel.pour(pts, u, .085, .07, 0);
      th.position.set(0, mix(-.6, 1.05, out((u - .35) / .5)), -.6); },
    n: (u) => u < .2 ? 3 : 1, over(u) { if (u > .9) pill('= XANTHAN GUM', W / 2, 330, 64, DEEP, back((u - .9) / .3)); } });
}
{ // the rule: berry; the slab lands on the dressing bottle on beat 48
  const s = set(...PAL.berry, { key: 125, env: .5 }), wm = mat('#fffaf8', { roughness: .3, clearcoat: .8 }), a = new T.Group(); s.add(a); text3("DON'T KNOW", .3, .16, wm, a, .43); text3('WHAT IT IS?', .3, .16, wm, a, 0); const b = dressingBottle(L); b.scale.setScalar(.62); s.add(b);
  const sl = new T.Group(); s.add(sl); mesh(new RoundedBoxGeometry(2.62, .7, .8, 6, .1), wm, [0, .35, -.1], sl); text3("DON'T EAT IT.", .275, .07, mat(RED, { roughness: .35, clearcoat: .6 }), sl, .25, .31); const c = contact(1.7, s, [0, 0, .3]), X = 3 * B;
  const dm = mat('#e9a23b', { roughness: .12, clearcoat: 1 }), dr = [...Array(26)].map(() => mesh(new T.SphereGeometry(1, 14, 10), dm, [0, 0, 0], s));
  shot(45, 50, 'rule', { s, cam: [[0, [0, 1.3, 0], [.25, .1, 1], 3.3, -.03], [1.5, [0, 1.25, 0], [.05, .08, 1], 3.35], [1.66, [0, 1.18, 0], [.04, .1, 1], 3.35], [2.73, [0, 1.12, 0], [-.1, .14, 1], 3.4, .01]],
    f(u) { L.draw(); const p = out(u / .3); a.position.set(0, 1.82, 0); a.scale.setScalar(.4 + .6 * back(u / .35)); const Lq = cl((u - X + .17) / .17), k = u - X, sh = k > 0 ? Math.exp(-k * 10) * Math.cos(k * 32) : 0; sl.visible = Lq > 0; sl.position.set(0, 4.2 * (1 - Lq * Lq), .1); sl.scale.set(1 + .03 * sh, 1 - .08 * sh, 1); a.position.y += k > 0 ? .05 * Math.abs(sh) : 0;
      const sq = cl(sl.position.y / (2.55 * .62), .02, 1); face(b, -.05 + .2 * Math.sin(u * 1.3) * (1 - p) ); b.scale.set(.62 * (1 + .5 * (1 - sq)), .62 * (Lq > 0 ? sq : 1), .62 * (1 + .3 * (1 - sq))); b.visible = k < .03; c.material.opacity = Math.max(.5, Lq * Lq);
      dr.forEach((d, i) => { const w = i * 2.4, v = 1.2 + 1.6 * rnd(i); d.visible = k > 0 && k < 1; const y = .15 + (1.2 + 2 * rnd(i + 40)) * k - 4.6 * k * k; d.position.set((.9 + v * k) * Math.cos(w) * 1.1, Math.max(.02, y), .5 + Math.abs(Math.sin(w)) * v * k); d.scale.setScalar(.03 + .05 * rnd(i + 90)); if (y < .02) d.scale.y *= .3; }); },
    n: (u) => (u > X - .15 && u < X + .2) ? 6 : 1 });
}
const TOT = data.total, ENDA = 50 * B;
shot(50, TOT / B, 'end', { card(u) { G.fillStyle = '#fffdfb'; G.fillRect(0, 0, W, H); const g = G.createRadialGradient(W / 2, 560, 60, W / 2, 560, 900); g.addColorStop(0, 'rgba(229,159,162,.20)'); g.addColorStop(1, 'rgba(229,159,162,0)'); G.fillStyle = g; G.fillRect(0, 0, W, H);
  const dots = ['229,159,162', '165,220,198', '198,179,236', '239,185,58']; for (let i = 0; i < 26; i++) { const r = 12 + 46 * rnd(i + 7), x = W * rnd(i + 60) + 26 * Math.sin(u * 1.1 + i), y = H + 90 - ((u * (50 + 110 * rnd(i + 20)) + (H + 180) * rnd(i + 90)) % (H + 180)); G.fillStyle = `rgba(${dots[i % 4]},${.10 + .13 * rnd(i + 33)})`; G.beginPath(); G.arc(x, y, r, 0, 7); G.fill(); }
  const pulse = Math.exp(-((u % (2 * B)) / B) * 5), lw = 720 * (.012 * pulse + .86 + .14 * back(u / .35)), lh = lw * logo.height / logo.width; G.globalAlpha = cl(u / .15); G.drawImage(logo, W / 2 - lw / 2, 545 - lh / 2, lw, lh); G.globalAlpha = 1; const tx = (s, y, z, col, at) => { const p = out((u - at) / .35); if (p <= 0) return; G.globalAlpha = p; G.font = `700 ${z}px Pop`; G.fillStyle = col; G.textAlign = 'center'; G.fillText(s, W / 2, y + 30 * (1 - p)); G.globalAlpha = 1; };
  tx('MEAL PREPS  ·  MIAMI', 905, 50, INK, .3); if (u > .6) pill('fitfastfood.us', W / 2, 1010, 78, DEEP, back((u - .6) / .35)); tx('In front of Above & Beyond Fitness', 1160, 42, INK, 1.0); tx('@miamifitfastfood', 1225, 42, DEEP, 1.2);
  if (u > 1.6) pill('What should we decode next? 👇', W / 2, 1360 + 5 * Math.sin((u - 1.6) * 3), 54, INK, back((u - 1.6) / .3)); tx('Follow for more Label Decoders', 1490, 38, '#8a7f82', 2.2); } });

// hard hits (flash + shake) only on the 4 reveals; other cuts are clean with a tiny punch
const HITS = [[0, .4, 0], [7, .3, 0], [11, 1, 10], [17, .3, 0], [23, 1, 10], [29, .3, 0], [36, .3, 0], [39, 1, 10], [45, .4, 0], [48, 1.4, 24], [50, .4, 0]].map(([b, s, k]) => [b * B, s, k]);
const tmp = document.createElement('canvas'); tmp.width = W; tmp.height = H; const Q = tmp.getContext('2d'), ch = ['#ff0000', '#00ff00', '#0000ff'].map((c) => { const k = document.createElement('canvas'); k.width = W; k.height = H; return [k, k.getContext('2d'), c]; });
function pic(tt) {
  const s = S.find((q) => tt >= q.a - 1e-6 && tt < q.b - 1e-6) || S.at(-1), u = tt - s.a; let punch = 0, dx = 0, dy = 0, ca = 0, fl = 0;
  for (const [h, k, sh] of HITS) { const d = tt - h; if (d >= -1e-6 && d < .6) { punch += .045 * k * Math.exp(-d * 9); dx += sh * Math.exp(-d * 11) * Math.sin(d * 70); dy += sh * Math.exp(-d * 11) * Math.cos(d * 61); if (sh > 0) { ca += 8 * k * Math.exp(-d * 15); fl += .3 * k * Math.exp(-d * 24); } } }
  G.setTransform(1, 0, 0, 1, 0, 0); G.globalAlpha = 1; G.globalCompositeOperation = 'source-over'; if (s.card) { s.card(u); } else {
    const n = Math.round((s.n?.(u) || 1)), sh = .5 / 30; for (let i = 0; i < n; i++) { const v = Math.max(0, u + (n > 1 ? (i / (n - 1) - 1) * sh : 0)); shoot(s.cam, v); s.f(v); R.render(s.s, cam); Q.globalAlpha = 1 / (i + 1); Q.drawImage(R.domElement, 0, 0); } s.end?.(); Q.globalAlpha = 1;
    const z = 1 + punch, w = W * z, h = H * z, x = (W - w) / 2 + dx, y = (H - h) / 2 + dy;
    if (ca > 1.2) { G.fillStyle = '#000'; G.fillRect(0, 0, W, H); ch.forEach(([k, q, c], i) => { q.globalCompositeOperation = 'source-over'; q.drawImage(tmp, x + (i - 1) * ca, y, w, h); q.globalCompositeOperation = 'multiply'; q.fillStyle = c; q.fillRect(0, 0, W, H); G.globalCompositeOperation = i ? 'lighter' : 'source-over'; G.drawImage(k, 0, 0); }); G.globalCompositeOperation = 'source-over'; } else G.drawImage(tmp, x, y, w, h);
    const v = G.createRadialGradient(W / 2, 880, 720, W / 2, 940, 1350); v.addColorStop(0, 'rgba(110,30,45,0)'); v.addColorStop(1, 'rgba(110,30,45,.18)'); G.fillStyle = v; G.fillRect(0, 0, W, H); }
  if (fl > .01) { G.fillStyle = `rgba(255,250,246,${Math.min(.45, fl)})`; G.fillRect(0, 0, W, H); }
  s.over?.(u); if (!s.card && !window.NOCAP) captions(tt);
}
const first = document.createElement('canvas'); first.width = W; first.height = H; let haveFirst = false; const LP = .3;
window.at = (tt, q = .95) => { if (tt > TOT - LP && !haveFirst) { pic(0); first.getContext('2d').drawImage(outC, 0, 0); haveFirst = true; } pic(tt); if (tt > TOT - LP) { const p = io((tt - TOT + LP) / LP); G.globalAlpha = p; G.drawImage(first, 0, 0); G.globalAlpha = 1; } return outC.toDataURL('image/jpeg', q); };
window.info = { shots: S.map((s) => [s.a, s.b, s.name]), hits: HITS, duration: TOT }; window.ready = true;
