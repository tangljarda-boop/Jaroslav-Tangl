// Ukázkové záběry v PS2 stylu: Jarpos, Marmodl a Arnymod u řeky při nízkém slunci.
// Vzhled je v styl_ps2.js; tady je jen svět, hraní postav a kamera.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import * as S from "./styl_ps2.js";

const { hash, hladce, osaCesty } = S;
const platno = document.getElementById("platno");
const renderer = new THREE.WebGLRenderer({ canvas: platno, antialias: false, preserveDrawingBuffer: true });
renderer.setSize(platno.width, platno.height, false);
const obraz = new S.Obraz(renderer, platno.width, platno.height);
const scena = new THREE.Scene();
const kamera = new THREE.PerspectiveCamera(45, platno.width / platno.height, 0.08, 130);
kamera.layers.enable(1);
S.slunce(scena);
S.obloha(renderer, scena);

// ------------------------------------------------------------------ terén
const osaReky = (z) => 4.35 + 0.55 * Math.sin(z * 0.15 + 0.7);
const mix = (a, b, t) => a + (b - a) * t;
function teren(x, z) {
  const n = S.fbm(x / 64 + 0.5, z / 64 + 0.5, 9, 77, 3), dc = Math.abs(x - osaCesty(z)), dr = Math.abs(x - osaReky(z)) + (S.fbm(x / 64 + 0.5, z / 64 + 0.5, 30, 66, 2) - 0.5) * 1.1;
  let h = (n - 0.45) * 0.7 * hladce(1.35, 3.2, dc);
  h += hladce(8, 22, Math.abs(x - 1)) * (2 + 5 * n) + hladce(-26, -46, z) * (2.5 + 7 * n) * hladce(2, 9, dr);
  return mix(h, -1.05, hladce(2.75, 0.7, dr));
}
{
  const g = new THREE.PlaneGeometry(44, 60, 200, 270).rotateX(-Math.PI / 2).translate(0, 0, -16), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) p.setY(i, teren(p.getX(i), p.getZ(i)));
  g.computeVertexNormals();
  const zem = new THREE.Mesh(g, S.materialZeme());
  zem.receiveShadow = true;
  scena.add(zem);
}
const reka = new S.Reka(osaReky, 6.6, [-45, 13.5], teren);
scena.add(reka.mesh);

// ------------------------------------------------------------------ stavby a příroda
const stiny = []; // [x, z, poloměr, síla] ztmavení země u pat
const kamen = S.materialKamen("#c4b7a4", 0.5), balvan = S.materialKamen("#c9c2b4", 0.5, false), kura = S.materialKura(), kov = S.materialKov(), listiMat = S.materialListi();
const pridej = (g, m, x, y, z, o = {}) => {
  const k = new THREE.Mesh(g, m);
  k.position.set(x, y, z); k.rotation.set(o.rx ?? 0, o.ry ?? 0, o.rz ?? 0); k.castShadow = k.receiveShadow = true;
  scena.add(k);
  return k;
};

// zídka vlevo od cesty: tři řady kamenů, místy vypadlý kus
for (let r = 0; r < 3; r++) for (let i = 0; i < 15; i++) {
  if (r === 2 && hash(i, 4, 8) < 0.35) continue;
  const z = -11.5 + i * 0.62 + (r % 2) * 0.3, x = osaCesty(z) - 2.15, d = 0.56 + hash(i, r, 8) * 0.05;
  pridej(new THREE.BoxGeometry(0.42 + hash(i, r, 9) * 0.07, 0.27, d), kamen, x + (hash(i, r, 10) - 0.5) * 0.06, teren(x, z) + 0.1 + r * 0.275, z, { ry: (hash(i, r, 11) - 0.5) * 0.12, rz: (hash(i, r, 12) - 0.5) * 0.05 });
  if (!r) stiny.push([x, z, 0.75, 0.55]);
}

// kamenný most přes řeku
{
  const o = new THREE.Shape();
  o.moveTo(-4.6, -1.4); o.lineTo(-4.6, 0.55);
  for (let i = 0; i <= 10; i++) { const a = i / 10 * 2 - 1; o.lineTo(a * 3.9, 0.55 + 0.95 * (1 - a * a)); }
  o.lineTo(4.6, 0.55); o.lineTo(4.6, -1.4); o.lineTo(2.1, -1.4);
  for (let i = 0; i <= 12; i++) { const a = Math.PI * i / 12; o.lineTo(Math.cos(a) * 2.1, -0.35 + Math.sin(a) * 1.25); }
  o.lineTo(-2.1, -1.4);
  const g = new THREE.ExtrudeGeometry(o, { depth: 2.1, bevelEnabled: false }).translate(0, 0, -1.05);
  pridej(g, kamen, osaReky(-15), 0, -15);
  for (const s of [-1, 1]) for (let i = 0; i < 9; i++) {
    const a = (i - 4) / 4.6;
    pridej(new THREE.BoxGeometry(0.78, 0.42, 0.24), kamen, osaReky(-15) + a * 4.3, 0.55 + 0.95 * Math.max(0, 1 - a * a * 1.1) + 0.2, -15 + s * 0.95, { rz: -a * 0.42 });
  }
}

// zřícená věž v dálce (mizí v mlze)
pridej(new THREE.CylinderGeometry(2.3, 2.9, 15, 9), kamen, -7.5, 9, -41);
for (let i = 0; i < 9; i++) if (i !== 2 && i !== 3) pridej(new THREE.BoxGeometry(1, 1.4 + hash(i, 1, 2), 0.7), kamen, -7.5 + Math.cos(i * 0.698) * 2.2, 17, -41 + Math.sin(i * 0.698) * 2.2, { ry: -i * 0.698 });

// balvany na břehu i v řece
[[2.75, -0.2, 0.3], [2.2, -4.9, 0.42], [3.4, -1.7, 0.34], [5.1, -3.6, 0.5], [6.5, 0.2, 0.45], [4.6, 2.9, 0.3], [2.5, -8.2, 0.5], [6.6, -6.5, 0.6], [5.6, 1.2, 0.26], [-2.9, 3.1, 0.38], [3.0, -11.4, 0.45]].forEach(([x, z, r], i) => {
  const g = new THREE.IcosahedronGeometry(r, 1), p = g.attributes.position;
  for (let k = 0; k < p.count; k++) {
    const a = [p.getX(k), p.getY(k), p.getZ(k)], q = 0.78 + 0.44 * hash(Math.round(a[0] * 99), Math.round(a[1] * 99), Math.round(a[2] * 99) + i);
    p.setXYZ(k, a[0] * q * 1.2, a[1] * q * 0.8, a[2] * q);
  }
  pridej(g, balvan, x, teren(x, z) + r * 0.3, z, { ry: i * 1.3 });
  stiny.push([x, z, r * 2.1, 0.6]);
});

// stromy a keře
const chomace = [];
function strom(x, z, v, i) {
  const y = teren(x, z), g = new THREE.CylinderGeometry(0.1 * v, 0.23 * v, 2.9 * v, 7, 5), p = g.attributes.position;
  const a = hash(i, 1, 20) * 6.28, ohyb = (t) => 0.38 * v * t * t;
  for (let k = 0; k < p.count; k++) {
    const t = p.getY(k) / (2.9 * v) + 0.5, sir = 1 + 0.75 * Math.pow(1 - t, 6);
    p.setXYZ(k, p.getX(k) * sir + Math.cos(a) * ohyb(t), p.getY(k), p.getZ(k) * sir + Math.sin(a) * ohyb(t));
  }
  pridej(g, kura, x, y + 1.4 * v, z);
  const kx = x + Math.cos(a) * ohyb(1), kz = z + Math.sin(a) * ohyb(1);
  for (let k = 0; k < 3; k++) {
    const b = a + k * 2.1 + hash(i, k, 21), ven = 0.75 * v;
    const vetev = pridej(new THREE.CylinderGeometry(0.03 * v, 0.075 * v, 1.25 * v, 5), kura, kx + Math.cos(b) * ven * 0.45, y + 2.95 * v, kz + Math.sin(b) * ven * 0.45);
    vetev.rotation.set(Math.sin(b) * 0.85, 0, -Math.cos(b) * 0.85);
    chomace.push([kx + Math.cos(b) * ven * 1.15, y + (3.25 + hash(i, k, 22) * 0.5) * v, kz + Math.sin(b) * ven * 1.15, (0.82 + hash(i, k, 23) * 0.25) * v, 70]);
  }
  chomace.push([kx, y + 4.15 * v, kz, 0.95 * v, 80]);
  stiny.push([x, z, 1.15 * v, 0.7]);
}
[[-5.2, -6.6, 1.15], [-6.6, -1.6, 1.0], [-4.6, 4.2, 1.1], [-7.6, -15.5, 1.25], [-9.6, -11, 1.3], [8.6, -7.8, 1.2], [9.6, -1.6, 1.15], [8.3, -19, 1.3], [-2.6, -23, 1.4], [10.4, 4.6, 1.1]].forEach((s, i) => strom(...s, i));
const ker = (x, z, r, n = 34) => { chomace.push([x, teren(x, z) + r * 0.45, z, r, n]); stiny.push([x, z, r * 1.7, 0.75]); };
[[-3.1, -9.2, 0.55], [-3.3, 0.3, 0.5], [-4.3, -3.3, 0.62], [7.3, -3.2, 0.6], [7.5, 2.4, 0.5], [1.95, -10.4, 0.4], [7.2, -11.5, 0.7], [-2.7, 6.2, 0.5], [-3.3, -18, 0.7], [1.9, 4.6, 0.36]].forEach((k) => ker(...k));
scena.add(S.listi(chomace, listiMat));

// ------------------------------------------------------------------ lampy podél cesty: svítí jen sklo, to jediné dostane záři
const sklo = new THREE.MeshStandardMaterial({ color: "#2a1a0c", emissive: new THREE.Color(1.0, 0.56, 0.20), emissiveIntensity: 9 });
[[-1.62, 1.6], [1.72, -4.4], [-1.5, -12.6], [1.9, -7.4], [-1.2, -19]].forEach(([dx, z], i) => {
  const x = osaCesty(z) + dx * (Math.abs(dx) < 1.6 ? 1.1 : 1), y = teren(x, z);
  pridej(new THREE.CylinderGeometry(0.17, 0.24, 0.3, 6), kamen, x, y + 0.12, z);
  pridej(new THREE.CylinderGeometry(0.035, 0.055, 2.1, 6), kov, x, y + 1.25, z);
  pridej(new THREE.CylinderGeometry(0.15, 0.06, 0.08, 6), kov, x, y + 2.32, z);
  const s = pridej(new THREE.CylinderGeometry(0.125, 0.09, 0.27, 6), sklo, x, y + 2.49, z);
  s.castShadow = false;
  for (let k = 0; k < 6; k++) pridej(new THREE.BoxGeometry(0.016, 0.29, 0.016), kov, x + Math.cos(k * 1.047 + 0.52) * 0.122, y + 2.49, z + Math.sin(k * 1.047 + 0.52) * 0.122);
  pridej(new THREE.ConeGeometry(0.21, 0.19, 6), kov, x, y + 2.72, z);
  stiny.push([x, z, 0.55, 0.6]);
  if (i < 4) { const l = new THREE.PointLight(new THREE.Color(1, 0.55, 0.22), 5.5, 6.5, 1.9); l.position.set(x, y + 2.4, z); scena.add(l); }
});

// ------------------------------------------------------------------ tráva
{
  const mista = [];
  for (let i = 0; i < 52000 && mista.length < 15000; i++) {
    const x = -11 + hash(i, 1, 30) * 22, z = -30 + Math.pow(hash(i, 2, 30), 0.72) * 40, dc = Math.abs(x - osaCesty(z)), y = teren(x, z);
    const shluk = S.fbm(x / 64 + 0.5, z / 64 + 0.5, 26, 55, 2);
    if (dc < 1.28 + shluk * 0.35 || y < S.VODA + 0.1 || hash(i, 3, 30) > 0.3 + shluk) continue;
    mista.push([x, y - 0.02, z, (0.2 + 0.34 * shluk) * (0.75 + hash(i, 4, 30) * 0.5) * hladce(1.1, 1.9, dc)]);
  }
  scena.add(S.trava(mista));
}
S.upecStiny(stiny);

// ------------------------------------------------------------------ postavy (beze změny z postavy/*.glb)
const P = {};
async function postava(jmeno, nohy) {
  const gltf = await new GLTFLoader().loadAsync(`./assets/postavy/${jmeno}.glb`), o = gltf.scene;
  S.obrysPostavy(o);
  scena.add(o);
  const mixer = new THREE.AnimationMixer(o), akce = {}, tvare = [];
  for (const c of gltf.animations) { akce[c.name] = mixer.clipAction(c); akce[c.name].play().setEffectiveWeight(0); }
  o.traverse((m) => { if (m.morphTargetDictionary) tvare.push(m); });
  const p = (P[jmeno] = { o, mixer, akce, tvare });
  // rychlost chůze změřená z animace: o kolik ujede noha, která zrovna stojí na zemi
  const kosti = nohy.map((n) => o.getObjectByName(n)), bod = new THREE.Vector3(), d = akce.Walk.getClip().duration, K = 48;
  if (kosti.includes(undefined)) throw new Error(`${jmeno}: chybí kost z ${nohy}`);
  let pred = null, draha = 0;
  for (let i = 0; i <= K; i++) {
    hraj(p, "Walk", (i / K) * d * 0.9999);
    o.updateMatrixWorld(true);
    const ted = kosti.map((k) => bod.setFromMatrixPosition(k.matrixWorld).toArray());
    if (pred) { const n = ted.reduce((a, t, j) => (t[1] + pred[j][1] < ted[a][1] + pred[a][1] ? j : a), 0); draha += Math.max(0, pred[n][2] - ted[n][2]); }
    pred = ted;
  }
  p.rychlost = draha / d;
}

// Nastaví pózu přímo na čas `t`; `z2`/`v2` přimíchá druhou animaci.
function hraj(p, klip, t, { klip2, t2 = t, v2 = 0 } = {}) {
  for (const a of Object.values(p.akce)) a.setEffectiveWeight(0);
  const nastav = (n, c, v) => { const a = p.akce[n]; a.time = ((c % a.getClip().duration) + a.getClip().duration) % a.getClip().duration; a.setEffectiveWeight(v); };
  if (klip2 && v2 > 0) nastav(klip2, t2, v2);
  nastav(klip, t, 1 - v2);
  p.mixer.update(0);
}
function tvar(p, hodnoty) {
  for (const m of p.tvare) for (const [n, v] of Object.entries(hodnoty)) if (n in m.morphTargetDictionary) m.morphTargetInfluences[m.morphTargetDictionary[n]] = v;
}
const mrk = (t, s) => { const x = (t + s * 1.37) % 2.9; return x < 0.2 ? Math.sin((x / 0.2) * Math.PI) : 0; };
const stuj = (p, x, z, otoc) => { p.o.position.set(x, Math.max(0, teren(x, z)), z); p.o.rotation.y = otoc; };
function jdi(p, z0, t, bok) { // chůze po cestě směrem ke kameře, rychlost přesně podle kroků
  const z = z0 + p.rychlost * t, s = (osaCesty(z + 0.1) - osaCesty(z - 0.1)) / 0.2;
  stuj(p, osaCesty(z) + bok, z, Math.atan(s));
  p.o.position.y = 0;
  hraj(p, "Walk", t);
}

// ------------------------------------------------------------------ záběry: [délka, funkce(t, u)]; u = 0..1
const oko = (px, py, pz, cx, cy, cz, fov = 45) => { kamera.fov = fov; kamera.position.set(px, py, pz); kamera.lookAt(cx, cy, cz); kamera.updateProjectionMatrix(); };
const zabery = [
  [4.2, (t, u) => { // 1 celek: nízké slunce, mlha, řeka
    const { jarpos: j, marmodl: m, arnymod: a } = P;
    jdi(j, -6.6, t + 0.2, -0.45); jdi(m, -6.9, t, 0.5); jdi(a, -4.7, t, 0.05);
    for (const p of [j, m, a]) tvar(p, { Usmev: 0.7 });
    oko(mix(2.5, 2.1, u), mix(1.75, 1.45, u), mix(5.4, 4.2, u), mix(0.35, 0.1, u), mix(1.75, 1.6, u), -8, 50);
  }],
  [2.8, (t, u) => { // 2 dlažba: kamera u země, kameny chytají světlo
    const { jarpos: j, marmodl: m, arnymod: a } = P;
    jdi(a, -2.5, t, -0.1); jdi(j, -6.2, t, -0.5); jdi(m, -6.5, t + 0.4, 0.45);
    for (const p of [j, m, a]) tvar(p, { Usmev: 0.7 });
    oko(mix(0.75, 0.55, u), mix(0.3, 0.36, u), mix(1.7, 2.1, u), mix(-0.25, -0.1, u), 0.3, -3.2, 46);
  }],
  [3.4, (t, u) => { // 3 řeka: odraz, vlnky a kaustika na dně
    const { jarpos: j, marmodl: m, arnymod: a } = P;
    stuj(j, 1.75, -2.75, 1.15); hraj(j, "Idle", t);
    stuj(m, 1.7, -1.75, 1.45); hraj(m, "Idle", t + 0.7);
    stuj(a, 1.8, -0.95, 1.2); hraj(a, "Sed", t);
    for (const p of [j, m, a]) tvar(p, { Usmev: 0.6 });
    oko(mix(6.3, 6.0, u), mix(1.75, 1.35, u), mix(1.9, 1.2, u), 2.5, mix(0.05, 0.3, u), mix(-1.55, -1.5, u), 51);
  }],
  [3.0, (t, u) => { // 4 hrdina: teplý obrys proti slunci, prosvícené listí
    const { jarpos: j, marmodl: m, arnymod: a } = P;
    stuj(j, -0.5, -3.2, 0.3); hraj(j, "Idle", t, { klip2: "Wave", t2: Math.max(0, t - 0.9), v2: hladce(0.9, 1.3, t) });
    stuj(m, 3, 9, 0); stuj(a, 2, 9, 0); // mimo záběr
    tvar(j, { Usmev: hladce(0.5, 1.0, t) });
    oko(mix(0.3, 0.15, u), mix(1.25, 1.33, u), mix(-0.1, -0.45, u), mix(-0.78, -0.72, u), mix(1.62, 1.68, u), -3.3, 45);
  }],
  [3.6, (t, u) => { // 5 lampy a závěr: záře, skok Arnymoda, pohled do dálky
    const { jarpos: j, marmodl: m, arnymod: a } = P;
    stuj(j, -0.55, -2.6, 0.12); hraj(j, "Wave", t);
    stuj(m, 0.5, -2.75, 0.0); hraj(m, "Wave", t + 0.9);
    stuj(a, 0.05, -1.35, 0.0); hraj(a, "Jump", t + 0.1);
    for (const p of [j, m, a]) tvar(p, { Usmev: 1 });
    const k = hladce(0, 1, u);
    oko(mix(0.35, 0.75, k), mix(1.35, 2.7, k), mix(3.6, 5.4, k), mix(-0.15, 0.55, k), mix(1.45, 1.5, k), -5, 46);
  }],
];
const DELKA = zabery.reduce((s, z) => s + z[0], 0);

function kresli(t) {
  t = Math.min(Math.max(t, 0), DELKA - 1e-4);
  S.U.uT.value = t;
  let zac = 0, i = 0;
  while (t >= zac + zabery[i][0]) zac += zabery[i++][0];
  Object.values(P).forEach((p, k) => tvar(p, { Usmev: 0, Mrk: mrk(t, k) }));
  zabery[i][1](t - zac, (t - zac) / zabery[i][0]);
  obraz.kresli(scena, kamera, reka);
}

window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["studio3d"] = (async () => {
  await postava("jarpos", ["footL", "footR"]);
  await postava("marmodl", ["footL", "footR"]);
  await postava("arnymod", ["tlapka_PL", "tlapka_PR", "tlapka_ZL", "tlapka_ZR"]);
  console.info("rychlost chůze m/s:", Object.entries(P).map(([n, p]) => `${n} ${p.rychlost.toFixed(2)}`).join(", "));
  kresli(0);
  renderer.getContext().readPixels(0, 0, 1, 1, 6408, 5121, new Uint8Array(4)); // dokončit první (nejpomalejší) snímek ještě při přípravě
})();
window.addEventListener("hf-seek", (e) => {
  e.detail.waitUntil?.(window.__hf.buildReady["studio3d"].then(() => kresli(e.detail.time)));
});
