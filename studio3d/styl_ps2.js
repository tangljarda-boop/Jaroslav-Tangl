// PS2 styl: znovupoužitelný vzhled pro záběry s low-poly postavami.
//
//  1 měkké stabilní stíny      -> slunce()                7 záře jen u lamp a slunce  -> Obraz (bloom)
//  2 ambient occlusion         -> Obraz (AO) + trava()    8 kaustika na dně řeky      -> materialZeme()
//  3 šum země ve 3 velikostech -> materialZeme()          9 prosvítání listů a trávy  -> trava(), materialListi()
//  4 zrcadlení řeky            -> Reka                   10 teplý obrys hrdinů        -> obrysPostavy()
//  5 mapa drsnosti             -> všechny materiály      11 mlha v dálce barvy oblohy -> Obraz (mlha)
//  6 normálová mapa            -> dlažba a kámen         12 ACES filmové tónování     -> Obraz (finále)
//
// Všechno se počítá jen z času U.uT, takže každý snímek vyjde pokaždé stejně.
import * as THREE from "three";

export const VODA = -0.3; // výška hladiny
export const osaCesty = (z) => 0.55 * Math.sin(z * 0.17);
const OSA_GLSL = "float osaCesty(float z){ return 0.55 * sin(z * 0.17); }";

// ------------------------------------------------------------------ stálá "náhoda"
export function hash(x, y = 0, s = 0) {
  let h = (Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul(s | 0, 1274126177)) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
export const hladce = (a, b, t) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };
const mix = (a, b, t) => a + (b - a) * t;

// dlaždicový hodnotový šum: u, v v <0,1>, `f` buněk na dlaždici
function sum(u, v, f, s) {
  const x = u * f, y = v * f, i = Math.floor(x), j = Math.floor(y);
  const a = hladce(0, 1, x - i), b = hladce(0, 1, y - j), m = (n) => ((n % f) + f) % f;
  return mix(mix(hash(m(i), m(j), s), hash(m(i + 1), m(j), s), a), mix(hash(m(i), m(j + 1), s), hash(m(i + 1), m(j + 1), s), a), b);
}
export function fbm(u, v, f, s, okt = 4) {
  let h = 0, a = 0.5, c = 0;
  for (let o = 0; o < okt; o++) { h += a * sum(u, v, f << o, s + o); c += a; a *= 0.5; }
  return h / c;
}
// dlaždicový Voronoi: vzdálenost k nejbližší a druhé buňce, střed a číslo buňky
function bunky(u, v, f, s, trh = 0.8) {
  const x = u * f, y = v * f, i = Math.floor(x), j = Math.floor(y), m = (n) => ((n % f) + f) % f;
  let d1 = 9, d2 = 9, cx = 0, cy = 0, id = 0;
  for (let q = -1; q <= 1; q++) for (let p = -1; p <= 1; p++) {
    const a = m(i + p), b = m(j + q);
    const px = i + p + 0.5 + (hash(a, b, s) - 0.5) * trh, py = j + q + 0.5 + (hash(a, b, s + 1) - 0.5) * trh;
    const d = Math.hypot(px - x, py - y);
    if (d < d1) { d2 = d1; d1 = d; cx = x - px; cy = y - py; id = hash(a, b, s + 2); } else if (d < d2) d2 = d;
  }
  return { d1, d2, cx, cy, id };
}

// ------------------------------------------------------------------ textury v rozlišení PS2 (256 px)
const N = 256;
function textura(fce, srgb = false) {
  const d = new Uint8Array(N * N * 4);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const c = fce((x + 0.5) / N, (y + 0.5) / N, x, y);
    for (let k = 0; k < 4; k++) d[(y * N + x) * 4 + k] = Math.min(255, Math.max(0, Math.round(c[k] * 255)));
  }
  const t = new THREE.DataTexture(d, N, N, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.anisotropy = 4;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.needsUpdate = true;
  return t;
}

function dlazba() {
  const vys = new Float32Array(N * N), info = [];
  const paleta = [[0.56, 0.52, 0.46], [0.47, 0.49, 0.52], [0.63, 0.55, 0.45], [0.52, 0.47, 0.43]];
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const u = (x + 0.5) / N, v = (y + 0.5) / N;
    const wu = u + (sum(u, v, 16, 90) - 0.5) * 0.02, wv = v + (sum(u, v, 16, 91) - 0.5) * 0.02;
    const b = bunky(wu, wv, 5, 40, 0.72), spara = hladce(0.03, 0.15, b.d2 - b.d1);
    // prasklina: klikatá čára přes některé kameny
    const uhel = b.id * 37, rovina = b.cx * Math.cos(uhel) + b.cy * Math.sin(uhel) + (sum(u, v, 24, 95) - 0.5) * 0.24;
    const prasklina = b.id < 0.42 ? (1 - hladce(0.008, 0.04, Math.abs(rovina))) * spara : 0;
    const s = fbm(u, v, 12, 60, 3);
    vys[y * N + x] = spara * (0.72 + 0.2 * ((b.id * 7) % 1)) + (s - 0.5) * 0.16 * spara - prasklina * 0.34;
    info.push({ spara, prasklina, s, id: b.id, stred: 1 - hladce(0.1, 0.5, b.d1) });
  }
  const H = (x, y) => vys[((y + N) % N) * N + ((x + N) % N)];
  const A = textura((u, v, x, y) => { // RGB = barva, A = výška
    const i = info[y * N + x], p = paleta[Math.floor(i.id * 3.999)], j = 0.8 + 0.4 * ((i.id * 13) % 1) + (i.s - 0.5) * 0.35;
    const mech = hladce(0.5, 0.68, fbm(u, v, 6, 70)) * (1 - i.spara), sp = [mix(0.25, 0.25, mech), mix(0.2, 0.3, mech), mix(0.15, 0.13, mech)];
    return [0, 1, 2].map((k) => mix(sp[k], p[k] * j, i.spara) * (1 - 0.6 * i.prasklina)).concat(H(x, y));
  }, true);
  const B = textura((u, v, x, y) => { // RG = normála, B = drsnost, A = zastínění spár
    const i = info[y * N + x], dx = (H(x + 1, y) - H(x - 1, y)) * 1.5, dy = (H(x, y + 1) - H(x, y - 1)) * 1.5;
    const drs = mix(0.97, mix(0.52, 0.27, i.stred) + (i.s - 0.5) * 0.3, i.spara);
    return [0.5 + dx * 0.5, 0.5 + dy * 0.5, mix(drs, 0.95, i.prasklina), mix(0.4, 1, i.spara) * (1 - 0.35 * i.prasklina)];
  });
  return { A, B };
}

function texturaListi() {
  const c = document.createElement("canvas"); c.width = c.height = 128;
  const g = c.getContext("2d");
  for (let i = 0; i < 26; i++) {
    const a = hash(i, 1, 5) * 6.283, r = 8 + hash(i, 2, 5) * 42, s = 13 + hash(i, 3, 5) * 9, j = 105 + hash(i, 4, 5) * 75;
    g.save();
    g.translate(64 + Math.cos(a) * r, 64 + Math.sin(a) * r);
    g.rotate(a + (hash(i, 5, 5) - 0.5) * 1.6);
    g.fillStyle = `rgb(${j * 0.62 | 0},${j | 0},${j * 0.3 | 0})`;
    g.beginPath(); g.moveTo(-s, 0); g.quadraticCurveTo(0, -s * 0.75, s, 0); g.quadraticCurveTo(0, s * 0.75, -s, 0); g.fill();
    g.strokeStyle = `rgb(${j * 0.9 | 0},${Math.min(255, j * 1.25) | 0},${j * 0.5 | 0})`; g.lineWidth = 1.5;
    g.beginPath(); g.moveTo(-s, 0); g.lineTo(s, 0); g.stroke();
    g.restore();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// ------------------------------------------------------------------ společné hodnoty pro všechny shadery
const _dl = dlazba();
export const U = {
  uT: { value: 0 },
  uSum: { value: textura((u, v) => [fbm(u, v, 4, 1), fbm(u, v, 8, 11), fbm(u, v, 48, 21, 2), fbm(u, v, 5, 31)]) },
  uDlazA: { value: _dl.A },
  uDlazB: { value: _dl.B },
  uKaust: { value: textura((u, v) => {
    const b = bunky(u + (sum(u, v, 8, 3) - 0.5) * 0.09, v + (sum(u, v, 8, 4) - 0.5) * 0.09, 6, 7, 0.95);
    const c = Math.pow(1 - hladce(0, 0.42, b.d2 - b.d1), 2);
    return [c, c, c, 1];
  }) },
  uStinRostlin: { value: null }, // upečené ztmavení země u pat rostlin a staveb (viz upecStiny)
  uOblast: { value: new THREE.Vector4(-22, -46, 44, 60) }, // x0, z0, šířka, délka upečené mapy
  uSlunce: { value: new THREE.Vector3(-0.29, 0.285, -0.91).normalize() }, // směr KE slunci, nízko nad obzorem
  uSlunceBarva: { value: new THREE.Vector3(1.0, 0.66, 0.38).multiplyScalar(4.4) },
  uObrys: { value: 3.2 },
};

const OBLOHA_GLSL = /* glsl */ `
vec3 obloha(vec3 d, float detail) {
  float y = max(d.y, 0.0), c = max(dot(normalize(vec3(d.x, max(d.y, 0.0), d.z)), uSlunce), 0.0);
  float strana = pow(dot(normalize(d.xz + 1e-4), normalize(uSlunce.xz)) * 0.5 + 0.5, 1.6);
  vec3 obzor = mix(vec3(0.50, 0.43, 0.56), vec3(1.12, 0.58, 0.30), strana);
  vec3 k = mix(obzor, vec3(0.10, 0.22, 0.46), smoothstep(0.0, 0.75, pow(y, 0.72)));
  k += vec3(1.25, 0.66, 0.28) * (pow(c, 7.0) * 0.26 + pow(c, 70.0) * 0.7);
  if (detail > 0.5 && d.y > 0.0) {
    vec2 m = d.xz / (d.y + 0.16) * 0.075 + vec2(uT * 0.0012, 0.0);
    float o = smoothstep(0.5, 0.74, texture2D(uSum, m).r * 0.7 + texture2D(uSum, m * 2.7).g * 0.3) * smoothstep(0.02, 0.2, d.y);
    k = mix(k, mix(vec3(0.50, 0.42, 0.52), vec3(1.45, 0.86, 0.52), strana), o * 0.75);
    k += vec3(15.0, 9.5, 5.0) * smoothstep(0.99955, 0.99975, c) * (1.0 - o * 0.6);
  }
  return k;
}`;

const SPOLECNE = /* glsl */ `
uniform float uT; uniform float uObrys;
uniform sampler2D uSum, uDlazA, uDlazB, uKaust, uStinRostlin;
uniform vec3 uSlunce, uSlunceBarva; uniform vec4 uOblast;
varying vec3 vSvet;
#define VODA ${VODA.toFixed(3)}
`;
const STIN = /* glsl */ `
float stinSlunce(float odstup) {
  #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
    DirectionalLightShadow s = directionalLightShadows[0];
    return receiveShadow ? getShadow(directionalShadowMap[0], s.shadowMapSize, s.shadowIntensity, s.shadowBias, s.shadowRadius, vDirectionalShadowCoord[0] - vec4(0.0, 0.0, odstup / 70.0, 0.0)) : 1.0;
  #else
    return 1.0;
  #endif
}
float stinSlunce() { return stinSlunce(0.0); }
vec3 vPohledu(vec3 n) { return (viewMatrix * vec4(n, 0.0)).xyz; }
void main() {`;

// Vloží vlastní kousky do běžného materiálu three.js (stíny, světla i odlesky zůstávají jeho).
function zaplata(mat, klic, { vHlava = "", vTvar = "", fHlava = "", fBarva = "", fDrsnost = "", fNormala = "", fSvetlo = "", fKonec = "" }) {
  mat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, U);
    s.vertexShader = (`uniform float uT; uniform sampler2D uSum; varying vec3 vSvet;\n${vHlava}\n` + s.vertexShader)
      .replace("#include <begin_vertex>", `#include <begin_vertex>\n${vTvar}`)
      .replace("#include <project_vertex>", `#include <project_vertex>
        vec4 svetPoz = vec4(transformed, 1.0);
        #ifdef USE_INSTANCING
          svetPoz = instanceMatrix * svetPoz;
        #endif
        vSvet = (modelMatrix * svetPoz).xyz;`);
    s.fragmentShader = (SPOLECNE + fHlava + "\n" + s.fragmentShader)
      .replace("void main() {", STIN)
      .replace("#include <color_fragment>", `#include <color_fragment>\n${fBarva}`)
      .replace("#include <roughnessmap_fragment>", `#include <roughnessmap_fragment>\n${fDrsnost}`)
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>\n${fNormala}`)
      .replace("#include <lights_fragment_end>", `#include <lights_fragment_end>\n${fSvetlo}`)
      .replace("#include <opaque_fragment>", `#include <opaque_fragment>\n${fKonec}`);
  };
  mat.customProgramCacheKey = () => klic;
  return mat;
}

// ------------------------------------------------------------------ materiály
// Země: tráva, hlína, dlážděná cesta a dno řeky v jednom. Hrbolky dělá jen normálová mapa, ne geometrie.
export function materialZeme() {
  return zaplata(new THREE.MeshStandardMaterial({ roughness: 1 }), "zeme", {
    fHlava: OSA_GLSL,
    fBarva: /* glsl */ `
      vec2 p = vSvet.xz;
      vec4 s1 = texture2D(uSum, p * 0.045), s2 = texture2D(uSum, p * 0.23), s3 = texture2D(uSum, p * 0.9); // plochy, hrboly, zrna
      float kraj = abs(p.x - osaCesty(p.y)) - 1.12 + (s2.g - 0.5) * 1.15 + (s3.b - 0.5) * 0.4;
      vec4 dA = texture2D(uDlazA, p / 2.0), dB = texture2D(uDlazB, p / 2.0);
      float cesta = smoothstep(0.1, -0.06, kraj - (dA.a - 0.5) * 0.25);
      float dno = smoothstep(VODA + 0.16, VODA - 0.06, vSvet.y + (s2.r - 0.5) * 0.1);
      vec3 zem = mix(vec3(0.060, 0.105, 0.022), vec3(0.19, 0.165, 0.05), smoothstep(0.38, 0.66, s1.r));
      vec3 hlina = vec3(0.17, 0.11, 0.06);
      zem = mix(zem, hlina, max(smoothstep(0.55, 0.05, kraj), smoothstep(0.55, 0.7, s2.a) * 0.55));
      zem *= (0.62 + 0.76 * s2.g) * (0.66 + 0.68 * s3.b);
      vec3 pisek = mix(vec3(0.34, 0.27, 0.17), vec3(0.15, 0.14, 0.11), smoothstep(0.35, 0.65, s2.r)) * (0.5 + s3.b);
      float louze = smoothstep(0.53, 0.60, s1.a + (0.5 - dA.a) * 0.06) * cesta;
      float mokro = max(louze, smoothstep(VODA + 0.34, VODA + 0.08, vSvet.y));
      vec3 b = mix(mix(zem, dA.rgb * (0.78 + 0.44 * s2.g), cesta), pisek, dno) * mix(1.0, 0.5, mokro * (1.0 - dno));
      float pata = texture2D(uStinRostlin, (p - uOblast.xy) / uOblast.zw).r;
      diffuseColor.rgb = b * mix(0.35, 1.0, pata);`,
    fDrsnost: /* glsl */ `
      float ohlazeno = smoothstep(0.40, 0.58, s1.g); // vyšlapaná místa se lesknou, zbytek je matný
      float dDlazby = mix(0.84, dB.b, max(ohlazeno, 0.35) * step(0.02, cesta));
      roughnessFactor = mix(0.97 - 0.12 * s3.b, dDlazby, cesta);
      roughnessFactor = mix(roughnessFactor, mix(0.34, 0.1, louze), mokro * mix(1.0, smoothstep(0.1, 0.7, dA.a) * 0.35 + 0.65, cesta));`,
    fNormala: /* glsl */ `
      vec2 e = vec2(0.012, 0.0);
      vec2 hrb = vec2(texture2D(uSum, p * 0.23 + e.xy).g - s2.g, texture2D(uSum, p * 0.23 + e.yx).g - s2.g) * 3.2
               + vec2(texture2D(uSum, p * 0.9 + e.xy).b - s3.b, texture2D(uSum, p * 0.9 + e.yx).b - s3.b) * 0.9;
      vec2 spad = mix(hrb, (dB.rg - 0.5) * 2.0 * 0.95 + hrb * 0.3, cesta) * mix(1.0, 0.12, louze) * mix(1.0, 0.4, mokro * (1.0 - cesta));
      normal = normalize(normal - vPohledu(vec3(spad.x, 0.0, spad.y)));`,
    fSvetlo: /* glsl */ `
      float stin = stinSlunce();
      reflectedLight.indirectDiffuse *= mix(1.0, dB.a, cesta) * mix(0.45, 1.0, pata);
      reflectedLight.indirectSpecular *= mix(1.0, dB.a * dB.a, cesta * (1.0 - louze)) * mix(0.5, 1.0, pata);
      float hl = VODA - vSvet.y;
      reflectedLight.directSpecular *= smoothstep(0.02, -0.10, hl) * mix(1.0, 0.45, mokro * (1.0 - cesta));
      if (hl > 0.0) { // kaustika: dvě světelné sítě přes sebe, s hloubkou slábnou
        vec2 q = p + uSlunce.xz / uSlunce.y * hl * 0.25;
        float k = min(texture2D(uKaust, q * 0.80 + vec2(uT * 0.060, uT * 0.037)).r, texture2D(uKaust, q * 0.63 + vec2(0.37 - uT * 0.050, uT * 0.045)).r);
        reflectedLight.directDiffuse += diffuseColor.rgb * uSlunceBarva * smoothstep(0.04, 0.60, k) * 2.3 * exp(-hl * 1.7) * smoothstep(0.0, 0.07, hl) * mix(0.4, 1.0, stin);
      }`,
  });
}

// Kámen (zídka, most, balvany, věž): stejná dlažbová mapa promítnutá podle směru plochy.
export function materialKamen(barva = "#b9ab98", meritko = 0.5, zdivo = true) {
  return zaplata(new THREE.MeshStandardMaterial({ color: barva, roughness: 0.9, flatShading: true }), `kamen${meritko}${zdivo}`, {
    fBarva: /* glsl */ `
      vec3 nSvet = normalize(cross(dFdx(vSvet), dFdy(vSvet))), an = abs(nSvet);
      int osa = an.y > max(an.x, an.z) ? 1 : (an.x > an.z ? 0 : 2);
      vec2 uvK = (osa == 1 ? vSvet.xz : (osa == 0 ? vSvet.zy : vSvet.xy)) * ${meritko.toFixed(3)};
      vec4 kA = texture2D(uDlazA, uvK), kB = texture2D(uDlazB, uvK), sK = texture2D(uSum, uvK * 0.6);
      ${zdivo ? "" : "vec4 zr = texture2D(uSum, uvK * 2.2); kA = vec4(vec3(0.40, 0.385, 0.36) * (0.45 + 0.9 * zr.g) * (0.6 + 0.8 * zr.b), 1.0); kB = vec4(0.5 + (zr.g - sK.g) * 0.5, 0.5 + (zr.r - 0.5) * 0.5, 0.45 + 0.9 * zr.r, 1.0);"}
      float mokroK = smoothstep(VODA + 0.22, VODA + 0.04, vSvet.y);
      diffuseColor.rgb *= kA.rgb * 1.5 * (0.7 + 0.6 * sK.g);
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.085, 0.12, 0.03), smoothstep(0.52, 0.66, sK.r) * (osa == 1 ? 0.8 : 0.35)) * mix(1.0, 0.45, mokroK);`,
    fDrsnost: `roughnessFactor = mix(mix(0.9, kB.b, 0.55), 0.16, mokroK);`,
    fNormala: /* glsl */ `
      vec2 nK = (kB.rg - 0.5) * 1.7;
      normal = normalize(normal - vPohledu(osa == 1 ? vec3(nK.x, 0.0, nK.y) : (osa == 0 ? vec3(0.0, nK.y, nK.x) : vec3(nK.x, nK.y, 0.0))));`,
    fSvetlo: `reflectedLight.indirectDiffuse *= kB.a; reflectedLight.indirectSpecular *= kB.a; reflectedLight.directSpecular *= smoothstep(VODA - 0.02, VODA + 0.04, vSvet.y);`,
  });
}

export function materialKura() {
  return zaplata(new THREE.MeshStandardMaterial({ color: "#6d4c35", flatShading: true }), "kura", {
    fBarva: `vec4 sR = texture2D(uSum, vec2((vSvet.x + vSvet.z) * 1.5, vSvet.y * 0.28)); diffuseColor.rgb *= 0.45 + 1.1 * sR.g;`,
    fDrsnost: `roughnessFactor = 0.98 - 0.25 * sR.r;`,
    fNormala: `normal = normalize(normal + vPohledu(vec3(sR.g - 0.5, 0.0, sR.r - 0.5)) * 0.9);`,
  });
}

export function materialKov(barva = "#3a3833") {
  return zaplata(new THREE.MeshStandardMaterial({ color: barva, metalness: 0.55, flatShading: true }), "kov", {
    fBarva: `vec4 sM = texture2D(uSum, vec2(vSvet.x + vSvet.z, vSvet.y) * 1.1);`,
    fDrsnost: `roughnessFactor = mix(0.85, 0.34, smoothstep(0.45, 0.62, sM.g));`, // lesklé jen ohmatané plochy
  });
}

// Listí: karty s texturou 128 px. Normály míří od středu koruny, listy proti slunci prosvítají.
export function materialListi() {
  const m = new THREE.MeshStandardMaterial({ map: texturaListi(), alphaTest: 0.42, side: THREE.DoubleSide });
  return zaplata(m, "listi", {
    vHlava: "attribute vec4 aStred; varying vec3 vKoule; varying float vKraj;",
    vTvar: /* glsl */ `
      { vec3 s = aStred.xyz; transformed.xy += 0.05 * vec2(sin(uT * 1.9 + s.x * 2.0 + instanceMatrix[3].y * 1.7), cos(uT * 1.5 + instanceMatrix[3].x * 2.3)); }
      vKoule = (instanceMatrix * vec4(transformed, 1.0)).xyz - aStred.xyz;
      vKraj = smoothstep(0.35, 1.0, length(vKoule) / aStred.w);`,
    fHlava: "varying vec3 vKoule; varying float vKraj;",
    fBarva: `diffuseColor.rgb *= mix(0.2, 0.72, vKraj) * (0.6 + 0.8 * texture2D(uSum, vSvet.xz * 0.3).r);`, // uvnitř koruny tma
    fDrsnost: `roughnessFactor = 0.62 + 0.3 * texture2D(uSum, vSvet.xy * 0.8).g;`,
    fNormala: `normal = normalize(vPohledu(normalize(vKoule + vec3(0.0, 0.25, 0.0))));`,
    fSvetlo: /* glsl */ `
      float proti = pow(max(dot(normalize(vSvet - cameraPosition), uSlunce), 0.0), 3.0);
      reflectedLight.directDiffuse += vec3(0.95, 0.88, 0.30) * diffuseColor.rgb * uSlunceBarva * (0.03 + 0.62 * proti) * mix(0.25, 1.0, vKraj) * mix(0.3, 1.0, stinSlunce());`,
  });
}

// Tráva: trsy stébel; dole hluboký stín (AO), nahoře prosvícené slunce.
export function trava(mista) {
  const poz = [], vys = [];
  for (let i = 0; i < 7; i++) {
    const a = hash(i, 1, 9) * 6.283, r = hash(i, 2, 9) * 0.11, v = 0.62 + hash(i, 3, 9) * 0.5, s = 0.013 + hash(i, 4, 9) * 0.008, oh = 0.1 + hash(i, 5, 9) * 0.2;
    const cx = Math.cos(a) * r, cz = Math.sin(a) * r, n = a * 1.7 + 1, nx = Math.cos(n) * s, nz = Math.sin(n) * s, ox = Math.cos(a) * oh, oz = Math.sin(a) * oh;
    const B = [[cx - nx, 0, cz - nz], [cx + nx, 0, cz + nz], [cx - nx * 0.8 + ox * 0.35, v * 0.55, cz - nz * 0.8 + oz * 0.35], [cx + nx * 0.8 + ox * 0.35, v * 0.55, cz + nz * 0.8 + oz * 0.35], [cx + ox, v, cz + oz]];
    for (const k of [0, 1, 2, 1, 3, 2, 2, 3, 4]) { poz.push(...B[k]); vys.push(B[k][1]); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(poz, 3));
  g.setAttribute("aVys", new THREE.Float32BufferAttribute(vys, 1));
  g.computeVertexNormals();
  const m = zaplata(new THREE.MeshStandardMaterial({ side: THREE.DoubleSide }), "trava", {
    vHlava: "attribute float aVys; varying float vVys;",
    vTvar: /* glsl */ `
      vVys = aVys;
      { vec3 k = instanceMatrix[3].xyz;
        float vitr = sin(uT * 1.7 + k.x * 0.9 + k.z * 0.6) * 0.5 + sin(uT * 3.1 + k.x * 2.3) * 0.2 + 0.35;
        transformed += (transpose(mat3(instanceMatrix)) * vec3(vitr, -abs(vitr) * 0.2, vitr * 0.35)) * 0.5 * aVys * aVys; }`,
    fHlava: "varying float vVys;",
    fBarva: /* glsl */ `
      float susina = smoothstep(0.40, 0.64, texture2D(uSum, vSvet.xz * 0.045).r + (texture2D(uSum, vSvet.xz * 0.23).g - 0.5) * 0.25);
      vec3 stonek = mix(vec3(0.10, 0.19, 0.035), vec3(0.30, 0.26, 0.085), susina);
      float hloub = mix(0.10, 1.0, smoothstep(0.0, 0.62, vVys)); // tma v hloubce trávy
      diffuseColor.rgb = stonek * hloub * mix(0.8, 1.35, vVys);`,
    fDrsnost: `roughnessFactor = mix(0.95, 0.6, vVys);`,
    fNormala: `normal = normalize(vPohledu(normalize(vec3(0.0, 1.0, 0.0) + 0.25 * (vSvet - cameraPosition) / max(length(vSvet - cameraPosition), 0.1) * -1.0)));`,
    fSvetlo: /* glsl */ `
      float proti = pow(max(dot(normalize(vSvet - cameraPosition), uSlunce), 0.0), 4.0);
      reflectedLight.directDiffuse += vec3(0.9, 1.0, 0.3) * stonek * uSlunceBarva * (0.08 + 1.15 * proti) * vVys * hloub * stinSlunce();
      reflectedLight.indirectDiffuse *= hloub;`,
  });
  const t = new THREE.InstancedMesh(g, m, mista.length), o = new THREE.Object3D();
  mista.forEach(([x, y, z, v], i) => {
    o.position.set(x, y, z); o.rotation.y = hash(i, 7, 9) * 6.283; o.scale.set(v * 1.25, v, v * 1.25); o.updateMatrix(); t.setMatrixAt(i, o.matrix);
  });
  t.receiveShadow = true;
  t.frustumCulled = false;
  t.layers.set(1); // v odrazu řeky se tráva nekreslí
  return t;
}

// Koruna/keř z listových karet. `chomace`: [x, y, z, poloměr, počet karet]
export function listi(chomace, material) {
  const pocet = chomace.reduce((s, c) => s + c[4], 0), g = new THREE.PlaneGeometry(1, 1), stred = new Float32Array(pocet * 4);
  const m = new THREE.InstancedMesh(g, material, pocet), o = new THREE.Object3D();
  let i = 0;
  for (const [x, y, z, r, n] of chomace) for (let k = 0; k < n; k++, i++) {
    const a = hash(i, 1, 3) * 6.283, b = Math.acos(2 * hash(i, 2, 3) - 1), q = r * (0.5 + 0.5 * Math.sqrt(hash(i, 3, 3)));
    o.position.set(x + q * Math.sin(b) * Math.cos(a), y + q * Math.cos(b) * 0.78, z + q * Math.sin(b) * Math.sin(a));
    o.rotation.set(hash(i, 4, 3) * 6.283, hash(i, 5, 3) * 6.283, hash(i, 6, 3) * 6.283);
    o.scale.setScalar(r * (0.62 + hash(i, 7, 3) * 0.3));
    o.updateMatrix(); m.setMatrixAt(i, o.matrix); stred.set([x, y, z, r * 1.25], i * 4);
  }
  g.setAttribute("aStred", new THREE.InstancedBufferAttribute(stred, 4));
  m.castShadow = m.receiveShadow = true;
  m.frustumCulled = false;
  return m;
}

// Postavy zůstávají, jak jsou (tvar i barvy). Přidá se jen teplý obrys ze strany slunce a jemná drsnost.
export function obrysPostavy(o) {
  const hotove = new Map();
  o.traverse((m) => {
    if (!m.isMesh) return;
    m.castShadow = m.receiveShadow = true;
    m.frustumCulled = false;
    const uprav = (x) => {
      if (hotove.has(x)) return hotove.get(x);
      const k = x.clone(), leskle = /cerna|stribro|oko|duhovka/.test(x.name);
      k.roughness = leskle ? 0.28 : 0.92;
      if (/stribro/.test(x.name)) k.metalness = 0.7;
      zaplata(k, `postava${leskle}`, {
        fDrsnost: leskle ? "" : `roughnessFactor -= 0.22 * smoothstep(0.5, 0.7, texture2D(uSum, vec2(vSvet.x + vSvet.z, vSvet.y) * 0.9).g);`,
        fSvetlo: /* glsl */ `
          { float f = pow(1.0 - clamp(dot(normal, normalize(vViewPosition)), 0.0, 1.0), 3.4) * smoothstep(0.9, 0.6, abs(dot(normal, vPohledu(vec3(0.0, 1.0, 0.0)))));
            float strana = smoothstep(-0.25, 0.8, dot(normal, normalize(vPohledu(uSlunce))));
            totalEmissiveRadiance += vec3(1.0, 0.60, 0.27) * uObrys * 0.6 * f * (0.05 + strana) * mix(0.15, 1.0, stinSlunce(0.9)); }`,
        fKonec: `gl_FragColor.a = 0.25 + 0.5 * stinSlunce(0.9);`, // maska postavy pro tenkou hranu
      });
      hotove.set(x, k);
      return k;
    };
    m.material = Array.isArray(m.material) ? m.material.map(uprav) : uprav(m.material);
  });
}

// ------------------------------------------------------------------ světlo a obloha
// Mapa stínů má pevné místo ve světě (nejede s kamerou), takže se stíny při pohybu kamery nechvějí.
export function slunce(scena, stred = new THREE.Vector3(0.5, 0, -5)) {
  const s = new THREE.DirectionalLight(new THREE.Color(1.0, 0.66, 0.38), 4.4);
  s.target.position.copy(stred);
  s.position.copy(stred).addScaledVector(U.uSlunce.value, 40);
  s.castShadow = true;
  s.shadow.mapSize.set(2048, 1024);
  Object.assign(s.shadow.camera, { left: -15, right: 15, top: 8, bottom: -5.5, near: 5, far: 75 });
  s.shadow.radius = 7;
  s.shadow.blurSamples = 14;
  s.shadow.bias = -0.0006;
  s.shadow.normalBias = 0.03;
  scena.add(s, s.target);
  scena.add(new THREE.HemisphereLight(new THREE.Color(0.62, 0.66, 0.95), new THREE.Color(0.42, 0.34, 0.20), 0.9));
  const vypln = new THREE.DirectionalLight(new THREE.Color(1.0, 0.84, 0.72), 0.85); // měkké odražené světlo na tváře
  vypln.position.set(2.5, 3, 8);
  scena.add(vypln);
  return s;
}

export function obloha(renderer, scena) {
  const mat = (detail) => new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, uniforms: U,
    vertexShader: "varying vec3 vSvet; void main(){ vSvet = (modelMatrix * vec4(position, 1.0)).xyz; gl_Position = projectionMatrix * viewMatrix * vec4(vSvet, 1.0); }",
    fragmentShader: `${SPOLECNE}${OBLOHA_GLSL} void main(){ gl_FragColor = vec4(obloha(normalize(vSvet - cameraPosition), ${detail.toFixed(1)}), 1.0); }`,
  });
  const koule = new THREE.SphereGeometry(95, 32, 20), k = new THREE.Mesh(koule, mat(1));
  k.renderOrder = -10;
  k.frustumCulled = false;
  scena.add(k);
  const pro = new THREE.Scene();
  pro.add(new THREE.Mesh(koule, mat(0)));
  const pmrem = new THREE.PMREMGenerator(renderer);
  scena.environment = pmrem.fromScene(pro, 0, 0.1, 200).texture;
  scena.environmentIntensity = 0.55;
  return k;
}

// Ztmavení země kolem pat rostlin, kamenů a staveb. `body`: [x, z, poloměr, síla]
export function upecStiny(body) {
  const W = 512, H = 700, d = new Uint8Array(W * H * 4).fill(255), o = U.uOblast.value, f = new Float32Array(W * H).fill(1);
  for (const [x, z, r, s] of body) {
    const cx = (x - o.x) / o.z * W, cz = (z - o.y) / o.w * H, px = r / o.z * W, pz = r / o.w * H;
    for (let j = Math.max(0, Math.floor(cz - pz)); j <= Math.min(H - 1, cz + pz); j++) for (let i = Math.max(0, Math.floor(cx - px)); i <= Math.min(W - 1, cx + px); i++) {
      const q = Math.hypot((i - cx) / px, (j - cz) / pz);
      if (q < 1) f[j * W + i] *= 1 - s * (1 - q) * (1 - q);
    }
  }
  for (let i = 0; i < W * H; i++) d[i * 4] = f[i] * 255;
  const t = new THREE.DataTexture(d, W, H, THREE.RGBAFormat);
  t.magFilter = t.minFilter = THREE.LinearFilter;
  t.needsUpdate = true;
  U.uStinRostlin.value = t;
}

// ------------------------------------------------------------------ řeka
export class Reka {
  constructor(osa, sirka, delka, teren) { // osa(z) = střed řeky
    const nx = 44, nz = 320, g = new THREE.PlaneGeometry(1, 1, nx, nz), p = g.attributes.position, hl = new Float32Array(p.count);
    for (let i = 0; i < p.count; i++) {
      const z = mix(delka[0], delka[1], p.getY(i) + 0.5), x = osa(z) + p.getX(i) * sirka;
      p.setXYZ(i, x, VODA, z);
      hl[i] = VODA - teren(x, z);
    }
    g.setAttribute("aHl", new THREE.BufferAttribute(hl, 1));
    this.cil = null;
    this.kamera = new THREE.PerspectiveCamera();
    this.uOdraz = { value: null };
    this.uOdrazM = { value: new THREE.Matrix4() };
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({
      side: THREE.DoubleSide, transparent: true, depthWrite: true,
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.SrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
      uniforms: { ...U, uOdraz: this.uOdraz, uOdrazM: this.uOdrazM },
      vertexShader: /* glsl */ `
        attribute float aHl; uniform mat4 uOdrazM; varying vec3 vSvet; varying vec4 vOdraz; varying float vHl;
        void main() { vSvet = position; vHl = aHl; vOdraz = uOdrazM * vec4(position, 1.0); gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.0); }`,
      fragmentShader: /* glsl */ `${SPOLECNE}
        uniform sampler2D uOdraz; varying vec4 vOdraz; varying float vHl;
        void main() {
          vec2 p = vSvet.xz; vec3 V = cameraPosition - vSvet; float vzd = length(V); V /= vzd;
          vec2 n = (texture2D(uSum, p * vec2(0.20, 0.12) + vec2(0.0, -uT * 0.035)).rg - 0.5) * 1.1
                 + (texture2D(uSum, p * vec2(0.52, 0.33) + vec2(uT * 0.012, -uT * 0.07)).ga - 0.5) * 0.8;
          vec3 N = normalize(vec3(n.x * 0.42, 1.0, n.y * 0.42));
          vec3 odraz = texture2D(uOdraz, clamp(vOdraz.xy / vOdraz.w + N.xz * vec2(0.16, 0.10) / (1.0 + vzd * 0.05), 0.002, 0.998)).rgb; // vlnky odraz ohýbají
          float F = clamp(0.03 + 0.97 * pow(1.0 - max(dot(N, V), 0.0), 4.2), 0.0, 0.9);
          float hl = max(vHl, 0.0), t = exp(-hl * 0.62 / max(V.y, 0.35));
          float pena = smoothstep(0.075, 0.0, hl + (texture2D(uSum, p * 0.9 + vec2(0.0, uT * 0.02)).b - 0.5) * 0.12 + 0.012 * sin(uT * 1.6 + p.y));
          float jiskra = pow(max(dot(reflect(-V, N), uSlunce), 0.0), 260.0);
          vec3 c = vec3(0.020, 0.075, 0.070) * (1.0 - t) * (1.0 - F) + odraz * F + uSlunceBarva * jiskra * 1.1;
          c = mix(c, vec3(0.52, 0.44, 0.38), pena * 0.55);
          gl_FragColor = vec4(c, t * (1.0 - F) * (1.0 - pena * 0.55));
        }`,
    }));
    this.mesh.frustumCulled = false;
  }

  // Vykreslí scénu převrácenou kamerou pod hladinou, v polovičním rozlišení obrazu.
  odraz(renderer, scena, kamera, w, h) {
    this.cil ??= new THREE.WebGLRenderTarget(w >> 1, h >> 1, { type: THREE.HalfFloatType });
    const k = this.kamera, poz = new THREE.Vector3().setFromMatrixPosition(kamera.matrixWorld), smer = new THREE.Vector3(0, 0, -1).transformDirection(kamera.matrixWorld);
    const up = new THREE.Vector3(0, 1, 0).transformDirection(kamera.matrixWorld);
    k.position.set(poz.x, 2 * VODA - poz.y, poz.z);
    k.up.set(up.x, -up.y, up.z);
    k.lookAt(poz.x + smer.x, 2 * VODA - (poz.y + smer.y), poz.z + smer.z);
    k.updateMatrixWorld();
    k.matrixWorldInverse.copy(k.matrixWorld).invert();
    k.projectionMatrix.copy(kamera.projectionMatrix);
    this.uOdrazM.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(k.projectionMatrix).multiply(k.matrixWorldInverse);
    // šikmá ořezová rovina: co je pod hladinou, se do odrazu nedostane (Lengyel)
    const r = new THREE.Plane(new THREE.Vector3(0, 1, 0), -VODA).applyMatrix4(k.matrixWorldInverse), P = k.projectionMatrix.elements;
    const c = new THREE.Vector4(r.normal.x, r.normal.y, r.normal.z, r.constant);
    const q = new THREE.Vector4((Math.sign(c.x) + P[8]) / P[0], (Math.sign(c.y) + P[9]) / P[5], -1, (1 + P[10]) / P[14]);
    c.multiplyScalar(2 / c.dot(q));
    P[2] = c.x; P[6] = c.y; P[10] = c.z + 1; P[14] = c.w;
    k.projectionMatrixInverse.copy(k.projectionMatrix).invert();
    this.mesh.visible = false;
    renderer.setRenderTarget(this.cil);
    renderer.clear();
    renderer.render(scena, k);
    this.mesh.visible = true;
    this.uOdraz.value = this.cil.texture;
  }
}

// ------------------------------------------------------------------ obraz: AO, mlha, záře, ACES, PS2 rozlišení
export class Obraz {
  constructor(renderer, sirka, vyska, { zmenseni = 2, expozice = 0.72 } = {}) {
    Object.assign(this, { renderer, sirka, vyska, w: Math.round(sirka / zmenseni), h: Math.round(vyska / zmenseni) });
    renderer.toneMapping = THREE.NoToneMapping;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.VSMShadowMap; // rozmazání přímo v mapě stínů = žádný šum vázaný na obrazovku
    renderer.shadowMap.autoUpdate = false;
    const cil = (d, o = {}) => new THREE.WebGLRenderTarget(Math.max(1, this.w / d | 0), Math.max(1, this.h / d | 0), { type: THREE.HalfFloatType, depthBuffer: false, ...o });
    this.hlavni = cil(1, { depthBuffer: true, depthTexture: new THREE.DepthTexture(this.w, this.h, THREE.UnsignedIntType) });
    this.ao = cil(2); this.slozeny = cil(1);
    this.b1 = cil(2); this.b2 = cil(4); this.b2x = cil(4); this.b3 = cil(8); this.b3x = cil(8);
    this.platno = new THREE.Mesh(new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)));
    this.platno.frustumCulled = false;
    this.ortho = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const P = (uniforms, hlava, telo) => new THREE.ShaderMaterial({
      depthTest: false, depthWrite: false, uniforms: { ...U, ...uniforms },
      vertexShader: "varying vec2 uv_; void main(){ uv_ = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }",
      fragmentShader: `${SPOLECNE} varying vec2 uv_;\n${hlava}\nvoid main(){ ${telo} }`,
    });
    const H = { value: this.hlavni.depthTexture }, iP = (this.iP = { value: new THREE.Matrix4() }), iV = (this.iV = { value: new THREE.Matrix4() }), kam = (this.kam = { value: new THREE.Vector3() });
    const prM = (this.prM = { value: new THREE.Matrix4() }), px = { value: new THREE.Vector2(1 / this.w, 1 / this.h) };
    const POLOHA = "uniform sampler2D uH; uniform mat4 uIP; uniform vec2 uPx; vec3 poloha(vec2 q){ vec4 v = uIP * vec4(vec3(q, texture2D(uH, q).r) * 2.0 - 1.0, 1.0); return v.xyz / v.w; }";

    this.mAO = P({ uH: H, uIP: iP, uPx: px, uPM: prM }, `${POLOHA} uniform mat4 uPM;`, /* glsl */ `
      vec3 c = poloha(uv_);
      if (-c.z > 40.0) { gl_FragColor = vec4(1.0, 99.0, 0.0, 1.0); return; }
      vec3 a = poloha(uv_ + vec2(uPx.x, 0.0)) - c, b = c - poloha(uv_ - vec2(uPx.x, 0.0)), d = poloha(uv_ + vec2(0.0, uPx.y)) - c, e = c - poloha(uv_ - vec2(0.0, uPx.y));
      vec3 n = normalize(cross(abs(a.z) < abs(b.z) ? a : b, abs(d.z) < abs(e.z) ? d : e));
      vec2 m = mod(floor(gl_FragCoord.xy), 4.0);
      float f = (m.x + m.y * 4.0 + 0.5) / 16.0 * 6.2832, s = 0.0, r = clamp(0.42 * uPM[1][1] / -c.z, 0.004, 0.16) * 0.5;
      for (int i = 0; i < 12; i++) {
        float k = (float(i) + 0.5) / 12.0, u = f + k * 15.7;
        vec3 v = poloha(uv_ + vec2(cos(u) * uPx.x / uPx.y, sin(u)) * r * k) - c;
        float l = dot(v, v);
        s += max(dot(v, n) - 0.02 - 0.004 * -c.z, 0.0) / (l + 0.02) * smoothstep(0.55, 0.1, l);
      }
      gl_FragColor = vec4(clamp(1.0 - s * 0.085, 0.0, 1.0), -c.z, 0.0, 1.0);`);

    // AO (rozmazané 4×4 s ohledem na hloubku) + objemová mlha; popředí do 11 m je úplně čisté
    this.mSloz = P({ uC: { value: this.hlavni.texture }, uA: { value: this.ao.texture }, uH: H, uIP: iP, uIV: iV, uPx: px, uKam: kam }, `${POLOHA}${OBLOHA_GLSL} uniform sampler2D uC, uA; uniform mat4 uIV; uniform vec3 uKam;`, /* glsl */ `
      vec4 cm = texture2D(uC, uv_);
      vec3 c = cm.rgb, v = poloha(uv_);
      float hl = texture2D(uH, uv_).r, a = 0.0, w = 0.0;
      for (int y = 0; y < 4; y++) for (int x = 0; x < 4; x++) {
        vec4 s = texture2D(uA, uv_ + (vec2(float(x), float(y)) - 1.5) * uPx * 2.0);
        float q = 1.0 / (0.05 + abs(s.g + v.z)); a += s.r * q; w += q;
      }
      if (hl < 1.0) c *= mix(1.0, a / w, smoothstep(34.0, 18.0, -v.z));
      if (cm.a < 0.9 && hl < 1.0) { // hrana siluety: za okrajem postavy směrem ke slunci je už pozadí
        vec3 sl = (vec4(uSlunce, 0.0) * uIV).xyz;
        vec2 k = normalize(sl.xy + vec2(0.0, 0.12)) * clamp(0.012 / (-v.z * uIP[1][1]) * 0.5 / uPx.y, 1.0, 5.0) * uPx;
        float ke = smoothstep(0.12, 0.4, -poloha(uv_ + k).z + v.z), od = smoothstep(0.12, 0.4, -poloha(uv_ - k * 0.7).z + v.z);
        c += vec3(1.0, 0.47, 0.15) * uObrys * (ke * 0.42 + od * 0.07) * clamp((cm.a - 0.25) * 2.0, 0.12, 1.0);
      }
      vec3 smer = normalize((uIV * vec4(v, 0.0)).xyz);
      float delka = hl < 1.0 ? length(v) : 90.0, zac = 11.0, hust = 0.0, krok = (min(delka, 90.0) - zac) / 7.0;
      if (krok > 0.0) {
        for (int i = 0; i < 7; i++) {
          vec3 p = uKam + smer * (zac + krok * (float(i) + 0.5));
          float chum = texture2D(uSum, p.xz * 0.021 + vec2(uT * 0.006, uT * 0.003)).r;
          hust += krok * 0.062 * smoothstep(zac, 34.0, length(p - uKam)) * exp(-max(p.y, 0.0) * 0.10) * (0.35 + 1.3 * chum);
        }
        c = mix(obloha(normalize(vec3(smer.x, max(smer.y, 0.0) * 0.6 + 0.01, smer.z)), 0.0), c, exp(-hust));
      }
      gl_FragColor = vec4(max(c, 0.0), 1.0);`);

    // Záře: projde jen to, co je opravdu jasnější než osvětlená scéna (lampy, slunce, jeho odlesky)
    this.mJas = P({ uC: { value: this.slozeny.texture }, uPx: px }, "uniform sampler2D uC; uniform vec2 uPx;", /* glsl */ `
      vec3 s = vec3(0.0);
      for (int i = 0; i < 4; i++) { vec3 c = min(texture2D(uC, uv_ + (vec2(float(i & 1), float(i >> 1)) - 0.5) * uPx).rgb, 14.0); float j = max(c.r, max(c.g, c.b)); s += c * smoothstep(4.5, 8.5, j) / (1.0 + j * 0.12); }
      gl_FragColor = vec4(s * 0.25, 1.0);`);
    this.uS = { value: null }; this.uD = { value: new THREE.Vector2() };
    this.mRoz = P({ uS: this.uS, uD: this.uD }, "uniform sampler2D uS; uniform vec2 uD;", /* glsl */ `
      vec3 s = texture2D(uS, uv_).rgb * 0.1964;
      s += (texture2D(uS, uv_ + uD * 1.41).rgb + texture2D(uS, uv_ - uD * 1.41).rgb) * 0.2969;
      s += (texture2D(uS, uv_ + uD * 3.29).rgb + texture2D(uS, uv_ - uD * 3.29).rgb) * 0.0945;
      s += (texture2D(uS, uv_ + uD * 5.18).rgb + texture2D(uS, uv_ - uD * 5.18).rgb) * 0.0104;
      gl_FragColor = vec4(s, 1.0);`);

    // ACES (Stephen Hill), trochu sytosti zpět a 16bitové barvy s rastrem jako na PS2
    this.mFin = P({ uC: { value: this.slozeny.texture }, uB1: { value: this.b1.texture }, uB2: { value: this.b2.texture }, uB3: { value: this.b3.texture }, uRoz: { value: new THREE.Vector2(this.w, this.h) } }, `uniform sampler2D uC, uB1, uB2, uB3; uniform vec2 uRoz;
      vec3 aces(vec3 c) {
        c = mat3(0.59719, 0.07600, 0.02840, 0.35458, 0.90834, 0.13383, 0.04823, 0.01566, 0.83777) * (c / 0.6);
        c = (c * (c + 0.0245786) - 0.000090537) / (c * (0.983729 * c + 0.4329510) + 0.238081);
        return clamp(mat3(1.60475, -0.10208, -0.00327, -0.53108, 1.10813, -0.07276, -0.07367, -0.00605, 1.07602) * c, 0.0, 1.0);
      }`, /* glsl */ `
      vec2 b = (floor(uv_ * uRoz) + 0.5) / uRoz; // ostré velké pixely
      vec3 c = texture2D(uC, b).rgb + texture2D(uB1, b).rgb * 0.05 + texture2D(uB2, b).rgb * 0.16 + texture2D(uB3, b).rgb * 0.22;
      c = aces(c * ${expozice.toFixed(3)});
      c = clamp(mix(vec3(dot(c, vec3(0.2126, 0.7152, 0.0722))), c, 1.16), 0.0, 1.0);
      c = mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
      vec2 r = mod(floor(uv_ * uRoz), 4.0);
      float d = (mod(r.x * 2.0 + mod(r.y, 2.0) * 3.0 + floor(r.y * 0.5) * 4.0 + floor(r.x * 0.5) * 5.0, 16.0) + 0.5) / 16.0 - 0.5;
      gl_FragColor = vec4(floor(c * 63.0 + 0.5 + d * 0.9) / 63.0, 1.0);`);
  }

  pruchod(mat, cil) {
    this.platno.material = mat;
    this.renderer.setRenderTarget(cil);
    this.renderer.render(this.platno, this.ortho);
  }

  rozmaz(zdroj, pomoc, cil) {
    this.uS.value = zdroj.texture; this.uD.value.set(1 / cil.width, 0); this.pruchod(this.mRoz, pomoc);
    this.uS.value = pomoc.texture; this.uD.value.set(0, 1 / cil.height); this.pruchod(this.mRoz, cil);
  }

  kresli(scena, kamera, reka) {
    kamera.updateMatrixWorld();
    this.iP.value.copy(kamera.projectionMatrixInverse);
    this.prM.value.copy(kamera.projectionMatrix);
    this.iV.value.copy(kamera.matrixWorld);
    this.kam.value.setFromMatrixPosition(kamera.matrixWorld);
    this.renderer.shadowMap.needsUpdate = true;
    reka?.odraz(this.renderer, scena, kamera, this.w, this.h);
    this.renderer.setRenderTarget(this.hlavni);
    this.renderer.clear();
    this.renderer.render(scena, kamera);
    this.pruchod(this.mAO, this.ao);
    this.pruchod(this.mSloz, this.slozeny);
    this.pruchod(this.mJas, this.b1);
    this.rozmaz(this.b1, this.b2x, this.b2);
    this.rozmaz(this.b2, this.b3x, this.b3);
    this.pruchod(this.mFin, null);
  }
}
