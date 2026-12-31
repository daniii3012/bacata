// Gente: personas modeladas que caminan, se sientan y conversan. El movimiento lo hace la tarjeta gráfica.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { air, dress } from './aire.ts';
import { esDeTeja } from '../mundo/colonial.ts';
import { centroid, inside, Path, pisaVia, seeded, type Plan, type Point, type Ring } from '../mundo/plano.ts';

export const DE_PIE = 0, CUENTA = 1, SENTADO = 2, CONVERSA = 3;
export type Quien = 'estudiante' | 'universitaria' | 'abuelo' | 'senora' | 'oficinista' | 'artista' | 'cuentero' | 'viajera';
/** Alguien que no camina. `z` es la altura de los pies cuando no están en el suelo. */
export type Quieto = { x: number; y: number; turn: number; quien?: Quien; pose?: number; z?: number; adentro?: boolean };
type Nivel = 'a' | 'b' | 'c';
type Ropa = 'piel' | 'arriba' | 'abajo' | 'pelo' | 'extra';
export type Pinta = Partial<Record<Ropa, string | string[]>>;

const formas = new Map<string, Record<Nivel, THREE.BufferGeometry>>();
export async function cargarGente() {
  const g = await new GLTFLoader().loadAsync(`${import.meta.env.BASE_URL}arte/piezas/personas.glb`);
  g.scene.traverse((o) => {
    const m = o as THREE.Mesh; if (!m.isMesh) return; const f = m.geometry, quien = m.name.slice(0, -2), nivel = m.name.slice(-1) as Nivel;
    for (const [de, a] of [['color', 'dato'], ['color_1', 'propio'], ['_hueso', 'hueso']] as const) { f.setAttribute(a, f.getAttribute(de)); f.deleteAttribute(de); }
    formas.set(quien, { ...(formas.get(quien) ?? { a: f, b: f, c: f }), [nivel]: f });
  });
}

const PIEL = ['#8d5a3b', '#a9714d', '#c08a63', '#6f4530', '#b67c55'], NEGRO = ['#1e1815', '#2b211b', '#3a2c22', '#241a15', '#4a3324'], CANAS = ['#8a827a', '#a39c92', '#6d6660', '#57514c', '#b8b2a8'];
const PINTAS: Record<Quien, Required<Record<Ropa, string[]>>> = {
  estudiante: { piel: PIEL, pelo: NEGRO, arriba: ['#59603f', '#7a3b34', '#3d4a63', '#6b6560', '#a5803c'], abajo: ['#2b3648', '#3a3a3e', '#4a5a72', '#22262c', '#5a5144'], extra: ['#a83a2c', '#2f6b62', '#c98f36', '#33425c', '#6a4a6e'] },
  universitaria: { piel: PIEL, pelo: ['#2b1a14', '#1e1815', '#4a2c1c', '#5e3523', '#30221c'], arriba: ['#c98f36', '#8a3b3b', '#39695f', '#4a5578', '#b9a78a'], abajo: ['#3a3a3e', '#2b3648', '#22262c', '#5b4a40', '#4a5a72'], extra: ['#7a4157', '#d3c3a2', '#2f6b7a', '#a83a2c', '#59603f'] },
  abuelo: { piel: ['#b67c55', '#a9714d', '#8d5a3b', '#c08a63', '#9a6644'], pelo: CANAS, arriba: ['#d6cbb5', '#b9ab92', '#a9b0ae', '#cfc4a4', '#98a3ad'], abajo: ['#4d4437', '#3a3a3e', '#5a5046', '#2f2f33', '#5f5a50'], extra: ['#8f7a5c', '#5b5148', '#a89a80', '#6b3b30', '#4b4a4f'] },
  senora: { piel: ['#b67c55', '#a9714d', '#8d5a3b', '#c08a63', '#9a6644'], pelo: ['#4a403a', '#6d6660', '#2b211b', '#8a827a', '#57514c'], arriba: ['#7a4157', '#39695f', '#a04a35', '#4a5578', '#c0a06a'], abajo: ['#2f4a63', '#3a3338', '#5a3a35', '#3f4a3f', '#4a4058'], extra: ['#c4b08a', '#8f4a3a', '#e0d5bd', '#5f7a78', '#a7786a'] },
  oficinista: { piel: PIEL, pelo: NEGRO, arriba: ['#3d3d45', '#6a5540', '#2f3b4c', '#7d776c', '#4a3230'], abajo: ['#22262c', '#3a3a3e', '#2b2b30', '#403a34', '#2b3648'], extra: ['#a83a2c', '#c9b89a', '#4f6f5a', '#c98f36', '#5a6a8a'] },
  artista: { piel: PIEL, pelo: NEGRO, arriba: ['#39695f', '#4a5a72', '#7a5a34', '#3d3d45', '#8a3b3b'], abajo: ['#2b3648', '#3a3a3e', '#5a5144', '#22262c', '#4a4a3a'], extra: ['#c98f36', '#b9ab92', '#a83a2c', '#2f6b7a', '#6a7a4a'] },
  cuentero: { piel: ['#a9714d'], pelo: ['#3a2c22'], arriba: ['#7a2e24'], abajo: ['#3b3a40'], extra: ['#d8c9a8'] },
  viajera: { piel: ['#a9714d'], pelo: ['#241a15'], arriba: ['#2f4a63'], abajo: ['#3a3a3e'], extra: ['#c98f36'] },
};
const ORDEN: Ropa[] = ['piel', 'arriba', 'abajo', 'pelo', 'extra'];

const GESTO = `attribute vec4 dato, propio, hueso, gesto;
  void doblar(inout vec3 p, inout vec3 n, float eje, float a){ float c = cos(a), s = sin(a); p.y -= eje; p.yz = vec2(p.y * c - p.z * s, p.y * s + p.z * c); p.y += eje; n.yz = vec2(n.y * c - n.z * s, n.y * s + n.z * c); }
  void girar(inout vec3 p, inout vec3 n, float a){ float c = cos(a), s = sin(a); p.xz = vec2(p.x * c + p.z * s, -p.x * s + p.z * c); n.xz = vec2(n.x * c + n.z * s, -n.x * s + n.z * c); }
  void mover(inout vec3 p, inout vec3 n){
    float clase = floor(hueso.x * 3. + .5), fase = gesto.x, f = gesto.y, lado = hueso.y, suerte = gesto.w, t = uTime + suerte * 40., s = sin(fase) * lado, quieto = 1. - min(f, 1.); int pose = int(gesto.z + .5);
    float cadera = 0., rodilla = 0., hombro = 0., codo = 0.;
    if (clase == 1.) { cadera = s * .5 * f; rodilla = max(0., cos(fase) * lado) * .95 * f + .03; if (pose == 2) { cadera = 1.47 + lado * (.05 * sin(suerte * 30.)); rodilla = 1.4 + lado * .12 * sin(suerte * 50.); }
      doblar(p, n, .5, -rodilla * hueso.w); doblar(p, n, .92, cadera * hueso.z); }
    if (clase == 2.) { hombro = -s * .42 * f + quieto * .02 * sin(t * 1.3); codo = .16 + .3 * f;
      if (pose == 1) { hombro = .55 + .5 * sin(t * 1.5 + lado * 1.3); codo = 1.15 + .5 * sin(t * 2.3 + lado * 2.1); } if (pose == 2) { hombro = .1 + .03 * sin(t * .8); codo = 1.08; } if (pose == 3) { hombro = .24 + .1 * sin(t * .9 + lado); codo = 1.15 + (lado > 0. ? .3 * sin(t * 1.7) : .1); }
      float abre = pose == 1 ? .32 + .16 * sin(t * 1.1) : pose == 2 ? -.12 : .02;
      doblar(p, n, 1.14, codo * hueso.w); doblar(p, n, 1.405, hombro * hueso.z);
      { float a = lado * abre * hueso.z, c = cos(a), q = sin(a), x = p.x - lado * .16, y = p.y - 1.405; p.x = x * c - y * q + lado * .16; p.y = x * q + y * c + 1.405; n.xy = vec2(n.x * c - n.y * q, n.x * q + n.y * c); } }
    float cabeza = clase == 3. ? hueso.z : 0.;
    if (clase == 3.) { doblar(p, n, 1.49, -cabeza * (.05 * sin(t * .7) + (pose == 1 ? .1 * sin(t * 2.1) : 0.)) * quieto); girar(p, n, cabeza * quieto * (pose == 2 ? .16 : .38) * sin(t * .43)); }
    // Los hombros giran al contrario de las piernas, y todo el cuerpo sube con cada paso.
    girar(p, n, sin(fase) * .09 * f * smoothstep(.95, 1.32, position.y) * (1. - cabeza));
    if (pose == 2 && clase != 1.) doblar(p, n, .92, -.1 * smoothstep(.85, 1.1, position.y)); if (clase != 1.) p.z -= f * .03 * smoothstep(.9, 1.5, position.y);
    if (pose != 2) p.y += (abs(cos(fase)) * .028 - .014) * f; if (position.y > 1.) p.y += .003 * sin(t * 1.6) * quieto;
  }`;
/** Tela y piel pintadas: sombra de color, pincelada y un filo de sol. */
function tela(pinta: Pinta, base: Record<Ropa, string[]>) {
  const material = new THREE.MeshLambertMaterial(), ropa = ORDEN.flatMap((r) => { const v = pinta[r] ?? base[r], l = Array.isArray(v) ? v : [v]; return Array.from({ length: 5 }, (_, i) => new THREE.Color(l[i % l.length])); });
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, air, { uRopa: { value: ropa } });
    shader.vertexShader = shader.vertexShader.replace('#include <common>', `#include <common>\nuniform float uTime; uniform vec3 uRopa[25]; varying vec3 vTela; varying vec4 vTrazo; varying float vAdentro;\n${GESTO}`)
      .replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nvec3 puesto = position; mover(puesto, objectNormal);')
      .replace('#include <begin_vertex>', `vec3 transformed = puesto; { int prenda = int(propio.a * 255. + .5), azar = int(fract(gesto.w * (float(prenda) * 7.31 + 3.17) + float(prenda) * .37) * 4.999); vTela = prenda > 4 ? pow(propio.rgb, vec3(2.2)) : uRopa[prenda * 5 + azar] * propio.rgb; vTrazo = vec4(uv, dato.r, float(prenda)); vAdentro = step(1., gesto.w); }`);
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vTela; varying vec4 vTrazo; varying float vAdentro;')
      .replace('#include <color_fragment>', `#include <color_fragment>
        { bool piel = vTrazo.w < .5 || vTrazo.w > 4.5; float brocha = grano(vTrazo.xy * vec2(1.9, .55)).g, fino = grano(vTrazo.xy * vec2(7., 2.2) + .3).g, ao = vTrazo.z;
          vec3 c = vTela * (piel ? .95 + .1 * brocha : .74 + .38 * smoothstep(.3, .72, brocha) + .16 * fino); c = mix(c, c * vec3(1.1, 1.02, .9), smoothstep(.45, .8, brocha) * .5);
          // La sombra propia no es gris: se va hacia el violeta y en la piel hacia el rojo.
          diffuseColor.rgb = c * mix(piel ? vec3(.5, .24, .22) : vec3(.3, .22, .34), vec3(1.), smoothstep(.12, .92, ao)); }`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        { vec3 N = normalize(vNormal); float filo = pow(1. - max(dot(N, normalize(vViewPosition)), 0.), 3.2), arriba = .5 + .5 * dot(N, (viewMatrix * vec4(0., 1., 0., 0.)).xyz); totalEmissiveRadiance += mix(uHaze, uSunTone, .6) * diffuseColor.rgb * filo * (.25 + .75 * arriba) * mix(.85, .16, uDark);
          // Bajo techo alumbran las lámparas del cuarto.
          totalEmissiveRadiance += diffuseColor.rgb * vec3(1., .7, .4) * vAdentro * (.12 + .5 * arriba * arriba); }`);
  };
  material.customProgramCacheKey = () => 'gente'; dress(material); return material;
}
let bulto: THREE.MeshDepthMaterial | undefined;
/** La sombra también camina. */
function sombra() {
  if (bulto) return bulto; bulto = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
  bulto.onBeforeCompile = (shader) => { shader.uniforms.uTime = air.uTime; shader.vertexShader = shader.vertexShader.replace('#include <common>', `#include <common>\nuniform float uTime;\n${GESTO}`).replace('#include <begin_vertex>', 'vec3 transformed = position, nada = vec3(0.); mover(transformed, nada);'); };
  bulto.customProgramCacheKey = () => 'gente'; return bulto;
}

type Asiento = { hip: number; lean: number; reach: number; pedal: number };
/** Acomoda a alguien en una bici o una moto: dobla cada miembro hasta que alcanza el pedal y el manubrio. */
function montar(forma: THREE.BufferGeometry, { hip, lean, reach, pedal }: Asiento) {
  const g = forma.clone(), pos = g.getAttribute('position') as THREE.BufferAttribute, nor = g.getAttribute('normal'), hue = g.getAttribute('hueso'), P = new Float32Array(pos.count * 3), N = new Float32Array(pos.count * 3), L = Math.atan(lean), suave = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  const alcanzar = (dy: number, dz: number, a: number, b: number) => { const d = Math.min(a + b - 0.004, Math.hypot(dy, dz)); return { hacia: Math.atan2(-dz, -dy), abre: Math.acos(Math.max(-1, Math.min(1, (a * a + d * d - b * b) / (2 * a * d)))), dobla: Math.PI - Math.acos(Math.max(-1, Math.min(1, (a * a + b * b - d * d) / (2 * a * b)))) }; };
  const pierna = [-1, 1].map((s) => { const r = alcanzar(pedal + s * 0.09 + 0.08 - hip, -0.13, 0.42, 0.42); return { a: r.hacia + r.abre, k: r.dobla }; }), hy = 0.485 * Math.cos(L), hz = -0.485 * Math.sin(L), brazo = (() => { const r = alcanzar(0.12 - hy + (hy - 0.27), -reach - hz, 0.265, 0.275); return { a: r.hacia - r.abre + L, k: -r.dobla }; })();
  const v = { y: 0, z: 0, ny: 0, nz: 0 }, doblar = (eje: number, a: number) => { const c = Math.cos(a), s = Math.sin(a), y = v.y - eje; [v.y, v.z] = [y * c - v.z * s + eje, y * s + v.z * c]; [v.ny, v.nz] = [v.ny * c - v.nz * s, v.ny * s + v.nz * c]; };
  for (let i = 0; i < pos.count; i++) {
    const clase = Math.round(hue.getX(i) * 3), lado = hue.getY(i), y0 = pos.getY(i); Object.assign(v, { y: y0, z: pos.getZ(i), ny: nor.getY(i), nz: nor.getZ(i) });
    if (clase === 1) { const p = pierna[lado > 0 ? 1 : 0]; doblar(0.5, -p.k * hue.getW(i)); doblar(0.92, p.a * hue.getZ(i)); }
    else { if (clase === 2) { doblar(1.14, -brazo.k * hue.getW(i)); doblar(1.405, brazo.a * hue.getZ(i)); } if (clase === 3) doblar(1.49, L * 0.8 * hue.getZ(i)); doblar(0.92, -L * suave(0.84, 1.04, y0)); }
    P.set([pos.getX(i), v.y - 0.92 + hip, v.z], i * 3); N.set([nor.getX(i), v.ny, v.nz], i * 3);
  }
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('hueso', new THREE.BufferAttribute(new Float32Array(pos.count * 4), 4)); return g;
}

/** Varias copias de una misma persona con un nivel de detalle. */
export class People {
  readonly mesh: THREE.InstancedMesh; private gesto: THREE.InstancedBufferAttribute;
  constructor(quien: Quien, readonly room = 1, { pinta = {}, nivel = 'a', asiento, bronce }: { pinta?: Pinta; nivel?: Nivel; asiento?: Asiento; bronce?: string } = {}, material?: THREE.Material) {
    const f = formas.get(quien); if (!f) throw new Error(`Falta cargar a «${quien}»`); const g = asiento ? montar(f[nivel], asiento) : f[nivel].clone();
    if (bronce) { const p = g.getAttribute('propio'), a = new Uint8Array(p.count * 4).fill(255); for (let i = 0; i < p.count; i++) a[i * 4 + 3] = 1; g.setAttribute('propio', new THREE.BufferAttribute(a, 4, true)); pinta = { arriba: bronce }; }
    this.gesto = new THREE.InstancedBufferAttribute(new Float32Array(room * 4), 4).setUsage(THREE.DynamicDrawUsage) as THREE.InstancedBufferAttribute; g.setAttribute('gesto', this.gesto);
    this.mesh = new THREE.InstancedMesh(g, material ?? tela(pinta, PINTAS[quien]), room); this.mesh.customDepthMaterial = sombra(); this.mesh.frustumCulled = false; this.mesh.castShadow = this.mesh.receiveShadow = true; const m = new THREE.Matrix4(); for (let i = 0; i < room; i++) this.mesh.setMatrixAt(i, m);
  }
  step(i: number, fase: number, fuerza: number, pose = DE_PIE, suerte = 0.5) { this.gesto.setXYZW(i, fase, fuerza, pose, suerte); this.gesto.needsUpdate = true; }
}

const HASTA: Record<Nivel, number> = { a: 11, b: 38, c: 1e9 }, CUPO: Record<Nivel, number> = { a: 14, b: 40, c: 60 };
/** Una persona del reparto en sus tres niveles; cada copia cae en el que le toca por distancia. */
class Papel {
  readonly niveles: Record<Nivel, People>; private n: Record<Nivel, number> = { a: 0, b: 0, c: 0 };
  constructor(quien: Quien, grupo: THREE.Group) { const m = tela({}, PINTAS[quien]); this.niveles = { a: new People(quien, CUPO.a, { nivel: 'a' }, m), b: new People(quien, CUPO.b, { nivel: 'b' }, m), c: new People(quien, CUPO.c, { nivel: 'c' }, m) }; for (const p of Object.values(this.niveles)) grupo.add(p.mesh); }
  poner(m: THREE.Matrix4, lejos: number, fase: number, fuerza: number, pose: number, suerte: number) {
    for (const k of ['a', 'b', 'c'] as const) if (lejos < HASTA[k] && this.n[k] < CUPO[k]) { const i = this.n[k]++; this.niveles[k].mesh.setMatrixAt(i, m); this.niveles[k].step(i, fase, fuerza, pose, suerte); return; }
  }
  cerrar() { for (const k of ['a', 'b', 'c'] as const) { const { mesh } = this.niveles[k]; mesh.count = this.n[k]; mesh.visible = this.n[k] > 0; mesh.instanceMatrix.needsUpdate = true; this.n[k] = 0; } }
}

type Paseo = { path: Path; at: number; way: 1 | -1; speed: number; id: number; lane: number };
const VAN: Quien[] = ['estudiante', 'universitaria', 'oficinista', 'senora', 'artista', 'abuelo', 'universitaria', 'estudiante'];
/** Transeúntes que dan la vuelta a su manzana por el andén, y quienes se quedan en su sitio. */
export class Crowd {
  readonly group = new THREE.Group(); private papeles = new Map<Quien, Papel>(); private walks = new Map<string, Paseo[]>(); private live: Paseo[] = []; private last = new THREE.Vector2(9e9, 9e9); private id = 0; /** Cuánta gente hay a menos de 30 m. */ cerca = 0;
  /** `piso` dice cuánto sube el andén sobre el terreno. */
  constructor(private plan: Plan, amount: number, private piso: (x: number, y: number) => number) {
    for (const q of [...new Set(VAN), 'cuentero', 'viajera'] as Quien[]) this.papeles.set(q, new Papel(q, this.group));
    const next = seeded(90), busy: Record<string, number> = { torres: 2.2, comercio: 2.4, colonial: 1.6, republicano: 1.8, popular: 1.5, ladera: 1.3 }, propia = (p: Point) => plan.cuadras.some((q) => inside(p, q.contorno));
    for (const b of plan.blocks) {
      const ring = b.rings[0], c = centroid(ring), teja = esDeTeja(plan.districts[b.district].tipologia), tienda = plan.districts[b.district].tipologia === 'comercio'; if (propia(c)) continue; const loop: Ring = [...ring, ring[0]].map(([x, y]) => { const d = Math.hypot(c[0] - x, c[1] - y) || 1, k = Math.min(teja ? 0.8 : tienda ? 1.38 : 1.5, d * 0.2) / d; return [x + (c[0] - x) * k, y + (c[1] - y) * k]; }), path = new Path(loop), n = Math.floor((path.length / 46) * amount * (busy[plan.districts[b.district].tipologia] ?? 1) * (0.5 + next()));
      for (let i = 0; i < n; i++) this.pasear(path, c, next, (next() - 0.5) * (teja || tienda ? 0.5 : 1.1));
    }
    this.strolls((line, n) => { const c = centroid(line); if (propia(c)) return; const path = new Path(line); for (let i = 0; i < n; i++) this.pasear(path, c, next); });
  }
  private pasear(path: Path, c: Point, next: () => number, lane = 0) { const key = `${Math.floor(c[0] / 80)},${Math.floor(c[1] / 80)}`; (this.walks.get(key) ?? this.walks.set(key, []).get(key)!).push({ path, at: next() * path.length, way: next() < 0.5 ? 1 : -1, speed: 0.85 + next() * 0.6, id: this.id++, lane }); }
  /** Rutas a la medida de una cuadra de autor. */
  rondar(rutas: Ring[], seed = 31) { const next = seeded(seed); for (const r of rutas) this.pasear(new Path([...r, r[0]]), centroid(r), next); this.last.set(9e9, 9e9); }
  /** Cruces en diagonal por plazas y parques. */
  private strolls(add: (line: Ring, n: number) => void) {
    const vias = this.plan.avenues.filter((a) => !['sendero', 'peatonal'].includes(a.tipo)), enCalle = (l: Ring) => { const p = new Path(l); for (let d = 0; d < p.length; d += 3) { const s = p.sample(d); if (vias.some((a) => pisaVia(a, s.x, s.y))) return true; } return false; };
    const next = seeded(515), cross = (ring: Ring, each: number) => { const c = centroid(ring), size = Math.max(...ring.map((p) => Math.hypot(p[0] - c[0], p[1] - c[1]))), n = Math.min(34, Math.ceil((size * size) / each)); for (let i = 0; i < n; i++) { const pick = () => { const p = ring[Math.floor(next() * ring.length)], q = ring[Math.floor(next() * ring.length)], u = next(), k = 0.45 + next() * 0.45; return [c[0] + (p[0] + (q[0] - p[0]) * u - c[0]) * k, c[1] + (p[1] + (q[1] - p[1]) * u - c[1]) * k] as [number, number]; }, a = pick(), b = pick(), d = pick(); if (Math.hypot(a[0] - b[0], a[1] - b[1]) > 8 && !enCalle([a, b, d, a])) add([a, b, d, a], 1); } };
    for (const g of this.plan.greens) if (g.tipo === 'plaza') cross(g.ring, 70); else if (g.tipo === 'parque') cross(g.ring, 380);
    for (const p of this.plan.places) if (p.planta && p.categoria === 'plaza') { const a = (p.giro * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a), [w, h] = [p.planta[0] / 2, p.planta[1] / 2]; cross(([[-w, -h], [w, -h], [w, h], [-w, h]] as Ring).map(([x, y]) => [p.pos[0] + x * c + y * s, p.pos[1] - x * s + y * c]), 90); }
  }
  private m = new THREE.Matrix4(); private q = new THREE.Quaternion(); private up = new THREE.Vector3(0, 1, 0); private one = new THREE.Vector3(); private donde = new THREE.Vector3();
  update(dt: number, x: number, y: number, active: boolean, standing: Quieto[] = [], ojo?: THREE.Vector3) {
    this.group.visible = active; if (!active) return;
    if (this.last.distanceTo(new THREE.Vector2(x, y)) > 14) { this.last.set(x, y); const i = Math.floor(x / 80), j = Math.floor(y / 80); this.live = []; for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) this.live.push(...(this.walks.get(`${i + a},${j + b}`) ?? [])); const near = (w: Paseo) => { const p = w.path.sample(w.at); return Math.hypot(p.x - x, p.y - y); }; this.live = this.live.map((w) => [near(w), w] as const).sort((a, b) => a[0] - b[0]).slice(0, 170).map(([, w]) => w); }
    const azar = (n: number) => { const s = Math.sin(n * 127.1 + 3.7) * 43758.5453; return s - Math.floor(s); }, poner = (quien: Quien, px: number, py: number, pz: number, giro: number, alto: number, fase: number, fuerza: number, pose: number, suerte: number) => {
      // Nadie se le atraviesa a la cámara.
      if (ojo && (ojo.x - px) ** 2 + (ojo.z + py) ** 2 < 2.2 && Math.abs(ojo.y - pz - 1) < 1.6) return; if ((px - x) ** 2 + (py - y) ** 2 < 900) this.cerca++; this.q.setFromAxisAngle(this.up, giro); this.m.compose(this.donde.set(px, pz, -py), this.q, this.one.setScalar(alto)); this.papeles.get(quien)!.poner(this.m, Math.hypot(px - x, py - y), fase, fuerza, pose, suerte); };
    this.cerca = 0; for (const s of standing) { if (Math.abs(s.x - x) > 130 || Math.abs(s.y - y) > 130) continue; const a = azar(s.x * 3.1 + s.y * 7.7); poner(s.quien ?? VAN[Math.floor(a * VAN.length)], s.x, s.y, s.z ?? this.plan.terrain.height(s.x, s.y) + this.piso(s.x, s.y), s.turn, 0.95 + a * 0.1, 0, 0, s.pose ?? DE_PIE, azar(a * 91) + (s.adentro ? 1 : 0)); }
    for (const w of this.live) {
      w.at = (w.at + w.speed * w.way * dt + w.path.length) % w.path.length; const p = w.path.sample(w.at), L = w.path.length, a = w.path.sample((w.at - 0.5 + L) % L), b = w.path.sample((w.at + 0.5) % L), dx = (b.x - a.x) * w.way || p.dx, dy = (b.y - a.y) * w.way || p.dy, px = p.x + p.dy * w.lane, py = p.y - p.dx * w.lane, alto = 0.94 + azar(w.id) * 0.12;
      poner(VAN[w.id % VAN.length], px, py, this.plan.terrain.height(px, py) + this.piso(px, py), -Math.atan2(dx, dy), alto, (w.at * w.way * 4) / alto + w.id, 0.9, DE_PIE, azar(w.id + 0.5));
    }
    for (const p of this.papeles.values()) p.cerrar();
  }
}
