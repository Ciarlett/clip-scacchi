// Il finale vero di SN3K3E contro pisello-ermetico, in 3D.
// disegna(p, t): p = punto della storia (0..5), t = secondi. Tutto dipende solo da p e t.
import * as T from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const FEN = 'rnb1kb1r/ppppqppp/8/4N3/2B1P1n1/8/PPPP1PPP/RNBQK2R';
const MOSSE = [ // p di partenza, da, a, lato, casa mangiata
  { c: 1, da: 'e5', a: 'f7', lato: 'r', salto: 1, preso: 'f7' },
  { c: 2, da: 'e7', a: 'c5', lato: 'b' },
  { c: 3, da: 'f7', a: 'h8', lato: 'r', salto: 1, preso: 'h8' },
  { c: 4, da: 'c5', a: 'f2', lato: 'b', preso: 'f2', matto: 1 },
];
const BLU = new T.Color('#2f6af0'), ROSSO = new T.Color('#e8132f'), NOTTE = new T.Color('#10121f');
const casa = s => new T.Vector3(s.charCodeAt(0) - 97 - 3.5, 0, 3.5 - (+s[1] - 1));
const sat = x => Math.min(1, Math.max(0, x)), ss = x => (x = sat(x), x * x * (3 - 2 * x)), tra = (a, b, x) => sat((x - a) / (b - a));
function caso(seme) { let a = seme >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

/* ---- pezzi ---- */
const tornio = (pts, seg) => new T.LatheGeometry(pts.map(([r, y]) => new T.Vector2(r, y)), seg);
const PIEDE = [[0, 0], [.37, 0], [.385, .03], [.385, .09], [.35, .12], [.335, .15], [.345, .17], [.335, .2], [.27, .235]];
const PROFILI = {
  p: [...PIEDE.map(([r, y]) => [r * .86, y * .9]), [.17, .3], [.125, .42], [.11, .53], [.2, .565], [.205, .59], [.12, .62]],
  r: [...PIEDE, [.225, .32], [.2, .5], [.195, .7], [.25, .76], [.285, .78], [.285, .98], [.2, .98], [.2, .9], [0, .9]],
  b: [...PIEDE, [.19, .33], [.14, .55], [.12, .76], [.215, .8], [.215, .825], [.13, .86], [.17, .93], [.195, 1.03], [.175, 1.14], [.11, 1.25], [.04, 1.31]],
  q: [...PIEDE, [.21, .34], [.15, .6], [.13, .93], [.24, .98], [.24, 1.01], [.14, 1.05], [.165, 1.16], [.255, 1.39], [.2, 1.4], [.15, 1.36], [0, 1.43]],
  k: [...PIEDE, [.22, .34], [.165, .6], [.145, .98], [.255, 1.03], [.255, 1.065], [.15, 1.1], [.175, 1.22], [.24, 1.45], [.2, 1.49], [.09, 1.54], [0, 1.55]],
  n: [...PIEDE, [.23, .27], [0, .28]],
};
const ALTEZZA = { p: .9, r: .98, b: 1.38, q: 1.52, k: 1.8, n: 1.3 };
function geo(k, seg) {
  const g = [tornio(PROFILI[k], seg)], sfera = (r, x, y, z) => g.push(new T.SphereGeometry(r, seg / 2 | 0, 12).translate(x, y, z)), box = (a, b, c, x, y, z, ry = 0) => g.push(new T.BoxGeometry(a, b, c).rotateY(ry).translate(x, y, z));
  if (k === 'p') sfera(.175, 0, .745, 0);
  if (k === 'b') sfera(.055, 0, 1.345, 0);
  if (k === 'q') { for (let i = 0; i < 9; i++) { const a = i / 9 * 6.2832; sfera(.045, Math.cos(a) * .235, 1.41, Math.sin(a) * .235); } sfera(.065, 0, 1.47, 0); }
  if (k === 'r') for (let i = 0; i < 6; i++) { const a = i / 6 * 6.2832; box(.1, .1, .17, Math.cos(a) * .24, 1.02, Math.sin(a) * .24, -a); }
  if (k === 'k') { box(.075, .27, .075, 0, 1.67, 0); box(.21, .075, .075, 0, 1.69, 0); }
  if (k === 'n') {
    const s = new T.Shape(); // profilo del cavallo, disegnato per questo progetto
    s.moveTo(.2, 0); s.bezierCurveTo(.3, .3, .34, .55, .16, .85); s.bezierCurveTo(.12, .93, .06, .98, .03, 1.06); s.lineTo(-.06, .95);
    s.bezierCurveTo(-.17, .93, -.24, .84, -.29, .73); s.lineTo(-.43, .55); s.bezierCurveTo(-.45, .47, -.4, .41, -.33, .4); s.bezierCurveTo(-.25, .46, -.16, .47, -.06, .5);
    s.bezierCurveTo(-.02, .38, -.23, .3, -.24, 0); s.closePath();
    const e = new T.ExtrudeGeometry(s, { depth: .13, bevelEnabled: true, bevelSize: .055, bevelThickness: .07, bevelSegments: 4, curveSegments: 14 });
    e.translate(0, 0, -.065); e.translate(.03, .24, 0); g.push(e.rotateY(Math.PI / 2));
  }
  const m = mergeGeometries(g.map(x => { x = x.index ? x.toNonIndexed() : x; x.deleteAttribute('uv'); return x; })); return m;
}

/* ---- texture ---- */
function tela(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d')); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; }
const alone = () => tela(128, 128, g => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, '#fff'); r.addColorStop(.25, 'rgba(255,255,255,.45)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
const raggi = () => tela(512, 512, g => { const q = caso(5); g.translate(256, 256); for (let i = 0; i < 34; i++) { const a = q() * 6.283, w = .01 + q() * .05, r = g.createRadialGradient(0, 0, 10, 0, 0, 256); r.addColorStop(0, `rgba(255,255,255,${.15 + q() * .5})`); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 256, a - w, a + w); g.fill(); } });
const vetro = () => tela(128, 128, g => { g.fillStyle = 'rgba(190,225,255,.5)'; g.fillRect(0, 0, 128, 128); g.strokeStyle = '#fff'; g.lineWidth = 7; g.strokeRect(3, 3, 122, 122); g.globalAlpha = .6; for (const [x, w] of [[30, 16], [66, 5], [104, 22], [160, 8], [190, 14]]) { g.lineWidth = w; g.beginPath(); g.moveTo(x - 128, 128); g.lineTo(x, 0); g.stroke(); } });
const lettera = (c, sf, tx) => tela(160, 160, g => { g.fillStyle = sf; g.fillRect(0, 0, 160, 160); g.fillStyle = tx; g.font = '800 98px Unbounded, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(c, 80, 86); });

// riprese: [p, posizione, bersaglio, apertura]
const RIPRESE = [
  [0, [3.3, 1.55, -6.1], [-.7, .95, -.2], 34], [.55, [2.5, 2.5, -6.4], [0, .55, -.9], 36],
  [1.2, [2.9, 1.9, -5.9], [1.2, .75, -1.6], 38], [1.4, [2.95, 1.45, -5.7], [1.35, .95, -2.1], 38], [1.5, [2.7, 1.1, -5.1], [1.5, .6, -2.4], 36], [1.85, [3.3, 2.1, -5.7], [1.1, .45, -2.1], 38],
  [2.2, [-2.2, 2.1, -5.7], [-.3, .5, -1.2], 36], [2.5, [-3.6, 1.35, -3.5], [-1.4, .7, -.5], 36], [2.85, [-3.9, 1.9, -3.2], [-1.0, .6, .1], 40],
  [3.2, [5.6, 1.9, -1.1], [2.6, .5, -2.8], 36], [3.4, [6.3, 1.5, -1.2], [3.1, .85, -3.1], 38], [3.5, [6.1, 1.2, -1.5], [3.3, .6, -3.3], 36], [3.85, [6.4, 2.5, -1.5], [2.7, .2, -3.1], 42],
  [4.12, [-4.3, 1.75, -3.9], [.1, .7, 1.2], 36], [4.42, [-4.0, 1.35, -3.3], [.35, .85, 1.7], 32], [4.5, [-.9, 1.1, -.2], [1.2, .7, 2.7], 42], [4.62, [-1.3, 1.5, -.8], [1.1, .7, 2.9], 42], [4.72, [-.4, 1.25, .5], [.7, .8, 3.3], 40],
  [5, [0, 9.6, -5.4], [0, 0, -.35], 40], [6, [0, 9.9, -5.2], [0, 0, -.3], 40],
];

export async function crea(canvas, { qualita = 1 } = {}) {
  const R = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap; R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = .92;
  const S = new T.Scene(); S.background = NOTTE.clone(); S.fog = new T.Fog(NOTTE.clone(), 9, 21);
  const pm = new T.PMREMGenerator(R); S.environment = pm.fromScene(new RoomEnvironment(), .04).texture; S.environmentIntensity = .32;
  const cam = new T.PerspectiveCamera(36, 1, .1, 60);

  const chiave = new T.SpotLight('#fff4e6', 150, 30, .62, .6, 2); chiave.position.set(-4.5, 9, -3.5); chiave.target.position.set(.3, 0, .2); chiave.castShadow = true;
  chiave.shadow.mapSize.setScalar(qualita > .7 ? 2048 : 1024); chiave.shadow.bias = -.0004; chiave.shadow.normalBias = .02; chiave.shadow.camera.near = 3; chiave.shadow.camera.far = 18;
  const taglioB = new T.DirectionalLight(BLU, 2.4), taglioR = new T.DirectionalLight(ROSSO, 2.2); taglioB.position.set(-6, 3, 7); taglioR.position.set(8, 2.5, 3.5);
  const lampo = new T.PointLight('#fff', 0, 9, 1.6); S.add(chiave, chiave.target, taglioB, taglioR, lampo);

  const cielo = new T.Mesh(new T.SphereGeometry(40, 24, 16), new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, fog: false, uniforms: { c: { value: new T.Color() }, n: { value: NOTTE.clone() }, f: { value: 0 } }, vertexShader: 'varying vec3 v;void main(){v=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 v;uniform vec3 c,n;uniform float f;void main(){float y=max(v.y+.02,0.);float g=exp(-y*5.5);gl_FragColor=vec4(mix(n*.55,c,g*f)+n*.5*g,1.);\n#include <colorspace_fragment>\n}' })); cielo.renderOrder = -1; S.add(cielo);

  // scacchiera
  const cq = new T.BoxGeometry(1, .16, 1), mChiara = new T.MeshPhysicalMaterial({ color: '#c4c1bd', roughness: .34, clearcoat: .5, clearcoatRoughness: .25 }), mScura = new T.MeshPhysicalMaterial({ color: '#3d4558', roughness: .3, clearcoat: .6, clearcoatRoughness: .2 });
  const ic = new T.InstancedMesh(cq, mChiara, 32), is = new T.InstancedMesh(cq, mScura, 32), M = new T.Matrix4(); let a = 0, b = 0;
  for (let f = 0; f < 8; f++) for (let r = 0; r < 8; r++) { M.setPosition(f - 3.5, -.08, 3.5 - r); (f + r) % 2 ? ic.setMatrixAt(a++, M) : is.setMatrixAt(b++, M); }
  ic.receiveShadow = is.receiveShadow = true; const bordo = new T.Mesh(new T.BoxGeometry(8.7, .3, 8.7), new T.MeshPhysicalMaterial({ color: '#0b0d18', roughness: .35, clearcoat: .8 })); bordo.position.y = -.17; bordo.receiveShadow = true;
  const suolo = new T.Mesh(new T.PlaneGeometry(80, 80), new T.MeshStandardMaterial({ color: '#0d0f1b', roughness: .55, metalness: .2 })); suolo.rotation.x = -Math.PI / 2; suolo.position.y = -.33; S.add(ic, is, bordo, suolo);

  // pezzi
  const seg = qualita > .7 ? 44 : 30, G = {}; for (const k in PROFILI) G[k] = geo(k, seg);
  const mat = { w: new T.MeshPhysicalMaterial({ color: '#e2ddd3', roughness: .36, clearcoat: .55, clearcoatRoughness: .25 }), b: new T.MeshPhysicalMaterial({ color: '#15161c', roughness: .27, clearcoat: .9, clearcoatRoughness: .16 }) };
  const pezzi = {}; FEN.split('/').forEach((riga, i) => { let f = 0; for (const c of riga) { if (c > '0' && c < '9') { f += +c; continue; } const k = c.toLowerCase(), l = c === k ? 'b' : 'w', m = new T.Mesh(G[k], mat[l]); m.castShadow = m.receiveShadow = true; m.userData = { k, l }; const id = String.fromCharCode(97 + f) + (8 - i); m.position.copy(casa(id)); m.rotation.y = k === 'n' ? (l === 'b' ? Math.PI : 0) + (f < 4 ? .8 : -.8) : 0; S.add(m); pezzi[id] = m; f++; } });
  // chi si muove e chi viene preso, dalla posizione reale
  const occ = { ...pezzi }; for (const m of MOSSE) { m.pezzo = occ[m.da]; m.vittima = m.preso && occ[m.preso]; delete occ[m.da]; occ[m.a] = m.pezzo; m.A = casa(m.da); m.B = casa(m.a); m.imp = m.c + .5; m.rott = m.imp - (m.salto ? .03 : 0); }
  const re = pezzi.e1;

  // frantumi
  const scheggia = q => { const g = new T.IcosahedronGeometry(1, 0), v = g.attributes.position, s = new Map(); for (let i = 0; i < v.count; i++) { const k = [0, 1, 2].map(j => v.array[i * 3 + j].toFixed(2)).join(); if (!s.has(k)) s.set(k, .45 + q() * .75); const m = s.get(k); v.setXYZ(i, v.getX(i) * m, v.getY(i) * m * .75, v.getZ(i) * m); } g.computeVertexNormals(); return g; };
  const forme = [1, 2, 3, 4].map(i => scheggia(caso(i * 91)));
  function rompi(m, quando, dir, n, forza) {
    const q = caso(quando * 1000 | 0), gr = new T.Group(), el = [], h = ALTEZZA[m.userData.k];
    for (let i = 0; i < n; i++) {
      const y = q() * h, pr = PROFILI[m.userData.k]; let r = .12; for (const [rr, yy] of pr) if (yy <= y) r = Math.max(.07, rr); const an = q() * 6.283, d = Math.sqrt(q()) * r * .8, o = new T.Mesh(forme[i % 4], mat[m.userData.l]), sc = (.045 + q() * .1) * (i < 8 ? 1.35 : 1);
      o.castShadow = true; gr.add(o); el.push({ o, sc, p: new T.Vector3(Math.cos(an) * d, y, Math.sin(an) * d), v: new T.Vector3(Math.cos(an) * (1 + q() * 2.6) + dir.x * (1 + q() * 2.4), 1.2 + q() * 3.4 * (y / h + .3), Math.sin(an) * (1 + q() * 2.6) + dir.z * (1 + q() * 2.4)).multiplyScalar(forza), r: new T.Vector3(q() - .5, q() - .5, q() - .5).multiplyScalar(16) });
    }
    S.add(gr); return { gr, el, quando, base: m };
  }
  const rotti = MOSSE.filter(m => m.vittima).map(m => rompi(m.vittima, m.rott, m.B.clone().sub(m.A).normalize(), qualita > .7 ? 46 : 30, 1)); const ROTTURA_RE = 4.7; rotti.push(rompi(re, ROTTURA_RE, new T.Vector3(.1, 0, .5), qualita > .7 ? 70 : 44, 1.25));
  function aggiornaRotti(r, tau, t) {
    r.gr.visible = tau > 0 && tau < 3.4; if (!r.gr.visible) return; const b = r.base.userData.dove;
    for (const e of r.el) { const s = (1 - Math.exp(-tau * 1.9)) / 1.9; let y = b.y + e.p.y + e.v.y * s - 2.6 * tau * tau * .55; const giu = y < e.sc * .5; if (giu) y = e.sc * .5; e.o.position.set(b.x + e.p.x + e.v.x * s, y, b.z + e.p.z + e.v.z * s); const g = Math.min(tau, 1.5) + (giu ? 0 : t * .05); e.o.rotation.set(e.r.x * g * .5, e.r.y * g * .5, e.r.z * g * .5); e.o.scale.setScalar(e.sc * (1 - ss(tra(2.3, 3.4, tau)))); }
  }

  // case illuminate, vetro, raggi
  const piana = new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), luceCasa = () => { const m = new T.Mesh(piana, new T.MeshBasicMaterial({ transparent: true, depthWrite: false, toneMapped: false })); m.renderOrder = 1; S.add(m); return m; };
  const cDa = luceCasa(), cA = luceCasa(), cRe = luceCasa(), tv = vetro(), vetri = ['c5', 'd4', 'e3', 'f2'].map((s, i) => { const m = new T.Mesh(piana, new T.MeshBasicMaterial({ map: tv, transparent: true, depthWrite: false, toneMapped: false, color: '#8ec2ff' })); m.position.copy(casa(s)).setY(.012 + i * .0004); m.renderOrder = 2; S.add(m); return m; });
  const agg = (map, op) => { const m = new T.Sprite(new T.SpriteMaterial({ map, blending: T.AdditiveBlending, transparent: true, depthWrite: false, opacity: op, fog: false })); S.add(m); return m; }, sAlone = agg(alone(), 0), sRaggi = agg(raggi(), 0); sRaggi.material.depthTest = false;
  const anello = new T.Mesh(new T.RingGeometry(.92, 1, 72).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false })); anello.position.y = .02; S.add(anello);

  // SCACCO MATTO sulle case
  try { await document.fonts.load('800 98px Unbounded', 'SCACOMT'); } catch { }
  const tess = []; [['SCACCO', -.5, [['#0c0d14', '#6fa8f5'], ['#6fa8f5', '#0c0d14']]], ['MATTO', -1.5, [['#ffffff', '#0c0d14'], ['#0c0d14', '#ffffff']]]].forEach(([w, z, c]) => [...w].forEach((ch, i) => { const g = new T.BoxGeometry(1, 1, .07), [sf, tx] = c[i % 2], lato = new T.MeshBasicMaterial({ color: sf }), fac = new T.MeshBasicMaterial({ map: lettera(ch, sf, tx), toneMapped: false }); const m = new T.Mesh(g, [lato, lato, lato, lato, fac, lato]), h = new T.Group(); m.rotation.set(-Math.PI / 2, 0, Math.PI); h.add(m); h.position.set(2.5 - i, .05, z); S.add(h); tess.push(h); }));

  let W = 1, H = 1, spostaX = 0, spostaY = 0, fisso = false;
  function misura(w, h, sx = 0, sy = 0, f = false) { fisso = f; W = w; H = h; spostaX = sx; spostaY = sy; R.setPixelRatio(Math.min(devicePixelRatio || 1, qualita > .7 ? 2 : 1.6)); R.setSize(w, h, false); cam.aspect = w / h; }
  const pos = new T.Vector3(), bers = new T.Vector3(), v1 = new T.Vector3(), col = new T.Color();

  function disegna(p, t) {
    p = Math.min(5.999, Math.max(0, p));
    // camera
    let i = 0; while (i < RIPRESE.length - 2 && p >= RIPRESE[i + 1][0]) i++; const A = RIPRESE[i], B = RIPRESE[i + 1], k = ss(tra(A[0], B[0], p));
    pos.fromArray(A[1]).lerp(v1.fromArray(B[1]), k); bers.fromArray(A[2]).lerp(v1.fromArray(B[2]), k); let fov = A[3] + (B[3] - A[3]) * k;
    const vert = sat((1.25 - cam.aspect) / .75), finale = ss(tra(4.75, 5, p)); pos.sub(bers).multiplyScalar(1 + vert * (.28 + .5 * finale)).add(bers); fov += vert * 9;
    pos.x += Math.sin(t * .35) * .14; pos.y += Math.sin(t * .27) * .06;
    let scossa = 0; for (const m of MOSSE) { const d = p - m.imp; if (d > 0 && d < .2) scossa = Math.max(scossa, (1 - d / .2) ** 2 * (m.matto ? .09 : m.vittima ? .05 : .015)); } { const d = p - ROTTURA_RE; if (d > 0 && d < .15) scossa = Math.max(scossa, (1 - d / .15) ** 2 * .11); }
    pos.x += Math.sin(p * 900) * scossa; pos.y += Math.cos(p * 1130) * scossa;
    cam.position.copy(pos); cam.fov = fov; cam.lookAt(bers); cam.setViewOffset(W, H, spostaX * W * (fisso ? 1 : 1 - finale), spostaY * H * (1 - .6 * finale), W, H); cam.updateProjectionMatrix();

    // mosse
    for (const s in pezzi) { const m = pezzi[s], u = m.userData; u.dove = u.dove || new T.Vector3(); u.dove.copy(casa(s)); u.giro ??= m.rotation.y; m.visible = true; if (s === 'e5') u.giro = 1.0; m.rotation.set(0, u.giro, 0); }
    cDa.visible = cA.visible = cRe.visible = false; let tinta = 0, forza = 0, colpo = null;
    for (const m of MOSSE) {
      const q = p - m.c; if (q < .12) continue; const o = m.pezzo, u = o.userData, su = ss(tra(.12, .32, q)), va = m.matto ? tra(.43, .5, q) : tra(.3, .5, q), e = m.matto ? va * va : ss(va);
      u.dove.lerpVectors(m.A, m.B, e); const alto = m.salto ? su * .35 * (1 - e) + Math.sin(e * Math.PI) * 1.25 : su * .3 * (1 - e ** 4); u.dove.y = Math.max(0, alto);
      const d = v1.subVectors(m.B, m.A).normalize(), inc = (m.matto ? .3 : .22) * Math.sin(sat(va) * Math.PI) - (m.matto ? .2 * su * (1 - va) : 0); if (m.salto) u.giro = m.c === 1 ? 1.0 : 1.0 - 1.9 * ss(va); o.rotation.set(d.z * inc, u.giro, -d.x * inc);
      const dopo = q - .5; if (dopo > 0) { u.dove.y += Math.abs(Math.sin(dopo * 40)) * .05 * Math.exp(-dopo * 22); }
      if (m.vittima && p >= m.rott) m.vittima.visible = false;
      const spento = m.matto ? 1 : 1 - ss(tra(.9, 1.05, q)), C = m.lato === 'b' ? BLU : ROSSO;
      if (spento > 0) { cDa.visible = cA.visible = true; cDa.position.copy(m.A).setY(.008); cA.position.copy(m.B).setY(.009); cDa.material.color.copy(C).lerp(col.set('#fff'), .45); cA.material.color.copy(C); cDa.material.opacity = .45 * su * spento; cA.material.opacity = (.35 * su + .5 * sat(dopo * 30)) * spento; }
      tinta = (m.lato === 'b' ? 1 : -1) * su * spento; if (dopo > 0) { forza = Math.exp(-dopo * (m.matto ? 3 : 6)) * (m.matto ? 1 : m.vittima ? .8 : .35) * spento; colpo = m; }
      if (m.matto) { cRe.visible = p < ROTTURA_RE; cRe.position.copy(casa('e1')).setY(.009); cRe.material.color.copy(ROSSO); cRe.material.opacity = .8 * su; }
    }
    const tremo = tra(4.6, ROTTURA_RE, p); if (tremo > 0) { re.userData.dove.x += Math.sin(t * 60) * .018 * tremo; re.rotation.z = Math.sin(t * 47) * .03 * tremo; } if (p >= ROTTURA_RE) re.visible = false;
    for (const s in pezzi) pezzi[s].position.copy(pezzi[s].userData.dove);
    for (const r of rotti) { const unit = r.quando === ROTTURA_RE ? 5.2 : 3.6; r.base.userData.dove.copy(r.base === re ? casa('e1') : MOSSE.find(m => m.vittima === r.base).B); aggiornaRotti(r, (p - r.quando) * unit, t); }

    // luci: il colore segue chi muove; prima del matto la scena si spegne
    const buio = ss(tra(4.12, 4.36, p)) * (1 - ss(tra(4.48, 4.52, p))), fine = ss(tra(4.8, 5, p));
    chiave.intensity = 150 * (1 - .8 * buio) * (1 + .15 * fine); S.environmentIntensity = .32 * (1 - .6 * buio) + .12 * fine; taglioB.intensity = 2.2 + 3.2 * sat(tinta) + 2 * buio; taglioR.intensity = 1.9 + 3.4 * sat(-tinta) * (1 - buio) - 1.2 * sat(tinta);
    const C = tinta >= 0 ? BLU : ROSSO; const ft = Math.abs(tinta) * (1 - .75 * buio); cielo.material.uniforms.c.value.copy(C).multiplyScalar(.62); cielo.material.uniforms.f.value = ft; S.fog.color.copy(NOTTE).multiplyScalar(.9).lerp(col.copy(C).multiplyScalar(.5), ft * .7); S.fog.near = 9 + 12 * fine * (1 + vert); S.fog.far = 21 + 26 * fine * (1 + vert);
    lampo.intensity = forza * 20; if (colpo) { lampo.position.copy(colpo.B).setY(1.1); lampo.color.copy(C).lerp(col.set('#fff'), .35); const d = p - colpo.imp; sAlone.position.copy(colpo.B).setY(.5); sAlone.scale.setScalar(3.4 + d * 4); sRaggi.position.copy(sAlone.position); sRaggi.scale.setScalar(6 + d * 5); sRaggi.material.rotation = t * .06; anello.position.x = colpo.B.x; anello.position.z = colpo.B.z; anello.scale.setScalar(.4 + d * 26); }
    const dRe = p - ROTTURA_RE; if (dRe > 0) { const f = Math.exp(-dRe * 9); forza = Math.max(forza * .5, f); lampo.intensity = Math.max(lampo.intensity, f * 26); lampo.position.copy(casa('e1')).setY(1.2); sAlone.position.copy(lampo.position); sRaggi.position.copy(lampo.position); anello.position.x = .5; anello.position.z = 3.5; anello.scale.setScalar(.4 + dRe * 26); }
    for (const s of [sAlone, sRaggi, anello]) { s.visible = forza > .02; s.material.color.copy(C).lerp(col.set('#fff'), .3); } sAlone.material.opacity = forza * .5; sRaggi.material.opacity = forza * .7; anello.material.opacity = forza * forza * .8;
    vetri.forEach((v, j) => { const g = ss(tra(4.47 + j * .006, 4.5 + j * .006, p)); v.visible = g > 0; v.material.opacity = g * (.95 - .35 * fine); });
    tess.forEach((h, j) => { const g = tra(4.84 + j * .012, 4.9 + j * .012, p); h.visible = g > 0; const x = 1 - Math.pow(1 - g, 3); h.rotation.z = (1 - x) * -1.6; h.position.y = .05 + Math.sin(g * Math.PI) * .5; });
    R.render(S, cam);
  }
  return { disegna, misura, R };
}
