// Flora de Bogotá: arma cada árbol con su esqueleto (tronco, ramas y ramitas) y le cuelga de cada ramita un ramillete pintado.
import * as THREE from 'three';
import { seeded } from '../mundo/plano.ts';
import { casilla, type Ramo } from './hojas.ts';

export type Species = 'urapan' | 'caucho' | 'nogal' | 'sietecueros' | 'chicala' | 'pimiento' | 'cerezo' | 'eucalipto' | 'pino' | 'cipres' | 'sauce' | 'acacia' | 'palma' | 'yuca' | 'frailejon' | 'mata' | 'flores' | 'junco';
/** `talla`: cuánto mide en el juego frente al esqueleto. `sube`: cuánto se paran los ramilletes. */
type Ficha = { formas: string[]; ramo: Ramo; talla: number; largo: number; ancho: number; liso?: number; cae?: number; sube?: number };
export const FLORA: Record<Species, Ficha> = {
  urapan: { formas: ['urapan_1', 'urapan_2'], ramo: 'urapan', talla: 0.82, largo: 1.75, ancho: 1.7 },
  caucho: { formas: ['caucho'], ramo: 'caucho', talla: 0.8, largo: 1.25, ancho: 1.2 },
  nogal: { formas: ['nogal'], ramo: 'nogal', talla: 0.78, largo: 1.9, ancho: 1.75 },
  sietecueros: { formas: ['sietecueros'], ramo: 'sietecueros', talla: 1.1, largo: 2, ancho: 2 },
  chicala: { formas: ['chicala'], ramo: 'chicala', talla: 1.15, largo: 2.1, ancho: 2.1 },
  pimiento: { formas: ['falso_pimiento'], ramo: 'pimiento', talla: 1.05, largo: 1.55, ancho: 1.25, cae: 0.5 },
  cerezo: { formas: ['cerezo'], ramo: 'cerezo', talla: 1.1, largo: 2.05, ancho: 2 },
  eucalipto: { formas: ['eucalipto_1', 'eucalipto_2'], ramo: 'eucalipto', talla: 0.86, largo: 2.1, ancho: 1.8, liso: 2, cae: 0.35 },
  pino: { formas: ['pino'], ramo: 'pino', talla: 0.84, largo: 1.12, ancho: 1.05 },
  cipres: { formas: ['cipres'], ramo: 'cipres', talla: 0.8, largo: 0.92, ancho: 0.95, sube: 1.5, cae: -0.25 },
  sauce: { formas: ['sauce'], ramo: 'sauce', talla: 0.95, largo: 1.3, ancho: 1.05, cae: 0.2 },
  acacia: { formas: ['acacia'], ramo: 'acacia', talla: 0.86, largo: 1.9, ancho: 1.8 },
  palma: { formas: ['palma'], ramo: 'palma', talla: 1, largo: 1, ancho: 1 },
  yuca: { formas: ['yuca'], ramo: 'espada', talla: 1, largo: 1, ancho: 1 },
  frailejon: { formas: ['frailejon_1', 'frailejon_2', 'frailejon_3'], ramo: 'espada', talla: 1.05, largo: 1, ancho: 1 },
  mata: { formas: ['mata'], ramo: 'mata', talla: 1, largo: 1, ancho: 1 },
  flores: { formas: ['flores'], ramo: 'jardin', talla: 1, largo: 1, ancho: 1 },
  junco: { formas: ['junco'], ramo: 'espada', talla: 1, largo: 1, ancho: 1 },
};

type Hueso = { cerca: Malla; lejos: Malla; ramitas: Float32Array; alto: number };
type Malla = { v: Float32Array; ix: Uint32Array };
export type Esqueletos = Map<string, Hueso>;
export async function cargarFlora(): Promise<Esqueletos> {
  const r = await fetch(`${import.meta.env.BASE_URL}arte/flora.bin`); if (!r.ok) throw new Error('No se pudo cargar la flora'); const b = await r.arrayBuffer(), [n, m] = new Uint32Array(b, 0, 2);
  const cabeza = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 8, n))) as Record<string, { cerca: number[][]; lejos: number[][]; ramitas: number[]; alto: number }>, num = new Float32Array(b, 8 + n, m), ix = new Uint32Array(b, 8 + n + m * 4);
  const malla = ([[a, l], [c, k]]: number[][]): Malla => ({ v: num.subarray(a, a + l), ix: ix.subarray(c, c + k) });
  return new Map(Object.entries(cabeza).map(([id, q]) => [id, { cerca: malla(q.cerca), lejos: malla(q.lejos), ramitas: num.subarray(q.ramitas[0], q.ramitas[0] + q.ramitas[1]), alto: q.alto }]));
}

/** `piel`: u y v de la corteza en metros y su clase (0 hoja, 1 rugosa, 2 lisa que se descascara, 3 anillada, 4 hoja modelada). */
class Tejido {
  position: number[] = []; normal: number[] = []; uv: number[] = []; color: number[] = []; sway: number[] = []; piel: number[] = []; ix: number[] = [];
  punto(p: THREE.Vector3, n: THREE.Vector3, uv: [number, number], c: [number, number, number], sway: number, piel: [number, number, number] = [0, 0, 0]) { this.position.push(p.x, p.y, p.z); this.normal.push(n.x, n.y, n.z); this.uv.push(...uv); this.color.push(...c); this.sway.push(sway); this.piel.push(...piel); return this.sway.length - 1; }
  cuadro(a: number, b: number, c: number, d: number) { this.ix.push(a, b, c, a, c, d); }
  geometria() { const g = new THREE.BufferGeometry(); for (const [k, n] of [['position', 3], ['normal', 3], ['uv', 2], ['color', 3], ['sway', 1], ['piel', 3]] as const) g.setAttribute(k, new THREE.Float32BufferAttribute(this[k], n)); g.setIndex(this.ix); return g; }
}
/** Punto opaco de la lámina: lo usan los troncos para que su sombra no salga agujereada. */
export const OPACO: [number, number] = [0.0006, 0.9994];
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

function madera(t: Tejido, m: Malla, clase: number, escala: number, alto: number) {
  const de = t.sway.length; for (let i = 0; i < m.v.length; i += 11) { const v = m.v.subarray(i, i + 11), y = v[1] * escala; t.punto(V(v[0] * escala, y, v[2] * escala), V(v[3], v[4], v[5]), OPACO, [v[8], v[9], v[10]], clase === 4 ? 0.05 + y * 0.05 : (Math.max(0, y) / alto) ** 2 * 0.22, [v[6] * escala, v[7] * escala, clase]); }
  for (const i of m.ix) t.ix.push(de + i);
}
/** Tira de follaje desde el arranque: `paso` tramos que se van doblando hacia abajo. */
function tira(t: Tejido, ramo: Ramo, de: THREE.Vector3, hacia: THREE.Vector3, lado: THREE.Vector3, largo: number, ancho: number, paso: number, cae: number, normal: (p: THREE.Vector3) => THREE.Vector3, tono: (p: THREE.Vector3, k: number) => [number, number, number], vaiven: number, voltea = false) {
  const [u0, v0, s] = casilla(ramo), dir = hacia.clone(), p = de.clone(), fila: number[][] = [];
  for (let i = 0; i <= paso; i++) { const k = i / paso; fila.push([-1, 1].map((w) => { const q = p.clone().addScaledVector(lado, (w * ancho) / 2); return t.punto(q, normal(q), [u0 + s * (voltea ? 0.5 - w / 2 : 0.5 + w / 2), v0 + s * k], tono(q, k), vaiven * (0.55 + 0.45 * k)); })); dir.y -= cae / paso; p.addScaledVector(dir.normalize(), largo / paso); }
  for (let i = 0; i < paso; i++) t.cuadro(fila[i][0], fila[i][1], fila[i + 1][1], fila[i + 1][0]);
}
/** Lado de una tira: perpendicular a su dirección y girado `a` alrededor de ella. */
const costado = (dir: THREE.Vector3, a: number) => { const e = Math.abs(dir.y) > 0.95 ? V(1) : V(0, 1), x = V().crossVectors(dir, e).normalize(), y = V().crossVectors(dir, x); return x.multiplyScalar(Math.cos(a)).addScaledVector(y, Math.sin(a)); };

function arbol(t: Tejido, h: Hueso, f: Ficha, cerca: boolean, azar: () => number) {
  const e = f.talla, r = h.ramitas, n = r.length / 6; madera(t, cerca ? h.cerca : h.lejos, f.liso ?? 1, e, h.alto * e); if (!n) return;
  const lo = V(9e9, 9e9, 9e9), hi = V(-9e9, -9e9, -9e9); for (let i = 0; i < r.length; i += 3) { const p = V(r[i], r[i + 1], r[i + 2]).multiplyScalar(e); lo.min(p); hi.max(p); }
  const centro = lo.clone().add(hi).multiplyScalar(0.5), radio = hi.clone().sub(lo).multiplyScalar(0.5); centro.y -= radio.y * 0.25; const fuera = (p: THREE.Vector3) => p.clone().sub(centro).divide(radio);
  const normal = (p: THREE.Vector3) => { const q = fuera(p); q.y += 0.25; return q.normalize(); };
  // Adentro de la copa y por debajo llega menos luz; las puntas quedan más claras.
  const base = V(1, 1, 1), tono = (p: THREE.Vector3, k: number): [number, number, number] => { const q = fuera(p), l = THREE.MathUtils.clamp(0.14 + Math.min(1, q.length()) * 0.66 + q.y * 0.2 + k * 0.14, 0.2, 1.14); return [base.x * l, base.y * l, base.z * (l * 0.86 + 0.13)]; };
  for (let i = 0; i < n; i++) {
    const a = V(...r.subarray(i * 6, i * 6 + 3)).multiplyScalar(e), b = V(...r.subarray(i * 6 + 3, i * 6 + 6)).multiplyScalar(e), dir = b.clone().sub(a), l = dir.length(); dir.normalize(); if (dir.y > -0.2) dir.y += 0.12; dir.y += f.sube ?? 0; dir.normalize();
    const largo = l * f.largo * (0.88 + azar() * 0.3) * (cerca ? 1 : 1.12), ancho = l * f.ancho * (0.9 + azar() * 0.25) * (cerca ? 1 : 1.18), giro = azar() * 3.14, viento = 0.32 + a.y * 0.035; base.set(0.92 + azar() * 0.18, 0.94 + azar() * 0.12, 0.9 + azar() * 0.16);
    a.addScaledVector(dir, -l * 0.12); for (let k = 0; k < (cerca ? 2 : 1); k++) tira(t, f.ramo, a, dir, costado(dir, giro + k * (1.3 + azar() * 0.5)), largo, ancho, cerca ? 2 : 1, f.cae ?? 0.28, normal, tono, viento, azar() < 0.5);
  }
}
/** Tronco torneado para las palmas, que el juego arma por su cuenta. */
function tallo(t: Tejido, eje: [y: number, r: number, x?: number][], lados: number, color: [number, number, number], clase: number, alto: number) {
  let v = 0; const filas = eje.map(([y, r, x = 0], j) => { if (j) v += y - eje[j - 1][0]; return Array.from({ length: lados + 1 }, (_, i) => { const a = (i / lados) * Math.PI * 2; return t.punto(V(x + Math.cos(a) * r, y, Math.sin(a) * r), V(Math.cos(a), 0.05, Math.sin(a)), OPACO, color, (Math.max(0, y) / alto) ** 2 * 0.3, [(i / lados) * r * 6.28, v, clase]); }); });
  for (let j = 1; j < filas.length; j++) for (let i = 0; i < lados; i++) t.cuadro(filas[j - 1][i], filas[j][i], filas[j][i + 1], filas[j - 1][i + 1]);
}
function palma(t: Tejido, cerca: boolean, azar: () => number) {
  const h = 14; tallo(t, [[-0.4, 0.3], [0.5, 0.2], [h * 0.5, 0.17, 0.12], [h - 0.6, 0.15, 0.05], [h, 0.2]], cerca ? 12 : 6, [0.74, 0.71, 0.65], 3, h); const n = cerca ? 26 : 13;
  for (let i = 0; i < n; i++) {
    const a = i * 2.4 + azar() * 0.3, k = i / n, dir = V(Math.cos(a), 1.15 - k * 1.55, Math.sin(a)).normalize(), lado = V(-Math.sin(a), 0, Math.cos(a)), de = V(0.05 + Math.cos(a) * 0.12, h - 0.1 - k * 0.3, Math.sin(a) * 0.12), seca = k > 0.88 ? 0.55 : 1;
    // Cada hoja va en V: dos mitades inclinadas que se tocan en el nervio.
    for (const s of cerca ? [0.42, -0.42] : [0]) tira(t, 'palma', de, dir, lado.clone().add(V(0, s, 0)).normalize(), 2.9 + azar() * 0.5, 1.5, cerca ? 6 : 3, 1.5 + k * 0.5, (p) => p.clone().sub(V(0, h - 1.7, 0)).normalize(), (_, q) => { const l = 0.72 + q * 0.35 + (1 - k) * 0.12; return [l * (seca < 1 ? 1.35 : 1), l * (seca < 1 ? 0.95 : 1), l * seca]; }, 0.5 + azar() * 0.2);
  }
}
/** Rosetas de hojas en espada sobre varios tallos cortos. */
function yuca(t: Tejido, cerca: boolean, azar: () => number) {
  for (const [x, z, h] of [[0, 0, 3], [0.42, 0.2, 2.1], [-0.3, 0.32, 1.5]]) { tallo(t, [[-0.3, 0.17, x * 0.6], [h * 0.5, 0.1, x * 0.8], [h, 0.09, x]].map(([y, r, q]) => [y, r, q]), cerca ? 8 : 5, [0.5, 0.42, 0.34], 1, 3.6); const c = V(x, h, 0), n = cerca ? 12 : 6; void z; for (let i = 0; i < n; i++) { const a = i * 2.4, k = i / n, dir = V(Math.cos(a), 1.5 - k * 2, Math.sin(a)).normalize(); tira(t, 'espada', c, dir, costado(dir, azar() * 0.6), 0.95 + azar() * 0.2, 0.9, 2, 0.35, (p) => p.clone().sub(c).add(V(0, 0.3, 0)).normalize(), (_, q) => { const l = 0.66 + q * 0.4; return [l, l, l]; }, 0.3); } }
}
function arbusto(t: Tejido, ramo: Ramo, cerca: boolean, azar: () => number, r: number, alto: number, tarjeta: number, cuantas: number) {
  const c = V(0, alto * 0.18, 0), n = cerca ? cuantas : Math.ceil(cuantas * 0.4);
  for (let i = 0; i < n; i++) { const a = i * 2.4 + azar(), k = Math.sqrt((i + 0.5) / n), dir = V(Math.cos(a) * k * 1.1, 1.05 - k * 0.72, Math.sin(a) * k * 1.1).normalize(), de = V(Math.cos(a) * r * k * 0.42, -0.06, Math.sin(a) * r * k * 0.42), l = tarjeta * (0.82 + azar() * 0.36) * (cerca ? 1 : 1.2), v = 0.9 + azar() * 0.2; tira(t, ramo, de, dir, costado(dir, azar() * 3.14), l, l * 1.05, cerca ? 2 : 1, 0.45, (p) => { const q = p.clone().sub(c).divide(V(r, alto, r)); q.y += 0.3; return q.normalize(); }, (p, q) => { const m = (0.42 + Math.min(1, p.y / alto) * 0.42 + q * 0.2) * v; return [m, m, m]; }, 0.24); }
}
function junco(t: Tejido, cerca: boolean, azar: () => number) { const total = cerca ? 17 : 5; for (let i = 0; i < total; i++) { const a = i * 2.4, d = Math.sqrt(i / total) * 0.5, dir = V(Math.cos(a) * 0.13, 1, Math.sin(a) * 0.13).normalize(), h = 1.1 + azar() * 0.75, seco = azar() < 0.22 ? 1 : 0; tira(t, 'espada', V(Math.cos(a) * d, -0.1, Math.sin(a) * d), dir, costado(dir, azar() * 3.14), h, cerca ? 0.36 : 0.75, 2, 0.16, (p) => V(p.x, 0.9, p.z).normalize(), (_, q) => { const l = 0.5 + q * 0.5; return [l * (1.02 + seco * 0.5), l * (0.95 + seco * 0.08), l * (0.72 - seco * 0.1)]; }, 0.45); } }

/** Arma una forma en su versión de cerca o de media distancia. */
export function forma(huesos: Esqueletos, especie: Species, variante: string, cerca: boolean) {
  const t = new Tejido(), f = FLORA[especie], azar = seeded(300 + [...variante].reduce((a, c) => a * 7 + c.charCodeAt(0), 0) % 9973);
  if (variante === 'palma') palma(t, cerca, azar); else if (variante === 'yuca') yuca(t, cerca, azar); else if (variante === 'junco') junco(t, cerca, azar);
  else if (variante === 'mata') arbusto(t, 'mata', cerca, azar, 0.9, 0.95, 0.92, 26); else if (variante === 'flores') arbusto(t, 'jardin', cerca, azar, 0.75, 0.85, 0.84, 22);
  else { const h = huesos.get(variante); if (!h) throw new Error(`Falta el esqueleto de ${variante}`); if (especie === 'frailejon') madera(t, cerca ? h.cerca : h.lejos, 4, f.talla, h.alto); else arbol(t, h, f, cerca, azar); }
  return t.geometria();
}
