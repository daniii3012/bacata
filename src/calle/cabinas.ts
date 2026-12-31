// Cabinas de TransMiCable y del teleférico de Monserrate: van y vienen todo el tiempo colgadas de su cable, y en las estaciones pasan despacio.
import * as THREE from 'three';
import { bodywork, gondola } from '../arte/carroceria.ts';
import { lineasAereas } from '../mundo/lugares.ts';
import type { Plan } from '../mundo/plano.ts';
import type { Bulto } from './bultos.ts';
import { merge } from './transito.ts';

type Sitio = { x: number; y: number; z: number; rumbo: number };
export class Cabins {
  readonly group = new THREE.Group(); alcance = 12;
  /** `reloj` guarda en qué segundo pasa una cabina por cada metro de la vuelta completa. */
  private routes: { en: (s: number) => Sitio; reloj: Float32Array; vuelta: number; mesh: THREE.InstancedMesh }[]; private time = 0;
  constructor(plan: Plan) {
    this.routes = lineasAereas(plan).map((r, i) => {
      const L = r.path.length, giro = Math.PI * r.vano, total = Math.ceil(2 * (L + giro)), en = (s: number): Sitio => {
        if (s < L || (s >= L + giro && s < 2 * L + giro)) { const ida = s < L, d = ida ? s : 2 * L + giro - s, p = r.path.sample(d), o = ida ? r.vano : -r.vano; return { x: p.x + p.dy * o, y: p.y - p.dx * o, z: r.altura(d), rumbo: Math.atan2(p.dx, p.dy) + (ida ? 0 : Math.PI) }; }
        // Media vuelta alrededor de la rueda de la punta.
        const fin = s < L + giro, p = r.path.sample(fin ? L : 0), a = (fin ? s - L : s - 2 * L - giro) / r.vano, w = fin ? 1 : -1, c = Math.cos(a) * r.vano * w, h = Math.sin(a) * r.vano * w; return { x: p.x + p.dy * c + p.dx * h, y: p.y - p.dx * c + p.dy * h, z: r.altura(fin ? L : 0), rumbo: Math.atan2(p.dx, p.dy) - a + (fin ? 0 : Math.PI) };
      };
      const rapido = i ? 6 : 5, reloj = new Float32Array(total + 1); for (let s = 1; s <= total; s++) { const q = s < L ? s : s < L + giro ? L : s < 2 * L + giro ? 2 * L + giro - s : 0, cerca = Math.min(1e9, ...r.estaciones.map((e) => Math.abs(e.d - q))), v = cerca > 30 ? rapido : 1.15 + (rapido - 1.15) * Math.max(0, (cerca - 13) / 17); reloj[s] = reloj[s - 1] + 1 / v; }
      const vuelta = reloj[total], count = i ? 2 : Math.max(2, Math.floor(vuelta / 12.5)), mesh = new THREE.InstancedMesh(merge(gondola(i ? '#c9c4b6' : '#b8261f')), bodywork, count); mesh.frustumCulled = false; mesh.castShadow = true; this.group.add(mesh); return { en, reloj, vuelta, mesh };
    });
  }
  /** Cabinas que pasan al lado de un punto, con su forma. */
  cercanas(x: number, y: number): Bulto[] {
    const salida: Bulto[] = [], m = new THREE.Matrix4(); for (const r of this.routes) for (let i = 0; i < r.mesh.count; i++) { r.mesh.getMatrixAt(i, m); const e = m.elements; if (Math.abs(e[12] - x) + Math.abs(e[14] + y) < this.alcance) salida.push({ x: e[12], y: -e[14], dx: -e[8], dy: e[10], largo: 1.25, ancho: 1.04, z: e[13] - 4.25, alto: 2.2 }); } return salida;
  }
  update(dt: number) {
    this.time += dt; const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1), v = new THREE.Vector3();
    for (const r of this.routes) { for (let i = 0; i < r.mesh.count; i++) { const t = (this.time + (i * r.vuelta) / r.mesh.count) % r.vuelta; let a = 0, b = r.reloj.length - 1; while (b - a > 1) { const k = (a + b) >> 1; if (r.reloj[k] <= t) a = k; else b = k; } const s = r.en(a + (t - r.reloj[a]) / (r.reloj[b] - r.reloj[a])); r.mesh.setMatrixAt(i, m.compose(v.set(s.x, s.z, -s.y), q.setFromAxisAngle(up, -s.rumbo), one)); } r.mesh.instanceMatrix.needsUpdate = true; }
  }
}
