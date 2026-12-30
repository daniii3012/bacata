// Gente: siete cabezas y media de alto, ruana, saco o morral, y un paso que se anima en la tarjeta gráfica.
import * as THREE from 'three';
import { air, dress } from './aire.ts';
import { centroid, Path, seeded, type Plan, type Ring } from '../mundo/plano.ts';

type Outfit = 'saco' | 'ruana' | 'morral';
type Joint = [number, number, number, number];
const SKIN = 0, TOP = 1, PANTS = 2, DARK = 3, EXTRA = 4;

class Body {
  position: number[] = []; normal: number[] = []; role: number[] = []; limb: number[] = [];
  /** `limb`: 0 tronco, 1 pierna, 2 brazo · lado · altura del giro de arriba · altura del giro de abajo. */
  add(g: THREE.BufferGeometry, role: number, limb: [number, number, number, number] = [0, 0, 0, 0]) {
    const s = g.index ? g.toNonIndexed() : g; if (!s.attributes.normal) s.computeVertexNormals();
    this.position.push(...s.attributes.position.array); this.normal.push(...s.attributes.normal.array); for (let i = 0; i < s.attributes.position.count; i++) { this.role.push(role); this.limb.push(...limb); } return this;
  }
  ball(x: number, y: number, z: number, a: number, b: number, c: number, role: number, limb?: [number, number, number, number]) { const g = new THREE.SphereGeometry(1, 12, 9); g.scale(a, b, c); g.translate(x, y, z); return this.add(g, role, limb); }
  /** Miembro redondo que pasa por varias articulaciones. */
  tube(joints: Joint[], role: number, limb?: [number, number, number, number], sides = 9) {
    const rings = joints.map(([x, y, z, r], i) => { const p = joints[Math.max(0, i - 1)], n = joints[Math.min(joints.length - 1, i + 1)], d = new THREE.Vector3(n[0] - p[0], n[1] - p[1], n[2] - p[2]).normalize(), u = new THREE.Vector3(1, 0, 0).cross(d).normalize(), v = d.clone().cross(u); return Array.from({ length: sides }, (_, k) => { const a = (k / sides) * Math.PI * 2, o = u.clone().multiplyScalar(Math.cos(a)).addScaledVector(v, Math.sin(a)); return { p: new THREE.Vector3(x, y, z).addScaledVector(o, r), n: o }; }); });
    const g = new THREE.BufferGeometry(), P: number[] = [], N: number[] = [];
    for (let i = 1; i < rings.length; i++) for (let k = 0; k < sides; k++) { const l = (k + 1) % sides; for (const q of [rings[i - 1][k], rings[i][k], rings[i - 1][l], rings[i - 1][l], rings[i][k], rings[i][l]]) { P.push(...q.p.toArray()); N.push(...q.n.toArray()); } }
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); return this.add(g, role, limb);
  }
  /** Tronco o prenda: elipses apiladas [altura, medio ancho, medio fondo, avance]. */
  stack(levels: [number, number, number, number?][], role: number, folds = 0, sides = 18) {
    const P: number[] = [], at = (i: number, k: number) => { const [y, a, b, z = 0] = levels[i], t = (k / sides) * Math.PI * 2, f = 1 + folds * (i / levels.length) * Math.sin(t * 7); return [Math.cos(t) * a * f, y + (folds ? Math.abs(Math.cos(t)) * 0.05 * (i / levels.length) : 0), Math.sin(t) * b * f + z]; };
    for (let i = 1; i < levels.length; i++) for (let k = 0; k < sides; k++) P.push(...at(i - 1, k), ...at(i - 1, k + 1), ...at(i, k), ...at(i - 1, k + 1), ...at(i, k + 1), ...at(i, k));
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    // Normales suaves alrededor del eje.
    const N: number[] = []; for (let i = 0; i < P.length; i += 3) { const v = new THREE.Vector3(P[i], 0.12, P[i + 2]).normalize(); N.push(v.x, v.y, v.z); } g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); return this.add(g, role);
  }
  geometry() { const g = new THREE.BufferGeometry(); for (const [k, v, n] of [['position', this.position, 3], ['normal', this.normal, 3], ['role', this.role, 1], ['limb', this.limb, 4]] as const) g.setAttribute(k, new THREE.Float32BufferAttribute(v, n)); return g; }
}
/** El frente mira hacia −z. `seated` acomoda a quien maneja bici o moto. */
export function figure(outfit: Outfit, seated?: { hip: number; lean: number; reach: number; pedal: number }) {
  const b = new Body(), dy = seated ? seated.hip - 0.92 : 0, tilt = seated?.lean ?? 0;
  const lean = (y: number, z = 0) => z - Math.max(0, y - 0.92) * tilt, Y = (y: number) => 0.92 + (y - 0.92) * Math.cos(tilt * 0.8) + dy;
  b.stack([[Y(1.5), 0.055, 0.055, lean(1.5)], [Y(1.455), 0.115, 0.078, lean(1.455)], [Y(1.4), 0.192, 0.1, lean(1.4)], [Y(1.28), 0.186, 0.116, lean(1.28)], [Y(1.12), 0.158, 0.104, lean(1.12)], [Y(1), 0.166, 0.116, lean(1)], [Y(0.9), 0.172, 0.122, 0], [Y(0.84), 0.15, 0.108, 0]], outfit === 'ruana' ? DARK : TOP);
  b.tube([[0, Y(1.46), lean(1.46), 0.05], [0, Y(1.55), lean(1.55, -0.01), 0.046]], SKIN).ball(0, Y(1.625), lean(1.625, -0.012), 0.082, 0.108, 0.094, SKIN).ball(0, Y(1.662), lean(1.662, 0.016), 0.093, 0.1, 0.103, DARK).ball(0, Y(1.715), lean(1.715, -0.03), 0.078, 0.052, 0.078, DARK).ball(-0.084, Y(1.625), lean(1.625, 0.002), 0.016, 0.028, 0.02, SKIN).ball(0.084, Y(1.625), lean(1.625, 0.002), 0.016, 0.028, 0.02, SKIN).ball(0, Y(1.61), lean(1.61, -0.106), 0.014, 0.022, 0.016, SKIN);
  for (const s of [-1, 1]) {
    if (seated) { const { reach, pedal } = seated, foot = s * 0.09; b.tube([[s * 0.09, Y(0.9), 0, 0.085], [s * 0.12, Y(0.93) - 0.1, -0.24, 0.07], [s * 0.12, pedal + 0.42 + foot, -0.36, 0.055]], PANTS).tube([[s * 0.12, pedal + 0.42 + foot, -0.36, 0.055], [s * 0.12, pedal + 0.08 + foot, -0.12, 0.042]], PANTS).ball(s * 0.12, pedal + foot + 0.03, -0.17, 0.046, 0.045, 0.125, DARK); b.tube([[s * 0.19, Y(1.4), lean(1.4), 0.056], [s * 0.25, Y(1.18), lean(1.2) - 0.16, 0.046], [s * 0.24, Y(1.4) - 0.36, -reach, 0.036]], TOP).ball(s * 0.24, Y(1.4) - 0.36, -reach - 0.03, 0.036, 0.036, 0.05, SKIN); continue; }
    const leg: [number, number, number, number] = [1, s, 0.92, 0.5], arm: [number, number, number, number] = [2, s, 1.4, 1.14];
    b.tube([[s * 0.09, 0.94, 0, 0.088], [s * 0.092, 0.72, -0.006, 0.076], [s * 0.09, 0.5, -0.004, 0.056], [s * 0.09, 0.3, 0.014, 0.052], [s * 0.09, 0.09, 0.01, 0.04]], PANTS, leg).ball(s * 0.092, 0.045, -0.045, 0.046, 0.046, 0.128, DARK, leg);
    if (outfit !== 'ruana') b.tube([[s * 0.15, 1.425, 0, 0.05], [s * 0.19, 1.395, 0, 0.061], [s * 0.214, 1.33, 0, 0.058], [s * 0.23, 1.14, 0.012, 0.046], [s * 0.236, 0.92, -0.02, 0.034]], TOP, arm); b.ball(s * 0.238, 0.865, -0.026, 0.028, 0.052, 0.034, SKIN, arm);
  }
  if (outfit === 'ruana') b.stack([[1.5, 0.075, 0.07], [1.44, 0.17, 0.115], [1.36, 0.27, 0.17], [1.2, 0.335, 0.225], [1.02, 0.36, 0.26], [0.9, 0.365, 0.27]], EXTRA, 0.1, 28).stack([[1.735, 0.05, 0.05], [1.73, 0.092, 0.1], [1.67, 0.098, 0.106], [1.665, 0.17, 0.18], [1.655, 0.172, 0.182]], DARK);
  if (outfit === 'morral') { b.stack([[Y(1.46), 0.07, 0.03, lean(1.46, 0.15)], [Y(1.44), 0.125, 0.06, lean(1.44, 0.165)], [Y(1.34), 0.148, 0.085, lean(1.34, 0.175)], [Y(1.1), 0.152, 0.095, lean(1.1, 0.18)], [Y(1.03), 0.14, 0.085, lean(1.03, 0.175)], [Y(1.01), 0.05, 0.03, lean(1.01, 0.17)]], EXTRA).stack([[Y(1.24), 0.06, 0.02, lean(1.24, 0.255)], [Y(1.225), 0.108, 0.034, lean(1.225, 0.26)], [Y(1.08), 0.112, 0.04, lean(1.08, 0.262)], [Y(1.06), 0.06, 0.02, lean(1.06, 0.255)]], EXTRA); for (const s of [-1, 1]) b.tube([[s * 0.1, Y(1.42), lean(1.42, 0.085), 0.016], [s * 0.11, Y(1.44), lean(1.44, -0.05), 0.016], [s * 0.12, Y(1.2), lean(1.2, -0.112), 0.016], [s * 0.13, Y(1.1), lean(1.1, 0.06), 0.016]], EXTRA, undefined, 5); }
  return b.geometry();
}

function cloth() {
  const material = new THREE.MeshLambertMaterial();
  const bend = `vec3 paso(vec3 p, bool normal){ if (limb.x < .5) return normal ? p : p + vec3(0., abs(cos(gait.x)) * .028 * gait.y - .014 * gait.y, 0.); float s = sin(gait.x) * limb.y, a = (limb.x < 1.5 ? s * .56 : -s * .42) * gait.y, k = limb.x < 1.5 ? max(0., cos(gait.x) * limb.y) * .95 * gait.y + .04 : -.16 - .3 * gait.y; bool low = position.y < limb.w; vec3 q = p;
    if (low) { float y = normal ? q.y : q.y - limb.w, c = cos(k), n = sin(k); q = vec3(q.x, y * c + q.z * n + (normal ? 0. : limb.w), -y * n + q.z * c); } float y = normal ? q.y : q.y - limb.z, c = cos(a), n = sin(a); return vec3(q.x, y * c - q.z * n + (normal ? 0. : limb.z), y * n + q.z * c); }`;
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, air);
    shader.vertexShader = shader.vertexShader.replace('#include <common>', `#include <common>\nattribute float role; attribute vec4 limb; attribute vec2 gait; attribute vec3 cSkin, cTop, cPants, cDark, cExtra; varying vec3 vCloth; varying float vRole;\n${bend}`)
      .replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nobjectNormal = paso(objectNormal, true);').replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed = paso(transformed, false); vRole = role; vCloth = role < .5 ? cSkin : role < 1.5 ? cTop : role < 2.5 ? cPants : role < 3.5 ? cDark : cExtra;');
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vCloth; varying float vRole;').replace('#include <color_fragment>', '#include <color_fragment>\nfloat hilo = grano(vWorld.xy * 2.3 + vWorld.z).b; diffuseColor.rgb = vCloth * (vRole < .5 ? 1. : .84 + .32 * hilo); if (vRole > 3.5) diffuseColor.rgb *= .82 + .3 * step(.5, fract(vWorld.y * 5.2));')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n{ float borde = pow(1. - max(dot(normalize(vNormal), normalize(vViewPosition)), 0.), 3.); totalEmissiveRadiance += uSunTone * diffuseColor.rgb * borde * .5; }');
  };
  material.customProgramCacheKey = () => 'gente'; dress(material); return material;
}
const LOOKS = { skin: ['#8d5a3b', '#a9714d', '#c08a63', '#6f4530', '#b67c55'], top: ['#a83a2c', '#2f4a63', '#59603f', '#c98f36', '#7a4157', '#3d3d45', '#b9ab92', '#39695f'], pants: ['#2b3648', '#3a3a3e', '#4d4437', '#22262c', '#5f6670'], dark: ['#1e1815', '#2b211b', '#3a2c22', '#57514c'], extra: ['#8f7a5c', '#5b5148', '#a89a80', '#6b3b30', '#c4b08a'] };
const parts = ['skin', 'top', 'pants', 'dark', 'extra'] as const;
let fabric: THREE.MeshLambertMaterial | undefined;

export class People {
  readonly mesh: THREE.InstancedMesh; private gait: THREE.InstancedBufferAttribute;
  constructor(shape: THREE.BufferGeometry, readonly room: number, look?: Partial<Record<(typeof parts)[number], string>>, seed = 3) {
    const g = shape.clone(), next = seeded(seed), c = new THREE.Color(); this.gait = new THREE.InstancedBufferAttribute(new Float32Array(room * 2), 2); this.gait.setUsage(THREE.DynamicDrawUsage); g.setAttribute('gait', this.gait);
    for (const p of parts) { const a = new Float32Array(room * 3); for (let i = 0; i < room; i++) { c.set(look?.[p] ?? LOOKS[p][Math.floor(next() * LOOKS[p].length)]); a.set([c.r, c.g, c.b], i * 3); } g.setAttribute(`c${p[0].toUpperCase()}${p.slice(1)}`, new THREE.InstancedBufferAttribute(a, 3)); }
    this.mesh = new THREE.InstancedMesh(g, (fabric ??= cloth()), room); this.mesh.frustumCulled = false; this.mesh.castShadow = true; this.mesh.count = room; const m = new THREE.Matrix4(); for (let i = 0; i < room; i++) this.mesh.setMatrixAt(i, m);
  }
  step(i: number, phase: number, strength: number) { this.gait.setXY(i, phase, strength); this.gait.needsUpdate = true; }
}

/** Transeúntes que dan la vuelta a su manzana por el andén. */
export class Crowd {
  readonly group = new THREE.Group(); private kinds: People[]; private walks = new Map<string, { path: Path; at: number; way: 1 | -1; speed: number; id: number; lane: number }[]>(); private live: { path: Path; at: number; way: 1 | -1; speed: number; id: number; lane: number }[] = []; private last = new THREE.Vector2(9e9, 9e9);
  constructor(private plan: Plan, amount: number) {
    this.kinds = (['saco', 'ruana', 'morral', 'saco'] as Outfit[]).map((o, i) => new People(figure(o), 44, undefined, 11 + i)); for (const k of this.kinds) this.group.add(k.mesh);
    const next = seeded(90), busy: Record<string, number> = { torres: 2.2, comercio: 2.4, colonial: 1.6, republicano: 1.8, popular: 1.5, ladera: 1.3 }; let id = 0;
    for (const b of plan.blocks) {
      const ring = b.rings[0], c = centroid(ring), loop: Ring = [...ring, ring[0]].map(([x, y]) => { const d = Math.hypot(c[0] - x, c[1] - y) || 1, k = Math.min(1.5, d * 0.2) / d; return [x + (c[0] - x) * k, y + (c[1] - y) * k]; }), path = new Path(loop), n = Math.floor((path.length / 46) * amount * (busy[plan.districts[b.district].tipologia] ?? 1) * (0.5 + next())), key = `${Math.floor(c[0] / 80)},${Math.floor(c[1] / 80)}`;
      const list = this.walks.get(key) ?? this.walks.set(key, []).get(key)!; for (let i = 0; i < n; i++) list.push({ path, at: next() * path.length, way: next() < 0.5 ? 1 : -1, speed: 1 + next() * 0.7, id: id++, lane: (next() - 0.5) * 1.1 });
    }
    this.strolls((line, n) => { const path = new Path(line), c = centroid(line), key = `${Math.floor(c[0] / 80)},${Math.floor(c[1] / 80)}`, list = this.walks.get(key) ?? this.walks.set(key, []).get(key)!; for (let i = 0; i < n; i++) list.push({ path, at: next() * path.length, way: next() < 0.5 ? 1 : -1, speed: 0.8 + next() * 0.7, id: id++, lane: 0 }); });
  }
  /** Cruces en diagonal por plazas y parques. */
  private strolls(add: (line: Ring, n: number) => void) {
    const next = seeded(515), cross = (ring: Ring, each: number) => { const c = centroid(ring), size = Math.max(...ring.map((p) => Math.hypot(p[0] - c[0], p[1] - c[1]))), n = Math.min(34, Math.ceil((size * size) / each)); for (let i = 0; i < n; i++) { const pick = () => { const p = ring[Math.floor(next() * ring.length)], q = ring[Math.floor(next() * ring.length)], u = next(), k = 0.45 + next() * 0.45; return [c[0] + (p[0] + (q[0] - p[0]) * u - c[0]) * k, c[1] + (p[1] + (q[1] - p[1]) * u - c[1]) * k] as [number, number]; }, a = pick(), b = pick(), d = pick(); if (Math.hypot(a[0] - b[0], a[1] - b[1]) > 8) add([a, b, d, a], 1); } };
    for (const g of this.plan.greens) if (g.tipo === 'plaza') cross(g.ring, 70); else if (g.tipo === 'parque') cross(g.ring, 380);
    for (const p of this.plan.places) if (p.planta && p.categoria === 'plaza') { const a = (p.giro * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a), [w, h] = [p.planta[0] / 2, p.planta[1] / 2]; cross(([[-w, -h], [w, -h], [w, h], [-w, h]] as Ring).map(([x, y]) => [p.pos[0] + x * c + y * s, p.pos[1] - x * s + y * c]), 90); }
  }
  private m = new THREE.Matrix4(); private q = new THREE.Quaternion(); private up = new THREE.Vector3(0, 1, 0); private one = new THREE.Vector3();
  update(dt: number, x: number, y: number, active: boolean, standing: { x: number; y: number; turn: number }[] = []) {
    this.group.visible = active; if (!active) return;
    if (this.last.distanceTo(new THREE.Vector2(x, y)) > 14) { this.last.set(x, y); const i = Math.floor(x / 80), j = Math.floor(y / 80); this.live = []; for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) this.live.push(...(this.walks.get(`${i + a},${j + b}`) ?? [])); const near = (w: { path: Path; at: number }) => { const p = w.path.sample(w.at); return Math.hypot(p.x - x, p.y - y); }; this.live = this.live.map((w) => [near(w), w] as const).sort((a, b) => a[0] - b[0]).slice(0, 170).map(([, w]) => w); }
    const count = this.kinds.map(() => 0);
    standing.forEach((s, n) => { const kind = (Math.abs(Math.round(s.x)) + n) % 4, i = count[kind]; if (i >= this.kinds[kind].room) return; count[kind]++; this.q.setFromAxisAngle(this.up, s.turn); this.m.compose(new THREE.Vector3(s.x, this.plan.terrain.height(s.x, s.y) + 0.16, -s.y), this.q, this.one.set(1, 1, 1)); this.kinds[kind].mesh.setMatrixAt(i, this.m); this.kinds[kind].step(i, performance.now() * 0.0006 + n, 0.1); });
    for (const w of this.live) {
      w.at = (w.at + w.speed * w.way * dt + w.path.length) % w.path.length; const p = w.path.sample(w.at), kind = w.id % 4, i = count[kind]; if (i >= this.kinds[kind].room) continue; count[kind]++;
      const px = p.x + p.dy * w.lane, py = p.y - p.dx * w.lane, tall = 0.93 + ((w.id * 37) % 17) / 110; this.q.setFromAxisAngle(this.up, -Math.atan2(p.dx * w.way, p.dy * w.way)); this.m.compose(new THREE.Vector3(px, this.plan.terrain.height(px, py) + 0.18, -py), this.q, this.one.set(tall, tall, tall)); this.kinds[kind].mesh.setMatrixAt(i, this.m); this.kinds[kind].step(i, w.at * w.way * 4.1 + w.id, 0.9);
    }
    this.kinds.forEach((k, i) => { k.mesh.count = count[i]; k.mesh.instanceMatrix.needsUpdate = true; });
  }
}
