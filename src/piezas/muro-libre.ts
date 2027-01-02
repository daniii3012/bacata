// El muro libre: quien llega con ganas de pintar escoge su pedazo de pared y deja una firma encima de las demás. Lo pintado se queda guardado en el navegador.
import * as THREE from 'three';
import { lamina } from '../arte/murales.ts';
import { LIBRE } from '../mundo/graffiti.ts';
import type { Sitio } from '../mundo/hito.ts';
import type { Oferta } from './hito.ts';
import { Masa, type Marco } from './kit.ts';

type Trazo = [nombre: string, x: number, z: number, ancho: number, ladeo: number];
const LLAVE = 'bacata.muro', CUPO = 44, N = 14, M = 7, TARDA = 2.2;
const NACE: Trazo[] = [['firma-9', -25.9, 3, 1.4, 0.06], ['firma-2', -23.3, 2.9, 1.3, -0.08], ['bomba-4', -21.6, 1.1, 2.6, 0.06], ['firma-15', -17.9, 2.8, 1.3, 0.04], ['firma-12', -14.6, 3, 1.3, -0.05], ['bomba-2', -11, 1.2, 2.5, -0.05], ['firma-0', -12, 3, 1.2, 0.09], ['firma-4', -27.2, 1.2, 1.5, 0.05], ['bomba-3', -24.6, 1.6, 3.4, 0.03], ['firma-10', -21.9, 2.4, 1.6, -0.06], ['bomba-1', -19.3, 1.5, 3.2, -0.04], ['firma-14', -16.6, 2.6, 1.4, 0.1], ['firma-1', -16.2, 1.1, 1.5, -0.05], ['bomba-5', -13.2, 1.7, 3.6, 0.02], ['firma-6', -10.4, 2.5, 1.5, 0.08], ['firma-13', -9, 1.2, 1.6, -0.04]];
const valido = (t: unknown): t is Trazo => Array.isArray(t) && t.length === 5 && /^(firma-(\d|1[0-5])|bomba-[0-5])$/.test(String(t[0])) && t.slice(1).every((v) => Number.isFinite(v)) && t[1] > LIBRE.x0 - 1 && t[1] < LIBRE.x1 + 1 && t[2] > 0 && t[2] < 5 && t[3] > 0.5 && t[3] < 5;

export class Muro {
  readonly grupo = new THREE.Group(); private trazos: Trazo[]; private malla: THREE.InstancedMesh; private va = TARDA; private desde = 0; private total = 0; private ultimo = '';
  private s: Sitio; private k: Marco;
  constructor(s: Sitio, k: Marco, material: THREE.Material) {
    this.s = s; this.k = k; let mios: Trazo[] = []; try { const t = JSON.parse(localStorage.getItem(LLAVE) ?? '[]'); if (Array.isArray(t)) mios = t.filter(valido); } catch { /* sin memoria se empieza de cero */ } this.trazos = [...NACE, ...mios].slice(-CUPO);
    this.malla = new THREE.InstancedMesh(new THREE.BufferGeometry(), material, 1); this.malla.setMatrixAt(0, new THREE.Matrix4()); this.malla.name = 'muro libre'; this.malla.receiveShadow = true; this.grupo.add(this.malla); this.pintar();
  }
  private pintar() {
    const m = new Masa(); this.trazos.forEach(([n, x, z, w, g], i) => {
      const [u0, v0, u1, v1] = lamina(n), h = (w * Math.abs(v1 - v0)) / Math.abs(u1 - u0), nuevo = i === this.trazos.length - 1, a = nuevo ? N : 1, b = nuevo ? M : 1, c = Math.cos(g), s = Math.sin(g); this.desde = m.triangulos * 3;
      const P = (e: number, y: number) => { const u = (e - 0.5) * w, v = (y - 0.5) * h; return this.k.p(x + u * c - v * s, z + u * s + v * c, LIBRE.f + 0.012 + i * 0.0016); };
      // Quien pinta va y viene de arriba abajo: en ese orden van las celdas.
      for (let j = b - 1; j >= 0; j--) for (let q = 0; q < a; q++) { const o = (b - 1 - j) % 2 ? a - 1 - q : q, e0 = o / a, e1 = (o + 1) / a, y0 = j / b, y1 = (j + 1) / b, U = (e: number) => u0 + (u1 - u0) * e, V = (y: number) => v0 + (v1 - v0) * y; m.cara([P(e0, y0), P(e1, y0), P(e1, y1), P(e0, y1)], 'impreso', [1, 1, 1], { uv: [[U(e0), V(y0)], [U(e1), V(y0)], [U(e1), V(y1)], [U(e0), V(y1)]] }); }
    }); this.total = m.triangulos * 3;
    const g = m.geometria(); g.setAttribute('tinteA', new THREE.InstancedBufferAttribute(new Float32Array([1, 1, 1, -0.5]), 4)); g.setAttribute('tinteB', new THREE.InstancedBufferAttribute(new Float32Array([1, 1, 1, 0.5]), 4)); this.malla.geometry.dispose(); this.malla.geometry = g; this.malla.computeBoundingSphere();
  }
  ofrece(x: number, y: number, z: number): Oferta | undefined { const [u, f] = this.s.local([x, y]); return u > LIBRE.x0 && u < LIBRE.x1 && f > LIBRE.f && f < LIBRE.f + LIBRE.corre && Math.abs(z - this.s.z) < 1.2 ? { id: 'muro', texto: this.va < TARDA ? 'Pintando…' : 'Pintar el muro', lista: this.va >= TARDA } : undefined; }
  /** Deja una pieza frente a quien está parado ahí. */
  hacer(x: number, y: number): { titulo: string; dice: string; rumbo: number } {
    const [u] = this.s.local([x, y]), az = Math.random; let n = this.ultimo; while (n === this.ultimo) n = az() < 0.72 ? `bomba-${Math.floor(az() * 6)}` : `firma-${Math.floor(az() * 16)}`; this.ultimo = n; const bomba = n[0] === 'b', w = bomba ? 2.5 + az() * 0.9 : 1.2 + az() * 0.6, alto = bomba ? w / 2 : w * 0.93, r = (v: number) => Math.round(v * 1000) / 1000;
    this.trazos.push([n, r(Math.min(LIBRE.x1 - w / 2, Math.max(LIBRE.x0 + w / 2, u + (az() - 0.5) * 0.3))), r(Math.min(LIBRE.z1 - alto / 2, Math.max(LIBRE.z0 + alto / 2, 1.3 + az() * 0.9))), r(w), r((az() - 0.5) * 0.16)]); this.trazos = this.trazos.slice(-CUPO); this.va = 0; this.pintar(); this.mover(0);
    try { localStorage.setItem(LLAVE, JSON.stringify(this.trazos.filter((t) => !NACE.includes(t)))); } catch { /* en modo privado no se guarda */ }
    return { titulo: 'Muro libre', dice: 'Lo que pintes se queda aquí, debajo de lo que venga después.', rumbo: Math.atan2(-this.s.F[0], -this.s.F[1]) };
  }
  /** Cuánto falta para terminar, de 0 a 1. */ get pinta() { return this.va < TARDA ? 1 - this.va / TARDA : 0; }
  mover(dt: number) { if (this.va >= TARDA && dt) return; this.va += dt; const e = Math.min(1, this.va / TARDA), cara = 6, q = this.total - this.desde; this.malla.geometry.setDrawRange(0, e >= 1 ? Infinity : this.desde + Math.floor((q * e) / cara) * cara); }
}
