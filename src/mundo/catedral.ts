// La Catedral Primada con la casa del Cabildo y el Sagrario: dónde queda cada cosa, qué se pisa y qué estorba. No dibuja nada.
import type { Plan, Point, Ring } from './plano.ts';

export const ID = 'catedral-primada';
/** El eje de la Catedral no es el del lote: a la derecha caben el Cabildo y el Sagrario. */
const CORRE = -9.3, FRENTE = 31;
/** Explanada a la altura de las puertas y gradas que se pierden en la loma de la Plaza. */
export const ATRIO = { x0: -22.3, x1: 41.2, vuelo: 6.4, huella: 0.36, alza: 0.155, n: 15, loma: 0.24 };
/** Lo que se recorre por dentro: medio ancho de las naves, columnas, muros y fondo. */
export const NAVE = { medio: 12.1, columna: 5.225, puerta: 1.86, muro: -1.72, hasta: -37, coro: 5.77, fin: -50.36, fondo: -61.5, ancho: 21.5, crucero: -32.3 };
export const EJES = [-2.3, -8.5, -14.7, -20.9, -27.1, -37.5, -43.7, -49.9];
/** Tres gradas del presbiterio, de abajo hacia arriba. */
export const CORO = { alto: 0.48, gradas: [-36.3, -36.66, -37.02], medio: 4.3, pie: -36.6 };
export const MESA = { f: NAVE.fin + 3.4, ancho: 4.4, fondo: 2.6, alto: 0.12 };
export const BANCAS = { x: 2.55, f: -5.6, paso: 1.18, n: 17 };
export const VECINOS = { cabildo: 25.5, sagrario: 34.9 };
/** Salientes del zócalo: de dónde a dónde y cuánto se asoma. */
const ZOCALO: [number, number, number][] = [[1.87, 3.7, 0.36], [3.7, 7.35, 0.66], [7.35, 11.8, 0.16], [11.8, 15.7, 0.44], [15.7, 18.6, 0.16], [18.6, 20.85, 0.44], [20.85, 21.5, 0.16]];

export type Tope = { ring: Ring; top: number; base?: number };
/** Piso hecho a mano sobre la cota cero, o nada si ahí manda la loma. */
export function pisoEn(x: number, f: number): number | undefined {
  const w = Math.abs(x), a = ATRIO;
  if (f > 0) { if (x < a.x0 || x > a.x1) return undefined; const g = Math.ceil((f - a.vuelo) / a.huella - 1e-6); return g > a.n ? undefined : -Math.max(0, g) * a.alza; }
  if (f > NAVE.muro) return w < NAVE.puerta ? 0 : f > -0.7 && x > a.x0 && x < a.x1 ? 0 : undefined;
  if (f > NAVE.hasta) { if (w > NAVE.medio) return undefined; if (w > CORO.medio) return f < CORO.pie && w < NAVE.coro ? CORO.alto : 0; return CORO.gradas.filter((g) => f < g).length * 0.16; }
  if (f < NAVE.fin - 1 || w > NAVE.coro) return undefined;
  return CORO.alto + (w < MESA.ancho / 2 && Math.abs(f - MESA.f) < MESA.fondo / 2 ? MESA.alto : 0);
}

/** Muros, columnas, bancas y altares, con su altura sobre la cota cero. */
export function topesLocales(): Tope[] {
  const out: Tope[] = [], pon = (x0: number, x1: number, f0: number, f1: number, top: number, base?: number) => out.push({ ring: [[Math.min(x0, x1), Math.min(f0, f1)], [Math.max(x0, x1), Math.min(f0, f1)], [Math.max(x0, x1), Math.max(f0, f1)], [Math.min(x0, x1), Math.max(f0, f1)]], top, ...(base === undefined ? {} : { base }) });
  const redondo = (x: number, f: number, r: number, top: number, base?: number) => out.push({ ring: Array.from({ length: 10 }, (_, i): Point => [x + r * Math.cos(i * 0.6283), f + r * Math.sin(i * 0.6283)]), top, ...(base === undefined ? {} : { base }) });
  const N = NAVE;
  for (const s of [-1, 1]) {
    // Frente: el zócalo con sus resaltos, la portada y las hojas abiertas de la puerta mayor.
    for (const [a, b, f] of ZOCALO) pon(s * a, s * b, N.muro, f, 17); pon(s * 2.46, s * 3.38, 0, 1.0, 9); pon(s * 1.75, s * 1.87, -3.52, N.muro, 6.5); redondo(s * 3.3, N.muro - 0.62, 0.42, 1.02);
    // Naves laterales: capillas con reja, torre, pilastras y brazos del crucero.
    pon(s * 12.24, s * N.ancho, N.fondo, N.muro, 15); for (const e of EJES.slice(0, 5)) pon(s * 11.62, s * 12.3, e - 0.62, e + 0.62, 10); pon(s * 11.02, s * 12.3, -6.8, -4, 2.5);
    pon(s * 5.75, s * 6.83, -27.6, -26.65, 13); pon(s * 11.02, s * 12.3, -27.6, -26.65, 13); pon(s * N.medio, s * 12.3, -37, -27.6, 13);
    pon(s * 5.75, s * N.ancho, N.fondo, N.hasta, 15); pon(s * 6.72, s * 11.13, N.hasta, -35.55, 7);
    // Columnas y sillería del coro.
    for (const e of EJES) redondo(s * N.columna, e, 0.88, 10); for (const f of [-40.6, -46.8]) pon(s * 4.72, s * 5.8, f - 2.58, f + 2.58, 4.8);
    pon(s * 3.3, s * 6, N.fin - 3, N.fin, 15); redondo(s * 1.75, MESA.f, 0.13, 2.2);
    for (let i = 0; i < BANCAS.n; i++) pon(s * BANCAS.x - 1.65, s * BANCAS.x + 1.65, BANCAS.f - i * BANCAS.paso - 0.22, BANCAS.f - i * BANCAS.paso + 0.3, 0.95);
  }
  pon(-3.3, 3.3, N.fondo, N.fin - 0.7, 14); pon(-1.45, 1.45, MESA.f - 0.55, MESA.f + 0.55, 1.75); redondo(3.55, MESA.f + 1.1, 0.4, 1.9); redondo(-3.7, MESA.f - 0.9, 0.52, 2.6);
  // Cabildo y Sagrario, con las columnas de su portada.
  const { cabildo: c, sagrario: g } = VECINOS; pon(c - 4, c + 4, -30, 0.13, 14); pon(g - 5.35, g + 5.35, -38, 0.02, 20); for (const s of [-1, 1]) pon(g + s * 1.56, g + s * 2.4, 0, 0.7, 7);
  // Paredes del atrio y de sus gradas: desde abajo frenan, desde arriba se puede saltar.
  for (const [x, d] of [[ATRIO.x0, 0.16], [ATRIO.x1, -0.16]]) { pon(x, x + d, -0.8, ATRIO.vuelo, 0); for (let i = 0; i < ATRIO.n; i++) pon(x, x + d, ATRIO.vuelo + i * ATRIO.huella, ATRIO.vuelo + (i + 1) * ATRIO.huella, -(i + 1) * ATRIO.alza); }
  pon(ATRIO.x0, -21.2, -0.85, -0.65, 0);
  // Baranda del costado, donde el atrio queda en alto sobre la calle.
  pon(ATRIO.x1 - 0.16, ATRIO.x1 + 0.08, -0.6, ATRIO.vuelo, 1); pon(ATRIO.x1 - 0.34, ATRIO.x1 + 0.12, ATRIO.vuelo - 0.3, ATRIO.vuelo + 0.16, 1.2);
  return out;
}

export type Catedral = { z: number; punto(x: number, f: number): Point; local(p: Point): Point; F: Point; U: Point };
const hechas = new WeakMap<object, Catedral>();
export function catedral(plan: Plan): Catedral | undefined {
  const l = plan.places.find((p) => p.id === ID); if (!l) return undefined; const ya = hechas.get(plan); if (ya) return ya;
  const g = (l.giro * Math.PI) / 180, F: Point = [-Math.cos(g), Math.sin(g)], U: Point = [-Math.sin(g), -Math.cos(g)], [px, py] = l.pos, cx = px + U[0] * CORRE + F[0] * FRENTE, cy = py + U[1] * CORRE + F[1] * FRENTE;
  const punto = (x: number, f: number): Point => [cx + U[0] * x + F[0] * f, cy + U[1] * x + F[1] * f];
  // El atrio queda un poco por encima del punto más alto de la Plaza frente a él.
  const z = Math.max(...Array.from({ length: 9 }, (_, i) => plan.terrain.crudo(...punto(ATRIO.x0 + ((ATRIO.x1 - ATRIO.x0) * i) / 8, 1)))) + 0.92;
  const c: Catedral = { z, punto, F, U, local: ([x, y]) => [(x - cx) * U[0] + (y - cy) * U[1], (x - cx) * F[0] + (y - cy) * F[1]] }; hechas.set(plan, c); return c;
}
export const topes = (c: Catedral): Tope[] => topesLocales().map((t) => ({ ring: t.ring.map((p) => c.punto(...p)), top: c.z + t.top, ...(t.base === undefined ? {} : { base: c.z + t.base }) }));
const caja = (x0: number, x1: number, f0: number, f1: number): Ring => [[x0, f0], [x1, f0], [x1, f1], [x0, f1]];
/** Bajo la iglesia la loma pasa por encima del piso: ahí el suelo de la ciudad deja el hueco. */
export const huecoDe = (plan: Plan): Ring[] => { const c = catedral(plan); return c ? [caja(-21.3, 21.3, -61.2, -0.8).map((p) => c.punto(...p))] : []; };
/** Lo que se camina: el atrio con sus gradas y el interior. */
export const ANDABLE: Ring[] = [caja(ATRIO.x0, ATRIO.x1, 0, ATRIO.vuelo + ATRIO.n * ATRIO.huella), caja(-12.3, 12.3, -38, 0.5), caja(-6, 6, -52, -36)];
/** Vuelta de quienes entran, recorren las naves y salen; y la de quienes pasean por el atrio. */
export const RONDAS: Ring[] = [[[0, 4], [0, -4], [-7.6, -5], [-8.6, -20], [-8.9, -30], [0, -31.5], [8.9, -30], [8.6, -20], [7.6, -5], [0.7, -4], [0.8, 4]], [[-19, 3.4], [-6, 4.6], [8, 5], [24, 3.6], [38, 3], [30, 5.2], [10, 5.8], [-12, 5.6]]];
