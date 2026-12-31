// Semáforos: el reloj de los cruces, los postes y las luces prendidas.
import * as THREE from 'three';
import { luz, type Cruces } from '../mundo/cruces.ts';
import { crucesDe } from '../mundo/desniveles.ts';
import { Path, type Plan } from '../mundo/plano.ts';

/** `dx, dy` es hacia donde va quien lo mira. */
export type Poste = { x: number; y: number; z: number; dx: number; dy: number; cruce: number; turno: number };
const TONOS = [new THREE.Color(0.12, 1.5, 0.55), new THREE.Color(2, 1.05, 0.08), new THREE.Color(2.2, 0.16, 0.08)], ALTO = [4.87, 5.15, 5.43], CABE = 900;

export class Semaforos {
  readonly red: Cruces; readonly postes: Poste[] = []; reloj = 0;
  readonly luces: THREE.InstancedMesh;
  private m = new THREE.Matrix4(); private tic = 0;
  constructor(plan: Plan) {
    this.red = crucesDe(plan);
    for (const a of plan.avenues) for (const p of this.red.pasos.get(a.id) ?? []) {
      const path = new Path(a.line);
      for (const w of [1, -1]) {
        // Va del otro lado del cruce, a la derecha de quien llega. Si de este lado no hay vía, sobra.
        if (w > 0 ? p.de < 8 : p.a > path.length - 8) continue;
        const d = w > 0 ? p.a + 1.3 : p.de - 1.3, s = path.sample(d), extra = d - Math.max(0, Math.min(path.length, d)), dx = s.dx * w, dy = s.dy * w, lado = a.ancho / 2 + 0.8, x = s.x + s.dx * extra + dy * lado, y = s.y + s.dy * extra - dx * lado;
        this.postes.push({ x, y, z: plan.terrain.height(x, y), dx, dy, cruce: p.cruce, turno: p.turno });
      }
    }
    this.luces = new THREE.InstancedMesh(new THREE.CircleGeometry(0.115, 14), new THREE.MeshBasicMaterial({ fog: false }), CABE); this.luces.setColorAt(0, TONOS[0]); this.luces.count = 0; this.luces.frustumCulled = false; this.luces.name = 'luces de semáforo';
  }
  luz(cruce: number, turno: number) { return luz(this.red.lista[cruce], turno, this.reloj); }
  /** Corre el reloj y prende lo que se alcanza a ver desde `eye`. */
  update(dt: number, eye?: { x: number; y: number }) {
    this.reloj += dt; if (this.tic++ % 8) return; let n = 0;
    if (eye) for (const p of this.postes) {
      if (Math.abs(p.x - eye.x) > 320 || Math.abs(p.y - eye.y) > 320) continue; const l = this.luz(p.cruce, p.turno), giro = Math.atan2(-p.dx, p.dy);
      for (const z of [2, 3.5]) { if (n >= CABE) break; this.m.makeRotationY(giro).setPosition(p.x - p.dx * 0.26 - p.dy * z, p.z + ALTO[l], -(p.y - p.dy * 0.26 + p.dx * z)); this.luces.setMatrixAt(n, this.m); this.luces.setColorAt(n++, TONOS[l]); }
    }
    this.luces.count = n; this.luces.instanceMatrix.needsUpdate = true; this.luces.instanceColor!.needsUpdate = true;
  }
}
