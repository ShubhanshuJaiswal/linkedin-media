import * as THREE from 'three';

const DATA = await (await fetch('./data.json')).json();
// Landscape 1280x720 by default; data.json "size": [1080, 1920] renders a vertical Short.
const [W, H] = DATA.size || [1280, 720];
const PORT = H > W, U = PORT ? W / 720 : 1, LW = W / U, LH = H / U;  // overlay is drawn in a 720-wide logical space when vertical
await document.fonts.load('800 40px M'); await document.fonts.load('600 30px M'); await document.fonts.load('700 30px M');

const gl = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
gl.setPixelRatio(1); gl.setSize(W, H);
gl.toneMapping = THREE.ACESFilmicToneMapping; gl.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(gl.domElement); gl.domElement.style.display = 'none';
const out = document.createElement('canvas'); out.width = W; out.height = H; document.body.appendChild(out);
const ctx = out.getContext('2d');

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const ease = t => 1 - Math.pow(1 - clamp(t), 3);
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const CORAL = '#ff5a4e', TEAL = '#19c3a6', GOLD = '#f5b942';

function softTex() {
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
  const r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.4, 'rgba(255,255,255,0.5)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c);
}
const SOFT = softTex();

function textTex(text, { w = 1024, h = 160, size = 72, color = '#fff', bg = null, weight = 800, align = 'center', accent = null, num = null } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  if (bg) { g.fillStyle = bg; roundRect(g, 4, 4, w - 8, h - 8, h * 0.22); g.fill(); }
  if (accent) { g.fillStyle = accent; roundRect(g, 4, 4, 18, h - 8, 9); g.fill(); }
  let x = align === 'center' ? w / 2 : 60;
  if (num !== null) {
    g.fillStyle = accent || TEAL; g.beginPath(); g.arc(90, h / 2, h * 0.32, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#0b1020'; g.font = `800 ${size * 0.8}px M`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(num, 90, h / 2 + 3);
    x = 170;
  }
  g.fillStyle = color; g.font = `${weight} ${size}px M`; g.textAlign = num !== null ? 'left' : align; g.textBaseline = 'middle';
  g.fillText(text, x, h / 2 + 3);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
function labelSprite(text, scale = 1, opts = {}) {
  const tex = textTex(text, opts); const m = new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false });
  const s = new THREE.Sprite(m); const a = (opts.w || 1024) / (opts.h || 160); s.scale.set(scale * a, scale, 1); return s;
}
function roundRect(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }

function baseScene(bg = 0x0b1020, fog = null) {
  const s = new THREE.Scene(); s.background = new THREE.Color(bg);
  if (fog) s.fog = new THREE.Fog(bg, fog[0], fog[1]);
  s.add(new THREE.HemisphereLight(0xbfd9ff, 0x20141a, 1.1));
  const d = new THREE.DirectionalLight(0xffffff, 2.2); d.position.set(4, 6, 5); s.add(d);
  const r = new THREE.PointLight(0x5ad1ff, 30, 30); r.position.set(-5, 2, -4); s.add(r);
  return s;
}
function dust(scene, n = 260, spread = 30, color = 0x9fc6ff, size = 0.12) {
  const g = new THREE.BufferGeometry(); const p = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { p[i * 3] = (hash(i) - .5) * spread; p[i * 3 + 1] = (hash(i + 99) - .5) * spread * .6; p[i * 3 + 2] = (hash(i + 7) - .5) * spread - 4; }
  g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const pts = new THREE.Points(g, new THREE.PointsMaterial({ size, map: SOFT, transparent: true, opacity: .45, depthWrite: false, color, blending: THREE.AdditiveBlending }));
  scene.add(pts); return pts;
}
function glow(color, scale) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: SOFT, color, transparent: true, opacity: .55, depthWrite: false, blending: THREE.AdditiveBlending })); s.scale.set(scale, scale, 1); return s; }

// ---------- visual builders: return {scene, cam:{pos,target}, update(lt,dur,S), hud(ctx,lt,dur,S), camFn?} ----------
const B = {};

B.heart = (p) => {
  const scene = baseScene(p.gold ? 0x140f08 : 0x12080d); dust(scene, 220, 26, p.gold ? 0xffd27a : 0xff8a8a);
  const s = new THREE.Shape(); const x = 0, y = 0;
  s.moveTo(x + 5, y + 5); s.bezierCurveTo(x + 5, y + 5, x + 4, y, x, y); s.bezierCurveTo(x - 6, y, x - 6, y + 7, x - 6, y + 7);
  s.bezierCurveTo(x - 6, y + 11, x - 3, y + 15.4, x + 5, y + 19); s.bezierCurveTo(x + 12, y + 15.4, x + 16, y + 11, x + 16, y + 7);
  s.bezierCurveTo(x + 16, y + 7, x + 16, y, x + 10, y); s.bezierCurveTo(x + 7, y, x + 5, y + 5, x + 5, y + 5);
  const geo = new THREE.ExtrudeGeometry(s, { depth: 3, bevelEnabled: true, bevelThickness: 3, bevelSize: 2.5, bevelSegments: 10, curveSegments: 48 });
  geo.center(); geo.scale(.13, .13, .13); geo.rotateZ(Math.PI);
  const mat = new THREE.MeshPhysicalMaterial({ color: p.gold ? 0xe8a23a : 0xd8233a, roughness: .32, clearcoat: 1, clearcoatRoughness: .2, emissive: p.gold ? 0x5a3500 : 0x3a0008, emissiveIntensity: .6 });
  const heart = new THREE.Mesh(geo, mat); scene.add(heart);
  const halo = glow(p.gold ? 0xffc35a : 0xff3355, 9); halo.position.z = -1.5; scene.add(halo);
  const rings = [];
  if (p.tight) for (let i = 0; i < 3; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(2.6 + i * .5, .03, 8, 120), new THREE.MeshBasicMaterial({ color: 0xff5a4e, transparent: true, opacity: .5 })); scene.add(r); rings.push(r); }
  // orbiting blood cells
  const cellG = new THREE.SphereGeometry(.09, 12, 8); cellG.scale(1, .45, 1);
  const cells = new THREE.InstancedMesh(cellG, new THREE.MeshStandardMaterial({ color: 0xe23a4a, roughness: .5 }), 90); scene.add(cells);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  const bpm0 = p.bpm, bpm1 = p.to ?? p.bpm;
  const bpmAt = (lt, dur) => lerp(bpm0, bpm1, smooth((lt - dur * .2) / (dur * .55)));
  let ecg = [];
  return {
    scene, cam: { pos: [0, .2, 7.5], target: [0, 0, 0] },
    update(lt, dur) {
      let ph = 0; const st = 1 / 30; for (let t = 0; t < lt; t += st) ph += bpmAt(t, dur) / 60 * st;
      const f = ph % 1; const beat = Math.exp(-f * 9) * .13 + Math.exp(-Math.max(0, f - .18) * 12) * (f > .18 ? .07 : 0);
      heart.scale.setScalar(1 + beat); heart.rotation.y = Math.sin(lt * .35) * .5; heart.rotation.x = Math.sin(lt * .23) * .12;
      halo.material.opacity = .35 + beat * 2.5 * (p.glow ? 1.4 : 1);
      rings.forEach((r, i) => { const k = 1 - beat * 1.5; r.scale.setScalar(k * (1 + .02 * Math.sin(lt * 3 + i))); r.rotation.x = 1.2 + i * .25; r.rotation.y = lt * .2 * (i % 2 ? 1 : -1); });
      for (let i = 0; i < 90; i++) {
        const a = hash(i) * 6.28 + lt * (.25 + hash(i + 3) * .35) * (bpmAt(lt, dur) / 72), R = 3.2 + hash(i + 5) * 2.2, yy = (hash(i + 9) - .5) * 3.5;
        e.set(lt * hash(i + 1) * 2, lt * hash(i + 2), 0); q.setFromEuler(e);
        m4.compose(new THREE.Vector3(Math.cos(a) * R, yy + Math.sin(a * 2) * .3, Math.sin(a) * R - 1), q, new THREE.Vector3(1, 1, 1)); cells.setMatrixAt(i, m4);
      }
      cells.instanceMatrix.needsUpdate = true;
      this._bpm = bpmAt(lt, dur); this._f = f;
    },
    hud(c, lt, dur) {
      const bpm = Math.round(this._bpm);
      c.save(); c.globalAlpha = clamp(lt / .6);
      c.fillStyle = 'rgba(8,10,20,.55)'; roundRect(c, 40, 380, 330, 130, 18); c.fill();
      c.fillStyle = p.gold ? GOLD : CORAL; c.font = '800 64px M'; c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillText(bpm, 64, 462);
      c.fillStyle = '#cfd6e6'; c.font = '700 22px M'; c.fillText('BPM  HEART RATE', 64, 495);
      // ECG trace
      c.strokeStyle = p.gold ? GOLD : CORAL; c.lineWidth = 3; c.beginPath();
      const per = 60 / this._bpm;
      for (let i = 0; i <= 140; i++) { const tt = lt - (140 - i) / 140 * 2.2; const ph = ((tt % per) + per) % per / per; let v = 0;
        if (ph > .1 && ph < .14) v = -6; else if (ph >= .14 && ph < .18) v = 34; else if (ph >= .18 && ph < .22) v = -14; else if (ph > .4 && ph < .5) v = 7 * Math.sin((ph - .4) / .1 * Math.PI);
        const X = 190 + i * 1.2, Y = 445 - v; i ? c.lineTo(X, Y) : c.moveTo(X, Y); }
      c.stroke(); c.restore();
    }
  };
};

B.blood = (p) => {
  const scene = baseScene(0x1a0306, [2, 26]);
  const pts = []; for (let i = 0; i < 40; i++) pts.push(new THREE.Vector3(Math.sin(i * .7) * 6, Math.cos(i * .45) * 3, -i * 8));
  const curve = new THREE.CatmullRomCurve3(pts);
  const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 600, 3.2, 32, false), new THREE.MeshStandardMaterial({ color: 0x8a1222, roughness: .7, side: THREE.BackSide, emissive: 0x2a0207 }));
  scene.add(tube);
  const lamp = new THREE.PointLight(0xffb0a0, 40, 18); scene.add(lamp);
  const lathePts = []; for (let i = 0; i <= 12; i++) { const r = i / 12 * .5; const h = (.12 + .18 * Math.pow(i / 12, 2)) * Math.sqrt(1 - Math.pow(i / 12, 2) * .98); lathePts.push(new THREE.Vector2(r, h)); }
  for (let i = 12; i >= 0; i--) { const r = i / 12 * .5; const h = (.12 + .18 * Math.pow(i / 12, 2)) * Math.sqrt(1 - Math.pow(i / 12, 2) * .98); lathePts.push(new THREE.Vector2(r, -h)); }
  const rbcG = new THREE.LatheGeometry(lathePts, 28);
  const N = 170;
  const rbc = new THREE.InstancedMesh(rbcG, new THREE.MeshStandardMaterial({ color: 0xd8283a, roughness: .45, emissive: 0x300006 }), N); scene.add(rbc);
  const molG = new THREE.SphereGeometry(.13, 12, 10);
  const co = new THREE.InstancedMesh(molG, new THREE.MeshStandardMaterial({ color: 0x3b3b44, roughness: .4, metalness: .3 }), N); scene.add(co);
  const o2 = new THREE.InstancedMesh(molG, new THREE.MeshStandardMaterial({ color: 0x8fe9ff, emissive: 0x2aa9d8, emissiveIntensity: 1.2 }), N); scene.add(o2);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), zero = new THREE.Matrix4().makeScale(0, 0, 0);
  const lvl = (lt, dur) => lerp(p.co, p.to ?? p.co, smooth((lt - dur * .15) / (dur * .6)));
  let camU = 0;
  return {
    scene, cam: { pos: [0, 0, 0], target: [0, 0, -1] },
    camFn(cam, lt) {
      camU = .02 + lt * .0018; const a = curve.getPointAt(camU % 1), b = curve.getPointAt((camU + .01) % 1);
      cam.position.copy(a); cam.lookAt(b); lamp.position.copy(a);
    },
    update(lt, dur) {
      const L = lvl(lt, dur); this._L = L;
      for (let i = 0; i < N; i++) {
        const u = (camU + .004 + hash(i) * .09 + lt * .0006 * (1 + hash(i + 4))) % 1; const P = curve.getPointAt(u);
        const ang = hash(i + 2) * 6.28, rad = .4 + hash(i + 8) * 2.1; P.x += Math.cos(ang) * rad; P.y += Math.sin(ang) * rad;
        e.set(lt * (.5 + hash(i + 3)) + i, lt * .7 * hash(i + 6), i); q.setFromEuler(e);
        m4.compose(P, q, new THREE.Vector3(1, 1, 1)); rbc.setMatrixAt(i, m4);
        const off = new THREE.Vector3(0, .42, 0).applyQuaternion(q); const M = new THREE.Matrix4().makeTranslation(P.x + off.x, P.y + off.y, P.z + off.z);
        const isCO = hash(i + 17) < L;
        co.setMatrixAt(i, isCO ? M : zero); o2.setMatrixAt(i, isCO ? zero : M);
      }
      rbc.instanceMatrix.needsUpdate = co.instanceMatrix.needsUpdate = o2.instanceMatrix.needsUpdate = true;
    },
    hud(c, lt) {
      const L = this._L; c.save(); c.globalAlpha = clamp(lt / .6);
      c.fillStyle = 'rgba(8,10,20,.6)'; roundRect(c, 40, 398, 380, 110, 18); c.fill();
      c.font = '700 20px M'; c.fillStyle = '#cfd6e6'; c.textAlign = 'left'; c.fillText('CARBON MONOXIDE IN BLOOD', 62, 436);
      c.fillStyle = 'rgba(255,255,255,.12)'; roundRect(c, 62, 455, 336, 26, 13); c.fill();
      c.fillStyle = L > .5 ? CORAL : TEAL; roundRect(c, 62, 455, Math.max(26, 336 * L), 26, 13); c.fill();
      c.fillStyle = '#9aa3b8'; c.font = '600 16px M'; c.fillText('● CO   ', 62, 500); c.fillStyle = '#8fe9ff'; c.fillText('● OXYGEN', 130, 500);
      c.restore();
    }
  };
};

function brainGeo() {
  const g = new THREE.IcosahedronGeometry(2, 48); const pa = g.attributes.position; const v = new THREE.Vector3();
  for (let i = 0; i < pa.count; i++) {
    v.fromBufferAttribute(pa, i).normalize();
    let r = 2 + .07 * Math.sin(9 * v.x + 3 * Math.sin(5 * v.y)) * Math.sin(11 * v.y + 2 * v.z) + .05 * Math.sin(17 * v.z + 4 * v.x) * Math.cos(13 * v.y);
    r *= 1 - .1 * Math.exp(-Math.pow(v.x / .09, 2)) * clamp(v.y + .3);
    v.multiplyScalar(r); v.x *= 1.12; v.y *= .86; v.z *= 1.18; pa.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals(); return g;
}
const BRAIN = brainGeo();
B.brain = (p) => {
  const calm = p.calm; const scene = baseScene(calm ? 0x07141a : 0x0e0814); dust(scene, 240, 26, calm ? 0x7fe0d0 : 0xc8a0ff);
  const brain = new THREE.Mesh(BRAIN, new THREE.MeshPhysicalMaterial({ color: 0xf0a3b4, roughness: .55, clearcoat: .4, emissive: 0x2a0a14, emissiveIntensity: .5 }));
  scene.add(brain);
  const N = 180, rec = new THREE.InstancedMesh(new THREE.SphereGeometry(.07, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffffff }), N); brain.add(rec);
  const pa = BRAIN.attributes.position, m4 = new THREE.Matrix4(), col = new THREE.Color(), recPos = [];
  for (let i = 0; i < N; i++) { const k = Math.floor(hash(i * 3.3) * pa.count); const P = new THREE.Vector3().fromBufferAttribute(pa, k).multiplyScalar(1.02); recPos.push(P); m4.makeTranslation(P.x, P.y, P.z); rec.setMatrixAt(i, m4); }
  const burst = new THREE.InstancedMesh(new THREE.SphereGeometry(.05, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffd34d }), 220); scene.add(burst);
  const pulseLight = new THREE.PointLight(0xff3a3a, 0, 14); pulseLight.position.set(0, 1, 4); scene.add(pulseLight);
  const cr = p.craving;
  return {
    scene, cam: { pos: [0, .6, 7.8], target: [0, 0, 0] },
    update(lt, dur, S) {
      brain.rotation.y = lt * .22 + .6; brain.rotation.x = Math.sin(lt * .3) * .08;
      const pulse = .5 + .5 * Math.sin(lt * (2 + cr * 5));
      for (let i = 0; i < N; i++) {
        const on = hash(i + 50) < .85;
        if (calm) col.set(0x5fe0c8).multiplyScalar(.7 + .3 * Math.sin(lt * 2 + i));
        else if (p.empty || cr > .5) col.set(on ? 0xff3b3b : 0x666666).multiplyScalar(.6 + .8 * pulse * (hash(i) < cr ? 1 : .3));
        else col.set(0xffd34d).multiplyScalar(.7 + .3 * Math.sin(lt * 3 + i));
        rec.setColorAt(i, col);
      }
      rec.instanceColor.needsUpdate = true;
      pulseLight.intensity = (!calm && cr > .5) ? 25 * pulse * cr : 0;
      const zero = new THREE.Matrix4().makeScale(0, 0, 0);
      const hitT = p.hit && S.length > 2 ? S[2].t : 1e9;
      for (let i = 0; i < 220; i++) {
        const age = ((lt - hitT) * .6 + hash(i) * 1.2) % 1.6;
        if (lt < hitT) { burst.setMatrixAt(i, zero); continue; }
        const d = new THREE.Vector3(hash(i + 1) - .5, hash(i + 2) - .5, hash(i + 3) - .5).normalize().multiplyScalar(2.1 + age * 2.2);
        m4.makeTranslation(d.x, d.y, d.z); burst.setMatrixAt(i, m4);
      }
      burst.instanceMatrix.needsUpdate = true;
      this._c = clamp(cr * (.9 + .1 * pulse));
    },
    hud(c, lt) {
      c.save(); c.globalAlpha = clamp(lt / .6);
      c.fillStyle = 'rgba(8,10,20,.6)'; roundRect(c, 40, 410, 330, 96, 18); c.fill();
      c.font = '700 20px M'; c.fillStyle = '#cfd6e6'; c.textAlign = 'left'; c.fillText('CRAVING LEVEL', 62, 446);
      c.fillStyle = 'rgba(255,255,255,.12)'; roundRect(c, 62, 462, 286, 24, 12); c.fill();
      const g = c.createLinearGradient(62, 0, 348, 0); g.addColorStop(0, TEAL); g.addColorStop(.6, GOLD); g.addColorStop(1, CORAL);
      c.fillStyle = g; roundRect(c, 62, 462, Math.max(24, 286 * this._c), 24, 12); c.fill(); c.restore();
    }
  };
};

B.cigarette = (p) => {
  const scene = baseScene(0x0d0a0a); dust(scene, 180, 24, 0xffb38a, .1);
  const grp = new THREE.Group(); scene.add(grp);
  const body = new THREE.Mesh(new THREE.CylinderGeometry(.2, .2, 3.4, 40), new THREE.MeshStandardMaterial({ color: 0xf2f0ea, roughness: .8 })); body.rotation.z = Math.PI / 2; body.position.x = .3; grp.add(body);
  const filt = new THREE.Mesh(new THREE.CylinderGeometry(.205, .205, 1.2, 40), new THREE.MeshStandardMaterial({ color: 0xd88a3c, roughness: .7 })); filt.rotation.z = Math.PI / 2; filt.position.x = -2; grp.add(filt);
  const ash = new THREE.Mesh(new THREE.CylinderGeometry(.19, .2, .35, 40), new THREE.MeshStandardMaterial({ color: 0x77736e, roughness: 1 })); ash.rotation.z = Math.PI / 2; ash.position.x = 2.15; grp.add(ash);
  const emb = new THREE.Mesh(new THREE.CylinderGeometry(.18, .19, .06, 40), new THREE.MeshStandardMaterial({ color: 0x331100, emissive: 0xff5a10, emissiveIntensity: 3 })); emb.rotation.z = Math.PI / 2; emb.position.x = 2.33; grp.add(emb);
  const eg = glow(0xff6a20, 1.6); eg.position.x = 2.35; grp.add(eg);
  const tray = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 1.8, .45, 64, 1, true), new THREE.MeshStandardMaterial({ color: 0x3a3f4a, metalness: .7, roughness: .3, side: THREE.DoubleSide }));
  tray.position.set(1.2, -1.6, 0); scene.add(tray); const trayB = new THREE.Mesh(new THREE.CircleGeometry(1.8, 64), tray.material); trayB.rotation.x = -Math.PI / 2; trayB.position.set(1.2, -1.82, 0); scene.add(trayB);
  const NS = p.smoke ? 300 : 200; const smoke = [];
  for (let i = 0; i < NS; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: SOFT, color: 0xc9ccd6, transparent: true, depthWrite: false, opacity: 0 })); scene.add(s); smoke.push(s); }
  const ember = new THREE.Vector3();
  return {
    scene, cam: { pos: [0.4, .5, 7], target: [.6, -.1, 0] },
    update(lt, dur) {
      const stubT = p.stub ? dur * .78 : 1e9, k = smooth((lt - stubT) / .9);
      grp.rotation.z = lerp(.12 + Math.sin(lt * .4) * .03, -1.15, k); grp.position.set(lerp(-.6, .9, k), lerp(.3, -1.05, k), 0);
      grp.rotation.y = Math.sin(lt * .25) * .25;
      const fl = .75 + .25 * Math.sin(lt * 13) * Math.sin(lt * 7.3);
      emb.material.emissiveIntensity = 3 * fl * (1 - k); eg.material.opacity = .6 * fl * (1 - k);
      emb.getWorldPosition(ember);
      const life = 4.2;
      for (let i = 0; i < NS; i++) {
        const birth = Math.floor((lt - hash(i) * life) / life) * life + hash(i) * life; const age = lt - birth;
        const s = smoke[i]; if (birth > stubT || age < 0) { s.material.opacity = 0; continue; }
        const a = age / life; const sw = Math.sin(age * 1.7 + i) * .5 * a + Math.sin(age * .9 + i * 3) * .3 * a;
        s.position.set(ember.x + sw + a * .6, ember.y + .1 + age * .55, ember.z + Math.cos(age * 1.3 + i) * .35 * a);
        s.scale.setScalar(.25 + a * 2.2); s.material.opacity = (p.smoke ? .22 : .16) * Math.sin(Math.PI * clamp(a)) ;
      }
    }
  };
};

const MILES_DEFAULT = ['20 MIN', '12 HRS', '3 DAYS', '1 MONTH', '3 MONTHS', '1 YEAR', '5 YEARS', '10 YEARS', '15 YEARS'];
B.timeline = (p) => {
  const MILES = p.labels || MILES_DEFAULT, WARN = p.warn ?? 3;
  const scene = baseScene(0x070b18, [10, 70]); dust(scene, 300, 50, 0x8fd1ff);
  const roadTex = (() => { const c = document.createElement('canvas'); c.width = 64; c.height = 512; const g = c.getContext('2d'); const gr = g.createLinearGradient(0, 0, 64, 0);
    gr.addColorStop(0, '#0e1630'); gr.addColorStop(.5, '#16234a'); gr.addColorStop(1, '#0e1630'); g.fillStyle = gr; g.fillRect(0, 0, 64, 512);
    g.fillStyle = '#19c3a6'; for (let y = 0; y < 512; y += 64) g.fillRect(29, y, 6, 36); const t = new THREE.CanvasTexture(c); t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, 30); return t; })();
  const road = new THREE.Mesh(new THREE.PlaneGeometry(6, 220), new THREE.MeshStandardMaterial({ map: roadTex, roughness: .6, emissive: 0x0a1430 }));
  road.rotation.x = -Math.PI / 2; road.position.z = -100; scene.add(road);
  const SP = 12;
  MILES.forEach((m, i) => {
    const z = -i * SP - 6; const col = i < WARN ? 0xff5a4e : 0x19c3a6;
    const post = new THREE.Mesh(new THREE.CylinderGeometry(.08, .08, 2.6, 12), new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: .8 })); post.position.set(i % 2 ? 3.6 : -3.6, 1.3, z); scene.add(post);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(.5, .06, 12, 48), new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: 1.5 })); ring.position.set(post.position.x, 2.9, z); ring.userData.spin = true; scene.add(ring);
    const lab = labelSprite(m, .62, { bg: 'rgba(10,16,36,.85)', color: '#fff', size: 80, w: 640, h: 160, accent: i < WARN ? CORAL : TEAL }); lab.position.set(post.position.x * .9, 3.7, z); lab.userData.lab = true; scene.add(lab);
    const g = glow(col, 3); g.position.set(post.position.x, 2.9, z); scene.add(g);
  });
  let wave = null;
  if (p.wave || p.slip) {
    const pts = []; for (let i = 0; i <= 120; i++) { const z = -i * .9; const d = (-z - 6) / SP; const h = p.slip ? (1.2 + .8 * Math.exp(-Math.pow((d - 4) / .4, 2))) : (.3 + 4.5 * Math.exp(-Math.pow((d - 2) / 1.0, 2)) * (d < 2 ? clamp(d / 2 + .2) : 1) + .2); pts.push(new THREE.Vector3(0, h + .3, z)); }
    const curve = new THREE.CatmullRomCurve3(pts);
    wave = new THREE.Mesh(new THREE.TubeGeometry(curve, 400, .09, 10), new THREE.MeshStandardMaterial({ color: 0xffb35a, emissive: 0xff7a2a, emissiveIntensity: 1.4 }));
    scene.add(wave);
  }
  const rings = scene.children.filter(o => o.userData.spin);
  return {
    scene, cam: { pos: [0, 2.4, 6], target: [0, 1.6, -10] },
    camFn(cam, lt, dur) {
      if (p.wave || p.slip) { const k = ease(lt / dur); cam.position.set(9 - 2 * k, 5.5, lerp(-4, -22, k)); cam.lookAt(0, 2, lerp(-14, -30, k)); return; }
      const end = p.recap ? (MILES.length - 1) * SP + 6 : (p.fly ? 40 : 20);
      const k = p.recap ? smooth(lt / (dur * .92)) : ease(lt / dur); const z = lerp(8, -end, k);
      cam.position.set(Math.sin(lt * .3) * .6, 2.6, z); cam.lookAt(0, 2.1, z - 12);
    },
    update(lt, dur) {
      rings.forEach((r, i) => r.rotation.y = lt * 1.5 + i);
      scene.children.forEach(o => { if (o.userData.lab) o.material.opacity = clamp((o.position.distanceTo(camera.position) - 5) / 4); });
      if (wave) wave.geometry.setDrawRange(0, Math.floor(wave.geometry.index.count * clamp(lt / (dur * .7))) );
    }
  };
};

B.checklist = (p) => {
  const scene = baseScene(0x081221); dust(scene, 220, 26, 0x7fe0d0);
  const cards = p.items.map((t, i) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(6.4, 1.05, .14), [0, 0, 0, 0, new THREE.MeshStandardMaterial({ map: textTex(t, { w: 1280, h: 210, size: 84, bg: '#111b33', align: 'left', num: String(i + 1), accent: TEAL }), roughness: .5 }), 0].map(x => x || new THREE.MeshStandardMaterial({ color: 0x19c3a6, emissive: 0x0b5a4d })));
    m.position.set(0, (p.top ?? 2.25) - i * (p.gap ?? 1.18), 0); m.material.forEach(x => { x.transparent = true; }); scene.add(m); return m;
  });
  return {
    scene, cam: { pos: [0, .2, p.cz ?? 8.6], target: [0, .2, 0] },
    update(lt, dur, S) {
      cards.forEach((c, i) => {
        const at = S[Math.min(S.length - 1, i + 1)].t - .2; const k = ease((lt - at) / .7);
        c.rotation.x = lerp(-Math.PI / 2, 0, k) + Math.sin(lt * .8 + i) * .03; c.rotation.y = Math.sin(lt * .5 + i) * .06;
        c.scale.setScalar(lerp(.92, 1, k)); c.material.forEach(x => x.opacity = lerp(.18, 1, k)); if (k < 1) c.rotation.x = lerp(-.35, 0, k);
        const active = lt >= at && (i === cards.length - 1 || lt < S[Math.min(S.length - 1, i + 2)].t - .2);
        c.position.x = lerp(c.position.x, active ? .35 : 0, .25);
      });
    }
  };
};

B.symptoms = (p) => {
  const scene = baseScene(0x140a10); dust(scene, 220, 26, 0xff9a8a);
  const n = p.items.length; const bubs = p.items.map((t, i) => {
    const g = new THREE.Group(); const sph = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 30), new THREE.MeshPhysicalMaterial({ color: 0xff5a4e, transparent: true, opacity: .42, roughness: .1, clearcoat: 1, emissive: 0x6a1a14 }));
    g.add(sph); const l = labelSprite(t, .8, { size: 84, w: 900, h: 160 }); l.position.z = 1.05; g.add(l);
    const a = i / n * Math.PI * 2; g.position.set(Math.cos(a) * 3.6, Math.sin(a) * 1.9, (hash(i) - .5) * 1.5); scene.add(g); return g;
  });
  return {
    scene, cam: { pos: [0, 0, 9], target: [0, 0, 0] },
    update(lt, dur, S) {
      const t0 = S[1] ? S[1].t : dur * .1, t1 = S[3] ? S[3].t + S[3].dur : dur * .7;
      bubs.forEach((b, i) => { const at = lerp(t0, t1, i / (n - 1)) - .3; const k = ease((lt - at) / .6); b.scale.setScalar(.9 * k + .0001 + .04 * Math.sin(lt * 2 + i));
        b.position.y += Math.sin(lt * .9 + i * 2) * .003; b.rotation.y = Math.sin(lt * .4 + i) * .3; });
    }
  };
};

B.senses = (p) => {
  const scene = baseScene(p.home ? 0x07131a : 0x120d08); dust(scene, 200, 24, p.home ? 0x9ff0d8 : 0xffd29a);
  const grp = new THREE.Group(); scene.add(grp);
  if (p.home) {
    const house = new THREE.Mesh(new THREE.BoxGeometry(2.6, 2, 2.2), new THREE.MeshStandardMaterial({ color: 0xf3efe6, roughness: .8 })); grp.add(house);
    const roof = new THREE.Mesh(new THREE.ConeGeometry(2.25, 1.4, 4), new THREE.MeshStandardMaterial({ color: 0xe0574a })); roof.position.y = 1.7; roof.rotation.y = Math.PI / 4; grp.add(roof);
    const door = new THREE.Mesh(new THREE.BoxGeometry(.6, 1, .05), new THREE.MeshStandardMaterial({ color: 0x19c3a6 })); door.position.set(0, -.5, 1.11); grp.add(door);
    const win = new THREE.Mesh(new THREE.BoxGeometry(.6, .5, .05), new THREE.MeshStandardMaterial({ color: 0xffe9a0, emissive: 0xffc860, emissiveIntensity: 1 })); win.position.set(.8, .3, 1.11); grp.add(win);
    const ground = new THREE.Mesh(new THREE.CircleGeometry(4.5, 64), new THREE.MeshStandardMaterial({ color: 0x1f6b4f })); ground.rotation.x = -Math.PI / 2; ground.position.y = -1; grp.add(ground);
  } else {
    const prof = [[0, -.9], [.75, -.9], [.85, .8], [.8, .8], [.7, -.8], [0, -.8]].map(a => new THREE.Vector2(a[0], a[1]));
    const cup = new THREE.Mesh(new THREE.LatheGeometry(prof, 48), new THREE.MeshStandardMaterial({ color: 0xf5f1e8, roughness: .4, side: THREE.DoubleSide })); grp.add(cup);
    const cof = new THREE.Mesh(new THREE.CircleGeometry(.78, 48), new THREE.MeshStandardMaterial({ color: 0x5a3216 })); cof.rotation.x = -Math.PI / 2; cof.position.y = .62; grp.add(cof);
    const hand = new THREE.Mesh(new THREE.TorusGeometry(.38, .09, 16, 40, Math.PI * 1.3), cup.material); hand.position.set(.9, 0, 0); hand.rotation.z = -Math.PI * .65; grp.add(hand);
    const plate = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.3, .1, 64), cup.material); plate.position.y = -.95; grp.add(plate);
  }
  const N = 160, parts = [];
  const cols = p.home ? [0x3f8f7c, 0x3a6f99, 0x5f8f78] : [0xffc96b, 0xff8e6b, 0xfff0c0, 0xc8ff9a];
  for (let i = 0; i < N; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: SOFT, color: cols[i % cols.length], transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); scene.add(s); parts.push(s); }
  return {
    scene, cam: { pos: [0, .9, 7], target: [0, .4, 0] },
    update(lt) {
      grp.rotation.y = lt * .25;
      parts.forEach((s, i) => { const life = 5, age = (lt + hash(i) * life) % life, a = age / life; const ang = hash(i + 1) * 6.28 + age * .8;
        const R = (p.home ? 2.4 : .3) + a * (p.home ? 1.5 : 2.2); s.position.set(Math.cos(ang) * R, (p.home ? -.5 : .7) + age * .7, Math.sin(ang) * R);
        s.scale.setScalar(.2 + .25 * hash(i + 3)); s.material.opacity = .8 * Math.sin(Math.PI * a); });
    }
  };
};

B.money = () => {
  const scene = baseScene(0x0b1210); dust(scene, 200, 24, 0xffe08a);
  const coinG = new THREE.CylinderGeometry(.5, .5, .1, 40); const N = 260;
  const coins = new THREE.InstancedMesh(coinG, new THREE.MeshStandardMaterial({ color: 0xf5b942, metalness: .9, roughness: .25, emissive: 0x3a2400 }), N); scene.add(coins);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), zero = new THREE.Matrix4().makeScale(0, 0, 0);
  return {
    scene, cam: { pos: [0, 5.5, 9], target: [0, 1.4, 0] },
    update(lt, dur) {
      const shown = Math.floor(N * clamp(lt / (dur * .8)));
      for (let i = 0; i < N; i++) {
        if (i >= shown) { coins.setMatrixAt(i, zero); continue; }
        const stack = i % 9, h = Math.floor(i / 9); const x = (stack - 4) * 1.25, z = (hash(stack) - .5) * 1.5;
        const age = lt - (i / N) * dur * .8; const drop = Math.max(0, 1.5 - age * 6);
        q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), hash(i) * 6); m4.compose(new THREE.Vector3(x, h * .11 + drop, z), q, new THREE.Vector3(1, 1, 1)); coins.setMatrixAt(i, m4);
      }
      coins.instanceMatrix.needsUpdate = true; coins.rotation.y = Math.sin(lt * .2) * .2;
    }
  };
};

B.calendar = (p) => {
  const scene = baseScene(0x07121a); dust(scene, 220, 26, 0x7fe0d0);
  const tiles = [];
  for (let i = 0; i < 28; i++) {
    const front = new THREE.MeshStandardMaterial({ map: textTex(String(i + 1), { w: 256, h: 256, size: 110, bg: '#19c3a6', color: '#06231e' }) });
    const back = new THREE.MeshStandardMaterial({ map: textTex(String(i + 1), { w: 256, h: 256, size: 110, bg: '#26304a', color: '#7d88a3' }) });
    const side = new THREE.MeshStandardMaterial({ color: 0x1b2440 });
    const m = new THREE.Mesh(new THREE.BoxGeometry(1, 1, .12), [side, side, side, side, back, front]);
    m.position.set((i % 7 - 3) * 1.18 - .9, (1.5 - Math.floor(i / 7)) * 1.18 + .55, 0); scene.add(m); tiles.push(m);
  }
  return {
    scene, cam: { pos: [0, .3, 11], target: [0, .3, 0] },
    update(lt, dur) {
      const done = clamp((lt - dur * .08) / (dur * .6)) * 28; this._d = Math.floor(done);
      tiles.forEach((m, i) => { const k = ease(done - i); m.rotation.y = Math.PI * k + Math.sin(lt * .6 + i * .3) * .05; m.position.z = Math.sin(Math.PI * clamp(done - i)) * .6; });
      scene.rotation.y = Math.sin(lt * .25) * .15; scene.rotation.x = Math.sin(lt * .2) * .05;
    },
    hud(c, lt) { c.save(); c.globalAlpha = clamp(lt / .6); c.fillStyle = 'rgba(8,10,20,.6)'; roundRect(c, 40, 410, 250, 96, 18); c.fill();
      c.fillStyle = TEAL; c.font = '800 56px M'; c.textAlign = 'left'; c.fillText(`DAY ${Math.max(1, this._d)}`, 62, 478); c.restore(); }
  };
};

B.vessels = () => {
  const scene = baseScene(0x10070b); dust(scene, 200, 26, 0xff9aa8);
  const segs = []; let id = 0;
  const grow = (from, dir, len, rad, depth) => {
    const to = from.clone().add(dir.clone().multiplyScalar(len)); const mid = from.clone().lerp(to, .5).add(new THREE.Vector3(hash(id) - .5, hash(id + 1) - .5, hash(id + 2) - .5).multiplyScalar(len * .25));
    const curve = new THREE.QuadraticBezierCurve3(from, mid, to); segs.push({ curve, rad, depth, id: id++ });
    if (depth < 5) for (let k = 0; k < 2; k++) { const nd = dir.clone().applyAxisAngle(new THREE.Vector3(0, 0, 1), (k ? 1 : -1) * (.35 + hash(id) * .3)).applyAxisAngle(new THREE.Vector3(1, 0, 0), (hash(id + 5) - .5) * .8).normalize(); grow(to, nd, len * .78, rad * .68, depth + 1); }
  };
  grow(new THREE.Vector3(0, -4, 0), new THREE.Vector3(0, 1, 0), 2.2, .28, 0);
  const mat = new THREE.MeshStandardMaterial({ color: 0x6b2a2a, emissive: 0x200508, roughness: .5 });
  segs.forEach(s => scene.add(new THREE.Mesh(new THREE.TubeGeometry(s.curve, 16, s.rad, 10), mat)));
  const pulses = new THREE.InstancedMesh(new THREE.SphereGeometry(.09, 10, 8), new THREE.MeshBasicMaterial({ color: 0xff8fa0 }), segs.length * 2); scene.add(pulses);
  const m4 = new THREE.Matrix4(), cA = new THREE.Color(0x6b2a2a), cB = new THREE.Color(0xff3d55);
  return {
    scene, cam: { pos: [0, .5, 10], target: [0, .5, 0] },
    update(lt, dur) {
      const h = smooth(lt / (dur * .7)); mat.color.copy(cA).lerp(cB, h); mat.emissive.setRGB(.12 * h + .05, .01, .02);
      scene.rotation.y = Math.sin(lt * .2) * .5;
      for (let i = 0; i < segs.length * 2; i++) { const s = segs[i % segs.length]; const u = ((lt * (.3 + h * .7) + hash(i) + s.depth * .25) % 1); const P = s.curve.getPoint(u); const sc = .4 + h; m4.makeScale(sc, sc, sc).setPosition(P); pulses.setMatrixAt(i, m4); }
      pulses.instanceMatrix.needsUpdate = true;
    }
  };
};

B.lungs = (p) => {
  const scene = baseScene(0x0c0a12); dust(scene, 220, 26, 0xffb0c0);
  const grp = new THREE.Group(); scene.add(grp);
  const lobeG = new THREE.SphereGeometry(1, 64, 48); const pa = lobeG.attributes.position; const v = new THREE.Vector3();
  for (let i = 0; i < pa.count; i++) { v.fromBufferAttribute(pa, i); const y = v.y; v.x *= 1.15 * (1 - .25 * clamp(y)); v.y *= 1.75; v.z *= .9; if (v.x < 0) v.x *= .55; v.multiplyScalar(1 + .03 * Math.sin(v.x * 9) * Math.sin(v.y * 7)); pa.setXYZ(i, v.x, v.y, v.z); }
  lobeG.computeVertexNormals();
  const mat = new THREE.MeshPhysicalMaterial({ color: 0x6e5a52, roughness: .55, clearcoat: .3, emissive: 0x1a0505 });
  const L = new THREE.Mesh(lobeG, mat); L.position.x = 1.25; grp.add(L);
  const R = new THREE.Mesh(lobeG, mat); R.scale.x = -1; R.position.x = -1.25; grp.add(R);
  const tmat = new THREE.MeshStandardMaterial({ color: 0xe8c9c9, roughness: .5 });
  const tr = new THREE.Mesh(new THREE.CylinderGeometry(.22, .22, 2, 24), tmat); tr.position.y = 2.2; grp.add(tr);
  [-1, 1].forEach(sx => { const b = new THREE.Mesh(new THREE.CylinderGeometry(.14, .16, 1.3, 16), tmat); b.position.set(sx * .5, .95, 0); b.rotation.z = sx * .9; grp.add(b); });
  const spots = new THREE.InstancedMesh(new THREE.SphereGeometry(.08, 8, 6), new THREE.MeshBasicMaterial({ color: 0x1a1210, transparent: true, opacity: .8 }), 140); grp.add(spots);
  const m4 = new THREE.Matrix4();
  for (let i = 0; i < 140; i++) { const s = hash(i) < .5 ? 1 : -1; const a = hash(i + 1) * 6.28, b = (hash(i + 2) - .5) * 2.6; const P = new THREE.Vector3(s * 1.25 + Math.cos(a) * .9 * (s > 0 ? 1.1 : 1.1), b * 1.2, Math.sin(a) * .85); m4.makeTranslation(P.x, P.y, P.z); spots.setMatrixAt(i, m4); }
  const halo = glow(0xff8fa8, 9); halo.position.z = -2; scene.add(halo);
  // cilia close-up
  let field = null, cil = null, mucus = null;
  if (p.cilia) {
    field = new THREE.Group(); scene.add(field); field.visible = false;
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(14, 8), new THREE.MeshStandardMaterial({ color: 0xc86a7a, roughness: .7 })); fl.rotation.x = -Math.PI / 2; field.add(fl);
    const cg = new THREE.CylinderGeometry(.025, .04, .9, 6); cg.translate(0, .45, 0);
    cil = new THREE.InstancedMesh(cg, new THREE.MeshStandardMaterial({ color: 0xffd0d8, roughness: .5 }), 1400); field.add(cil);
    mucus = new THREE.InstancedMesh(new THREE.SphereGeometry(.22, 16, 12), new THREE.MeshPhysicalMaterial({ color: 0xd8e27a, roughness: .2, clearcoat: 1, transparent: true, opacity: .85 }), 22); field.add(mucus);
  }
  const hA = new THREE.Color(0x6e5a52), hB = new THREE.Color(0xf08a9a), q = new THREE.Quaternion(), e = new THREE.Euler();
  return {
    scene, cam: { pos: [0, .4, 8.5], target: [0, .3, 0] },
    camFn(cam, lt, dur, S) {
      if (field && S[1] && lt > S[1].t - .3) { const k = ease((lt - S[1].t + .3) / 1.2); cam.position.set(lerp(0, -1, k) + Math.sin(lt * .2) * .5, lerp(.4, 2.2, k), lerp(8.5, 4.2, k)); cam.lookAt(0, .3, 0); grp.visible = k < .5; field.visible = k >= .5; halo.visible = k < .5; return true; }
      return false;
    },
    update(lt, dur) {
      const h = lerp(p.health, p.to ?? p.health, smooth((lt - dur * .1) / (dur * .7)));
      mat.color.copy(hA).lerp(hB, h); spots.material.opacity = .85 * (1 - h); halo.material.opacity = .15 + .4 * h * (p.glow ? 1.3 : 1);
      let br = 1 + .05 * Math.sin(lt * 1.4); if (p.cough) { const c = (lt % 3.2); br -= c < .35 ? .1 * Math.sin(c / .35 * Math.PI) : 0; }
      grp.scale.setScalar(br); grp.rotation.y = Math.sin(lt * .3) * .35;
      if (cil) {
        const strength = clamp(.3 + h);
        for (let i = 0; i < 1400; i++) { const x = (i % 56 - 28) * .22 + (hash(i) - .5) * .1, z = (Math.floor(i / 56) - 12.5) * .22 + (hash(i + 1) - .5) * .1;
          const ang = Math.sin(lt * 4 * strength - x * 1.4) * .6 * strength; e.set(0, 0, -ang); q.setFromEuler(e); m4.compose(new THREE.Vector3(x, 0, z), q, new THREE.Vector3(1, .7 + .3 * hash(i + 2), 1)); cil.setMatrixAt(i, m4); }
        cil.instanceMatrix.needsUpdate = true;
        for (let i = 0; i < 22; i++) { const x = ((hash(i) * 14 + lt * .9 * strength) % 14) - 7; m4.makeTranslation(x, 1.05 + .08 * Math.sin(lt * 3 + i), (hash(i + 3) - .5) * 5); mucus.setMatrixAt(i, m4); }
        mucus.instanceMatrix.needsUpdate = true;
      }
    }
  };
};

B.stats = (p) => {
  const scene = baseScene(0x080d1c); dust(scene, 200, 26, 0x9fc6ff);
  const n = p.bars.length, max = Math.max(...p.bars.map(b => b[1]));
  const bars = p.bars.map((b, i) => {
    const col = i === 0 && !p.years ? 0xff5a4e : 0x19c3a6;
    const m = new THREE.Mesh(new THREE.BoxGeometry(1.3, 1, 1.3), new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: .25, roughness: .35 }));
    const x = (i - (n - 1) / 2) * (n > 2 ? 2.2 : 3); m.position.x = x; scene.add(m);
    const lab = labelSprite(b[0], .42, { size: 64, w: 900, h: 140, weight: 700, color: '#d8deeb' }); lab.position.set(x, -.45, .8); scene.add(lab);
    const val = labelSprite(p.years ? `+${b[1]} yrs` : p.abs ? `${p.prefix || ''}${b[1].toLocaleString('en-US')}${p.suffix || ''}` : `${Math.round(b[1] / max * 100)}%`, .6, { size: 96, w: 600, h: 160, color: i === 0 && !p.years ? CORAL : TEAL }); scene.add(val);
    return { m, val, h: b[1] / max * 3.0 };
  });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 12), new THREE.MeshStandardMaterial({ color: 0x0e1730, roughness: .9 })); floor.rotation.x = -Math.PI / 2; floor.position.y = -.01; scene.add(floor);
  const at = p.at || (p.years ? [2, 3, 3, 3] : [0, 1]);
  return {
    scene, cam: { pos: [0, 1.9, 9.5], target: [0, 1.0, 0] },
    update(lt, dur, S) {
      bars.forEach((b, i) => { const si = Math.min(S.length - 1, at[i] ?? 1); const t0 = (S[si].t) + (p.years && i > 1 ? (i - 1) * S[si].dur / 3.2 : 0) + (i === 0 && !p.years ? .3 : 0);
        const k = ease((lt - t0) / 1.2); const h = Math.max(.001, b.h * k); b.m.scale.y = h; b.m.position.y = h / 2; b.val.position.set(b.m.position.x, h + .55, 0); b.val.material.opacity = clamp(k * 2); });
      scene.rotation.y = Math.sin(lt * .2) * .12;
    },
    hud(c, lt) { c.save(); c.globalAlpha = clamp(lt / .6); c.font = '700 22px M'; c.fillStyle = '#cfd6e6'; c.textAlign = 'left'; c.fillText(p.unit.toUpperCase(), 42, 140); c.restore(); }
  };
};

B.loop = (p) => {
  const scene = baseScene(0x0a0c1c); dust(scene, 240, 26, 0xb8a8ff);
  const R = 2.1, cols = [0xff5a4e, 0xf5b942, 0x19c3a6];
  const ring = new THREE.Mesh(new THREE.TorusGeometry(R, .05, 12, 200), new THREE.MeshStandardMaterial({ color: 0x5866a8, emissive: 0x1c2450 })); ring.position.y = .55; scene.add(ring);
  const orbs = p.items.map((t, i) => {
    const a = Math.PI / 2 - i / 3 * Math.PI * 2; const g = new THREE.Group(); g.position.set(Math.cos(a) * R, Math.sin(a) * R, 0);
    const m = new THREE.Mesh(new THREE.SphereGeometry(.62, 40, 30), new THREE.MeshPhysicalMaterial({ color: cols[i], emissive: cols[i], emissiveIntensity: .2, roughness: .25, clearcoat: 1 })); g.add(m);
    const gl2 = glow(cols[i], 3.2); g.add(gl2);
    const l = labelSprite(t, .55, { size: 84, w: 700, h: 160, bg: 'rgba(10,14,30,.85)', accent: '#' + cols[i].toString(16).padStart(6, '0') }); l.position.set(i === 0 ? 2.0 : (i === 1 ? 1.9 : -1.9), i === 0 ? 0 : .15, .8); g.add(l);
    g.position.y += .55; scene.add(g); return { g, m, gl2 };
  });
  const pulse = glow(0xffffff, 1.3); scene.add(pulse); const core = new THREE.Mesh(new THREE.SphereGeometry(.14, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffffff })); scene.add(core);
  return {
    scene, cam: { pos: [0, 0, 9], target: [0, 0, 0] },
    update(lt, dur, S) {
      const loopT = S[5] ? S[5].t : dur * .7; const fast = lt > loopT ? 1 + (lt - loopT) * .6 : 1;
      let ph; if (lt < loopT) { const k = S.findLastIndex(x => x.t - .2 <= lt); const idx = clamp(k - 2, 0, 2); const st = S[Math.max(2, Math.min(4, k))]?.t ?? 0; ph = idx / 3 + (lt < (S[2]?.t ?? 0) ? 0 : ease((lt - st) / 1) * 0); }
      else ph = 2 / 3 + (lt - loopT) * .35 * fast;
      const a = Math.PI / 2 - ph * Math.PI * 2; pulse.position.set(Math.cos(a) * R, Math.sin(a) * R + .55, .1); core.position.copy(pulse.position);
      orbs.forEach((o, i) => { const at = S[i + 2] ? S[i + 2].t - .2 : 0; const on = lt >= at; const act = on && (lt > loopT ? Math.abs(((ph % 1) + 1) % 1 - i / 3) < .08 : (lt < (S[i + 3]?.t ?? 1e9) - .2));
        o.m.material.emissiveIntensity = act ? 1.1 : on ? .35 : .08; o.gl2.material.opacity = act ? .8 : on ? .3 : .08; o.g.scale.setScalar(lerp(o.g.scale.x, act ? 1.15 : 1, .2)); });
      scene.rotation.y = Math.sin(lt * .25) * .25; scene.rotation.x = Math.sin(lt * .18) * .08;
    }
  };
};

// ---------- money / economics builders ----------
// linechart {points:[numbers], up:true|false, label:'', prefix:'', suffix:''}: a 3D line + area growing left to right.
B.linechart = (p) => {
  const pts0 = p.points || [10, 12, 11, 15, 14, 19, 18, 24, 27, 33]; const up = p.up ?? (pts0[pts0.length - 1] >= pts0[0]);
  const col = up ? 0xe3a72f : 0xff5a4e; const scene = baseScene(0x0b1226); dust(scene, 200, 26, up ? 0xffe08a : 0xff9a8a);
  const mn = Math.min(...pts0), mx = Math.max(...pts0); const W3 = 8.6, H3 = 3.8;
  const P = pts0.map((v, i) => new THREE.Vector3(-W3 / 2 + (PORT ? 0 : 1.4) + i / (pts0.length - 1) * W3, (v - mn) / (mx - mn || 1) * H3 - 1.4, 0));
  const curve = new THREE.CatmullRomCurve3(P, false, 'centripetal');
  const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 400, .07, 10), new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: .9 })); scene.add(tube);
  const N = 300, pos = new Float32Array((N + 1) * 6), idx = [];
  for (let i = 0; i <= N; i++) { const q = curve.getPoint(i / N); pos.set([q.x, q.y, 0, q.x, -1.8, 0], i * 6); if (i < N) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } }
  const ag = new THREE.BufferGeometry(); ag.setAttribute('position', new THREE.BufferAttribute(pos, 3)); ag.setIndex(idx);
  const area = new THREE.Mesh(ag, new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: .18, side: THREE.DoubleSide, depthWrite: false })); scene.add(area);
  const grid = new THREE.GridHelper(14, 14, 0x2a3a6a, 0x1a2648); grid.position.y = -1.8; scene.add(grid);
  const head = new THREE.Mesh(new THREE.SphereGeometry(.16, 20, 16), new THREE.MeshBasicMaterial({ color: 0xffffff })); scene.add(head);
  const hg = glow(col, 1.6); scene.add(hg);
  return {
    scene, cam: { pos: [0, 1.2, 10.5], target: [0, .4, 0] },
    update(lt, dur) {
      const k = clamp(lt / (dur * .75)); tube.geometry.setDrawRange(0, Math.floor(tube.geometry.index.count * k)); ag.setDrawRange(0, Math.floor(idx.length * k));
      const h = curve.getPoint(Math.max(.001, k)); head.position.copy(h); hg.position.copy(h);
      const vi = k * (pts0.length - 1), i0 = Math.floor(vi), f = vi - i0; this._v = lerp(pts0[i0], pts0[Math.min(i0 + 1, pts0.length - 1)], f);
      scene.rotation.y = Math.sin(lt * .2) * .12;
    },
    hud(c, lt) { if (!p.label) return; c.save(); c.globalAlpha = clamp(lt / .6); c.fillStyle = 'rgba(8,10,20,.6)'; roundRect(c, 40, 380, 360, 120, 18); c.fill();
      c.fillStyle = up ? GOLD : CORAL; c.font = '800 56px M'; c.textAlign = 'left'; c.fillText(`${p.prefix || ''}${Math.round(this._v).toLocaleString('en-US')}${p.suffix || ''}`, 62, 450);
      c.fillStyle = '#cfd6e6'; c.font = '700 20px M'; c.fillText(p.label.toUpperCase(), 62, 482); c.restore(); }
  };
};

// candles {n:40, trend:1 bull | -1 bear | 0 crash-then-recovery}: 3D candlestick chart drawn over time.
B.candles = (p) => {
  const n = p.n || 40, tr = p.trend ?? 1; const scene = baseScene(0x090f1e); dust(scene, 200, 28, 0x9fc6ff);
  let v = 50; const data = [];
  for (let i = 0; i < n; i++) { const drift = tr === 0 ? (i < n * .45 ? .6 : i < n * .6 ? -4 : 1.4) : tr * 1.1; const o = v; const c = o + drift + (hash(i) - .5) * 6; const hi = Math.max(o, c) + hash(i + 7) * 2.5, lo = Math.min(o, c) - hash(i + 9) * 2.5; data.push({ o, c, hi, lo }); v = c; }
  const mn = Math.min(...data.map(d => d.lo)), mx = Math.max(...data.map(d => d.hi)); const y = x => (x - mn) / (mx - mn) * 4.0 - 2.2; const sp = .32;
  const grp = new THREE.Group(); scene.add(grp);
  const mUp = new THREE.MeshStandardMaterial({ color: 0x19c3a6, emissive: 0x0b5a4d, roughness: .4 }), mDn = new THREE.MeshStandardMaterial({ color: 0xff5a4e, emissive: 0x5a1a14, roughness: .4 });
  const bars = data.map((d, i) => { const m = d.c >= d.o ? mUp : mDn; const g = new THREE.Group(); const bh = Math.max(.05, Math.abs(y(d.c) - y(d.o)));
    const body = new THREE.Mesh(new THREE.BoxGeometry(.2, bh, .2), m); body.position.y = (y(d.c) + y(d.o)) / 2; g.add(body);
    const wick = new THREE.Mesh(new THREE.BoxGeometry(.04, y(d.hi) - y(d.lo), .04), m); wick.position.y = (y(d.hi) + y(d.lo)) / 2; g.add(wick);
    g.position.x = (i - n / 2) * sp; grp.add(g); return g; });
  const grid = new THREE.GridHelper(16, 16, 0x2a3a6a, 0x1a2648); grid.position.y = -2.4; scene.add(grid);
  return {
    scene, cam: { pos: [0, 1.1, 10.5], target: [0, .4, 0] },
    update(lt, dur) { const shown = clamp(lt / (dur * .8)) * n; bars.forEach((b, i) => { const k = ease(shown - i); b.scale.set(1, Math.max(.001, k), 1); b.visible = k > .001; });
      grp.position.x = -Math.max(0, (shown - n * .6)) * sp * .5; scene.rotation.y = Math.sin(lt * .18) * .18; }
  };
};

// globe {arcs: 8}: ink-blue globe with glowing trade/money flows between points.
B.globe = (p) => {
  const scene = baseScene(0x070b18); dust(scene, 260, 30, 0x8fd1ff);
  const R = 2.4, g = new THREE.Group(); scene.add(g);
  g.add(new THREE.Mesh(new THREE.SphereGeometry(R, 64, 48), new THREE.MeshStandardMaterial({ color: 0x22357f, roughness: .55, emissive: 0x0c1538 })));
  const lp = []; for (let la = -60; la <= 60; la += 30) for (let lo = 0; lo < 360; lo += 4) { const a = (n) => { const t = THREE.MathUtils.degToRad; return new THREE.Vector3().setFromSphericalCoords(R * 1.002, t(90 - la), t(n)); }; lp.push(a(lo), a(lo + 4)); }
  for (let lo = 0; lo < 360; lo += 30) for (let la = -88; la < 88; la += 4) { const t = THREE.MathUtils.degToRad; lp.push(new THREE.Vector3().setFromSphericalCoords(R * 1.002, t(90 - la), t(lo)), new THREE.Vector3().setFromSphericalCoords(R * 1.002, t(90 - la - 4), t(lo))); }
  g.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(lp), new THREE.LineBasicMaterial({ color: 0x3d5aa8, transparent: true, opacity: .45 })));
  const cities = []; for (let i = 0; i < 14; i++) { const t = THREE.MathUtils.degToRad; cities.push(new THREE.Vector3().setFromSphericalCoords(R, t(40 + hash(i) * 80), t(-75 + hash(i + 50) * 150))); }
  cities.forEach(c => { const d = new THREE.Mesh(new THREE.SphereGeometry(.06, 10, 8), new THREE.MeshBasicMaterial({ color: 0xe3a72f })); d.position.copy(c); g.add(d); const gl2 = glow(0xe3a72f, .5); gl2.position.copy(c); g.add(gl2); });
  const arcs = []; const na = p.arcs || 9;
  for (let i = 0; i < na; i++) { const a = cities[i % cities.length], b = cities[(i * 5 + 3) % cities.length]; const mid = a.clone().add(b).multiplyScalar(.5).normalize().multiplyScalar(R * (1.25 + a.distanceTo(b) * .08));
    const cv = new THREE.QuadraticBezierCurve3(a, mid, b); const m = new THREE.Mesh(new THREE.TubeGeometry(cv, 60, .018, 6), new THREE.MeshBasicMaterial({ color: i % 2 ? 0x19c3a6 : 0xe3a72f, transparent: true, opacity: .8 })); g.add(m);
    const pulse = new THREE.Mesh(new THREE.SphereGeometry(.05, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff })); g.add(pulse); arcs.push({ cv, m, pulse, i }); }
  const halo = glow(0x3d7bff, 8.5); halo.position.z = -1; scene.add(halo);
  return {
    scene, cam: { pos: [0, .6, 8], target: [0, 0, 0] },
    update(lt, dur) { g.rotation.y = Math.sin(lt * .12) * .5; g.rotation.x = .15;
      arcs.forEach(a => { const st = .4 + (a.i / na) * Math.min(dur * .3, 6); const k = clamp((lt - st) / 1.2); a.m.geometry.setDrawRange(0, Math.floor(a.m.geometry.index.count * k)); a.pulse.visible = k >= 1; a.pulse.position.copy(a.cv.getPoint(((lt - st) * .4) % 1)); }); }
  };
};

// cta {label:'FULL STORY', sub:'15-MIN VIDEO ON INKONOMICS'}: Short ending - the Inkonomics ink drop falls, splashes,
// becomes a play button, and an arrow points to the channel name (bottom-left in the Shorts player).
B.cta = (p) => {
  const scene = baseScene(0x0b1226); dust(scene, 220, 26, 0xffe08a);
  const sh = new THREE.Shape(); sh.moveTo(0, 1.9); sh.bezierCurveTo(0, 1.9, 1.05, .6, 1.05, -.15); sh.absarc(0, -.15, 1.05, 0, Math.PI, true); sh.bezierCurveTo(-1.05, .6, 0, 1.9, 0, 1.9);
  const dg = new THREE.ExtrudeGeometry(sh, { depth: .35, bevelEnabled: true, bevelThickness: .12, bevelSize: .08, bevelSegments: 6, curveSegments: 40 }); dg.center();
  const drop = new THREE.Mesh(dg, new THREE.MeshPhysicalMaterial({ color: 0x1b2a6b, roughness: .25, clearcoat: 1, emissive: 0x0a1235 })); scene.add(drop);
  const tri = new THREE.Shape(); tri.moveTo(-.32, -.42); tri.lineTo(.48, 0); tri.lineTo(-.32, .42); tri.lineTo(-.32, -.42);
  const play = new THREE.Mesh(new THREE.ExtrudeGeometry(tri, { depth: .08, bevelEnabled: false }), new THREE.MeshStandardMaterial({ color: 0xe3a72f, emissive: 0xe3a72f, emissiveIntensity: .7 })); drop.add(play); play.position.set(.06, -.25, .3);
  const rings = [0, 1, 2].map(i => { const r = new THREE.Mesh(new THREE.TorusGeometry(1, .025, 8, 100), new THREE.MeshBasicMaterial({ color: 0xe3a72f, transparent: true, opacity: 0 })); r.rotation.x = -Math.PI / 2; r.position.y = -1.6; scene.add(r); return r; });
  const halo = glow(0xe3a72f, 5); halo.position.z = -1; scene.add(halo);
  const lab = labelSprite(p.label || 'FULL STORY', .7, { size: 88, w: 900, h: 160, bg: 'rgba(227,167,47,.95)', color: '#0b1226' }); lab.position.set(0, 2.55, 0); scene.add(lab);
  return {
    scene, cam: { pos: [0, .3, 8], target: [0, .2, 0] },
    update(lt) {
      const fall = ease(lt / .9); drop.position.y = lerp(6, 0, fall) + (lt > .9 ? Math.exp(-(lt - .9) * 5) * Math.sin((lt - .9) * 18) * .15 : 0);
      drop.rotation.y = Math.sin(lt * .8) * .35; play.scale.setScalar(ease((lt - 1.1) / .5) + .0001);
      rings.forEach((r, i) => { const a = lt - .85 - i * .25; r.visible = a > 0; const s = .6 + Math.max(0, a) * 2.2; r.scale.setScalar(s); r.material.opacity = clamp(1 - a / 1.4) * .9; });
      halo.material.opacity = .25 + .2 * Math.sin(lt * 3); lab.material.opacity = clamp((lt - 1.3) / .4);
    },
    hud(c, lt) {
      const k = ease((lt - 1.6) / .5); if (k <= 0) return; c.save(); c.globalAlpha = k;
      const bx = 40, by = (PORT ? LH * .80 : LH - 230) + Math.sin(lt * 5) * 6;
      c.fillStyle = 'rgba(8,10,20,.75)'; roundRect(c, bx, by - 54, PORT ? 520 : 560, 60, 14); c.fill();
      c.fillStyle = '#fff'; c.font = '800 26px M'; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText(p.sub || 'TAP INKONOMICS FOR THE 15-MIN VIDEO', bx + 20, by - 24);
      c.strokeStyle = GOLD; c.lineWidth = 7; c.lineCap = 'round'; c.beginPath(); c.moveTo(bx + 40, by + 14); c.lineTo(bx + 40, by + 84); c.moveTo(bx + 22, by + 64); c.lineTo(bx + 40, by + 86); c.lineTo(bx + 58, by + 64); c.stroke();
      c.restore();
    }
  };
};

// ---------- networking builders (LinkedIn technical series) ----------
const NCOL = { coral: 0xff5a4e, teal: 0x19c3a6, gold: 0xf5b942, blue: 0x5a8cff };
const KIND = {
  spine: { c: 0x3d5aa8, w: 1.9, h: .62 }, leaf: { c: 0x1d8f7e, w: 1.9, h: .62 }, edge: { c: 0xc2413a, w: 2.1, h: .7 },
  host: { c: 0x2a3552, w: 2.1, h: .62 }, gw: { c: 0xb07d1c, w: 2.3, h: .7 }
};
const SI = (S, i) => S[Math.max(0, Math.min(S.length - 1, i))];
function tubeBetween(a, b, r, mat) {
  const d = new THREE.Vector3().subVectors(b, a); const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, d.length(), 8), mat);
  m.position.copy(a).addScaledVector(d, .5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize()); return m;
}
// net {nodes:[{id,label,kind,x,y}], links:[[a,b]], theme:'split'|'unified', flows:[{path:[ids],color,at,tunnel}], hl:{id:sentence}, bgp:[[a,b]], bgpAt, still}
B.net = (p) => {
  const split = p.theme === 'split';
  const scene = baseScene(split ? 0x0a0f1f : 0x07141a); dust(scene, 200, 28, split ? 0x9fc6ff : 0x8ff0dc, .1);
  const pos = {}; const nodes = {};
  if (split) { // two zones: physical fabric (top) and NSX overlay (bottom)
    const z1 = new THREE.Mesh(new THREE.PlaneGeometry(13.4, 3.1), new THREE.MeshBasicMaterial({ color: 0x18264f, transparent: true, opacity: .55 })); z1.position.set(0, 1.75, -.6); scene.add(z1);
    const z2 = new THREE.Mesh(new THREE.PlaneGeometry(13.4, 1.7), new THREE.MeshBasicMaterial({ color: 0x3a1620, transparent: true, opacity: .55 })); z2.position.set(0, -.9, -.6); scene.add(z2);
  } else {
    const z = new THREE.Mesh(new THREE.PlaneGeometry(13.4, 4.9), new THREE.MeshBasicMaterial({ color: 0x0f3a3a, transparent: true, opacity: .45 })); z.position.set(0, .85, -.6); scene.add(z);
  }
  p.nodes.forEach(n => {
    const k = KIND[n.kind] || KIND.leaf; const g = new THREE.Group(); g.position.set(n.x, n.y, 0); pos[n.id] = g.position.clone();
    const box = new THREE.Mesh(new THREE.BoxGeometry(k.w, k.h, .55), new THREE.MeshStandardMaterial({ color: k.c, emissive: k.c, emissiveIntensity: .28, roughness: .35, metalness: .2 })); g.add(box);
    const lab = labelSprite(n.label, .44, { size: 84, w: 760, h: 130, weight: 800 }); lab.position.z = .6; lab.material.depthTest = false; lab.renderOrder = 10; g.add(lab);
    const halo = glow(n.kind === 'edge' ? 0xff5a4e : 0xf5b942, 3.4); halo.material.opacity = 0; halo.position.z = -.2; g.add(halo);
    scene.add(g); nodes[n.id] = { g, box, halo, n };
  });
  const lmat = new THREE.MeshStandardMaterial({ color: 0x5a6f9e, emissive: 0x1a2550, roughness: .6 });
  p.links.forEach(([a, b]) => { const A = pos[a].clone(), Bp = pos[b].clone(); const dy = Math.sign(Bp.y - A.y) * .31; A.y += dy; Bp.y -= dy; scene.add(tubeBetween(A, Bp, .025, lmat)); });
  // BGP session arcs
  const bgps = (p.bgp || []).map(([a, b]) => {
    const A = pos[a], Bp = pos[b]; const mid = A.clone().add(Bp).multiplyScalar(.5); mid.y -= 1.5; mid.z = .8;
    const cv = new THREE.QuadraticBezierCurve3(A.clone().add(new THREE.Vector3(0, -.35, 0)), mid, Bp.clone().add(new THREE.Vector3(0, -.35, 0)));
    const m = new THREE.Mesh(new THREE.TubeGeometry(cv, 80, .045, 8), new THREE.MeshBasicMaterial({ color: 0xf5b942, transparent: true, opacity: .95 })); scene.add(m);
    const lab = labelSprite('MP-BGP EVPN', .34, { size: 80, w: 760, h: 130, bg: 'rgba(245,185,66,.95)', color: '#0b1226' }); lab.position.copy(cv.getPoint(.5)).add(new THREE.Vector3(0, -.3, .2)); scene.add(lab);
    return { m, lab, cv };
  });
  // flows
  const flows = (p.flows || []).map((f, fi) => {
    const pts = f.path.map(id => pos[id].clone().add(new THREE.Vector3(0, 0, .45)));
    const cv = new THREE.CatmullRomCurve3(pts, false, 'catmullrom', .05); const col = NCOL[f.color] || NCOL.teal;
    const trail = new THREE.Mesh(new THREE.TubeGeometry(cv, 300, f.tunnel ? .09 : .05, 8), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: f.tunnel ? .55 : .7 })); scene.add(trail);
    const pk = [0, 1, 2].map(() => { const g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.SphereGeometry(.13, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffffff }))); g.add(glow(col, 1.2)); scene.add(g); return g; });
    return { f, cv, trail, pk, len: cv.getLength() };
  });
  return {
    scene, cam: { pos: [0, .5, 10.3], target: [0, .45, 0] },
    update(lt, dur, S) {
      if (p.still) lt = 30;
      Object.values(nodes).forEach(o => { const at = p.hl && p.hl[o.n.id] !== undefined ? SI(S, p.hl[o.n.id]).t - .1 : null;
        const on = at !== null && lt >= at; o.halo.material.opacity = on ? .55 + .25 * Math.sin(lt * 4) : 0; o.box.material.emissiveIntensity = on ? .7 : .28;
        o.g.rotation.y = Math.sin(lt * .4 + o.n.x) * .08; });
      bgps.forEach(b => { const at = p.still ? -1 : SI(S, p.bgpAt ?? 0).t - .1; const k = clamp((lt - at) / 1.0);
        b.m.geometry.setDrawRange(0, Math.floor(b.m.geometry.index.count * k)); b.lab.material.opacity = clamp((lt - at - .6) / .4); b.m.material.opacity = .65 + .3 * Math.sin(lt * 5); });
      flows.forEach(fl => { const at = p.still ? -10 : SI(S, fl.f.at ?? 0).t - .1; const k = clamp((lt - at) / 2.2);
        fl.trail.geometry.setDrawRange(0, Math.floor(fl.trail.geometry.index.count * ease(k)));
        fl.pk.forEach((g, j) => { const ph = (lt - at) / 3.2 - j / 3; g.visible = ph > 0 && !p.still; if (g.visible) g.position.copy(fl.cv.getPointAt(((ph % 1) + 1) % 1)); });
      });
      scene.rotation.y = p.still ? 0 : Math.sin(lt * .15) * .06; scene.rotation.x = p.still ? 0 : -.05 + Math.sin(lt * .11) * .03;
    },
    hud(c, lt) {
      if (p.still) return; c.save(); c.globalAlpha = clamp(lt / .6) * .9; c.font = '800 19px M'; c.textAlign = 'left';
      const tag = (t, x, y, col) => { const w = c.measureText(t).width + 26; c.fillStyle = 'rgba(8,10,20,.65)'; roundRect(c, x, y, w, 34, 8); c.fill(); c.fillStyle = col; c.fillText(t, x + 13, y + 23); };
      if (PORT) { if (split) { tag('PHYSICAL · VXLAN EVPN', 40, 300, '#9fc6ff'); tag('NSX · GENEVE', 40, 344, CORAL); } else tag('ONE EVPN FABRIC', 40, 300, TEAL); }
      else if (split) { tag('PHYSICAL FABRIC · VXLAN EVPN', 40, 120, '#9fc6ff'); tag('NSX OVERLAY · GENEVE', 40, 164, CORAL); }
      else tag('ONE EVPN-VXLAN FABRIC', 40, 120, TEAL);
      c.restore();
    }
  };
};


// sse {zones:[{x,y,w,h,color,label}], nodes:[{id,label,kind,x,y}], links:[[a,b,'tunnel'?]], flows:[{path,color,at,tunnel}], hl:{id:sentence},
//      tags:[[text,color]], still}: generic cloud / SSE topology (users and branches -> SSE provider -> AWS network -> apps).
const SKIND = {
  user: { c: 0x4f6fd0, w: 2.3, h: .62 }, branch: { c: 0x3d5aa8, w: 2.0, h: .62 }, sse: { c: 0x7a4fc9, w: 2.6, h: .72 },
  ssec: { c: 0xb07d1c, w: 2.5, h: .7 }, tgw: { c: 0x1d8f7e, w: 2.4, h: .7 }, vpc: { c: 0x2a3552, w: 2.2, h: .62 },
  conn: { c: 0xc2413a, w: 2.0, h: .56 }, app: { c: 0x34405e, w: 2.2, h: .62 },
  // cloudhub kinds (Azure Virtual WAN / any hub-and-spoke): hub router, in-hub security (firewall / NVA / SaaS), spoke network, on-prem, internet
  hub: { c: 0x1d8f7e, w: 2.4, h: .7 }, fw: { c: 0xc2413a, w: 2.2, h: .6 }, vnet: { c: 0x2a3552, w: 2.1, h: .6 },
  onprem: { c: 0x3d5aa8, w: 2.3, h: .62 }, inet: { c: 0x34405e, w: 2.0, h: .6 },
  // sdwan kinds: control components (Manager / Controller / Validator), WAN edge, WAN transport, DC hub edge, DC apps
  ctrl: { c: 0x9a6c16, w: 2.5, h: .66 }, wedge: { c: 0x3d5aa8, w: 2.1, h: .62 }, wan: { c: 0x34405e, w: 2.4, h: .62 },
  dchub: { c: 0x1d8f7e, w: 2.3, h: .7 }, apps: { c: 0x2a3552, w: 2.1, h: .6 },
  // zt kinds (Zero Trust / ZTNA: NIST 800-207 PE/PA/PEP, ZPA-style brokers): user device + agent, identity provider, app connector / gateway (PEP)
  client: { c: 0x4f6fd0, w: 2.6, h: .62 }, idp: { c: 0x9a6c16, w: 2.3, h: .6 }, pep: { c: 0xc2413a, w: 2.4, h: .58 },
  // netdevops kinds: Git repo, test runner (pyATS / scripts), virtual lab switch, real hardware switch, production
  repo: { c: 0x34405e, w: 2.4, h: .6 }, runner: { c: 0x4f6fd0, w: 2.85, h: .62 }, virt: { c: 0x2a3552, w: 2.85, h: .62 },
  hw: { c: 0x1d8f7e, w: 2.75, h: .66 }, prod: { c: 0x3d5aa8, w: 2.85, h: .62 },
  // aci kinds: EPG (forwarding group in one BD), endpoint / VM, L3Out external EPG, APIC controller
  epg: { c: 0x1d8f7e, w: 2.7, h: .62 }, vm: { c: 0x2a3552, w: 2.6, h: .58 }, extepg: { c: 0x3d5aa8, w: 2.8, h: .6 }, apic: { c: 0x9a6c16, w: 2.3, h: .62 },
  // mcloud kinds (cloud-to-cloud private interconnect): gateway attach point (e.g. Direct Connect gateway), managed interconnect object,
  // the other cloud's router, one physical link inside the interconnect, region hub (e.g. Cloud WAN core network edge)
  // nsxvpc kinds (VCF / NSX VPC networking): physical VLAN gateway (SVI), Distributed VLAN connection (DLC), Distributed Transit Gateway,
  // VPC Gateway, VM on the legacy VLAN port group (DVPG), VM in the VPC subnet
  pgw: { c: 0x3d5aa8, w: 2.6, h: .66 }, dlc: { c: 0xb07d1c, w: 2.6, h: .66 }, dtgw: { c: 0x1d8f7e, w: 2.6, h: .68 },
  vpcgw: { c: 0x7a4fc9, w: 2.6, h: .62 }, dvm: { c: 0x34405e, w: 2.2, h: .56 }, ovm: { c: 0x2a3552, w: 2.2, h: .56 },
  dxgw: { c: 0xb07d1c, w: 2.1, h: .7 }, ic: { c: 0x7a4fc9, w: 2.15, h: .72 }, csp: { c: 0x3d5aa8, w: 2.2, h: .66 }, lnk: { c: 0x34405e, w: 1.7, h: .48 }, cne: { c: 0x1d8f7e, w: 2.3, h: .66 },
  // ztb kinds (Zero Trust Branch / device segmentation): LAN endpoint (camera, laptop, printer), core / access switch, branch gateway appliance
  dev: { c: 0x34405e, w: 2.2, h: .58 }, csw: { c: 0x3d5aa8, w: 2.4, h: .62 }, ztgw: { c: 0xb07d1c, w: 2.5, h: .7 },
  // evpn kinds (campus EVPN fabric / subnet slicing): access leaf (switch stack), anchor / aggregation switch, endpoint
  leaf: { c: 0x3d5aa8, w: 2.1, h: .62 }, anchor: { c: 0xb07d1c, w: 2.3, h: .7 }, host: { c: 0x34405e, w: 1.9, h: .54 },
  // psci kinds (GCP Private Service Connect interface / managed service egress): producer VM (multi-NIC), network attachment
  // (consumer-side subnet the interface lands in), Cloud DNS private zone
  // ztplan kinds (NIST SP 800-207 migration: subjects incl. non-person entities, inventory / PIP): privileged user, service account / NPE, inventory
  admin: { c: 0xb07d1c, w: 2.4, h: .6 }, npe: { c: 0x1d8f7e, w: 2.4, h: .6 }, inv: { c: 0x34405e, w: 2.5, h: .62 },
  // apiauth kinds (controller API access: who logs in, the controller, where secrets live): automation script, controller (e.g. SD-WAN Manager), secret store
  script: { c: 0x4f6fd0, w: 2.85, h: .62 }, mgr: { c: 0x9a6c16, w: 3.0, h: .8 }, vault: { c: 0x7a4fc9, w: 2.85, h: .62 },
  // acipbr kinds (Cisco ACI policy-based redirect): spine switch, ACI leaf (reuse leaf), L4-L7 service node (reuse fw)
  spine: { c: 0x9a6c16, w: 2.1, h: .62 }, sleaf: { c: 0x1d8f7e, w: 2.4, h: .62 },
  // compact spine for fabrics with many spines (e.g. 8 spines across the frame; spine-and-leaf sizing)
  spn: { c: 0x9a6c16, w: 1.2, h: .56 },
  pvm: { c: 0x7a4fc9, w: 2.5, h: .7 }, natt: { c: 0xb07d1c, w: 2.75, h: .7 }, dnsz: { c: 0x9a6c16, w: 2.4, h: .6 }
};
B.sse = (p) => {
  const scene = baseScene(0x08111d); dust(scene, 200, 28, 0x9fc6ff, .1);
  const pos = {}; const nodes = {};
  // zones: {x,y,w,h,color,label, at?, fill?}: 'at' (sentence) fades the zone in, e.g. a security group appearing around nodes
  const zones = (p.zones || []).map(z => {
    const col = NCOL[z.color] || z.color || 0x18264f; const fo = z.fill ?? .2;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(z.w, z.h), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: fo })); m.position.set(z.x, z.y, z.at !== undefined ? -.5 : -.6); scene.add(m);
    const edge = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.PlaneGeometry(z.w, z.h)), new THREE.LineBasicMaterial({ color: col, transparent: true, opacity: .7 })); edge.position.copy(m.position); scene.add(edge);
    let l = null; if (z.label) { l = labelSprite(z.label, .34, { size: 70, w: Math.max(900, z.label.length * 44), h: 120, weight: 800, color: '#' + col.toString(16).padStart(6, '0') }); l.position.set(z.x - z.w / 2 + 1.25 * Math.max(900, z.label.length * 44) / 900 + (z.lx || 0), z.y + z.h / 2 + .2 + (z.ly || 0), -.4); scene.add(l); }
    return { z, m, edge, l, fo };
  });
  p.nodes.forEach(n => {
    const k = SKIND[n.kind] || KIND[n.kind] || SKIND.vpc; const g = new THREE.Group(); g.position.set(n.x, n.y, 0); pos[n.id] = g.position.clone();
    const geo = n.kind === 'sse' ? new THREE.CapsuleGeometry(k.h / 2, k.w - k.h, 6, 16) : new THREE.BoxGeometry(k.w, k.h, .55);
    if (n.kind === 'sse') geo.rotateZ(Math.PI / 2);
    const box = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: k.c, emissive: k.c, emissiveIntensity: .28, roughness: .35, metalness: .2 })); g.add(box);
    const lab = labelSprite(n.label, .42, { size: 80, w: 800, h: 130, weight: 800 }); lab.position.z = .6; lab.material.depthTest = false; lab.renderOrder = 10; g.add(lab);
    const halo = glow(n.kind === 'conn' || n.kind === 'fw' ? 0xff5a4e : 0xf5b942, 3.4); halo.material.opacity = 0; halo.position.z = -.2; g.add(halo);
    scene.add(g); nodes[n.id] = { g, box, halo, n };
  });
  // links: [a, b, style?]  style 'tunnel' (overlay tunnel) | 'ctrl' (control connection, gold) ; links touching a node in p.down fade out
  const links = (p.links || []).map(([a, b, st]) => { const A = pos[a].clone(), Bp = pos[b].clone(); A.z = Bp.z = -.1;
    const mat = st === 'tunnel' ? new THREE.MeshBasicMaterial({ color: 0x8a7ad8, transparent: true, opacity: .6 })
      : st === 'ctrl' ? new THREE.MeshBasicMaterial({ color: 0xf5b942, transparent: true, opacity: .45 })
      : new THREE.MeshStandardMaterial({ color: 0x5a6f9e, emissive: 0x1a2550, roughness: .6, transparent: true, opacity: 1 });
    const m = tubeBetween(A, Bp, st === 'tunnel' ? .06 : st === 'ctrl' ? .022 : .025, mat); scene.add(m); return { m, a, b, base: mat.opacity }; });
  // down: {id: sentence}: node goes dark with an OFFLINE tag (sentence 0 = from frame one)
  const downAt = (id, S) => { const d = p.down && p.down[id]; if (d === undefined) return null; return d === 0 ? -1 : SI(S, d).t - .1; };
  Object.values(nodes).forEach(o => { if (!p.down || p.down[o.n.id] === undefined) return;
    const t = labelSprite(p.downLabel || 'OFFLINE', .3, { size: 70, w: 520, h: 110, bg: 'rgba(255,90,78,.95)', color: '#ffffff' }); t.position.set(0, .62, .7); t.material.depthTest = false; t.renderOrder = 11; o.g.add(t); o.off = t; });
  const P = (id) => Array.isArray(id) ? new THREE.Vector3(id[0], id[1], 0) : pos[id].clone();   // flow waypoints: node id or [x, y]
  // marks: [{x, y, text, color, at}]: label pills (e.g. 'BLOCKED', '/32') that pop in at a sentence (at 0 = from frame one)
  const marks = (p.marks || []).map(mk => { const col = { coral: 'rgba(255,90,78,.95)', teal: 'rgba(25,195,166,.95)', gold: 'rgba(245,185,66,.95)', blue: 'rgba(90,140,255,.95)' }[mk.color] || 'rgba(255,90,78,.95)';
    const l = labelSprite(mk.text, mk.s || .3, { size: 70, w: Math.max(420, mk.text.length * 64 + 80), h: 110, bg: col, color: mk.color === 'gold' || mk.color === 'teal' ? '#0b1226' : '#ffffff' });
    l.userData.sx0 = l.scale.x; l.userData.sy0 = l.scale.y; l.position.set(mk.x, mk.y, .9); l.material.depthTest = false; l.renderOrder = 12; l.material.opacity = 0; scene.add(l); return { mk, l }; });
  const flows = (p.flows || []).map(f => {
    const pts = f.path.map(id => P(id).add(new THREE.Vector3(0, 0, .45)));
    const cv = new THREE.CatmullRomCurve3(pts, false, 'catmullrom', .05); const col = NCOL[f.color] || NCOL.teal;
    const trail = new THREE.Mesh(new THREE.TubeGeometry(cv, 300, f.tunnel ? .09 : .055, 8), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: f.tunnel ? .55 : .75 })); scene.add(trail);
    const pk = [0, 1, 2].map(() => { const g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.SphereGeometry(.13, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffffff }))); g.add(glow(col, 1.2)); scene.add(g); return g; });
    return { f, cv, trail, pk };
  });
  return {
    scene, cam: { pos: [p.cx ?? 1.0, .4, 11.6], target: [p.cx ?? 1.0, .35, 0] },
    update(lt, dur, S) {
      if (p.still) lt = 30;
      zones.forEach(o => { if (o.z.at === undefined) return; const at = o.z.at === 0 ? -1 : SI(S, o.z.at).t - .1; const k = p.still ? 1 : ease(clamp((lt - at) / .6));
        o.m.material.opacity = o.fo * k; o.edge.material.opacity = .9 * k; if (o.l) o.l.material.opacity = k; const sc = .92 + .08 * k; o.m.scale.set(sc, sc, 1); o.edge.scale.set(sc, sc, 1); });
      Object.values(nodes).forEach(o => { const at = p.hl && p.hl[o.n.id] !== undefined ? SI(S, p.hl[o.n.id]).t - .1 : null;
        const on = at !== null && lt >= at; o.halo.material.opacity = on ? .55 + .25 * Math.sin(lt * 4) : 0; o.box.material.emissiveIntensity = on ? .75 : .28;
        o.g.rotation.y = Math.sin(lt * .4 + o.n.x) * .08;
        const da = downAt(o.n.id, S); if (da !== null) { const k = p.still ? 1 : clamp((lt - da) / .5); const c0 = new THREE.Color((SKIND[o.n.kind] || KIND[o.n.kind] || SKIND.vpc).c);
          o.box.material.color.copy(c0).lerp(new THREE.Color(0x30343f), k); o.box.material.emissive.copy(c0).lerp(new THREE.Color(0x101218), k);
          o.box.material.emissiveIntensity = lerp(o.box.material.emissiveIntensity, .1, k); o.off.material.opacity = k * (.8 + .2 * Math.sin(lt * 5)); } });
      links.forEach(l => { const da = [downAt(l.a, S), downAt(l.b, S)].filter(x => x !== null); if (!da.length) return;
        const k = p.still ? 1 : clamp((lt - Math.min(...da)) / .5); l.m.material.opacity = lerp(l.base, .06, k); });
      flows.forEach(fl => { const at = p.still ? -10 : (fl.f.at === 0 ? -0.6 : SI(S, fl.f.at ?? 0).t - .1); const k = clamp((lt - at) / 2.2);
        fl.trail.geometry.setDrawRange(0, Math.floor(fl.trail.geometry.index.count * ease(k)));
        fl.pk.forEach((g, j) => { const ph = (lt - at) / 3.2 - j / 3; g.visible = ph > 0 && !p.still; if (g.visible) g.position.copy(fl.cv.getPointAt(((ph % 1) + 1) % 1)); });
      });
      marks.forEach(o => { const at = p.still ? -10 : (o.mk.at === 0 || o.mk.at === undefined ? -1 : SI(S, o.mk.at).t - .1); const k = ease(clamp((lt - at) / .35));
        o.l.material.opacity = k; const sc = (.6 + .4 * k) * (1 + (p.still ? 0 : .04 * Math.sin(lt * 5))); o.l.scale.set(o.l.userData.sx0 * sc, o.l.userData.sy0 * sc, 1); });
      scene.rotation.y = p.still ? 0 : Math.sin(lt * .15) * .05; scene.rotation.x = p.still ? 0 : -.04 + Math.sin(lt * .11) * .025;
    },
    hud(c, lt) {
      if (p.still || !p.tags) return; c.save(); c.globalAlpha = clamp(lt / .6) * .9; c.font = '800 19px M'; c.textAlign = 'left';
      p.tags.forEach(([t, col], i) => { const w = c.measureText(t).width + 26; const y = 120 + i * 44; c.fillStyle = 'rgba(8,10,20,.65)'; roundRect(c, 40, y, w, 34, 8); c.fill();
        c.fillStyle = { coral: CORAL, teal: TEAL, gold: GOLD, blue: '#9fc6ff' }[col] || col; c.fillText(t, 53, y + 23); });
      c.restore();
    }
  };
};

// cloudhub {zones, nodes, links, flows, hl, tags, still}: cloud hub-and-spoke design (regions / hubs with in-hub firewall,
//   spoke VNets / VPCs, branches, internet). Kinds: hub, fw, vnet, onprem, inet (+ all sse kinds). Same params as sse.
B.cloudhub = (p) => B.sse({ cx: 0, ...p });

// pbr {zones, nodes, links, flows, hl, marks, tags, still, ptable:{title, note, rows:[{n, match, to, color, at}], hit:[[row, sentence]]}}:
//   policy-based routing view (e.g. AWS Transit Gateway policy tables): the sse/cloudhub diagram plus, when ptable is set, an ordered
//   rule panel on the left (rule number, match, target route table). Rows pop in at their 'at' sentence; 'hit' marks which row the
//   current packet matched (last hit whose sentence has started stays lit). With ptable the camera shifts so the diagram sits right
//   of the panel: keep node x within -4.4..3.6, no tags and bullets=[] on those scenes. Rule numbers / CIDRs verbatim from the doc.
B.pbr = (p) => {
  const T = p.ptable; const b = B.sse({ ...p, cx: T ? -2.6 : (p.cx ?? 0) }); if (!T) return b;
  const COL = (x) => ({ coral: CORAL, teal: TEAL, gold: GOLD, blue: '#5a8cff' }[x] || x || GOLD);
  const AT = (S, a) => (a === 0 || a === undefined) ? -1 : SI(S, a).t - .1;
  const base = b.hud;
  b.hud = (c, lt, dur, S) => {
    if (base) base(c, lt, dur, S); if (p.still) return;
    const x0 = 26, y0 = 104, w = 432, rh = 72, rows = T.rows || []; const h = 58 + rows.length * (rh + 8);
    const k0 = ease(lt / .5); c.save(); c.globalAlpha = k0; c.textBaseline = 'middle';
    c.fillStyle = 'rgba(6,10,22,.9)'; roundRect(c, x0, y0, w, h, 14); c.fill(); c.strokeStyle = 'rgba(245,185,66,.6)'; c.lineWidth = 2; roundRect(c, x0, y0, w, h, 14); c.stroke();
    c.fillStyle = 'rgba(245,185,66,.15)'; roundRect(c, x0, y0, w, 44, 14); c.fill();
    c.font = '800 19px M'; c.fillStyle = '#fff'; c.textAlign = 'left'; c.fillText(T.title || 'POLICY TABLE', x0 + 16, y0 + 22);
    if (T.note) { c.font = '700 14px M'; c.fillStyle = GOLD; c.textAlign = 'right'; c.fillText(T.note, x0 + w - 14, y0 + 22); }
    c.restore();
    let cur = -1; (T.hit || []).forEach(([r, s]) => { if (lt >= AT(S, s)) cur = r; });
    rows.forEach((r, i) => { const k = ease((lt - AT(S, r.at) - i * .08) / .45); if (k <= 0) return; const y = y0 + 54 + i * (rh + 8), col = COL(r.color);
      c.save(); c.globalAlpha = k * k0; c.translate((1 - k) * -40, 0); const on = i === cur;
      c.fillStyle = on ? 'rgba(245,185,66,.12)' : 'rgba(14,20,40,.9)'; roundRect(c, x0 + 10, y, w - 20, rh, 10); c.fill();
      if (on) { c.strokeStyle = col; c.lineWidth = 3; c.globalAlpha = k * k0 * (.7 + .3 * Math.sin(lt * 6)); roundRect(c, x0 + 10, y, w - 20, rh, 10); c.stroke(); c.globalAlpha = k * k0; }
      c.fillStyle = col; roundRect(c, x0 + 20, y + 15, 62, 42, 8); c.fill();
      c.fillStyle = col === CORAL ? '#fff' : '#0b1226'; c.font = '800 19px "DejaVu Sans Mono", monospace'; c.textAlign = 'center'; c.fillText(String(r.n), x0 + 51, y + 37);
      c.textAlign = 'left'; c.font = '700 19px "DejaVu Sans Mono", monospace'; c.fillStyle = '#e6ecf5'; c.fillText(r.match, x0 + 96, y + 24);
      c.font = '800 19px M'; c.fillStyle = col; c.fillText('→ ' + r.to, x0 + 96, y + 52);
      c.restore(); });
  };
  return b;
};

// sdwan {zones, nodes, links, flows, hl, tags, down:{id:sentence}, downLabel, still}: Cisco Catalyst SD-WAN fabric view
//   (control components, WAN edges, transport, DC hub). Kinds: ctrl, wedge, wan, dchub, apps (+ sse / cloudhub kinds).
//   Links: [a,b,'ctrl'] control connection, [a,b,'tunnel'] overlay. Flow waypoints may be [x,y] for curved backup paths.
B.sdwan = (p) => B.sse({ cx: 0, ...p });

// zt {zones, nodes, links, flows, hl, tags, down, downLabel, still}: Zero Trust access view (user + agent, IdP, broker /
//   policy decision in the cloud ('sse' kind = capsule), app connectors / PEPs, private apps). Same params as sse; kinds client, idp, pep.
B.zt = (p) => B.sse({ cx: 0, ...p });

// ztplan {zones, nodes, links, flows, hl, tags, marks, down, downLabel, still}: NIST SP 800-207 migration view: subjects column
//   (human user, privileged admin, service account / non-person entity), inventory feeding the policy engine (sse capsule) and
//   policy administrator, PEP, resources. Kinds: admin, npe, inv (+ all sse / zt kinds). Same params as sse.
B.ztplan = (p) => B.sse({ cx: 0, ...p });

// aci {zones, nodes, links, flows, hl, tags, down, downLabel, still}: Cisco ACI policy view inside a VRF (EPGs / bridge domains,
//   endpoints, L3Out external EPG) with security groups (ESGs) drawn as zones that fade in at a sentence (zone.at).
//   Kinds: epg, vm, extepg, apic (+ all sse kinds). Links [a,b,'ctrl'] read as contracts. Same params as sse.
B.aci = (p) => B.sse({ cx: 0, ...p });

// cli {title, lines:[[text, sentence]], note}: terminal panel; each config line types in at its sentence.
//   Lines starting with '!' are dim, lines starting with '*' are highlighted gold (the '*' is not shown). Keep text verbatim from vendor docs.
B.cli = (p) => {
  const scene = baseScene(0x070d18); dust(scene, 260, 26, 0x8ff0dc, .1);
  const grid = new THREE.GridHelper(40, 40, 0x19c3a6, 0x1d3550); grid.rotation.x = Math.PI / 2; grid.position.z = -4; grid.material.transparent = true; grid.material.opacity = .25; scene.add(grid);
  const halo = glow(0x19c3a6, 9); halo.position.z = -3; scene.add(halo);
  return {
    scene, cam: { pos: [0, 0, 10], target: [0, 0, 0] },
    update(lt) { grid.position.y = -(lt * .15 % 1); halo.material.opacity = .18 + .06 * Math.sin(lt * 1.5); scene.rotation.y = Math.sin(lt * .2) * .05; },
    hud(c, lt, dur, S) {
      const x0 = 150, y0 = 122, w = LW - 300, lh = 27, h = Math.min(LH - 330, 46 + p.lines.length * lh + 20);
      c.save(); const k = ease(lt / .5); c.globalAlpha = k;
      c.fillStyle = 'rgba(6,10,22,.9)'; roundRect(c, x0, y0, w, h, 14); c.fill(); c.strokeStyle = 'rgba(25,195,166,.6)'; c.lineWidth = 2; roundRect(c, x0, y0, w, h, 14); c.stroke();
      c.fillStyle = 'rgba(25,195,166,.18)'; roundRect(c, x0, y0, w, 38, 14); c.fill();
      [CORAL, GOLD, TEAL].forEach((col, i) => { c.fillStyle = col; c.beginPath(); c.arc(x0 + 22 + i * 20, y0 + 19, 6, 0, 6.3); c.fill(); });
      c.font = '700 17px M'; c.fillStyle = '#cfd6e6'; c.textBaseline = 'middle'; c.fillText(p.title || 'BRANCH CLI', x0 + 92, y0 + 20);
      c.font = '600 20px "DejaVu Sans Mono", monospace';
      p.lines.forEach(([txt, si], i) => { const st = SI(S, si ?? 0).t - .1 + (i % 50) * 0; const kk = clamp((lt - st) / .7); if (kk <= 0) return;
        const hl = txt.startsWith('*'), dim = txt.startsWith('!'); const t = hl ? txt.slice(1) : txt; const n = Math.ceil(t.length * kk);
        const y = y0 + 58 + i * lh; if (hl) { c.fillStyle = 'rgba(245,185,66,.16)'; c.fillRect(x0 + 10, y - lh / 2 + 1, w - 20, lh - 2); }
        c.fillStyle = hl ? GOLD : dim ? 'rgba(160,170,190,.6)' : '#e6ecf5'; c.fillText(t.slice(0, n), x0 + 24, y); });
      if (p.note) { c.font = '600 15px M'; c.fillStyle = 'rgba(207,214,230,.75)'; c.textAlign = 'right'; c.fillText(p.note, x0 + w - 16, y0 + 20); }
      c.restore();
    }
  };
};

// api {title, note, lines:[[text, sentence]], status:[[text, sentence, color]]}: DevNet API-call panel. A request (method + path +
//   headers) types in like cli ('*' gold, '!' dim); status pills (e.g. HTTP codes from the RFC) pop in under the panel at their sentence.
//   Keep request lines verbatim from vendor docs / RFCs; never invent response bodies.
B.api = (p) => {
  const v = B.cli({ title: p.title || 'API CALL', note: p.note, lines: p.lines || [] }); const base = v.hud;
  v.hud = (c, lt, dur, S) => { base(c, lt, dur, S);
    const n = (p.lines || []).length, y = 122 + Math.min(LH - 330, 46 + n * 27 + 20) + 26; let x = 150;
    (p.status || []).forEach(([t, si, col]) => { const at = SI(S, si ?? 0).t - .1; const k = ease((lt - at) / .4); if (k <= 0) return;
      c.save(); c.font = '800 24px M'; const w = c.measureText(t).width + 40; c.globalAlpha = k; c.translate(x + w / 2, y + 24); c.scale(.7 + .3 * k, .7 + .3 * k);
      c.fillStyle = { coral: CORAL, teal: TEAL, gold: GOLD, blue: '#4f6fd0' }[col] || col || TEAL; roundRect(c, -w / 2, -24, w, 48, 12); c.fill();
      c.fillStyle = '#0b1226'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(t, 0, 1); c.restore(); x += w + 18; });
  };
  return v;
};

// netdevops {zones, nodes, links, flows, hl, tags, down, downLabel, still}: change pipeline view (Git repo, test runner,
//   virtual lab vs real-hardware sandbox, production). Same params as sse; kinds repo, runner, virt, hw, prod (+ all sse kinds).
B.netdevops = (p) => B.sse({ cx: 0, ...p });

// apiauth {zones, nodes, links, flows, hl, tags, marks, down, downLabel, still, pool}: controller API access view (scripts / CI runner /
//   operators -> controller such as SD-WAN Manager -> devices). Kinds script, mgr, vault (+ all sse / netdevops / sdwan kinds).
//   pool:{x, y, cols, rows, label, fill:[sentence, seconds] (0 = from frame one), full:true (all lit from the start), one:sentence
//   (only cell 0 lit, pulsing: one reused session), evict:sentence (cell 0 = least recently used turns coral with evictLabel)}.
//   The cells are a symbolic session pool; the label carries the real limit from the vendor doc.
B.apiauth = (p) => {
  const v = B.sse({ cx: 0, ...p }); const P0 = p.pool; if (!P0) return v;
  const cols = P0.cols || 10, rows = P0.rows || 2, total = cols * rows, sp = .31; const cells = [];
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(.25, .25, .12), new THREE.MeshStandardMaterial({ color: 0x2a3552, emissive: 0x2a3552, emissiveIntensity: .25, roughness: .4 }));
    m.position.set(P0.x + (c - (cols - 1) / 2) * sp, P0.y + ((rows - 1) / 2 - r) * sp, 0); v.scene.add(m); cells.push(m); }
  const lab = labelSprite(P0.label || 'SESSIONS', .3, { size: 70, w: Math.max(700, (P0.label || '').length * 46), h: 110, weight: 800, color: '#cfd6e6' });
  lab.position.set(P0.x, P0.y + rows * sp / 2 + .28, .3); lab.material.depthTest = false; lab.renderOrder = 10; v.scene.add(lab);
  let ev = null; if (P0.evict !== undefined) { ev = labelSprite(P0.evictLabel || 'EVICTED', .27, { size: 70, w: Math.max(420, (P0.evictLabel || 'EVICTED').length * 60 + 80), h: 110, bg: 'rgba(255,90,78,.95)', color: '#ffffff' });
    ev.position.set(cells[0].position.x + .2, P0.y - rows * sp / 2 - .32, .9); ev.material.depthTest = false; ev.renderOrder = 12; ev.material.opacity = 0; v.scene.add(ev); }
  const TC = new THREE.Color(0x19c3a6), DC = new THREE.Color(0x2a3552), RC = new THREE.Color(0xff5a4e), GC = new THREE.Color(0xf5b942);
  const set = (m, col, ei) => { m.material.color.copy(col); m.material.emissive.copy(col); m.material.emissiveIntensity = ei; };
  const up = v.update;
  v.update = (lt, dur, S) => { up(lt, dur, S); const L = p.still ? 30 : lt;
    let n = 0; if (P0.full) n = total; else if (P0.fill) { const st = P0.fill[0] === 0 ? -0.3 : SI(S, P0.fill[0]).t - .1; n = Math.floor(total * clamp((L - st) / (P0.fill[1] || 2))); }
    const oneAt = P0.one === undefined ? null : (P0.one === 0 ? -1 : SI(S, P0.one).t - .1);
    cells.forEach((m, i) => { if (oneAt !== null) { if (i === 0 && L >= oneAt) set(m, GC, .6 + .3 * Math.sin(L * 4)); else set(m, DC, .2); return; }
      set(m, i < n ? TC : DC, i < n ? .55 : .2); });
    if (ev) { const at = P0.evict === 0 ? -1 : SI(S, P0.evict).t - .1; const k = p.still ? 1 : ease(clamp((L - at) / .35));
      if (k > 0) set(cells[0], RC.clone().lerp(TC, 0), .5 + .4 * Math.abs(Math.sin(L * 5)));
      ev.material.opacity = k; }
  };
  return v;
};

// mcloud {zones, nodes, links, flows, hl, tags, down, downLabel, still}: cloud-to-cloud private interconnect design (VPCs, VGW / TGW /
//   Cloud WAN hubs, gateway attach point, managed interconnect object, other cloud's router and networks, physical links in facilities).
//   Kinds: dxgw, ic, csp, lnk, cne (+ all sse / cloudhub kinds). Links [a,b,'tunnel'] = encrypted interconnect path. Same params as sse.
B.mcloud = (p) => B.sse({ cx: 0, ...p });
// nsxvpc: VCF 9.1 NSX VPC networking (Distributed Transit Gateway, VLAN extension of a VPC subnet to a legacy VLAN).
//   Kinds: pgw, dlc, dtgw, vpcgw, dvm, ovm (+ all sse kinds). Zones = VLAN port group / VPC subnet. Same params as sse.
B.nsxvpc = (p) => B.sse({ cx: 0, ...p });
// ztb: Zero Trust Branch / agentless device segmentation (branch VLAN with endpoints, core switch on a trunk to the branch gateway
//   appliance, Zero Trust Exchange above). Kinds: dev, csw, ztgw (+ all sse kinds). marks:[{x,y,text,color,at}] pop BLOCKED / /32 pills.
B.ztb = (p) => B.sse({ cx: 0, ...p });
// evpn: campus BGP EVPN VXLAN fabric (access leaves, anchor group at aggregation, endpoints in one stretched subnet), e.g. EVPN
//   Subnet Slicing. Kinds: leaf, anchor, host (+ all sse kinds). Flow waypoints [x,y] draw leaf-to-leaf arcs; marks pop RT-2 / RT-5 pills.
B.evpn = (p) => B.sse({ cx: 0, ...p });
// acipbr: Cisco ACI policy-based redirect (service graph with PBR): spines, leaves (consumer / service / provider), client and web EPG
//   endpoints, L4-L7 firewalls under the service leaf. Kinds: spine, sleaf, leaf (+ all sse / aci kinds, fw for the service node).
//   Flow waypoints [x,y] route the redirected path leaf -> firewall -> leaf; marks pop REDIRECT / MAC REWRITE / HASH pills. Same params as sse.
B.acipbr = (p) => B.sse({ cx: 0, ...p });

// bgprpki: BGP route origin validation (RPKI ROV) / hijack view: forged-origin announcement source, fake server, a transit that drops
//   RPKI invalids and one that does not, the ROA object, the real prefix / server, and the users (e.g. mining sites) whose traffic
//   follows the longest match. Kinds: hij, fakep, rov, nrov, roa, pool, miner (+ all sse kinds). Same params as sse (marks, down, ctrl links).
SKIND.hij = { c: 0xc2413a, w: 2.4, h: .66 }; SKIND.fakep = { c: 0x7a2e2a, w: 2.3, h: .6 }; SKIND.rov = { c: 0x1d8f7e, w: 2.6, h: .66 };
SKIND.nrov = { c: 0x3d5aa8, w: 2.75, h: .66 }; SKIND.roa = { c: 0x9a6c16, w: 2.7, h: .64 }; SKIND.pool = { c: 0x2a3552, w: 2.6, h: .62 };
SKIND.miner = { c: 0x34405e, w: 2.6, h: .62 };
B.bgprpki = (p) => B.sse({ cx: 0, ...p });

// psci: GCP Private Service Connect interface (managed service egress): producer VPC with a multi-NIC producer VM whose
//   PSC interface lands in the consumer's network attachment subnet, consumer subnets / hybrid reach, Cloud DNS private zone.
//   Kinds: pvm, natt, dnsz (+ all sse kinds). marks pop DENY / ALLOW / RESERVED pills. Same params as sse.
B.psci = (p) => B.sse({ cx: 0, ...p });

// nsp: Azure Network Security Perimeter (logical boundary around PaaS resources outside VNets): perimeter as a zone, PaaS members,
//   profile (access rules), diagnostic logs workspace, outside callers (CIDR / subscription / service tag / Private Link) and outbound
//   destinations (allowed FQDN / other host). Kinds: paas, prof, logw, ext, stag, plink (+ all sse kinds). Same params as sse (marks, down).
SKIND.paas = { c: 0x3d5aa8, w: 2.5, h: .66 }; SKIND.prof = { c: 0x9a6c16, w: 2.5, h: .62 }; SKIND.logw = { c: 0x7a4fc9, w: 2.5, h: .6 };
SKIND.ext = { c: 0x34405e, w: 2.5, h: .6 }; SKIND.stag = { c: 0x1d8f7e, w: 2.5, h: .6 }; SKIND.plink = { c: 0x4f6fd0, w: 2.5, h: .6 };
B.nsp = (p) => B.sse({ cx: 0, ...p });

// vpcgates: VCF 9.1 NSX VPC "four gates" view (VPCs on one transit gateway, VNA for north-south services, data center), with
//   numbered gate rings that pop in on the path. Kinds: vna, dfwvm (+ all sse / nsxvpc kinds). Same params as sse, plus
//   gates:[{x, y, n, at, color, pass, shut}]: ring with gate number n at (x,y); pops in at sentence 'at' (0 = frame one);
//   'pass' sentence turns it teal, 'shut' sentence turns it coral and pulses (traffic stopped at this gate).
SKIND.vna = { c: 0x7a4fc9, w: 2.7, h: .64 }; SKIND.dfwvm = { c: 0x2a3552, w: 2.35, h: .56 };
B.vpcgates = (p) => {
  const base = B.sse({ cx: 0, ...p }); const S0 = base.scene;
  const GC = { gold: 0xf5b942, teal: 0x19c3a6, coral: 0xff5a4e, blue: 0x5a8cff };
  const gates = (p.gates || []).map(gt => { const g = new THREE.Group(); g.position.set(gt.x, gt.y, .75);
    const col = GC[gt.color] || GC.gold;
    const ring = new THREE.Mesh(new THREE.TorusGeometry(.3, .055, 12, 40), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0 })); g.add(ring);
    const disc = new THREE.Mesh(new THREE.CircleGeometry(.27, 32), new THREE.MeshBasicMaterial({ color: 0x0b1226, transparent: true, opacity: 0 })); disc.position.z = -.01; g.add(disc);
    const num = labelSprite(String(gt.n), .36, { size: 90, w: 200, h: 140, weight: 900, color: '#ffffff' }); num.material.depthTest = false; num.renderOrder = 13; num.material.opacity = 0; g.add(num);
    ring.renderOrder = 12; disc.renderOrder = 11; ring.material.depthTest = false; disc.material.depthTest = false;
    S0.add(g); return { gt, g, ring, disc, num, col: new THREE.Color(col) }; });
  const at = (S, s) => s === undefined ? null : (s === 0 ? -1 : SI(S, s).t - .1);
  return { ...base, update(lt, dur, S) {
    base.update(lt, dur, S); const L = p.still ? 30 : lt;
    gates.forEach(o => { const a = at(S, o.gt.at ?? 0); const k = p.still ? 1 : ease(clamp((L - a) / .4));
      const sc = (.5 + .5 * k); o.g.scale.set(sc, sc, sc); o.ring.material.opacity = k; o.disc.material.opacity = .9 * k; o.num.material.opacity = k;
      const ps = at(S, o.gt.pass), sh = at(S, o.gt.shut); let c = o.col.clone();
      if (ps !== null && L >= ps) c = new THREE.Color(GC.teal);
      if (sh !== null && L >= sh) { c = new THREE.Color(GC.coral); if (!p.still) { const q = 1 + .12 * Math.sin(L * 6); o.g.scale.set(sc * q, sc * q, sc * q); } }
      o.ring.material.color.copy(c); o.ring.rotation.z = p.still ? 0 : L * .6; });
  } };
};

// rmap {title, dir, rule:{name, match:[..], action:[..], next}, inp:[[prefix, attr, 'drop'?]], out:[[prefix, attr, color]], at:{rule, inp, out}}:
//   route-map / route-policy view (HUD): routes in (left cards) -> one rule panel (match / action / next step) -> routes out (right cards).
//   Input cards marked 'drop' get a red strike when the output appears. Process view only: it shows routing information, not packets.
//   Keep prefixes / ASNs verbatim from the vendor doc's example. Bullets off on these scenes (the right column sits where bullets go).
B.rmap = (p) => {
  const scene = baseScene(0x070d18); dust(scene, 240, 26, 0x9fc6ff, .1);
  const grid = new THREE.GridHelper(40, 40, 0x5a8cff, 0x1d2a50); grid.rotation.x = Math.PI / 2; grid.position.z = -4; grid.material.transparent = true; grid.material.opacity = .22; scene.add(grid);
  const A = p.at || {}; const T = (S, k, d) => { const v = A[k] === undefined ? d : A[k]; return v === 0 ? 0 : SI(S, v).t - .1; };
  const card = (c, x, y, w, h, txt, sub, col, k, strike) => { if (k <= 0) return; c.save(); c.globalAlpha = k;
    c.fillStyle = 'rgba(8,12,26,.88)'; roundRect(c, x, y, w, h, 10); c.fill(); c.fillStyle = col; roundRect(c, x, y, 8, h, 4); c.fill();
    c.strokeStyle = col; c.globalAlpha = k * .55; c.lineWidth = 2; roundRect(c, x, y, w, h, 10); c.stroke(); c.globalAlpha = k;
    c.textBaseline = 'middle'; c.textAlign = 'left'; c.font = '800 23px "DejaVu Sans Mono", monospace'; c.fillStyle = '#fff'; c.fillText(txt, x + 22, y + (sub ? h * .36 : h / 2));
    if (sub) { c.font = '700 16px M'; c.fillStyle = 'rgba(207,214,230,.85)'; c.fillText(sub, x + 22, y + h * .74); }
    if (strike > 0) { c.strokeStyle = CORAL; c.lineWidth = 4; c.beginPath(); c.moveTo(x + 12, y + h / 2); c.lineTo(x + 12 + (w - 24) * strike, y + h / 2); c.stroke(); }
    c.restore(); };
  return {
    scene, cam: { pos: [0, 0, 10], target: [0, 0, 0] },
    update(lt) { grid.position.y = -(lt * .15 % 1); scene.rotation.y = Math.sin(lt * .2) * .05; },
    hud(c, lt, dur, S) {
      const top = 150, colW = 330, ch = 58, gap = 12, lx = 60, rx = LW - 60 - colW, mx = lx + colW + 48, mw = rx - 48 - mx;
      const tIn = T(S, 'inp', 0), tRule = T(S, 'rule', 0), tOut = T(S, 'out', 1);
      c.save(); c.font = '800 18px M'; c.textBaseline = 'middle'; c.textAlign = 'left';
      c.globalAlpha = ease(lt / .5); c.fillStyle = '#9fc6ff'; c.fillText('ROUTES IN', lx + 4, top - 16); c.fillText('ROUTES OUT', rx + 4, top - 16);
      if (p.dir) { c.textAlign = 'center'; c.fillStyle = GOLD; c.fillText(p.dir, mx + mw / 2, top - 16); }
      c.restore();
      const inp = p.inp || [], out = p.out || [];
      inp.forEach(([px, sub, f], i) => { const k = ease((lt - tIn - i * .18) / .45); const y = top + i * (ch + gap);
        const st = f === 'drop' ? clamp((lt - tOut) / .5) : 0; card(c, lx - (1 - k) * 60, y, colW, ch, px, sub, f === 'drop' && st > 0 ? CORAL : '#5a8cff', k * (st > 0 ? 1 - .45 * st : 1), st); });
      const r = p.rule || {}; const rows = [['MATCH', r.match || [], '#9fc6ff'], ['ACTION', r.action || [], GOLD], ['NEXT STEP', r.next ? [r.next] : [], TEAL]];
      const nl = rows.reduce((a, [, l]) => a + Math.max(1, l.length), 0); const rh = 56 + nl * 30 + rows.length * 30;
      const kr = ease((lt - tRule) / .5); if (kr > 0) { c.save(); c.globalAlpha = kr; c.translate(mx + mw / 2, top + rh / 2); c.scale(.92 + .08 * kr, .92 + .08 * kr); c.translate(-(mx + mw / 2), -(top + rh / 2));
        c.fillStyle = 'rgba(6,10,22,.92)'; roundRect(c, mx, top, mw, rh, 14); c.fill(); c.strokeStyle = 'rgba(245,185,66,.7)'; c.lineWidth = 2; roundRect(c, mx, top, mw, rh, 14); c.stroke();
        c.fillStyle = 'rgba(245,185,66,.16)'; roundRect(c, mx, top, mw, 42, 14); c.fill();
        c.font = '800 19px M'; c.fillStyle = '#fff'; c.textBaseline = 'middle'; c.textAlign = 'left'; c.fillText(p.title || 'ROUTE MAP', mx + 18, top + 21);
        if (r.name) { c.textAlign = 'right'; c.fillStyle = GOLD; c.font = '700 17px "DejaVu Sans Mono", monospace'; c.fillText(r.name, mx + mw - 16, top + 21); c.textAlign = 'left'; }
        let y = top + 62; rows.forEach(([h, l, col]) => { c.font = '800 15px M'; c.fillStyle = col; c.fillText(h, mx + 18, y); y += 28;
          c.font = '700 18px "DejaVu Sans Mono", monospace'; c.fillStyle = '#e6ecf5'; (l.length ? l : ['-']).forEach(t => { c.fillText(t, mx + 30, y); y += 30; }); y += 2; });
        c.restore(); }
      if (lt > tRule + .4) { c.save(); for (let j = 0; j < 3; j++) { const ph = ((lt - tRule) / 2.4 + j / 3) % 1; const y = top + 30;
          if (ph >= .5 && lt < tOut) continue; const x = ph < .5 ? lerp(lx + colW + 4, mx - 4, ph * 2) : lerp(mx + mw + 4, rx - 4, (ph - .5) * 2);
          c.globalAlpha = .9; c.fillStyle = ph < .5 ? '#9fc6ff' : GOLD; c.beginPath(); c.arc(x, y, 7, 0, 6.29); c.fill(); } c.restore(); }
      out.forEach(([px, sub, col], i) => { const k = ease((lt - tOut - i * .2) / .45); if (k <= 0) return; c.save(); const y = top + i * (ch + gap);
        c.translate(rx + colW / 2, y + ch / 2); c.scale(.8 + .2 * k, .8 + .2 * k); c.translate(-(rx + colW / 2), -(y + ch / 2));
        card(c, rx, y, colW, ch, px, sub, { coral: CORAL, teal: TEAL, gold: GOLD, blue: '#5a8cff' }[col] || col || TEAL, k, 0); c.restore(); });
    }
  };
};

// sla {title, cls:{name, th:[[metric, limit]]}, rows:[{name, at, cells:['ok'|'bad', ...], verdict, vcol}], win:[{label, n, unit, total, color, at, speed}], note}:
//   SD-WAN application-aware routing view (HUD). Table mode: one SLA class (thresholds from the vendor doc) checked against each
//   tunnel / transport color; cells show OK / OVER per metric (no invented measurements), verdict pill pops at the row's sentence.
//   Window mode (win): poll windows as blocks that fill left to right (e.g. 6 x 10 min vs 6 x 10 s), total pill at the end.
//   Bullets off on these scenes (panel spans the frame).
B.sla = (p) => {
  const scene = baseScene(0x070d18); dust(scene, 240, 26, 0x9fc6ff, .1);
  const grid = new THREE.GridHelper(40, 40, 0xf5b942, 0x2a2a3a); grid.rotation.x = Math.PI / 2; grid.position.z = -4; grid.material.transparent = true; grid.material.opacity = .16; scene.add(grid);
  const COL = (x) => ({ coral: CORAL, teal: TEAL, gold: GOLD, blue: '#5a8cff' }[x] || x || TEAL);
  const T = (S, a) => (a === 0 || a === undefined) ? 0 : SI(S, a).t - .1;
  const pill = (c, x, y, t, col, k, font) => { if (k <= 0) return 0; c.save(); c.font = font || '800 20px M'; const w = c.measureText(t).width + 32; c.globalAlpha = k;
    c.translate(x + w / 2, y + 20); c.scale(.75 + .25 * k, .75 + .25 * k); c.fillStyle = col; roundRect(c, -w / 2, -20, w, 40, 10); c.fill();
    c.fillStyle = col === CORAL ? '#fff' : '#0b1226'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(t, 0, 1); c.restore(); return w; };
  return {
    scene, cam: { pos: [0, 0, 10], target: [0, 0, 0] },
    update(lt) { grid.position.y = -(lt * .12 % 1); scene.rotation.y = Math.sin(lt * .2) * .05; },
    hud(c, lt, dur, S) {
      const x0 = 110, w = LW - 220, y0 = 118; c.save(); c.textBaseline = 'middle';
      const k0 = ease(lt / .5); c.globalAlpha = k0;
      c.fillStyle = 'rgba(6,10,22,.9)'; roundRect(c, x0, y0, w, 440, 16); c.fill(); c.strokeStyle = 'rgba(245,185,66,.55)'; c.lineWidth = 2; roundRect(c, x0, y0, w, 440, 16); c.stroke();
      c.fillStyle = 'rgba(245,185,66,.15)'; roundRect(c, x0, y0, w, 50, 16); c.fill();
      c.font = '800 21px M'; c.fillStyle = '#fff'; c.textAlign = 'left'; c.fillText(p.title || 'APP-AWARE ROUTING', x0 + 22, y0 + 26);
      if (p.note) { c.font = '600 16px M'; c.fillStyle = 'rgba(207,214,230,.75)'; c.textAlign = 'right'; c.fillText(p.note, x0 + w - 20, y0 + 26); }
      c.restore();
      if (p.cls) { const cl = p.cls; let y = y0 + 74; c.save(); c.textBaseline = 'middle'; c.font = '800 17px M'; c.fillStyle = GOLD; c.textAlign = 'left';
        c.globalAlpha = k0; c.fillText('SLA CLASS', x0 + 24, y + 2); c.font = '800 24px "DejaVu Sans Mono", monospace'; c.fillStyle = '#fff'; c.fillText(cl.name, x0 + 150, y + 2); c.restore();
        const cx = [x0 + 330, x0 + 500, x0 + 670]; y += 46;
        c.save(); c.globalAlpha = k0; c.textBaseline = 'middle'; c.textAlign = 'center'; (cl.th || []).forEach(([m, lim], i) => { c.font = '800 16px M'; c.fillStyle = '#9fc6ff'; c.fillText(m, cx[i], y);
          c.font = '700 20px "DejaVu Sans Mono", monospace'; c.fillStyle = GOLD; c.fillText(lim, cx[i], y + 28); }); c.restore();
        y += 62; (p.rows || []).forEach((r, i) => { const at = T(S, r.at); const k = ease((lt - at) / .45); if (k <= 0) return; const ry = y + i * 72;
          c.save(); c.globalAlpha = k; c.fillStyle = 'rgba(255,255,255,.05)'; roundRect(c, x0 + 16, ry, w - 32, 60, 10); c.fill();
          c.fillStyle = COL(r.color || 'blue'); roundRect(c, x0 + 16, ry, 8, 60, 4); c.fill();
          c.textBaseline = 'middle'; c.textAlign = 'left'; c.font = '800 22px "DejaVu Sans Mono", monospace'; c.fillStyle = '#fff'; c.fillText(r.name, x0 + 40, ry + 30);
          (r.cells || []).forEach((v, j) => { const kk = ease((lt - at - .15 - j * .15) / .3); if (kk <= 0) return; c.globalAlpha = k * kk; c.textAlign = 'center'; c.font = '800 22px M';
            c.fillStyle = v === 'bad' ? CORAL : TEAL; c.fillText(v === 'bad' ? '✕ OVER' : '✓ OK', cx[j], ry + 30); }); c.restore();
          if (r.verdict) { const va = r.vat !== undefined ? T(S, r.vat) : at + .7; pill(c, x0 + w - 220, ry + 10, r.verdict, COL(r.vcol || ((r.cells || []).includes('bad') ? 'coral' : 'teal')), ease((lt - va) / .35)); } });
      }
      if (p.win) { const bw = 104, bh = 46, gx = 10; (p.win).forEach((r, i) => { const at = T(S, r.at); const k = ease((lt - at) / .4); if (k <= 0) return; const ry = y0 + 92 + i * (p.gap || 160);
          c.save(); c.globalAlpha = k; c.textBaseline = 'middle'; c.textAlign = 'left'; c.font = '800 20px M'; c.fillStyle = COL(r.color); c.fillText(r.label, x0 + 30, ry); c.restore();
          const n = r.n || 6; const sp = r.speed || .5;
          for (let j = 0; j < n; j++) { const bx = x0 + 30 + j * (bw + gx), by = ry + 26; const f = clamp((lt - at - .3) / sp - j);
            c.save(); c.globalAlpha = k; c.strokeStyle = COL(r.color); c.lineWidth = 2; roundRect(c, bx, by, bw, bh, 8); c.stroke();
            if (f > 0) { c.globalAlpha = k * .85; c.fillStyle = COL(r.color); roundRect(c, bx, by, bw * f, bh, 8); c.fill(); }
            c.globalAlpha = k; c.fillStyle = f > .5 ? '#0b1226' : '#e6ecf5'; c.font = '700 17px "DejaVu Sans Mono", monospace'; c.textAlign = 'center'; c.fillText(r.unit, bx + bw / 2, by + bh / 2 + 1); c.restore(); }
          const done = at + .3 + n * sp; pill(c, x0 + 30 + n * (bw + gx) + 14, ry + 29, r.total, COL(r.color), ease((lt - done) / .35), '800 24px M'); });
      }
    }
  };
};

// encap {left,right,lsub,rsub}: two overlays side by side (tunnels with packets), or {stack:[labels outer->inner]}: VXLAN headers attach one by one.
B.encap = (p) => {
  const scene = baseScene(0x0a0d1d); dust(scene, 200, 26, 0xb8c8ff, .1);
  if (p.stack) {
    const n = p.stack.length; const ws = p.stack.map((t, i) => i === n - 1 ? 2.8 : 1.9); const tot = ws.reduce((a, b) => a + b, 0) + (n - 1) * .12;
    const cols = [0x3d5aa8, 0x4f6fd0, 0xb07d1c, 0x19c3a6, 0x2a3552]; let x = -tot / 2;
    const blocks = p.stack.map((t, i) => { const w = ws[i]; const m = new THREE.Mesh(new THREE.BoxGeometry(w, 1.9, .5), new THREE.MeshStandardMaterial({ color: cols[i % cols.length], emissive: cols[i % cols.length], emissiveIntensity: .3, roughness: .35 }));
      const lab = labelSprite(t, w > 2 ? .42 : .3, { size: 92, w: w > 2 ? 760 : 620, h: 130, weight: 800 }); lab.position.z = .3; lab.material.depthTest = false; lab.renderOrder = 10; m.add(lab);
      const tx = x + w / 2; x += w + .12; m.userData.tx = tx; scene.add(m); return m; });
    const brace = labelSprite('+ ~50 BYTES', .5, { size: 90, w: 800, h: 150, bg: 'rgba(245,185,66,.95)', color: '#0b1226' }); brace.position.set(-tot / 2 + (tot - 3.12) / 2, -1.45, .4); scene.add(brace);
    return {
      scene, cam: { pos: [0, .2, 10], target: [0, .2, 0] },
      update(lt, dur, S) {
        const t0 = SI(S, 1).t, t1 = SI(S, 1).t + SI(S, 1).dur;
        blocks.forEach((m, i) => { const inner = i === n - 1; const at = inner ? .2 : lerp(t0, t1, (n - 2 - i) / Math.max(1, n - 2)) - .2;
          const k = ease((lt - at) / .7); m.position.set(lerp(inner ? m.userData.tx : -9, m.userData.tx, inner ? 1 : k), inner ? 0 : lerp(2.5, 0, k), 0); m.scale.setScalar(inner ? ease(lt / .6) + .001 : 1); m.visible = inner || k > 0;
          m.rotation.y = Math.sin(lt * .5 + i) * .05; });
        brace.material.opacity = clamp((lt - t1) / .5); scene.rotation.x = -.08; scene.rotation.y = Math.sin(lt * .2) * .08;
      }
    };
  }
  const rows = [[p.left, p.lsub, 0xff5a4e, .95], [p.right, p.rsub, 0x19c3a6, -1.35]].map(([t, sub, col, y], ri) => {
    const tube = new THREE.Mesh(new THREE.CylinderGeometry(.55, .55, 9.5, 40, 1, true), new THREE.MeshPhysicalMaterial({ color: col, transparent: true, opacity: .22, side: THREE.DoubleSide, roughness: .1, emissive: col, emissiveIntensity: .25, depthWrite: false }));
    tube.rotation.z = Math.PI / 2; tube.position.set(.9, y, 0); scene.add(tube);
    const lab = labelSprite(t, .62, { size: 96, w: 700, h: 150, bg: 'rgba(8,10,20,.85)', accent: '#' + col.toString(16).padStart(6, '0') }); lab.position.set(-4.6, y + .05, .4); scene.add(lab);
    const sl = labelSprite(sub, .3, { size: 70, w: 1100, h: 120, weight: 700, color: '#cfd6e6' }); sl.position.set(-4.1, y + .72, .4); scene.add(sl);
    const pk = [0, 1, 2, 3].map(j => { const m = new THREE.Mesh(new THREE.BoxGeometry(.7, .4, .4), new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: col, emissiveIntensity: .6 })); scene.add(m); return m; });
    return { tube, lab, sl, pk, y, ri };
  });
  return {
    scene, cam: { pos: [0, .3, 10], target: [0, .2, 0] },
    update(lt, dur, S) {
      rows.forEach(r => { const at = SI(S, 1 + r.ri).t - .2; const k = ease((lt - at) / .8);
        r.tube.scale.set(1, Math.max(.001, k), 1); r.lab.material.opacity = k; r.sl.material.opacity = k;
        r.pk.forEach((m, j) => { const ph = ((lt - at) * .22 + j / 4) % 1; m.visible = k > .9; m.position.set(-3.6 + ph * 9, r.y, 0); m.rotation.x = lt * 2 + j; }); });
      scene.rotation.y = Math.sin(lt * .2) * .08;
    }
  };
};

// routes {left,right,lr:[labels],rl:[labels],lrAt,rlAt}: two routers exchanging EVPN route cards.
B.routes = (p) => {
  const scene = baseScene(0x09121f); dust(scene, 200, 26, 0xffe08a, .1); const X = PORT ? 2.4 : 4.0;
  const mk = (t, x, col) => { const g = new THREE.Group(); g.position.set(x, -.2, 0);
    g.add(new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.0, .7, 40), new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: .3, roughness: .3 })));
    const l = labelSprite(t, .55, { size: 96, w: 700, h: 150, bg: 'rgba(8,10,20,.85)' }); l.position.set(0, -1.05, .6); g.add(l); g.add(glow(col, 3.5)); scene.add(g); return g; };
  mk(p.left, -X, 0x1d8f7e); mk(p.right, X, 0x3d5aa8);
  const card = (t, dir, i) => { const s = labelSprite(t, .42, { size: 72, w: 1000, h: 140, bg: dir > 0 ? 'rgba(25,195,166,.95)' : 'rgba(245,185,66,.95)', color: '#0b1226' }); scene.add(s); return { s, dir, i }; };
  const cards = [...(p.lr || []).map((t, i) => card(t, 1, i)), ...(p.rl || []).map((t, i) => card(t, -1, i))];
  return {
    scene, cam: { pos: [0, .5, 9.5], target: [0, .4, 0] },
    update(lt, dur, S) {
      cards.forEach(c => { const at = SI(S, c.dir > 0 ? (p.lrAt ?? 1) : (p.rlAt ?? 3)).t - .2 + c.i * .9; const k = ease((lt - at) / 1.4);
        const y = (c.dir > 0 ? 1.3 : -.55) - c.i * .62 - (PORT ? 0 : 0); c.s.position.set(c.dir * lerp(-X, X * .05, k) * 1 + (c.dir < 0 ? 0 : 0), y, .5); c.s.material.opacity = clamp(k * 3); c.s.visible = k > 0; });
      scene.rotation.y = Math.sin(lt * .2) * .08;
    },
    hud(c, lt) { c.save(); c.globalAlpha = clamp(lt / .6) * .9; c.font = '800 19px M'; c.textAlign = 'left'; c.fillStyle = '#cfd6e6'; c.fillText(p.hud || 'EVPN ROUTE TYPE 5 · IP PREFIX', 42, PORT ? 300 : 140); c.restore(); }
  };
};

// ctanet {label, sub}: LinkedIn Short ending - a fabric node pulses into a play button.
B.ctanet = (p) => {
  const scene = baseScene(0x07141a); dust(scene, 240, 26, 0x8ff0dc, .1);
  const hex = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.5, .45, 6), new THREE.MeshPhysicalMaterial({ color: 0x19c3a6, emissive: 0x0b5a4d, roughness: .25, clearcoat: 1 })); hex.rotation.x = Math.PI / 2; scene.add(hex);
  const tri = new THREE.Shape(); tri.moveTo(-.4, -.55); tri.lineTo(.62, 0); tri.lineTo(-.4, .55); tri.lineTo(-.4, -.55);
  const play = new THREE.Mesh(new THREE.ExtrudeGeometry(tri, { depth: .1, bevelEnabled: false }), new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xffffff, emissiveIntensity: .6 })); play.position.z = .3; scene.add(play);
  const spokes = [0, 1, 2, 3, 4, 5].map(i => { const a = i / 6 * Math.PI * 2 + Math.PI / 6; const end = new THREE.Vector3(Math.cos(a) * 3.6, Math.sin(a) * 3.6, -.3);
    const t = tubeBetween(new THREE.Vector3(Math.cos(a) * 1.6, Math.sin(a) * 1.6, -.3), end, .03, new THREE.MeshBasicMaterial({ color: 0x5a8cff, transparent: true, opacity: .7 })); scene.add(t);
    const d = new THREE.Mesh(new THREE.SphereGeometry(.18, 16, 12), new THREE.MeshBasicMaterial({ color: 0xf5b942 })); d.position.copy(end); scene.add(d); return { t, d, a }; });
  const halo = glow(0x19c3a6, 6); halo.position.z = -1; scene.add(halo);
  const lab = labelSprite(p.label || 'FULL BREAKDOWN', .62, { size: 88, w: 1000, h: 160, bg: 'rgba(245,185,66,.95)', color: '#0b1226' }); lab.position.set(0, 2.9, 0); scene.add(lab);
  return {
    scene, cam: { pos: [0, .4, 9], target: [0, .3, 0] },
    update(lt) { const k = ease(lt / .8); hex.scale.setScalar(k + .001); play.scale.setScalar(ease((lt - .6) / .5) + .001); hex.rotation.z = lt * .3;
      spokes.forEach((s, i) => { const kk = ease((lt - .4 - i * .1) / .5); s.t.scale.set(1, kk + .001, 1); s.d.visible = kk > .9; s.d.scale.setScalar(1 + .3 * Math.sin(lt * 4 + i)); });
      halo.material.opacity = .3 + .2 * Math.sin(lt * 3); lab.material.opacity = clamp((lt - 1) / .4); },
    hud(c, lt) { const k = ease((lt - 1.4) / .5); if (k <= 0 || !p.sub) return; c.save(); c.globalAlpha = k; c.font = '800 28px M'; const w = c.measureText(p.sub).width + 48;
      const y = PORT ? LH * .52 : LH - 250; c.fillStyle = 'rgba(8,10,20,.8)'; roundRect(c, LW / 2 - w / 2, y, w, 62, 14); c.fill(); c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(p.sub, LW / 2, y + 32); c.restore(); }
  };
};

// ---------- frame driver ----------
const SC = DATA.scenes; const camera = new THREE.PerspectiveCamera(PORT ? 72 : 45, W / H, .1, 300);
let curIdx = -1, cur = null;
function sceneAt(t) { let i = SC.findIndex(s => t < s.end); return i < 0 ? SC.length - 1 : i; }
function disposeScene(s) { s.traverse(o => { o.geometry && o.geometry !== BRAIN && o.geometry.dispose(); const m = o.material; if (m) (Array.isArray(m) ? m : [m]).forEach(x => { x.map && x.map !== SOFT && x.map.dispose(); x.dispose(); }); }); }

const coralIds = new Set(['hook2', 'base1', 'base2', 'base3', 'base4', 'crave1', 'd3a', 'd3b']);
function wrap(text, maxW) { const words = text.split(' '); const lines = []; let line = ''; for (const w of words) { const t = line ? line + ' ' + w : w; if (ctx.measureText(t).width > maxW && line) { lines.push(line); line = w; } else line = t; } if (line) lines.push(line); return lines; }

window.frame = (t) => {
  const i = sceneAt(t);
  if (i !== curIdx) { if (cur) disposeScene(cur.scene); const s = SC[i]; cur = B[s.visual](s.params || {}); curIdx = i; }
  const s = SC[i], lt = t - s.start, dur = s.end - s.start;
  const S = s.sentences.map(x => ({ t: x.t - s.start, dur: x.dur, text: x.text }));
  cur.update(lt, dur, S);
  let handled = false;
  if (cur.camFn) handled = cur.camFn(camera, lt, dur, S) !== false;
  if (!handled) { const [px, py, pz] = cur.cam.pos, [tx, ty, tz] = cur.cam.target; const k = lt / dur;
    if (PORT) { const D = pz * 1.4 * (1 - .1 * k), sh = .2 * D * Math.tan(36 * Math.PI / 180);   // vertical: pull back to fit the width, lift content above the captions
      camera.position.set(px + Math.sin(lt * .17 + i) * .5, py + Math.sin(lt * .13) * .2 - sh, D); camera.lookAt(tx, ty - sh, tz); }
    else { // during the hook, pull back and look higher so the diagram sits below the headline, then glide in
      const hk = (i === 0 && DATA.hook && !window.NOHUD) ? 1 - ease(clamp((t - (DATA.hook.dur || 5) + .2) / 1.0)) : 0;
      camera.position.set(px + Math.sin(lt * .17 + i) * .5, py + Math.sin(lt * .13) * .2 + 1.35 * hk, pz * (1 - .1 * k) * (1 + .42 * hk)); camera.lookAt(tx, ty + 1.35 * hk, tz); } }
  gl.render(cur.scene, camera);
  ctx.drawImage(gl.domElement, 0, 0);
  ctx.save(); ctx.setTransform(U, 0, 0, U, 0, 0);
  // vignette
  const vg = ctx.createRadialGradient(LW / 2, LH / 2, LH * .35, LW / 2, LH / 2, LH * .95); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.55)'); ctx.fillStyle = vg; ctx.fillRect(0, 0, LW, LH);
  const raw = window.NOHUD ? {} : (DATA.meta[s.id] || {});
  const HK = window.NOHUD ? null : DATA.hook, hookOn = HK && t < (HK.dur || 5);
  if (cur.hud && !window.NOHUD && !hookOn) cur.hud(ctx, lt, dur, S);
  if (raw.badge && !hookOn) { const k = ease((lt - .15) / .5); ctx.save(); ctx.font = '800 34px M'; const tw = ctx.measureText(raw.badge).width; const x = lerp(-tw - 80, 40, k);
    ctx.fillStyle = (raw.warn || coralIds.has(s.id)) ? CORAL : TEAL; roundRect(ctx, x, 40, tw + 44, 62, 12); ctx.fill(); ctx.fillStyle = (raw.warn || coralIds.has(s.id)) ? '#fff' : '#04201b'; ctx.textBaseline = 'middle'; ctx.fillText(raw.badge, x + 22, 73); ctx.restore(); }
  // bullets
  (raw.bullets || []).forEach(([si, txt], j) => { const st = S[Math.min(si, S.length - 1)].t + j * .12; const k = ease((lt - st) / .5); if (k <= 0) return;
    ctx.save(); ctx.font = '700 25px M'; const tw = ctx.measureText(txt).width; const x = LW - 40 - tw - 50 + (1 - k) * 120, y = (PORT ? 200 : 140) + j * 64; ctx.globalAlpha = k;
    ctx.fillStyle = 'rgba(8,12,26,.72)'; roundRect(ctx, x, y, tw + 50, 50, 10); ctx.fill(); ctx.fillStyle = (raw.warn || coralIds.has(s.id)) ? CORAL : TEAL; roundRect(ctx, x, y, 8, 50, 4); ctx.fill();
    ctx.fillStyle = '#fff'; ctx.textBaseline = 'middle'; ctx.fillText(txt, x + 30, y + 26); ctx.restore(); });
  // open-loop overlays. q: [[sentence, x, y]] red '?' pop with a loop arc where a question opens.
  //   mech: [sentence, 'NAME', seconds] big named-mechanism card (waits for the hook headline to clear in scene 0).
  if (!window.NOHUD && !hookOn) {
    (raw.q || []).forEach(([si, qx, qy]) => { const a = lt - (SI(S, si).t - .05); if (a < 0 || a > 2.8) return;
      const sc = a < .22 ? 1.3 * ease(a / .22) : 1.3 - .3 * ease((a - .22) / .25), al = clamp((2.8 - a) / .45);
      ctx.save(); ctx.globalAlpha = al; ctx.translate(qx, qy); ctx.scale(sc, sc);
      ctx.strokeStyle = CORAL; ctx.lineWidth = 5; ctx.lineCap = 'round'; ctx.beginPath(); const r0 = a * 3.2; ctx.arc(0, 0, 50, r0, r0 + Math.PI * 1.55); ctx.stroke();
      ctx.beginPath(); const ae = r0 + Math.PI * 1.55; ctx.moveTo(50 * Math.cos(ae), 50 * Math.sin(ae)); ctx.lineTo(50 * Math.cos(ae) - 12 * Math.cos(ae - .9), 50 * Math.sin(ae) - 12 * Math.sin(ae - .9)); ctx.stroke();
      ctx.fillStyle = CORAL; ctx.beginPath(); ctx.arc(0, 0, 34, 0, 6.29); ctx.fill(); ctx.fillStyle = '#fff'; ctx.font = '900 48px M'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('?', 0, 3);
      ctx.restore(); });
    if (raw.mech) { const [si, txt, md] = raw.mech; const hk = (i === 0 && DATA.hook) ? (DATA.hook.dur || 5) - s.start + .1 : 0; const st = Math.max(SI(S, si).t - .05, hk);
      const a = lt - st, d = md || 3.5; if (a >= 0 && a < d) { const k = ease(a / .3), o = clamp((d - a) / .4);
        ctx.save(); ctx.globalAlpha = o; ctx.font = '900 66px M'; const tw = ctx.measureText(txt).width; const cx = LW / 2, cy = LH * .36;
        ctx.fillStyle = 'rgba(6,9,22,.86)'; roundRect(ctx, cx - tw / 2 - 46, cy - 92, tw + 92, 168, 18); ctx.fill();
        ctx.font = '800 22px M'; ctx.fillStyle = CORAL; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('THE MECHANISM', cx, cy - 58);
        ctx.translate(cx, cy + 4); ctx.scale(.85 + .15 * k, .85 + .15 * k); ctx.font = '900 66px M'; ctx.fillStyle = '#fff'; ctx.fillText(txt, 0, 0);
        ctx.fillStyle = CORAL; ctx.fillRect(-tw / 2, 42, tw * ease((a - .2) / .5), 7); ctx.restore(); } }
  }
  // hook: the first ~5 s carry a big headline (LinkedIn autoplays muted, so the text must work without sound)
  if (hookOn) { const hd = HK.dur || 5, out = clamp((hd - t) / .4), pop = (d) => (d <= 0 ? 1 : ease(clamp((t - d) / .28)));   // tag + line1 are on screen from frame 0
    ctx.save(); ctx.globalAlpha = out; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    const band = ctx.createLinearGradient(0, 0, 0, LH * .62); band.addColorStop(0, 'rgba(4,6,16,.82)'); band.addColorStop(1, 'rgba(4,6,16,0)');
    ctx.fillStyle = band; ctx.fillRect(0, 0, LW, LH * .5);
    const big = (txt, y, size, col, d) => { const k = pop(d); if (k <= 0) return; ctx.save(); ctx.translate(LW / 2, y); ctx.scale(.86 + .14 * k, .86 + .14 * k); ctx.globalAlpha = out * k;
      ctx.font = `900 ${size}px M`; let w = ctx.measureText(txt).width; if (w > LW - 120) { ctx.font = `900 ${Math.floor(size * (LW - 120) / w)}px M`; }
      ctx.lineJoin = 'round'; ctx.lineWidth = 12; ctx.strokeStyle = 'rgba(0,0,0,.85)'; ctx.strokeText(txt, 0, 0); ctx.fillStyle = col; ctx.fillText(txt, 0, 0); ctx.restore(); };
    if (HK.tag) { const k = pop(0); ctx.font = '800 26px M'; const w = ctx.measureText(HK.tag).width + 40; ctx.globalAlpha = out * k;
      ctx.fillStyle = CORAL; roundRect(ctx, LW / 2 - w / 2, LH * .1 - 22, w, 44, 10); ctx.fill(); ctx.fillStyle = '#fff'; ctx.fillText(HK.tag, LW / 2, LH * .1 + 1); ctx.globalAlpha = out; }
    big(HK.line1, LH * .22, 70, '#ffffff', 0); if (HK.line2) big(HK.line2, LH * .33, 70, '#f5b942', .35);
    const pb = clamp(t / hd); ctx.globalAlpha = out * .9; ctx.fillStyle = 'rgba(255,255,255,.18)'; ctx.fillRect(0, 0, LW, 6); ctx.fillStyle = '#f5b942'; ctx.fillRect(0, 0, LW * pb, 6);
    ctx.restore(); }
  // captions
  const CAPFIX = [[/R P K I/g, 'RPKI'], [/R O As/g, 'ROAs'], [/R O A/g, 'ROA'], [/R O V/g, 'ROV'], [/I O S X R/g, 'IOS XR'], [/E B G P/g, 'EBGP'], [/R I S Live/g, 'RIS Live'], [/R I S/g, 'RIS'], [/N L N O G/g, 'NLNOG'], [/R F C sixty-eight eleven/g, 'RFC 6811'], [/R F C ninety-three nineteen/g, 'RFC 9319'], [/R F C ten one oh two/g, 'RFC 10102'], [/Stratum V one/g, 'Stratum V1'], [/November twenty-fifth/g, 'November 25'], [/November twentieth/g, 'November 20'], [/one thousand fifty to sixteen hundred/g, '1,050 to 1,600'], [/six to forty-nine minutes/g, '6 to 49 minutes'], [/forty-nine of fifty-one/g, '49 of 51'], [/ninety seconds/g, '90 seconds'], [/max length of twenty/g, 'maxLength of 20'], [/slash twenty-four/g, '/24'], [/slash twenty(?![-\w])/g, '/20'], [/origin A S validity/g, 'origin-as validity'], [/origin A S validation/g, 'origin-as validation'], [/origin A S/g, 'origin AS'], [/A S number/g, 'AS number'], [/best path prefix validate disable/g, 'bestpath prefix-validate disable'], [/show B G P/g, 'show bgp'], [/P B R/g, 'PBR'], [/December seventh/g, 'December 7'], [/E X or F X/g, 'EX or FX'], [/five point two(?! one)/g, '5.2'], [/four point two/g, '4.2'], [/three point one/g, '3.1'], [/L three out/g, 'L3Out'], [/L four to L seven/g, 'L4-L7'], [/[Cc]lass I Ds/g, m => m[0] + 'lass IDs'], [/N S P/g, 'NSP'], [/S A S tokens/g, 'SAS tokens'], [/secured by perimeter/g, 'SecuredByPerimeter'], [/December seventeenth/g, 'December 17'], [/S Q L Database/g, 'SQL Database'], [/Cosmos D B/g, 'Cosmos DB'], [/two hundred inbound and two hundred outbound/g, '200 inbound and 200 outbound'], [/F Q D Ns/g, 'FQDNs'], [/F Q D N/g, 'FQDN'], [/East U S/g, 'East US'], [/J session I D/g, 'JSESSIONID'], [/j security check/g, 'j_security_check'], [/j username/g, 'j_username'], [/j password/g, 'j_password'], [/slash dataservice slash client slash token/g, '/dataservice/client/token'], [/X X S R F token/g, 'X-XSRF-TOKEN'], [/X S R F/g, 'XSRF'], [/slash logout/g, '/logout'], [/slash J W T slash login/g, '/jwt/login'], [/slash J W T slash refresh/g, '/jwt/refresh'], [/J W T/g, 'JWT'], [/C S R F/g, 'CSRF'], [/C I job/g, 'CI job'], [/twenty point eighteen point one/g, '20.18.1'], [/twenty six point one point one/g, '26.1.1'], [/one hundred sessions/g, '100 sessions'], [/twenty-four hours/g, '24 hours'], [/U R L/g, 'URL'], [/ten calls a second/g, '10 calls a second'], [/five from the Manager/g, '5 from the Manager'], [/one second to seven days/g, '1 second to 7 days'], [/one hundred, one ten, one twenty/g, '100, 110, 120'], [/S D Ks/g, 'SDKs'], [/ten dot one dot ten dot zero slash twenty-four/g, '10.1.10.0/24'], [/fifty thousand/g, '50,000'], [/December fourteenth/g, 'December 14'], [/A W S GovCloud U S/g, 'AWS GovCloud (US)'], [/T C P thirty-three oh six/g, 'TCP 3306'], [/thirty-three oh six/g, '3306'], [/T C P/g, 'TCP'], [/Packet Drop Count No Policy/g, 'PacketDropCountNoPolicy'], [/packets lost, no policy/g, 'packets-lost-no-policy'], [/Twenty policy tables/g, '20 policy tables'], [/[Rr]ule one hundred/g, m => m[0] + 'ule 100'], [/[Rr]ule two hundred/g, m => m[0] + 'ule 200'], [/five-tuple/g, '5-tuple'], [/G A O's/g, "GAO's"], [/G A O/g, 'GAO'], [/O M B/g, 'OMB'], [/M F A/g, 'MFA'], [/November eighteenth/g, 'November 18'], [/U S Government/g, 'US Government'], [/D F W/g, 'DFW'], [/V N As/g, 'VNAs'], [/V N A/g, 'VNA'], [/v Defend/g, 'vDefend'], [/four forty-three/g, '443'], [/T G W/g, 'TGW'], [/I C M P/g, 'ICMP'], [/N T P/g, 'NTP'], [/December ninth/g, 'December 9'], [/December eighteenth/g, 'December 18'], [/I P tables/g, 'iptables'], [/nic zero/g, 'nic0'], [/I Ds/g, 'IDs'], [/guest O S/g, 'guest OS'], [/slash twenty-eight/g, '/28'], [/sixty-five thousand five hundred thirty-four/g, '65534'], [/[Pp]riority one thousand/g, m => m[0] + 'riority 1000'], [/December first/g, 'December 1'], [/v C P Us/g, 'vCPUs'], [/nine virtual/g, '9 virtual'], [/fifteen dynamic/g, '15 dynamic'], [/H T T P two hundred/g, 'HTTP 200'], [/A A R/g, 'AAR'], [/S L A/g, 'SLA'], [/seventeen twelve one a/g, '17.12.1a'], [/twenty twelve one/g, '20.12.1'], [/sixty minutes/g, '60 minutes'], [/ten minutes/g, '10 minutes'], [/ten seconds/g, '10 seconds'], [/sixty-second/g, '60-second'], [/a hundred and twenty seconds/g, '120 seconds'], [/three hundred milliseconds/g, '300 ms'], [/sixty milliseconds/g, '60 ms'], [/two percent/g, '2%'], [/twelve bytes/g, '12 bytes'], [/every hundred milliseconds/g, 'every 100 ms'], [/twenty minutes/g, '20 minutes'], [/twenty minute/g, '20-minute'], [/forty minutes/g, '40 minutes'], [/three hundred seconds/g, '300 seconds'], [/sixty seconds/g, '60 seconds'], [/Q o S/g, 'QoS'], [/G R E/g, 'GRE'], [/route type two/g, 'route type 2'], [/route type five/g, 'route type 5'], [/L three optimized/g, 'L3-optimized'], [/I R B/g, 'IRB'], [/F I B/g, 'FIB'], [/\bN D\b/g, 'ND'], [/T T L one/g, 'TTL=1'], [/E V P N/g, 'EVPN'], [/V X LAN/g, 'VXLAN'], [/I E T F/g, 'IETF'], [/B E S S/g, 'BESS'], [/R F C ninety one thirty five/g, 'RFC 9135'], [/R F C ninety one thirty six/g, 'RFC 9136'], [/two slash seventeens/g, 'two /17s'], [/slash sixteen/g, '/16'], [/slash sixty four/g, '/64'], [/slash sixty seven/g, '/67'], [/twenty twenty seven/g, '2027'], [/twenty seven point one point one/g, '27.1.1'], [/ninety four hundred/g, '9400'], [/ninety five hundred H/g, '9500-H'], [/ninety six hundred/g, '9600'], [/Supervisor one/g, 'Supervisor 1'], [/nine thousand/g, '9000'], [/two hundred thousand/g, '200,000'], [/two thousand/g, '2,000'], [/a hundred access leaves/g, '100 access leaves'], [/hundred-fold/g, '100-fold'], [/[Ll]eaf one/g, m => m[0] + 'eaf 1'], [/I P v four/g, 'IPv4'], [/S V I/g, 'SVI'], [/R D P/g, 'RDP'], [/I o T/g, 'IoT'], [/\bO T\b/g, 'OT'], [/Z I A/g, 'ZIA'], [/D N S/g, 'DNS'], [/C I S A's/g, "CISA's"], [/C I S A/g, 'CISA'], [/December third/g, 'December 3'], [/option one/g, 'option 1'], [/fifty spoke V Nets/g, '50 spoke VNets'], [/V Nets/g, 'VNets'], [/V Net/g, 'VNet'], [/A S Ns/g, 'ASNs'], [/A S path/g, 'AS path'], [/A S numbers/g, 'AS numbers'], [/A S sixty-four five eleven/g, 'AS 64511'], [/sixty-four five eleven/g, '64511'], [/sixty-five five fifteen/g, '65515'], [/ten dot zero dot zero dot zero slash sixteen/g, '10.0.0.0/16'], [/ten dot one twenty-two slash sixteen/g, '10.122.0.0/16'], [/ten dot one twenty-two/g, '10.122'], [/[Tt]en dot one hundred slash sixteen/g, '10.100.0.0/16'], [/ten dot ninety/g, '10.90'], [/slash twenty-fours/g, '/24s'], [/slash eighteen/g, '/18'], [/slash nineteen/g, '/19'], [/slash twenty-two/g, '/22'], [/slash fifteen/g, '/15'], [/A S five thousand/g, 'AS 5000'], [/path five thousand/g, 'path 5000'], [/four thousand/g, '4,000'], [/one thousand/g, '1,000'], [/one hundred routes/g, '100 routes'], [/a hundred routes/g, '100 routes'], [/sixteen peers/g, '16 peers'], [/thirty minutes/g, '30 minutes'], [/two-byte/g, '2-byte'], [/D L Cs/g, 'DLCs'], [/D L C/g, 'DLC'], [/D V P G/g, 'DVPG'], [/V C F/g, 'VCF'], [/N S X/g, 'NSX'], [/D H C P/g, 'DHCP'], [/D T G W/g, 'DTGW'], [/E S X/g, 'ESX'], [/six four oh five two four/g, '640524'], [/C I D R/g, 'CIDR'], [/\bI D\b/g, 'ID'], [/A R Ps/g, 'ARPs'], [/A R P/g, 'ARP'], [/v Sphere/g, 'vSphere'], [/layer two plus layer three/g, 'Layer 2 + Layer 3'], [/[Ll]ayer two/g, 'Layer 2'], [/[Ll]ayer three/g, 'Layer 3'], [/A P I C/g, 'APIC'], [/E P Gs/g, 'EPGs'], [/E P G's/g, "EPG's"], [/E P G/g, 'EPG'], [/E S Gs/g, 'ESGs'], [/E S G's/g, "ESG's"], [/E S G/g, 'ESG'], [/A C I/g, 'ACI'], [/V M M/g, 'VMM'], [/V Ms/g, 'VMs'], [/V M/g, 'VM'], [/V Center/g, 'vCenter'], [/v z Any/g, 'vzAny'], [/F thirty-six oh two/g, 'F3602'], [/five point two one/g, '5.2(1)'], [/five point oh one/g, '5.0(1)'], [/VLAN ten/g, 'VLAN 10'], [/VLAN twenty/g, 'VLAN 20'], [/I Ps/g, 'IPs'], [/R F C eighty forty/g, 'RFC 8040'], [/U A D P three point oh/g, 'UADP 3.0'], [/ninety-three hundred/g, '9300'], [/ninety-two hundred C X/g, '9200CX'], [/g N M I/g, 'gNMI'], [/I O S X E/g, 'IOS XE'], [/H T T P S/g, 'HTTPS'], [/H T T P/g, 'HTTP'], [/A A A/g, 'AAA'], [/S D M/g, 'SDM'], [/T C A M/g, 'TCAM'], [/S S H/g, 'SSH'], [/J S O N/g, 'JSON'], [/December fourth/g, 'December 4'], [/[Tt]wo hundred/g, '200'], [/two oh four/g, '204'], [/two oh one/g, '201'], [/pie A T S/g, 'pyATS'], [/slash restconf slash data/g, '/restconf/data'], [/application yang-data plus JSON/g, 'application/yang-data+json'], [/I O x/g, 'IOx'], [/A P Is/g, 'APIs'], [/A P I/g, 'API'], [/REST-conf/g, 'RESTCONF'], [/NET-conf/g, 'NETCONF'], [/jay-son/g, 'JSON'], [/eighty forty/g, '8040'], [/N C C/g, 'NCC'], [/H A V P N/g, 'HA VPN'], [/N G F W/g, 'NGFW'], [/two seventy five/g, '275'], [/ten, twenty, and 275/g, '10, 20, and 275'], [/December tenth/g, 'December 10'], [/Z P A/g, 'ZPA'], [/S A M L/g, 'SAML'], [/S C I M/g, 'SCIM'], [/A C L/g, 'ACL'], [/N A T/g, 'NAT'], [/NIST S P eight hundred dash two oh seven/g, 'NIST SP 800-207'], [/two milliseconds/g, '2 ms'], [/twenty checks/g, '20 checks'], [/six thousand/g, '6,000'], [/I K E version two/g, 'IKEv2'], [/I P sec/g, 'IPsec'], [/twenty six point two point one/g, '26.2.1'], [/twenty six point two/g, '26.2'], [/S D-WAN/g, 'SD-WAN'], [/O M P/g, 'OMP'], [/B F D/g, 'BFD'], [/V R F/g, 'VRF'], [/T LOC/g, 'TLOC'], [/A E S/g, 'AES'], [/D T L S/g, 'DTLS'], [/T L S one point three/g, 'TLS 1.3'], [/T L S/g, 'TLS'], [/U D P/g, 'UDP'], [/P Q C/g, 'PQC'], [/P P K/g, 'PPK'], [/M L KEM seven sixty eight/g, 'ML-KEM-768'], [/M L KEM ten twenty four/g, 'ML-KEM-1024'], [/M L KEM/g, 'ML-KEM'], [/twelve three four six to twelve four four five/g, '12346-12445'], [/forty five hundred/g, '4500'], [/two fifty one/g, '251'], [/two fifty three/g, '253'], [/twelve hours/g, '12 hours'], [/twenty-four hour/g, '24-hour'], [/eight thousand series/g, '8000 Series'], [/Catalyst eight thousand/g, 'Catalyst 8000'], [/I S R one thousand/g, 'ISR 1000'], [/C L I/g, 'CLI'], [/M P B G P E V P N/g, 'MP-BGP EVPN'], [/nine point one/g, '9.1'], [/twenty twenty six/g, '2026'], [/slash thirty two/g, '/32'], [/forty seven eighty nine/g, '4789'], [/twenty four bit/g, '24-bit'], [/sixteen million/g, '16 million'], [/fifty bytes/g, '50 bytes'], [/eight byte/g, '8-byte'], [/one to one/g, '1:1'], [/layer three VNI/g, 'Layer 3 VNI'], [/type five/g, 'Type 5'], [/five minutes/g, '5 minutes'], [/five minute/g, '5-minute'], [/V G Ws/g, 'VGWs'], [/V G W/g, 'VGW'], [/E C M P/g, 'ECMP'], [/Mac sec/g, 'MACsec'], [/C N Es/g, 'CNEs'], [/C N E/g, 'CNE'], [/O C I/g, 'OCI'], [/G A/g, 'GA'], [/Cloud Watch/g, 'CloudWatch'], [/five hundred megabits/g, '500 Mbps'], [/one gigabit/g, '1 Gbps'], [/O C I D/g, 'OCID'], [/Get S S E Connect Routes/g, 'GetSseConnectRoutes'], [/S S E/g, 'SSE'], [/A W S/g, 'AWS'], [/V P C/g, 'VPC'], [/I P v four/g, 'IPv4'], [/I P v six/g, 'IPv6'], [/I P/g, 'IP'], [/twenty nine/g, '29'], [/S D-WAN/g, 'SD-WAN'], [/S NAT/g, 'SNAT'], [/R F C nineteen eighteen/g, 'RFC 1918'], [/N V As/g, 'NVAs'], [/N V A/g, 'NVA'], [/B G P/g, 'BGP'], [/D NAT/g, 'DNAT'], [/six hundred/g, '600'], [/ninety percent/g, '90%'], [/site-to-site V P N/g, 'site-to-site VPN'], [/V P N/g, 'VPN']];
  const capText = t => CAPFIX.reduce((x, [r, v]) => x.replace(r, v), t);
  const cs = window.NOHUD ? null : S.find(x => lt >= x.t - .05 && lt < x.t + x.dur + .25);
  if (cs) { ctx.save(); ctx.font = '600 28px M'; const lines = wrap(capText(cs.text), PORT ? 620 : 980); const lh = 40, bh = lines.length * lh + 22, y0 = PORT ? LH * .64 : LH - 40 - bh;
    const mw = Math.max(...lines.map(l => ctx.measureText(l).width)); ctx.fillStyle = 'rgba(5,8,18,.62)'; roundRect(ctx, LW / 2 - mw / 2 - 22, y0, mw + 44, bh, 12); ctx.fill();
    let kw = (raw.kw || [])[S.indexOf(cs)] || null, kcol = '#3ddc84'; if (kw && kw[0] === '!') { kw = kw.slice(1); kcol = CORAL; } let done = false;
    ctx.textBaseline = 'middle'; ctx.textAlign = 'left'; lines.forEach((l, k) => { const y = y0 + 11 + lh / 2 + k * lh; let x = LW / 2 - ctx.measureText(l).width / 2; const j = (kw && !done) ? l.indexOf(kw) : -1;
      const parts = j < 0 ? [[l, '#fff']] : [[l.slice(0, j), '#fff'], [kw, kcol], [l.slice(j + kw.length), '#fff']]; if (j >= 0) done = true;
      parts.forEach(([tx, c]) => { ctx.fillStyle = c; ctx.font = c === '#fff' ? '600 28px M' : '800 28px M'; ctx.fillText(tx, x, y); x += ctx.measureText(tx).width; }); }); ctx.restore(); }
  if (DATA.credit && !window.NOHUD && (DATA.creditScenes || []).includes(s.id)) { ctx.save(); ctx.font = '600 16px M'; ctx.fillStyle = 'rgba(207,214,230,.8)'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText(DATA.credit, 16, LH - 16); ctx.restore(); }
  // fades
  const f = Math.max(i === 0 ? 0 : clamp(1 - lt / .3), clamp(1 - (dur - lt) / .3)) * .85;   // first scene starts on a full frame, no fade from black
  if (f > 0) { ctx.fillStyle = `rgba(0,0,0,${f})`; ctx.fillRect(0, 0, LW, LH); }
  ctx.restore();
  return out.toDataURL('image/jpeg', .9);
};
window.READY = true;

window.thumb = () => {
  // Layout comes from THUMB in script.py (via data.json); defaults to the quit-smoking lungs.
  const T = DATA.thumb || { left: { visual: 'lungs', params: { health: 0 }, label: 'DAY 1' }, right: { visual: 'lungs', params: { health: 1 }, label: '1 YEAR' }, line1: 'QUIT SMOKING', line2: '& THIS HAPPENS' };
  const S0 = [0, 1, 2, 3, 4, 5].map(i => ({ t: i ? 99 : 0, dur: 1, text: '' }));
  const shot = (side) => { const v = B[side.visual](side.params || {}); v.update(side.t ?? 2, 10, S0); v.scene.background = null; gl.setClearColor(0x000000, 0);
    const [px, py, pz] = v.cam.pos, [tx, ty, tz] = v.cam.target; camera.position.set(px, py, pz * .9); camera.lookAt(tx, ty, tz);
    gl.render(v.scene, camera); const c = document.createElement('canvas'); c.width = W; c.height = H; c.getContext('2d').drawImage(gl.domElement, 0, 0); return c; };
  const bad = shot(T.left), good = shot(T.right);
  const g = ctx; g.clearRect(0, 0, W, H);
  // backgrounds: left smoky dark-red, right fresh teal
  let gr = g.createLinearGradient(0, 0, W / 2, H); gr.addColorStop(0, '#2a0f0f'); gr.addColorStop(1, '#120707'); g.fillStyle = gr; g.fillRect(0, 0, W / 2, H);
  gr = g.createLinearGradient(W / 2, 0, W, H); gr.addColorStop(0, '#08343a'); gr.addColorStop(1, '#041a1e'); g.fillStyle = gr; g.fillRect(W / 2, 0, W / 2, H);
  g.drawImage(bad, 0, 0, W, H, -330, 90, W, H); g.drawImage(good, 0, 0, W, H, 330, 90, W, H);
  g.fillStyle = '#ffffff'; g.fillRect(W / 2 - 3, 0, 6, H);
  // arrow badge
  g.fillStyle = '#f5b942'; g.beginPath(); g.arc(W / 2, 430, 46, 0, 6.29); g.fill(); g.fillStyle = '#111'; g.font = '800 54px M'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('➜', W / 2 + 3, 432);
  const pill = (txt, x, y, bg, fg) => { g.font = '800 54px M'; const w = g.measureText(txt).width + 50; g.fillStyle = bg; roundRect(g, x - w / 2, y - 40, w, 80, 16); g.fill(); g.fillStyle = fg; g.fillText(txt, x, y + 3); };
  pill(T.left.label, W / 4, 640, '#ff5a4e', '#fff'); pill(T.right.label, W * 3 / 4, 640, '#19c3a6', '#04201b');
  // headline
  g.textAlign = 'center'; g.lineJoin = 'round';
  const line = (t, y, size, col) => { g.font = `800 ${size}px M`; g.lineWidth = 16; g.strokeStyle = '#000'; g.strokeText(t, W / 2, y); g.fillStyle = col; g.fillText(t, W / 2, y); };
  line(T.line1, 78, 92, '#ffffff'); line(T.line2, 175, 92, '#f5b942');
  return out.toDataURL('image/png');
};
window.THUMB_READY = true;
