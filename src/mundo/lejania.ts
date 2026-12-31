// Lejanía: el relieve sigue más allá del mapa. La Sabana al norte, el páramo al sur y al oriente, y los montes que bajan a tierra caliente al occidente.
import * as THREE from 'three';
import { landMaterial } from '../arte/materia.ts';
import type { Spot } from '../arte/arboles.ts';
import { seeded, type Plan, type Point } from './plano.ts';

/** Distancias de cada anillo al borde: juntos cerca, donde se mira de frente, y sueltos lejos. */
const ANILLOS = [0, 14, 34, 64, 105, 160, 235, 340, 480, 680, 960, 1400, 2100, 3200, 5000, 7800];
const suave = (v: number) => { const k = Math.max(0, Math.min(1, v)); return k * k * (3 - 2 * k); };
const azar = (i: number, j: number) => { const v = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return v - Math.floor(v); };
const ruido = (x: number, y: number) => { const i = Math.floor(x), j = Math.floor(y), u = suave(x - i), v = suave(y - j); return (azar(i, j) * (1 - u) + azar(i + 1, j) * u) * (1 - v) + (azar(i, j + 1) * (1 - u) + azar(i + 1, j + 1) * u) * v; };
/** Filos de montaña: donde el ruido cruza la mitad queda la cuerda. */
const filo = (x: number, y: number) => { let s = 0, k = 0.6, f = 1; for (let o = 0; o < 4; o++) { s += (1 - Math.abs(ruido(x * f + o * 17, y * f - o * 9) * 2 - 1)) * k; f *= 2.1; k *= 0.42; } return s; };

export function lejania(plan: Plan, color: (x: number, y: number, z: number, slope: number) => [number, number, number]) {
  const t = plan.terrain, x0 = t.x0, y0 = t.y0, x1 = x0 + (t.columns - 1) * t.step, y1 = y0 + (t.rows - 1) * t.step;
  const lejos = (x: number, y: number) => {
    const oriente = suave((x - 1500) / 1500), sur = suave((-2700 - y) / 900) * suave((x + 2900) / 900), occidente = suave((x0 + 500 - x) / 900), alto = Math.max(oriente, sur), norte = suave((y - y1 + 300) / 1600);
    return 24 + alto * 300 + occidente * 70 + (filo(x / 1500, y / 1500) - 0.55) * (60 + alto * 210 + occidente * 170 + norte * 60);
  };
  const altura = (x: number, y: number) => {
    const cx = Math.max(x0, Math.min(x1, x)), cy = Math.max(y0, Math.min(y1, y)), d = Math.hypot(x - cx, y - cy), borde = t.height(cx, cy); if (d < 0.01) return borde;
    return borde + (lejos(x, y) - borde) * suave(d / 1500) + (filo(x / 260, y / 260) - 0.6) * 34 * suave(d / 420) * suave((borde - 20) / 120);
  };

  // Un punto cada paso del terreno, para que el borde case vértice con vértice.
  const orilla: Point[] = []; const { columns: C, rows: R, step } = t;
  for (let c = 0; c < C - 1; c++) orilla.push([x0 + c * step, y0]); for (let r = 0; r < R - 1; r++) orilla.push([x1, y0 + r * step]);
  for (let c = C - 1; c > 0; c--) orilla.push([x0 + c * step, y1]); for (let r = R - 1; r > 0; r--) orilla.push([x0, y0 + r * step]);
  const n = orilla.length, radio = 1600, hacia = orilla.map(([x, y]): Point => { const dx = x - Math.max(x0 + radio, Math.min(x1 - radio, x)), dy = y - Math.max(y0 + radio, Math.min(y1 - radio, y)), s = Math.hypot(dx, dy); return [dx / s, dy / s]; });
  const position = new Float32Array(n * ANILLOS.length * 3), normal = new Float32Array(position.length), tinte = new Float32Array(position.length), index: number[] = [];
  ANILLOS.forEach((d, a) => orilla.forEach((p, i) => {
    const x = p[0] + hacia[i][0] * d, y = p[1] + hacia[i][1] * d, z = altura(x, y), e = 5 + d * 0.05, gx = (altura(x + e, y) - altura(x - e, y)) / (2 * e), gy = (altura(x, y + e) - altura(x, y - e)) / (2 * e), s = Math.hypot(gx, gy, 1), k = (a * n + i) * 3;
    position.set([x, z, -y], k); normal.set([-gx / s, 1 / s, gy / s], k); tinte.set(color(x, y, z, Math.hypot(gx, gy)), k);
    if (a) { const j = (i + 1) % n, q = (a - 1) * n + i, r = (a - 1) * n + j, u = a * n + i, v = a * n + j; index.push(q, u, r, r, u, v); }
  }));
  const geometry = new THREE.BufferGeometry(); geometry.setAttribute('position', new THREE.BufferAttribute(position, 3)); geometry.setAttribute('normal', new THREE.BufferAttribute(normal, 3)); geometry.setAttribute('color', new THREE.BufferAttribute(tinte, 3)); geometry.setIndex(index);
  const mesh = new THREE.Mesh(geometry, landMaterial()); mesh.name = 'lejania';

  // El monte y los frailejones tampoco se cortan en la raya.
  const next = seeded(8821), arboles: Spot[] = [];
  for (let i = 0; i < 26000; i++) {
    const k = Math.floor(next() * n), d = Math.pow(next(), 1.5) * 620 + 1, x = orilla[k][0] + hacia[k][0] * d, y = orilla[k][1] + hacia[k][1] * d, z = altura(x, y), dado = next(), talla = next(), pendiente = Math.hypot(altura(x + 6, y) - altura(x - 6, y), altura(x, y + 6) - altura(x, y - 6)) / 12;
    if (z > 130 && azar(i, 5) < (-2150 - y) / 420) { if (pendiente < 0.7) arboles.push({ x, y, z, size: 0.7 + talla * 0.8, kind: 'frailejon' }); continue; }
    if (pendiente > 1.25 || dado > Math.min(0.95, Math.max(0, pendiente - 0.12) * 2.2 + Math.max(0, z - 120) / 400) + 0.03) continue;
    arboles.push({ x, y, z, size: 0.9 + talla * 0.9, kind: next() < 0.55 ? 'eucalipto' : 'urapan' });
  }
  return { mesh, arboles, altura };
}
