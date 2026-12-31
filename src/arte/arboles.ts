// Árboles por anillos: con hojas cerca, copa de masas a media distancia y bulto liviano a lo lejos.
import * as THREE from 'three';
import { air, dress, NOISE } from './aire.ts';
import { seeded, type Terrain } from '../mundo/plano.ts';

export type Species = 'urapan' | 'eucalipto' | 'cipres' | 'palma' | 'frailejon' | 'mata';
/** `z` es para lo que no crece sobre el terreno, como un talud. */
export type Spot = { x: number; y: number; size: number; kind: Species; z?: number };
type Mesh = { position: number[]; normal: number[]; uv: number[]; color: number[]; sway: number[] };
const blank = (): Mesh => ({ position: [], normal: [], uv: [], color: [], sway: [] });
const build = (m: Mesh) => { const g = new THREE.BufferGeometry(); for (const [k, n] of [['position', 3], ['normal', 3], ['uv', 2], ['color', 3], ['sway', 1]] as const) g.setAttribute(k, new THREE.Float32BufferAttribute(m[k], n)); return g; };
const hue = (hex: string) => new THREE.Color(hex);

/** Ramillete de hojas pintado una vez; la mitad derecha es hoja larga (eucalipto, palma, frailejón). */
function leaves() {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d')!, next = seeded(41);
  const leaf = (x: number, y: number, a: number, l: number, w: number, light: number) => { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = `hsl(0 0% ${light}%)`; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(l * 0.5, -w, l, 0); g.quadraticCurveTo(l * 0.5, w, 0, 0); g.fill(); g.strokeStyle = `hsl(0 0% ${light * 0.8}%)`; g.lineWidth = 1.4; g.beginPath(); g.moveTo(2, 0); g.lineTo(l * 0.9, 0); g.stroke(); g.restore(); };
  for (let i = 0; i < 74; i++) { const a = next() * 6.283, r = Math.sqrt(next()) * 88; leaf(128 + Math.cos(a) * r, 128 + Math.sin(a) * r, a + (next() - 0.5) * 1.7, 26 + next() * 14, 8 + next() * 4, 62 + next() * 38); }
  for (let i = 0; i < 52; i++) { const t = next(), a = Math.PI / 2 + (next() - 0.5) * 1.5; leaf(384 + (next() - 0.5) * 130 * (1 - t * 0.4), 14 + t * 150, a, 60 + next() * 34, 4.5 + next() * 2.5, 60 + next() * 40); }
  const t = new THREE.CanvasTexture(c); t.anisotropy = 4; t.generateMipmaps = true; return t;
}
function tube(m: Mesh, path: [number, number, number, number][], color: THREE.Color, sides = 7) {
  for (let i = 1; i < path.length; i++) for (let k = 0; k < sides; k++) {
    const corner = (j: number, s: number) => { const [x, y, z, r] = path[j], a = (s / sides) * Math.PI * 2; return { p: [x + Math.cos(a) * r, y, z + Math.sin(a) * r], n: [Math.cos(a), 0.1, Math.sin(a)] }; };
    const [a, b, c, d] = [corner(i - 1, k), corner(i - 1, k + 1), corner(i, k + 1), corner(i, k)];
    for (const q of [a, d, b, b, d, c]) { m.position.push(...q.p); m.normal.push(...q.n); m.uv.push(-1, -1); const shade = 0.75 + 0.25 * ((k * 3) % 5) / 4; m.color.push(color.r * shade, color.g * shade, color.b * shade); m.sway.push(0); }
  }
}
/** Tarjeta de hojas: la normal sale del centro de la copa para que la luz la lea como una masa. */
function card(m: Mesh, at: THREE.Vector3, heart: THREE.Vector3, size: number, q: THREE.Quaternion, color: THREE.Color, long: boolean, stretch = 1) {
  const n = at.clone().sub(heart); n.y += size * 0.35; n.normalize();
  const v = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, y]) => new THREE.Vector3(x * size, y * size * stretch, 0).applyQuaternion(q).add(at)), t = [[0, 0], [1, 0], [1, 1], [0, 1]];
  for (const i of [0, 1, 2, 0, 2, 3]) { m.position.push(...v[i].toArray()); m.normal.push(...n.toArray()); m.uv.push((t[i][0] + (long ? 1 : 0)) * 0.5, t[i][1]); m.color.push(color.r, color.g, color.b); m.sway.push(0.4 + at.y * 0.05); }
}
const PAINT: Record<Species, [string, string, string]> = { urapan: ['#34602f', '#7c9c42', '#5b4a38'], eucalipto: ['#4c7160', '#93ab7c', '#9a8d78'], cipres: ['#24482f', '#557a3c', '#4d3d2f'], palma: ['#4f7a3a', '#9dae55', '#a59d8c'], frailejon: ['#8c9a62', '#d3cf98', '#5a4731'], mata: ['#2f4f27', '#86994a', '#4d3f2e'] };

/** `rich` = cantidad de tarjetas de hoja; con 0 queda el bulto lejano. */
function grow(kind: Species, rich: number, seed: number) {
  const m = blank(), next = seeded(seed), [dark, lit, bark] = PAINT[kind].map(hue), q = new THREE.Quaternion(), e = new THREE.Euler();
  const spin = (tilt = 3) => q.setFromEuler(e.set((next() - 0.5) * tilt, next() * 6.283, (next() - 0.5) * tilt));
  const mass = (cx: number, cy: number, cz: number, r: number, ry: number, count: number, size: number, long = false) => {
    const heart = new THREE.Vector3(cx, cy, cz);
    if (rich) for (let i = 0; i < count * rich; i++) { const a = next() * 6.283, u = next() * 2 - 1, k = 0.5 + 0.5 * Math.cbrt(next()), s = Math.sqrt(1 - u * u), at = new THREE.Vector3(cx + Math.cos(a) * s * r * k, cy + u * ry * k, cz + Math.sin(a) * s * r * k); const l = THREE.MathUtils.clamp(0.28 + 0.52 * (u * 0.5 + 0.5) + (k - 0.75) * 0.8 + (next() - 0.5) * 0.36, 0, 1); card(m, at, heart, size * (0.8 + next() * 0.5), long ? q.setFromEuler(e.set((next() - 0.5) * 0.6, next() * 6.283, (next() - 0.5) * 0.4)) : spin(), dark.clone().lerp(lit, l), long, long ? 1.35 : 1); }
    else { const g = new THREE.IcosahedronGeometry(1, 0), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(p, i), b = 0.86 + 0.26 * Math.abs(Math.sin(v.x * 5.1 + cx) * Math.cos(v.z * 4.7 + cy) + Math.sin(v.y * 6)); m.position.push(cx + v.x * r * b, cy + v.y * ry * b, cz + v.z * r * b); m.normal.push(v.x, v.y, v.z); m.uv.push(-1, -1); const l = dark.clone().lerp(lit, THREE.MathUtils.clamp(0.32 + v.y * 0.34 + b * 0.12, 0, 1)); m.color.push(l.r, l.g, l.b); m.sway.push(0.3); } }
  };
  const S = rich ? 7 : 4;
  if (kind === 'urapan') { tube(m, [[0, -0.6, 0, 0.32], [0.06, 1.4, 0, 0.2], [0, 3.2, 0.08, 0.16], [0.1, 5.4, 0, 0.06]], bark, S); if (rich) for (const [x, z] of [[1.5, 0.5], [-1.3, 0.9], [0.2, -1.5]]) tube(m, [[0, 2.5, 0, 0.12], [x * 0.55, 3.7, z * 0.55, 0.08], [x, 4.9, z, 0.04]], bark, 5);
    for (const [x, y, z, r] of rich ? [[0, 6.1, 0, 1.7], [1.35, 5, 0.6, 1.45], [-1.2, 5.1, 0.9, 1.4], [0.1, 4.8, -1.4, 1.45], [-0.6, 4.2, -0.4, 1.2]] : [[0, 5.5, 0, 2], [1, 4.7, 0.5, 1.6], [-1, 4.8, -0.3, 1.6]]) mass(x, y, z, r, r * 0.86, 15, 0.62); }
  else if (kind === 'eucalipto') { tube(m, [[0, -0.6, 0, 0.36], [0.12, 5, 0.05, 0.24], [0, 10, 0.1, 0.16], [0.18, 14, 0, 0.06]], bark, S); for (const [x, y, z, r] of rich ? [[0.2, 14.2, 0, 1.3], [1.1, 11.9, 0.4, 1.35], [-1, 11, 0.5, 1.3], [0.2, 9.4, -1, 1.25], [0.9, 8, 0.8, 1]] : [[0.1, 13, 0, 1.5], [0.1, 9.8, 0, 1.7]]) { if (rich) tube(m, [[0, y - 2, 0, 0.09], [x * 0.7, y - 0.6, z * 0.7, 0.05]], bark, 4); mass(x, y, z, r, r * 1.15, 12, 0.72, true); } }
  else if (kind === 'cipres') { tube(m, [[0, -0.6, 0, 0.28], [0, 9, 0, 0.05]], bark, S); const tiers = rich ? 7 : 3; for (let i = 0; i < tiers; i++) { const t = i / (tiers - 1); mass(0, 2 + t * 7.4, 0, (1 - t) * 1.75 + 0.35, rich ? 0.9 : 2, 11 - i, 0.68 - t * 0.22); } }
  else if (kind === 'palma') { const h = 13; tube(m, [[0, -0.5, 0, 0.26], [0.1, h * 0.5, 0, 0.2], [0, h, 0, 0.17]], bark, S); const heart = new THREE.Vector3(0, h - 1.4, 0); for (let i = 0; i < (rich ? 20 : 8); i++) { const a = i * 2.4, up = 0.75 - (i % 5) * 0.32; for (let k = 0; k < (rich ? 3 : 1); k++) { const r = rich ? 0.75 + k * 0.95 : 1.4, at = new THREE.Vector3(Math.cos(a) * r, h + up * r * 0.7 - r * r * 0.17, Math.sin(a) * r); q.setFromEuler(e.set(-1.25 + k * 0.28, -a + Math.PI / 2, 0, 'YXZ')); card(m, at, heart, rich ? 0.62 : 0.9, q, dark.clone().lerp(lit, 0.4 + next() * 0.5), true, 1.1); } } }
  else if (kind === 'mata') for (const [x, y, z, r] of rich ? [[0, 0.5, 0, 0.72], [0.62, 0.34, 0.2, 0.52], [-0.55, 0.36, -0.22, 0.56], [0.08, 0.3, 0.6, 0.46]] : [[0, 0.42, 0, 0.85]]) mass(x, y, z, r, r * 0.72, 11, 0.3);
  else { tube(m, [[0, -0.3, 0, 0.24], [0.02, 1.1, 0, 0.3], [0, 1.9, 0, 0.2]], bark, S); const heart = new THREE.Vector3(0, 1.4, 0); for (let i = 0; i < (rich ? 30 : 9); i++) { const a = i * 2.4, t = i / 30, r = 0.44; q.setFromEuler(e.set(-1.15 + t * 1.1, -a + Math.PI / 2, 0, 'YXZ')); card(m, new THREE.Vector3(Math.cos(a) * r, 2.05 + t * 0.32, Math.sin(a) * r), heart, 0.34, q, dark.clone().lerp(lit, 0.45 + next() * 0.55), true, 1.5); } }
  return build(m);
}
function foliage(map: THREE.Texture | null, hide: number) {
  const material = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, map, alphaTest: map ? 0.42 : 0 });
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, air);
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute float sway; uniform float uTime; uniform vec3 uEye; varying float vLeaf;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>\nvLeaf = step(-.5, uv.x) + step(.01, sway) * step(uv.x, -.5) * .5; vec3 pie = instanceMatrix[3].xyz; float w = uTime * 1.3 + pie.x * .13 + pie.z * .11; transformed.x += sway * (sin(w) * .16 + sin(w * 2.7 + position.y) * .05); transformed.z += sway * cos(w * .9 + position.x) * .1;${hide ? `\nif (distance(pie.xz, uEye.xz) < ${hide.toFixed(1)}) transformed *= 0.;` : ''}`);
    // Los troncos no usan la textura de hojas; las hojas se encienden a contraluz.
    if (map) shader.fragmentShader = shader.fragmentShader.replace('#include <map_fragment>', '{ vec4 hoja = texture2D(map, vMapUv); if (vLeaf > .9) { diffuseColor.a = hoja.a; diffuseColor.rgb *= hoja.r * 1.12; } }');
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', `#include <common>\n${NOISE} varying float vLeaf; uniform float uNight;`)
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nif (vLeaf > .4) normal = normalize(vNormal);')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\nif (vLeaf > .4) { float contra = pow(max(dot(normalize(vWorld - cameraPosition), uSun), 0.), 3.); totalEmissiveRadiance += diffuseColor.rgb * vec3(1.25, 1.2, .42) * uSunTone * (contra * 1.5 + .1) * (1. - uNight * .9); }');
  };
  material.customProgramCacheKey = () => `hoja${map ? 1 : 0}${hide}`; dress(material); return material;
}

const NEAR = 62, MIDDLE = 210;
export class Trees {
  readonly group = new THREE.Group();
  private cells = new Map<string, Spot[]>(); private rings: { mesh: THREE.InstancedMesh; kind: Species; from: number; to: number }[] = [];
  private last = new THREE.Vector2(9e9, 9e9); private far: THREE.InstancedMesh[] = [];
  constructor(private terrain: Terrain, spots: Spot[]) {
    const map = leaves(), kinds = Object.keys(PAINT) as Species[], leafy = foliage(map, 0), lump = foliage(null, MIDDLE);
    for (const s of spots) { const k = `${Math.floor(s.x / 70)},${Math.floor(s.y / 70)}`; (this.cells.get(k) ?? this.cells.set(k, []).get(k)!).push(s); }
    kinds.forEach((kind, i) => {
      for (const [rich, from, to, room] of [[2.6, 0, NEAR, 260], [0.75, NEAR, MIDDLE, 2600]] as const) { const mesh = new THREE.InstancedMesh(grow(kind, rich, 7 + i), leafy, room); mesh.count = 0; mesh.frustumCulled = false; mesh.castShadow = true; mesh.receiveShadow = rich > 1; mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.group.add(mesh); this.rings.push({ mesh, kind, from, to }); }
      const zones = new Map<string, Spot[]>(); for (const s of spots) if (s.kind === kind) { const k = `${Math.floor(s.x / 900)},${Math.floor(s.y / 900)}`; (zones.get(k) ?? zones.set(k, []).get(k)!).push(s); }
      const shape = grow(kind, 0, 7 + i); for (const list of zones.values()) { const mesh = new THREE.InstancedMesh(shape, lump, list.length); list.forEach((s, k) => mesh.setMatrixAt(k, this.pose(s))); mesh.computeBoundingSphere(); this.group.add(mesh); this.far.push(mesh); }
    });
  }
  private m = new THREE.Matrix4(); private q = new THREE.Quaternion(); private up = new THREE.Vector3(0, 1, 0);
  private pose(s: Spot) { const turn = s.x * 3.1 + s.y * 1.7; this.q.setFromAxisAngle(this.up, turn); const tall = s.size * (0.9 + Math.abs(Math.sin(turn * 7)) * 0.28); return this.m.compose(new THREE.Vector3(s.x, (s.z ?? this.terrain.height(s.x, s.y)) - 0.1, -s.y), this.q, new THREE.Vector3(s.size, tall, s.size)); }
  /** Reparte los anillos alrededor de la cámara. Con `active` en falso todo queda en bulto. */
  update(x: number, y: number, active: boolean) {
    if (!active) { if (air.uEye.value.y < 1e8) { air.uEye.value.set(9e9, 9e9, 9e9); for (const r of this.rings) r.mesh.count = 0; this.last.set(9e9, 9e9); } return; }
    if (this.last.distanceTo(new THREE.Vector2(x, y)) < 7) return; this.last.set(x, y); air.uEye.value.set(x, 0, -y);
    const reach = Math.ceil(MIDDLE / 70) , ci = Math.floor(x / 70), cj = Math.floor(y / 70); for (const r of this.rings) r.mesh.count = 0;
    for (let i = -reach; i <= reach; i++) for (let j = -reach; j <= reach; j++) for (const s of this.cells.get(`${ci + i},${cj + j}`) ?? []) { const d = Math.hypot(s.x - x, s.y - y), r = this.rings.find((o) => o.kind === s.kind && d >= o.from && d < o.to); if (r && r.mesh.count < r.mesh.instanceMatrix.count) r.mesh.setMatrixAt(r.mesh.count++, this.pose(s)); }
    for (const r of this.rings) r.mesh.instanceMatrix.needsUpdate = true;
  }
}

/** Pasto alto alrededor de quien camina, solo donde el suelo es campo o parque. */
export class Grass {
  readonly mesh: THREE.InstancedMesh; private last = new THREE.Vector2(9e9, 9e9);
  constructor(private terrain: Pick<Terrain, 'height'>, private open: (x: number, y: number) => boolean, private reach = 26, private step = 0.3) {
    const m = blank(), next = seeded(5), low = hue('#4c6b30'), high = hue('#93a852');
    for (let b = 0; b < 9; b++) { const a = next() * 6.283, r = next() * 0.21, h = 0.07 + next() * next() * 0.2, lean = 0.02 + next() * 0.09, x = Math.cos(a) * r, z = Math.sin(a) * r, dx = Math.cos(a * 3) * 0.008, dz = Math.sin(a * 3) * 0.008; for (const [px, py, pz, k] of [[x - dx, 0, z - dz, 0], [x + dx, 0, z + dz, 0], [x + Math.cos(a) * lean, h, z + Math.sin(a) * lean, 1]]) { m.position.push(px, py, pz); m.normal.push(0, 1, 0); m.uv.push(-1, -1); const c = low.clone().lerp(high, k); m.color.push(c.r, c.g, c.b); m.sway.push(k * 0.45); } }
    const n = Math.ceil((reach * 2) / step) ** 2; this.mesh = new THREE.InstancedMesh(build(m), foliage(null, 0), n); this.mesh.count = 0; this.mesh.frustumCulled = false; this.mesh.receiveShadow = true;
  }
  update(x: number, y: number, active: boolean) {
    if (!active) { this.mesh.count = 0; this.last.set(9e9, 9e9); return; }
    if (this.last.distanceTo(new THREE.Vector2(x, y)) < 3) return; this.last.set(x, y);
    const { step, reach } = this, m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0); let k = 0;
    for (let i = Math.floor((x - reach) / step); i * step < x + reach; i++) for (let j = Math.floor((y - reach) / step); j * step < y + reach; j++) {
      const h = Math.abs(Math.sin(i * 127.1 + j * 311.7) * 43758.5) % 1, h2 = (h * 97.3) % 1, px = (i + h) * step, py = (j + h2) * step, d = Math.hypot(px - x, py - y); if (d > reach * (0.55 + h2 * 0.45) || !this.open(px, py)) continue;
      const s = (0.6 + h * 0.8) * (1 - (d / reach) * 0.35); m.compose(new THREE.Vector3(px, this.terrain.height(px, py) + 0.12, -py), q.setFromAxisAngle(up, h * 6.283), new THREE.Vector3(s, s, s)); if (k < this.mesh.instanceMatrix.count) this.mesh.setMatrixAt(k++, m);
    }
    this.mesh.count = k; this.mesh.instanceMatrix.needsUpdate = true;
  }
}
