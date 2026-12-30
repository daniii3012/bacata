// Tránsito de ambiente: carros, taxis, buses y articulados que siguen las avenidas y frenan ante quien conduce.
import * as THREE from 'three';
import { Path, seeded, type Plan } from '../mundo/plano.ts';
import { trafficModels } from './vehiculos.ts';

type Car = { path: Path; at: number; way: 1 | -1; lane: number; top: number; speed: number; kind: number; slot: number };

export class Traffic {
  readonly group = new THREE.Group();
  private cars: Car[] = [];
  private meshes: THREE.InstancedMesh[] = [];
  constructor(private plan: Plan, amount: number) {
    const next = seeded(77);
    const kinds: { model: () => THREE.Group; share: number; top: number }[] = [...trafficModels.carro.map((model) => ({ model, share: 0.12, top: 11 })), { model: trafficModels.taxi, share: 0.2, top: 12 }, { model: trafficModels.bus, share: 0.08, top: 9 }, { model: trafficModels.articulated, share: 0, top: 12 }];
    const counts = kinds.map(() => 0);
    const roads = plan.avenues.filter((a) => !['peatonal', 'sendero'].includes(a.tipo)).map((a) => ({ a, path: new Path(a.line) }));
    for (const { a, path } of roads) {
      const n = Math.round((path.length / (a.tipo === 'rural' ? 420 : 62)) * amount);
      for (let i = 0; i < n; i++) {
        let pick = next(), kind = 0; for (; kind < kinds.length - 2 && pick > kinds[kind].share; kind++) pick -= kinds[kind].share;
        const half = a.ancho / 2, inner = a.tipo === 'troncal' ? 7.6 : a.ancho >= 20 ? 1.2 : 0, lanes = Math.max(1, Math.floor((half - inner - 1.6) / 3.3));
        const lane = inner + 1.7 + Math.floor(next() * lanes) * 3.3;
        this.cars.push({ path, at: next() * path.length, way: next() < 0.5 ? 1 : -1, lane, top: kinds[kind].top * (0.8 + next() * 0.45), speed: 8, kind, slot: counts[kind]++ });
      }
      if (a.tipo === 'troncal') for (let d = 60 + next() * 160; d < path.length; d += 330 / amount) for (const way of [1, -1] as const) this.cars.push({ path, at: (d + (way > 0 ? 0 : 150)) % path.length, way, lane: 4.3, top: 12.5, speed: 10, kind: kinds.length - 1, slot: counts[kinds.length - 1]++ });
    }
    this.meshes = kinds.map(({ model }, i) => {
      const mesh = new THREE.InstancedMesh(merge(model()), new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true }), Math.max(1, counts[i]));
      mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); mesh.count = counts[i]; mesh.frustumCulled = false; mesh.castShadow = true; this.group.add(mesh); return mesh;
    });
  }
  update(dt: number, player?: { x: number; y: number }, scale = 1) {
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), s = new THREE.Vector3(scale, scale, scale), t = this.plan.terrain;
    for (const car of this.cars) {
      const now = car.path.sample(car.at), dx = now.dx * car.way, dy = now.dy * car.way, x = now.x + dy * car.lane, y = now.y - dx * car.lane;
      let goal = car.top;
      if (player) { const ax = player.x - x, ay = player.y - y, ahead = ax * dx + ay * dy, side = Math.abs(ax * dy - ay * dx); if (ahead > -2 && ahead < 15 && side < 2.6) goal = 0; }
      car.speed += THREE.MathUtils.clamp(goal - car.speed, -14 * dt, 4 * dt);
      car.at += car.speed * car.way * dt; if (car.at > car.path.length) car.at = 0; if (car.at < 0) car.at = car.path.length;
      const z = t.height(x, y), front = t.height(x + dx * 2, y + dy * 2);
      e.set(Math.atan2(front - z, 2), -Math.atan2(dx, dy), 0, 'YXZ'); m.compose(p.set(x, z + 0.07, -y), q.setFromEuler(e), s); this.meshes[car.kind].setMatrixAt(car.slot, m);
    }
    for (const mesh of this.meshes) mesh.instanceMatrix.needsUpdate = true;
  }
}
function merge(group: THREE.Group) {
  group.updateMatrixWorld(true);
  const position: number[] = [], color: number[] = [], v = new THREE.Vector3();
  group.traverse((o) => { if (!(o instanceof THREE.Mesh)) return; const g = o.geometry as THREE.BufferGeometry, p = g.attributes.position, c = g.attributes.color; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); position.push(v.x, v.y, v.z); color.push(c.getX(i), c.getY(i), c.getZ(i)); } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(position, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(color, 3)); return g;
}
