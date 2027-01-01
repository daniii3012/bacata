// La plaza de Usaquén: el mercado de las pulgas sobre la Séptima, la fuente en la mitad, la escalinata y el atrio de la iglesia arriba. Dónde queda cada cosa, qué se pisa y qué estorba.
import type { Species } from '../arte/arboles.ts';
import { caja, estorbos, type Crudo, type Hito } from './hito.ts';
import type { Point, Ring } from './plano.ts';

/** `x` corre loma arriba, hacia la iglesia, y `f` hacia el sur. La cota cero es la plazoleta de la fuente. */
export const LOTE = 28, ALZA = 0.15, HUELLA = 0.34;
/** Terraza del mercado, metida en la parte baja. */
export const MERCADO = { x0: -24.6, x1: -13.5, f: 22, z: -2.25, pretil: 0.5 };
/** Plazoleta redonda y su muro-banca. */
export const RUEDO = { r: 6.5, muro: 0.45, paso: 4, boca: 2.7 };
/** Escalinata grande: dos tramos con descanso, de la fuente al atrio. */
export const SUBIDA = { x: 6.5, n: 12, descanso: 1.6, f: 4 }, ATRIO = { x0: 6.5 + 24 * 0.34 + 1.6, x1: 31.5, f: 20, z: 3.6 };
/** Jardines de los cuatro lados. */
export const JARDIN = { x0: 2.7, x1: 12.7, /** Del lado de la iglesia van más angostos: por ahí se cruza la escalinata. */ alto: 10.3, f0: 5, f1: 23.4 };
export const LETRAS: Point = [-24.22, 0], ASIENTO = { x0: -25.5, x1: -24.9, f: 5.2, alto: 0.45 };
/** Por dónde se abre la alfajía de la escalinata: el descanso. */
export const CRUCE: Point = [SUBIDA.x + SUBIDA.n * HUELLA, SUBIDA.x + SUBIDA.n * HUELLA + SUBIDA.descanso];
/** Escaleras que se acomodan a la loma: desde dónde, hacia dónde bajan y qué tramo cubren. */
type Escalera = { eje: 'x' | 'f'; en: number; hacia: 1 | -1; a: number; b: number; z: number };
export const ESCALERAS: Escalera[] = [
  ...[-1, 1].map((s): Escalera => ({ eje: 'x', en: MERCADO.x0, hacia: -1, a: s * 8 - 2, b: s * 8 + 2, z: MERCADO.z })),
  { eje: 'x', en: MERCADO.x1, hacia: 1, a: -3, b: 3, z: MERCADO.z }, { eje: 'x', en: -RUEDO.r, hacia: -1, a: -RUEDO.paso, b: RUEDO.paso, z: 0 },
  // Salidas del descanso de la escalinata, a los dos lados.
  ...([-1, 1] as const).flatMap((s): Escalera[] => [{ eje: 'f', en: s * (SUBIDA.f + 0.4), hacia: s, a: CRUCE[0], b: CRUCE[1], z: SUBIDA.n * ALZA }, { eje: 'f', en: s * RUEDO.r, hacia: s, a: -RUEDO.boca, b: RUEDO.boca, z: 0 }, { eje: 'f', en: s * MERCADO.f, hacia: s, a: -20.8, b: -17.2, z: MERCADO.z }, { eje: 'f', en: s * ATRIO.f, hacia: s, a: 23.4, b: 27.6, z: ATRIO.z }]),
];
type Puesto = [pieza: string, x: number, f: number, giro: number];
const CLASES = ['pul_tejidos', 'pul_cuadros', 'pul_ceramica', 'pul_viejeras', 'pul_joyas'];
/** Dos hileras de carpas que se miran de frente. */
export const CARPAS: Puesto[] = [...[-18.6, -15.3, -12, 12, 15.3, 18.6].map((f, i): Puesto => [CLASES[(i * 2 + 1) % 5], -22.25, f, 90]), ...[-18.5, -15.2, -11.9, -8.6, -5.3, 5.3, 8.6, 11.9, 15.2, 18.5].map((f, i): Puesto => [CLASES[(i * 3) % 5], -15.45, f, -90])];
export const POSTES: Point[] = [-21, -15, -9, -3, 3, 9, 15, 21].map((f): Point => [-18.85, f]);
export const CARRITOS: Puesto[] = [['ofi_obleas', 19.4, -11.2, 60], ['ofi_tintos', 19.6, 10.8, 120], ['ofi_frutas', 24.8, 15.6, 200], ['ofi_flores', 27.6, -9.4, -120], ['ofi_jugos', -22.6, -3.6, 90], ['ofi_dulces', -22.6, 3.4, 90]];
/** Bancas: x, f y hacia dónde miran, en grados desde el sur. */
export const BANCOS: [x: number, f: number, giro: number][] = [...[-1, 1].flatMap((s): [number, number, number][] => [[s * 1.95, -13, -s * 90], [s * 1.95, -18.5, -s * 90], [s * 1.95, 13, -s * 90], [s * 1.95, 18.5, -s * 90], [17.4, s * 13.2, 90], [17.4, s * 6.9, 90]])];
export const ARBOLES: [x: number, f: number, talla: number, especie: Species][] = [
  [-9.6, -18.4, 1.45, 'urapan'], [-9.2, 18.2, 1.5, 'nogal'], [6.8, -19, 1.25, 'nogal'], [6.6, 19, 1.3, 'urapan'],
  [-10.2, -9.6, 0.95, 'sietecueros'], [-10.2, 9.6, 1, 'cerezo'], [7.6, -10.6, 0.95, 'cerezo'], [7.4, 11, 1, 'sietecueros'],
];
/** Árboles del atrio, cada uno en su alcorque de piedra. */
export const DEL_ATRIO: [x: number, f: number, talla: number, especie: Species][] = [[20.6, -17, 1.05, 'palma'], [20.6, 17, 1.1, 'palma']];
export const FAROLAS: Point[] = [-1, 1].flatMap((s): Point[] => [[s * 2.1, -10.9], [s * 2.1, 10.9], [-13.1, s * 3.9], [17.5, s * 9.9], [26.4, s * 11.6], [-26.9, s * 11.4], [s * 2.1, 22]]);
/** Donde riegan maíz. */
export const MAIZ_USAQUEN: Point = [22.6, 3.4];

const enRuedo = (x: number, f: number) => Math.hypot(x, f) < RUEDO.r || (Math.abs(f) < RUEDO.paso && Math.abs(x) <= RUEDO.r) || (Math.abs(x) < RUEDO.boca && Math.abs(f) <= RUEDO.r);
/** Los cuatro jardines, recortados por el muro redondo. */
export const JARDINES: Ring[] = [[1, 1], [-1, 1], [-1, -1], [1, -1]].map(([s, t]) => {
  const J = JARDIN, r = RUEDO.r + RUEDO.muro + 0.05, f0 = s > 0 ? J.f0 : J.f0 - 0.4, x1 = s > 0 ? J.alto : J.x1, a0 = Math.acos(Math.min(1, J.x0 / r)), a1 = Math.asin(f0 / r), arco = Array.from({ length: 6 }, (_, i): Point => { const a = a1 + ((a0 - a1) * i) / 5; return [r * Math.cos(a), r * Math.sin(a)]; });
  const ring: Ring = [[x1, f0], [x1, J.f1], [J.x0, J.f1], ...arco.reverse()], out = ring.map(([x, f]): Point => [s * x, t * f]); return s * t > 0 ? out : out.reverse();
});

/** De una tabla a la loma, grada por grada: baja si la loma va por debajo y sube si va por encima. */
const grada = (z: number, i: number, suelo: number) => (suelo < z ? Math.max(z - i * ALZA, suelo) : Math.min(z + i * ALZA, suelo));
/** La escalinata grande en `x`: altura de la huella. */
export const subida = (x: number) => { const S = SUBIDA, d = x - S.x, t = S.n * HUELLA, n = (v: number) => Math.min(S.n, Math.max(0, Math.ceil(v / HUELLA - 1e-6))); return ALZA * (n(d) + n(d - t - S.descanso)); };
/** La loma medida desde la fuente, para lo que no necesita el terreno exacto. */
export const loma = (x: number) => x * (x > 0 ? 0.128 : 0.118);
/** Lo de la iglesia —su umbral y sus gradas— lo pone ella. */
export function piso(x: number, f: number, crudo: Crudo) {
  const A = ATRIO, M = MERCADO, a = Math.abs(f); if (x >= A.x0 && x <= A.x1 && a <= A.f) return x > A.x1 - 2.94 && a < 7.9 ? undefined : A.z;
  if (Math.abs(x) > LOTE || a > LOTE) return undefined; const suelo = crudo(x, f) + 0.24;
  if (enRuedo(x, f)) return 0; if (x > SUBIDA.x && x < A.x0 && (a < SUBIDA.f || (a <= SUBIDA.f + 0.4 && x > CRUCE[0] && x < CRUCE[1]))) return subida(x); if (x > M.x0 && x < M.x1 && a < M.f) return M.z;
  for (const e of ESCALERAS) { const [u, v] = e.eje === 'x' ? [x, f] : [f, x], d = (u - e.en) * e.hacia; if (v > e.a && v < e.b && d >= 0 && d < 3.4) return grada(e.z, Math.ceil(d / HUELLA - 1e-6), suelo); }
  return suelo;
}

const tronco = (talla: number) => 0.26 * talla + 0.06;
/** Muros bajos que sostienen cada terraza: de dónde a dónde y su tope. */
export type Muro = [x0: number, x1: number, f0: number, f1: number, tope: number];
export const MUROS: Muro[] = (() => {
  const M = MERCADO, A = ATRIO, g = 0.4, t = M.z + M.pretil, c = A.z + 0.55, out: Muro[] = [[M.x0, M.x0 + 0.8, -6, 6, M.z + 0.55]];
  for (const s of [-1, 1]) {
    out.push([M.x0, M.x0 + g, ...(s > 0 ? [10, M.f] : [-M.f, -10]) as Point, t], [M.x1 - g, M.x1, ...(s > 0 ? [3, M.f] : [-M.f, -3]) as Point, Math.max(t, -1.2)]);
    const f = (s > 0 ? [M.f - g, M.f] : [-M.f, -M.f + g]) as Point, k = (s > 0 ? [A.f - g, A.f] : [-A.f, -A.f + g]) as Point;
    out.push([M.x0 + g, -20.8, ...f, Math.max(t, -1.55)], [-17.2, M.x1 - g, ...f, -1.0], [A.x0, A.x0 + g, ...(s > 0 ? [SUBIDA.f + 0.4, A.f] : [-A.f, -SUBIDA.f - 0.4]) as Point, c], [A.x0 + g, 23.4, ...k, c]);
  }
  return out;
})();
/** Giro en grados a los dos lados del muro redondo: los pasos del eje quedan abiertos, igual que los del norte y el sur. */
const PASO_EJE = (Math.asin((RUEDO.paso + 0.1) / RUEDO.r) * 180) / Math.PI, PASO_NS = (Math.asin((RUEDO.boca + 0.05) / RUEDO.r) * 180) / Math.PI;
export const ARCOS: Point[] = [[PASO_EJE, 90 - PASO_NS], [90 + PASO_NS, 180 - PASO_EJE], [180 + PASO_EJE, 270 - PASO_NS], [270 + PASO_NS, 360 - PASO_EJE]];
/** Tope del muro redondo: lomo de banca donde la loma va por debajo y contención donde la sube. */
export const lomo = (grados: number) => Math.max(0.45, loma(Math.cos((grados * Math.PI) / 180) * RUEDO.r) + 0.3);
// Remates del muro redondo: unen sus puntas con los machones de la escalinata y con las gradas del eje corto.
for (const s of [-1, 1]) for (const t of [-1, 1]) {
  const lado = (a: number, b: number, q: number): Point => (q > 0 ? [a, b] : [-b, -a]), e = lomo(s > 0 ? PASO_EJE : 180 - PASO_EJE), n = lomo(s > 0 ? 90 - PASO_NS : 90 + PASO_NS);
  MUROS.push([...lado(5.05, s > 0 ? 6.1 : 6.62, s), ...lado(4.05, 4.45, t), e] as Muro, [...lado(2.72, 3.12, s), ...lado(5.95, 6.62, t), n] as Muro);
}

function topes() {
  const { out, pon, redondo, anillo } = estorbos(), A = ATRIO, M = MERCADO, S = SUBIDA;
  for (const [x0, x1, f0, f1, t] of MUROS) pon(x0, x1, f0, f1, t + 0.35);
  for (const [a, b] of ARCOS) for (let i = 0; i < 5; i++) { const g = (k: number, r: number): Point => { const q = ((a + ((b - a) * k) / 5) * Math.PI) / 180; return [r * Math.cos(q), r * Math.sin(q)]; }; anillo([g(i, RUEDO.r), g(i + 1, RUEDO.r), g(i + 1, RUEDO.r + RUEDO.muro), g(i, RUEDO.r + RUEDO.muro)], Math.max(lomo(a), lomo(b)) + 0.25); }
  // Alfajías de la escalinata, en tres trozos que suben con ella.
  for (const s of [-1, 1]) for (const [x0, x1] of [[S.x, CRUCE[0]], [CRUCE[1], A.x0]]) for (let i = 0; i < 2; i++) { const w = (x1 - x0) / 2, x = x0 + i * w; pon(x, x + w, s * S.f, s * (S.f + 0.4), Math.max(subida(x + w), loma(x + w)) + 0.9); }
  // Jardines: el seto los cierra. El tope va holgado porque el terreno también sube hacia el sur.
  for (const r of JARDINES) anillo(r, Math.max(...r.map((p) => loma(p[0]))) + 2.6);
  redondo(0, 0, 2.35, 1.2); pon(LETRAS[0] - 0.4, LETRAS[0] + 0.4, -4.95, 4.95, M.z + 2.2); pon(ASIENTO.x0, ASIENTO.x1, -ASIENTO.f, ASIENTO.f, loma(ASIENTO.x0) + 0.6);
  for (const [, x, f] of CARPAS) { const s = x < -19 ? 1 : -1; /* La mesa y lo colgado; por los lados se entra a atender. */ pon(x + s * 0.3, x + s * 1.22, f - 1.28, f + 1.28, M.z + 1.2); pon(x - s * 1.25, x - s * 0.95, f - 1.38, f + 1.38, M.z + 2.4); for (const q of [-1, 1]) pon(x + s * 1.1, x + s * 1.3, f + q * 1.25, f + q * 1.45, M.z + 2.4); }
  for (const [x, f] of POSTES) redondo(x, f, 0.34, M.z + 4); for (const [, x, f] of CARRITOS) redondo(x, f, 0.72, (x > 0 ? A.z : M.z) + 1.6);
  for (const [x, f, g] of BANCOS) { const l = g % 180 === 0, z = x > A.x0 ? A.z : loma(x) + 1.4; pon(x - (l ? 1 : 0.32), x + (l ? 1 : 0.32), f - (l ? 0.32 : 1), f + (l ? 0.32 : 1), z + 0.95); }
  for (const [x, f, t] of ARBOLES) redondo(x, f, tronco(t), loma(x) + 6); for (const [x, f] of DEL_ATRIO) { pon(x - 0.95, x + 0.95, f - 0.95, f + 0.95, A.z + 0.7); redondo(x, f, 0.3, A.z + 6); }
  for (const [x, f] of FAROLAS) redondo(x, f, 0.22, (x > A.x0 ? A.z : loma(x)) + 4);
  return out;
}

const RONDAS: Ring[] = [
  // Por el pasillo del mercado, de ida y vuelta a los dos lados de los postes.
  [[-20.1, -19.6], [-20.1, 19.6], [-17.7, 19.6], [-17.7, -19.6]],
  // Alrededor de la fuente y hasta los bordes por el eje corto.
  [[0.3, 25], [0.2, 9], [3, 4.4], [4.2, 0], [3, -4.4], [0.2, -9], [0.3, -25], [-0.9, -25], [-0.9, -9], [-3, -4.4], [-4.2, 0], [-3, 4.4], [-0.9, 9], [-0.9, 25]],
  // Del mercado al atrio por toda la escalinata.
  [[-16.5, 1.6], [-9, 1.7], [-4, 3], [0, 3.6], [4, 3], [7, 2.2], [15, 2.2], [20, 2.4], [20, -2.4], [15, -2.2], [7, -2.2], [4, -3], [0, -3.6], [-4, -3], [-9, -1.7], [-16.5, -1.6]],
  // El atrio y el borde de la plaza.
  [[20.6, -8.6], [25, -9], [25.6, 0], [25, 11], [22, 9.5], [19.2, 3.6]], [[13.6, -20], [11.8, -6.5], [11.8, 6.5], [13.6, 20], [12.8, 20], [11, 6.5], [11, -6.5], [12.8, -20]], [[13, 25.9], [-27.45, 25.9], [-27.45, -25.9], [13, -25.9], [13, -26.9], [-27.75, -26.9], [-27.75, 26.9], [13, 26.9]],
];
type Mata = [number, number, number, Species, number];
/** Setos al borde, flores adentro y matas en el corazón de cada jardín. */
const jardin = JARDINES.flatMap((r, n): Mata[] => {
  const c: Point = [r.reduce((s, p) => s + p[0], 0) / r.length, r.reduce((s, p) => s + p[1], 0) / r.length], out: Mata[] = [];
  r.forEach((p, k) => { const q = r[(k + 1) % r.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]), m = Math.max(1, Math.round(l / 0.82)); for (let i = 0; i < m; i++) { const t = (i + 0.5) / m, x = p[0] + (q[0] - p[0]) * t, f = p[1] + (q[1] - p[1]) * t, d = Math.hypot(c[0] - x, c[1] - f); out.push([x + ((c[0] - x) / d) * 0.42, f + ((c[1] - f) / d) * 0.42, 0.56 + ((i * 3 + k) % 3) * 0.05, 'mata', 0.3]); if (i % 2 === 0) out.push([x + ((c[0] - x) / d) * 1.15, f + ((c[1] - f) / d) * 1.15, 0.6 + ((i * 5 + n) % 4) * 0.08, 'flores', 0.3]); } });
  for (let i = 0; i < 7; i++) { const g = i * 2.4 + n, d = 1 + (i % 3) * 0.75; out.push([c[0] + Math.cos(g) * d, c[1] + Math.sin(g) * d * 1.9, 0.75 + (i % 3) * 0.14, i % 3 === 2 ? 'mata' : 'flores', 0.3]); } return out;
});
export const USAQUEN: Hito = {
  id: 'usaquen', mira: 'sur', corre: 0, frente: 0, centro: [0, 0], radio: 44, anden: 'calado',
  cota: (crudo) => crudo(0, 0) + 0.24, pisos: [{ en: piso }], topes, /* Lo que el atrio se sale del lote lo abre la iglesia. */ huecos: [caja(-LOTE + 0.15, LOTE - 0.15, -LOTE + 0.15, LOTE - 0.15)], andable: [], rondas: RONDAS, cesped: JARDINES,
  siembra: [...ARBOLES, ...DEL_ATRIO.map(([x, f, t, e]): Mata => [x, f, t, e, 0.8]), ...jardin],
  bultos: [[-LOTE + 3.4, MERCADO.x1, -MERCADO.f, MERCADO.f, 0.1, '#c98a68', MERCADO.z], [ATRIO.x0, ATRIO.x1, -ATRIO.f, ATRIO.f, 3.6, '#d8c39a', 0], ...CARPAS.map(([, x, f]): Hito['bultos'][number] => [x - 1.3, x + 1.3, f - 1.45, f + 1.45, 2.9, '#f2ead8', MERCADO.z])],
};
