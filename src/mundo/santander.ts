// El Parque Santander: de la Séptima se sube por una escalinata a la terraza de la fuente y la estatua, con el Museo del Oro y la torre negra detrás. Dónde queda cada cosa, qué se pisa y qué estorba.
import type { Species } from '../arte/arboles.ts';
import { caja, estorbos, type Crudo, type Hito } from './hito.ts';
import type { Point, Ring } from './plano.ts';

/** `f` corre hacia la Séptima, que es para donde cae la loma. */
export const LOTE = { x: 29.2, f: 25.4 }, CAIDA = 0.102;
/** Terraza a nivel, y la escalinata que baja de ella hasta donde la alcance la loma. */
export const TERRAZA = { x: 15, f0: -10, f1: 8, muro: 0.42, pretil: 0.5 }, ESCALINATA = { x: 6.5, n: 22, alza: 0.155, huella: 0.34 };
export const ESTATUA: Point = [0, -4.6], FUENTE: Point = [0, 2.8], LETRAS: Point = [0, 21], PEDESTAL = { gradas: [[2.3, 0.18], [1.85, 0.36]], medio: 1.22, alto: 3.53 };
export const AJEDREZ: Point[] = [[-10, -6.4], [-10, -2.6], [-10, 1.2]];
/** Bancas: x, f y hacia dónde miran, en grados desde la Séptima. */
export const BANCOS: [x: number, f: number, giro: number][] = [...[-6.2, -1.2].map((f): [number, number, number] => [13.6, f, -90]), ...[-6.2, -1.2].map((f): [number, number, number] => [-13.6, f, 90]), ...[-1, 1].flatMap((s) => [-15.5, -6.5, 2.5, 11.5].map((f): [number, number, number] => [s * 22, f, 0])), [-9, -13.4, 180], [9, -13.4, 180]];
/** Materas de la terraza, con su árbol. */
export const MATERAS: Point[] = [[-10.6, 5.4], [10.6, 5.4]], MATERA = 1.3;
/** Jardín al pie del muro, a cada lado de la escalinata. */
export const JARDIN = { x0: 7.3, x1: 14.8, f0: 8.4, f1: 10.8, alto: 0.55 };
export const ARBOLES: [x: number, f: number, talla: number, especie: Species][] = [
  [-22, -20, 1.45, 'nogal'], [-22, -11, 1.6, 'caucho'], [-22, -2, 1.3, 'urapan'], [-22, 7, 1.55, 'caucho'], [-22, 16.4, 1.3, 'urapan'],
  [22, -20, 1.4, 'urapan'], [22, -11, 1.3, 'nogal'], [22, -2, 1.6, 'caucho'], [22, 7, 1.35, 'urapan'], [22, 16.4, 1.5, 'caucho'],
  [-12.4, -18.6, 1.25, 'nogal'], [12.4, -18.6, 1.3, 'urapan'], [-10.5, 17.6, 0.86, 'palma'], [10.5, 17.6, 0.92, 'palma'],
];
export const FAROLAS: Point[] = [-1, 1].flatMap((s): Point[] => [[s * 16.8, -20.5], [s * 16.8, -5], [s * 16.8, 6], [s * 16.8, 19], [s * 7.2, 12.2], [s * 6.6, -9.2]]);
export const PUESTOS: [pieza: string, x: number, f: number, giro: number][] = [['ofi_lustrabotas', 9.6, -6.6, -90], ['ofi_lustrabotas', 9.6, -3.2, -90], ['ofi_tintos', -5.6, -14.4, 150], ['ofi_obleas', 14.6, 20.4, 0], ['ofi_libros', -15.4, 20.6, 0], ['ofi_dulces', 5.8, -20.6, 180]];
/** Donde riegan maíz. */
export const MAIZ_PARQUE: Point = [14.2, 14.6];

const enTerraza = (x: number, f: number) => Math.abs(x) < TERRAZA.x + 0.25 && f > TERRAZA.f0 && f <= TERRAZA.f1;
/** La loma, contada desde la terraza, para lo que no necesita el terreno exacto. */
export const loma = (f: number) => -CAIDA * (f - TERRAZA.f0);
/** Un piso para todo el parque: ladrillo que sigue la loma, y encima la terraza con su escalinata. */
export function piso(x: number, f: number, crudo: Crudo) {
  if (Math.abs(x) > LOTE.x || Math.abs(f) > LOTE.f) return undefined; const suelo = crudo(x, f) + 0.24, E = ESCALINATA;
  if (enTerraza(x, f)) { const d = Math.max(Math.abs(x - ESTATUA[0]), Math.abs(f - ESTATUA[1])); let z = 0; for (const [m, h] of PEDESTAL.gradas) if (d < m) z = h; return Math.max(z, suelo); }
  if (Math.abs(x) < E.x && f > TERRAZA.f1) { const i = Math.ceil((f - TERRAZA.f1) / E.huella - 1e-6); if (i <= E.n) return Math.max(-i * E.alza, suelo); }
  return suelo;
}

/** Radio del tronco a la altura del cuerpo: el caucho engruesa mucho más que los demás. */
export const tronco = (talla: number, especie: Species) => (especie === 'caucho' ? 0.42 : 0.26) * talla + 0.06;

function topes() {
  const { out, pon, redondo } = estorbos(), T = TERRAZA, J = JARDIN, m = PEDESTAL.medio;
  // Pretiles de la terraza: los costados y el frente, con la escalinata abierta.
  for (const s of [-1, 1]) { pon(s * (T.x - T.muro), s * T.x, T.f0, T.f1, 0.9); pon(s * ESCALINATA.x, s * T.x, T.f1 - T.muro, T.f1, 0.9); pon(s * J.x0, s * J.x1, J.f0, J.f1, 0.2); }
  // Alfajías que encierran la escalinata.
  for (const s of [-1, 1]) pon(s * ESCALINATA.x, s * (ESCALINATA.x + 0.4), T.f1, T.f1 + 4.4, 0.7);
  for (const s of [-1, 1]) pon(s * (ESCALINATA.x - 0.08), s * (ESCALINATA.x + 0.48), T.f1 + 4.32, T.f1 + 4.88, -0.7);
  pon(ESTATUA[0] - m, ESTATUA[0] + m, ESTATUA[1] - m, ESTATUA[1] + m, PEDESTAL.alto); redondo(...FUENTE, 3.05, 1.2);
  for (const [x, f] of AJEDREZ) { pon(x - 0.43, x + 0.43, f - 0.43, f + 0.43, 0.85); for (const s of [-1, 1]) redondo(x, f + s * 0.82, 0.2, 0.75); }
  for (const [x, f] of MATERAS) pon(x - MATERA, x + MATERA, f - MATERA, f + MATERA, 1);
  for (const [x, f, g] of BANCOS) { const z = enTerraza(x, f) ? 0 : loma(f), largo = g % 180 === 0; pon(x - (largo ? 1 : 0.32), x + (largo ? 1 : 0.32), f - (largo ? 0.32 : 1), f + (largo ? 0.32 : 1), z + 0.95); }
  for (const [x, f, talla, especie] of ARBOLES) redondo(x, f, tronco(talla, especie), loma(f) + 6); for (const [x, f] of FAROLAS) redondo(x, f, 0.22, (enTerraza(x, f) ? 0 : loma(f)) + 4);
  for (const [n, x, f] of PUESTOS) redondo(x, f, n === 'ofi_libros' ? 0.95 : 0.7, (enTerraza(x, f) ? 0 : loma(f)) + 1.6);
  pon(LETRAS[0] - 3.9, LETRAS[0] + 3.9, LETRAS[1] - 0.5, LETRAS[1] + 0.5, loma(LETRAS[1]) + 2);
  return out;
}

/** Vueltas de la gente: la de afuera entre los árboles, la que sube por el eje y la de la terraza. */
const lado = (s: number): Ring => [[s * 26, -23], [s * 26, 22.6], [s * 18.6, 22.6], [s * 18.6, -22]];
const RONDAS: Ring[] = [
  [[-18.7, -22.6], [18.7, -22.6], [18.7, 24.2], [-18.7, 24.2]],
  [[5.4, 23], [5.2, 14], [4.7, 6.8], [4.9, 2.8], [4.4, -4.6], [3.6, -12], [2, -22], [-2, -22], [-3.6, -12], [-4.4, -4.6], [-4.9, 2.8], [-4.7, 6.8], [-5.2, 14], [-5.4, 23]],
  [[7.2, -8], [6.8, 1], [5.4, 6.8], [-5.4, 6.8], [-7, 1], [-7.4, -8], [0, -8.6]], lado(-1), lado(1),
];
const jardin = [-1, 1].flatMap((s) => Array.from({ length: 15 }, (_, i): [number, number, number, Species, number] => [s * (JARDIN.x0 + 0.55 + (i % 8) * 0.92), JARDIN.f0 + (i < 8 ? 0.65 : 1.7) + ((i * 7) % 3) * 0.12, 0.62 + ((i * 3) % 4) * 0.08, i % 3 === 1 ? 'mata' : 'flores', i < 8 ? 0.74 : 0.84]));
export const SANTANDER: Hito = {
  // Centro de la plaza y su giro: no es un lugar de la lista, es una zona verde del plano.
  id: 'santander', lote: { pos: [223, 252], giro: 20 }, mira: 'occidente', corre: 0, frente: 0, centro: [0, 0], radio: 40, anden: true,
  cota: (crudo) => Math.max(...[-15, -8, 0, 8, 15].map((x) => crudo(x, TERRAZA.f0))) + 0.24,
  pisos: [{ en: piso }], topes, huecos: [caja(-LOTE.x + 0.15, LOTE.x - 0.15, -LOTE.f + 0.15, LOTE.f - 0.15)], andable: [], rondas: RONDAS,
  siembra: [...ARBOLES, ...MATERAS.map(([x, f], i): [number, number, number, Species, number] => [x, f, 0.95, i ? 'cerezo' : 'sietecueros', 2.18]), ...jardin],
  bultos: [],
};
