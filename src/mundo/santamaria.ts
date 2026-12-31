// Plaza de La Santamaría: dónde va cada gajo, por dónde se entra al ruedo, qué se pisa y qué estorba. No dibuja nada.
import type { Plan, Point, Ring } from './plano.ts';

export const ID = 'plaza-toros';
/** La puerta grande mira al Parque de la Independencia. Grados desde el norte. */
const RUMBO = 245, RAD = Math.PI / 180;
export const GAJOS = 36, APOTEMA = 46 * Math.cos(5 * RAD), RUEDO = 24, ANDEN = 49.4;
/** Medio ancho del túnel, su cielo raso y hasta dónde llega a cielo abierto. `NICHO`: desde ahí el paso se ensancha para que quepan las hojas de la puerta. */
export const PASO = 2.1, CIELO = 4.9, ABIERTO = 30.005, NICHO = 42.2, MEDIA_PUERTA = 2.46;
/** Gradas: primera huella, contrahuella y fondo de cada una. */
export const GRADA = { desde: 24.005, fondo: 0.75, alto: 0.4373, z0: 2.19, n: 24 };
/** Escalera del túnel a las gradas: ocupa el costado derecho de quien entra. */
export const ESCALERA = { x0: 1, x1: PASO, abajo: 30.6, arriba: 25.505, z: 2.63, pasos: 13 };

export const huella = (r: number) => GRADA.z0 + GRADA.alto * Math.max(0, Math.min(GRADA.n - 1, Math.floor((r - GRADA.desde) / GRADA.fondo)));
export type Plaza = { centro: Point; z: number; /** Del centro hacia la puerta y hacia la derecha de quien la mira de frente. */ F: Point; U: Point; punto(x: number, f: number): Point; local(p: Point): [x: number, f: number] };
export function plaza(plan: Plan): Plaza | undefined {
  const l = plan.places.find((p) => p.id === ID); if (!l) return undefined; const [cx, cy] = l.pos, F: Point = [Math.sin(RUMBO * RAD), Math.cos(RUMBO * RAD)], U: Point = [-F[1], F[0]];
  return { centro: l.pos, z: plan.terrain.crudo(cx, cy) + 0.21, F, U, punto: (x, f) => [cx + U[0] * x + F[0] * f, cy + U[1] * x + F[1] * f], local: ([x, y]) => [(x - cx) * U[0] + (y - cy) * U[1], (x - cx) * F[0] + (y - cy) * F[1]] };
}
/** Altura del escalón que se pisa a `f` metros del centro. */
export const peldano = (f: number) => { const { abajo, arriba, z, pasos } = ESCALERA; return f >= abajo ? 0 : f <= arriba ? z : z * (Math.ceil(((abajo - f) / (abajo - arriba)) * pasos) / pasos); };
/** Piso de la plaza sobre su cota, o nada si el punto queda por fuera. */
export function pisoEn(x: number, f: number): number | undefined {
  const r = Math.hypot(x, f); if (r > ANDEN) return undefined; if (f > 20 && Math.abs(x) < PASO) return x > ESCALERA.x0 && f > 24.7 ? peldano(f) : 0.02;
  if (r > APOTEMA - 1.7) return 0; return r < GRADA.desde ? 0.04 : r < 42.005 ? huella(r) : 12.22;
}
export type Tope = { ring: Ring; top: number; base?: number };
/** Muros, barrera y barandas que frenan a quien camina. */
export function topes(q: Plaza): Tope[] {
  const out: Tope[] = [], rect = (x0: number, x1: number, f0: number, f1: number, top: number, base?: number) => out.push({ ring: [q.punto(x0, f0), q.punto(x1, f0), q.punto(x1, f1), q.punto(x0, f1)], top: q.z + top, ...(base === undefined ? {} : { base: q.z + base }) });
  const P = (r: number, a: number): Point => q.punto(r * Math.sin(a), r * Math.cos(a)), arco = (r0: number, r1: number, j: number, top: number) => { const a = (j - 0.5) * 10 * RAD, b = (j + 0.5) * 10 * RAD; out.push({ ring: [P(r0, a), P(r0, b), P(r1, b), P(r1, a)], top: q.z + top }); };
  for (let j = 1; j < GAJOS; j++) { arco(43.4, 46.3, j, 15); arco(RUEDO - 0.15, RUEDO + 0.05, j, 1.8); arco(41.64, 41.84, j, 13.1); }
  for (const s of [-1, 1]) { const lado = (a: number, b: number, f0: number, f1: number, top: number, base?: number) => rect(Math.min(s * a, s * b), Math.max(s * a, s * b), f0, f1, top, base); lado(MEDIA_PUERTA + 0.05, 5.7, NICHO, 47.6, 21); if (s < 0) lado(PASO, PASO + 0.22, RUEDO, NICHO, 14); else { lado(PASO, PASO + 0.22, RUEDO, 24.7, 14); lado(PASO, PASO + 0.22, 25.6, NICHO, 14); } }
  rect(ESCALERA.x0 - 0.1, ESCALERA.x0, 24.6, 30.2, 3.7); rect(ESCALERA.x0, PASO, 24.55, 24.68, 3.7);
  // Encima del túnel nadie pasa: las gradas quedan cortadas por sus barandas.
  rect(-PASO - 0.2, PASO + 0.2, ABIERTO, 44, 14, CIELO - 0.4); rect(-MEDIA_PUERTA, MEDIA_PUERTA, 44, 47, 18, CIELO); return out;
}
