// Cabinas de TransMiCable y del teleférico de Monserrate: van y vienen todo el tiempo colgadas de su cable.
import * as THREE from 'three';
import { bodywork, gondola } from '../arte/carroceria.ts';
import { cableRoutes } from '../mundo/lugares.ts';
import { Path, type Plan } from '../mundo/plano.ts';
import { merge } from './transito.ts';

export class Cabins {
  readonly group = new THREE.Group();
  private routes: { at: (d: number) => { x: number; y: number; z: number; dx: number; dy: number }; length: number; gap: number; speed: number; mesh: THREE.InstancedMesh }[]; private time = 0;
  constructor(plan: Plan) {
    const t = plan.terrain;
    this.routes = cableRoutes(plan).map(({ line, pylon }, i) => {
      const path = new Path(line), n = Math.max(1, Math.round(path.length / 130)), step = path.length / n, tops = Array.from({ length: n + 1 }, (_, k) => { const p = path.sample(k * step); return t.height(p.x, p.y) + pylon; });
      const gap = i ? path.length : 62, count = Math.max(1, Math.floor((path.length * 2) / gap)), mesh = new THREE.InstancedMesh(merge(gondola(i ? '#c9c4b6' : '#b8261f')), bodywork, count); mesh.frustumCulled = false; mesh.castShadow = true; this.group.add(mesh);
      return { length: path.length, gap: (path.length * 2) / count, speed: i ? 6 : 5, mesh, at: (d) => { const p = path.sample(d), k = Math.min(n - 1, Math.floor(d / step)), u = d / step - k; return { ...p, z: tops[k] * (1 - u) + tops[k + 1] * u }; } };
    });
  }
  update(dt: number) {
    this.time += dt; const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
    for (const r of this.routes) { for (let i = 0; i < r.mesh.count; i++) { const loop = (this.time * r.speed + i * r.gap) % (r.length * 2), back = loop > r.length, p = r.at(back ? r.length * 2 - loop : loop), s = back ? -2.2 : 2.2; r.mesh.setMatrixAt(i, m.compose(new THREE.Vector3(p.x + p.dy * s, p.z, -(p.y - p.dx * s)), q.setFromAxisAngle(up, -Math.atan2(p.dx, p.dy) + (back ? Math.PI : 0)), one)); } r.mesh.instanceMatrix.needsUpdate = true; }
  }
}
