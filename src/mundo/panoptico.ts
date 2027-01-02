// El Museo Nacional: la vieja cárcel en cruz, con tres pisos que se caminan, la rotonda del aerolito, las celdas, la galería de pintura y los patios. Dónde queda cada cosa, qué se pisa y qué estorba.
import type { Species } from '../arte/arboles.ts';
import { caja, estorbos, type Hito } from './hito.ts';
import { inside, type Point, type Ring } from './plano.ts';

/** Medidas de las piezas (piezas/hitos/panoptico.py). El origen es el centro de la cruz; `f` crece hacia la Séptima y `x` hacia el sur. */
export const TRAMO = 4.2, AFUERA = 8.2, ADENTRO = 7.3, NACE = 10.5, ALERO = 15.1, CHAFLAN = 18.7, PISOS = [0, 6, 10.6], VACIO = 6.62;
export type Brazo = 'frente' | 'sur' | 'norte' | 'atras';
/** Cuatro brazos: hacia dónde salen, cuántos tramos tienen y hasta dónde llegan por dentro. */
export const BRAZOS: Record<Brazo, { giro: number; tramos: number; fin: number }> = { frente: { giro: 0, tramos: 8, fin: 44.1 }, sur: { giro: 90, tramos: 6, fin: 35.8 }, norte: { giro: -90, tramos: 6, fin: 35.8 }, atras: { giro: 180, tramos: 7, fin: 40 } };
const RAD = Math.PI / 180;
/** De un brazo al museo: `u` cruza el brazo y `r` se aleja del centro. */
export function en(b: Brazo, u: number, r: number): Point { const g = BRAZOS[b].giro * RAD, s = Math.round(Math.sin(g)), c = Math.round(Math.cos(g)); return [u * c + r * s, -u * s + r * c]; }
/** Comienzo y mitad de cada tramo. */
export const junta = (i: number) => NACE + TRAMO * i, medio = (i: number) => NACE + TRAMO * (i + 0.5);
/** Giro para que algo puesto al lado `u` del brazo mire al pasillo. */
export const alPasillo = (b: Brazo, u: number) => BRAZOS[b].giro - Math.sign(u) * 90;

/** El frente sobre la Séptima, la explanada con sus gradas y el recinto de los patios. */
export const FRENTE = { f: 47.5, medio: 11.6, fondo: 3.4, portal: 1.95 }, EXPLANADA = { x: 22, f0: 46.6, f1: 58 }, GRADAS = { f: 58, huella: 0.36, alza: 0.17, n: 8 };
export const RECINTO = { x: 41.5, f0: -49.5, f1: 46.6 }, CERCA = { alto: 3.1, tramo: 4.2 };
/** Los dos tiros de la escalera, en el brazo de atrás: de dónde salen, cuántos peldaños y qué tanto suben; y los ojos que abren en los pisos. */
export const TIROS = [{ r: 11, n: 35, desde: PISOS[0], sube: 6 }, { r: 13, n: 27, desde: PISOS[1], sube: 4.6 }], HUELLA = 0.3, ANCHO = 1.7, OJOS = [[16.5, 21.5], [16, 21.1]];
export const llega = (t: (typeof TIROS)[number]) => t.r + t.n * HUELLA;
const altura = (t: (typeof TIROS)[number], r: number) => t.desde + Math.max(0, Math.min(t.n, Math.ceil((r - t.r) / HUELLA - 1e-6))) * (t.sube / t.n);

/** Qué tan lejos del centro queda un punto, medido en ochavo. */
export const ochavo = (x: number, f: number) => Math.max(Math.abs(x), Math.abs(f), (Math.abs(x) + Math.abs(f)) * Math.SQRT1_2);
export const esquinas = (ap: number): Ring => Array.from({ length: 8 }, (_, k): Point => { const g = (k + 0.5) * Math.PI / 4, r = ap / Math.cos(Math.PI / 8); return [r * Math.sin(g), r * Math.cos(g)]; });
/** Si el punto queda entre los muros del edificio. */
export function bajoTecho(x: number, f: number) {
  const a = Math.abs(x), b = Math.abs(f), W = ADENTRO + 0.02; if (a <= NACE && b <= NACE) return a + b < CHAFLAN - 0.9;
  return a < W ? f < BRAZOS.frente.fin && f > -BRAZOS.atras.fin : b < W && a < BRAZOS.sur.fin;
}
/** Planta baja: todo el recinto a nivel, con el primer tiro de la escalera. */
function piso(x: number, f: number) {
  if (Math.abs(x) > RECINTO.x || f < RECINTO.f0) return undefined; if (f > RECINTO.f1) return Math.abs(x) <= EXPLANADA.x && f <= EXPLANADA.f1 ? 0 : undefined;
  const t = TIROS[0], r = -f; return Math.abs(x) < ANCHO && r > t.r && r <= llega(t) ? altura(t, r) : 0;
}
const grada = (x: number, f: number) => { const i = Math.ceil((f - GRADAS.f) / GRADAS.huella - 1e-6); return Math.abs(x) <= EXPLANADA.x && i > 0 && i <= GRADAS.n ? -i * GRADAS.alza : undefined; };
/** Lo que se pisa por encima de la planta baja: el segundo tiro y los pisos de arriba. */
function altos(x: number, f: number) {
  if (!bajoTecho(x, f) || ochavo(x, f) < VACIO) return []; const out: number[] = [], r = -f, dentro = Math.abs(x) < ANCHO, t = TIROS[1];
  if (dentro && r > t.r && r <= llega(t)) out.push(altura(t, r)); OJOS.forEach(([a, b], i) => { if (!dentro || r <= a || r > b) out.push(PISOS[i + 1]); }); return out;
}

/** Algo que se exhibe: pieza, lugar, piso, giro en grados y cuánto ocupa (medio ancho, medio fondo, alto y cuánto corre el centro hacia su frente). */
export type Cosa = { pieza: string; x: number; f: number; piso: number; giro: number; talla: [number, number, number, number?]; escala?: number };
const TALLAS: Record<string, [number, number, number, number?]> = { ace_busto_a: [0.34, 0.34, 1.95], ace_busto_b: [0.34, 0.34, 1.95], ace_busto_c: [0.34, 0.34, 1.95], ace_guardian: [0.65, 0.5, 2.8], ace_felino: [1.05, 0.5, 1.4], ace_urnas: [1.3, 0.55, 1.8], ace_vasijas: [1.3, 0.4, 2.1], ace_telar: [1.02, 0.5, 2.1], ace_bici: [1.2, 0.45, 1.4], ace_chiva: [0.75, 0.42, 1.7], ace_radio: [0.85, 0.4, 1.3], ace_mascaras: [1.45, 0.4, 2.5], ace_musica: [1.45, 0.42, 2.5], ace_atril: [0.24, 0.2, 1.1], oro_banca: [0.95, 0.24, 0.62], oro_taquilla: [2.6, 0.45, 1.1], oro_mostrador: [0.95, 0.45, 0.95], oro_barra: [3, 0.42, 1.1] };
const pone = (b: Brazo, pieza: string, u: number, r: number, nivel: number, giro = alPasillo(b, u), escala?: number): Cosa => { const [x, f] = en(b, u, r), [w, d, h, c] = TALLAS[pieza], e = escala ?? 1; return { pieza, x, f, piso: nivel, giro, talla: [w * e, d * e, h * e, (c ?? 0) * e], ...(escala ? { escala } : {}) }; };
const ambos = (u: number) => [-u, u];
export const COSAS: Cosa[] = [
  // Entrada: bustos entre los machones, taquilla a un lado y tienda al otro.
  ...['a', 'c', 'b'].flatMap((n, k) => ambos(3.3).map((u) => pone('frente', `ace_busto_${u < 0 ? n : 'bac'[k]}`, u, medio(5 - 2 * k), 0))),
  pone('frente', 'oro_taquilla', 5.75, 41.2, 0), ...[40.1, 42.7].map((r) => pone('frente', 'oro_mostrador', -5.6, r, 0)),
  pone('frente', 'ace_vasijas', 6.85, junta(2), 0), pone('frente', 'ace_urnas', -6.7, junta(2), 0), pone('frente', 'ace_urnas', 6.7, junta(4), 0), pone('frente', 'ace_vasijas', -6.85, junta(4), 0), ...ambos(5.4).map((u) => pone('frente', 'oro_banca', u, medio(0), 0, 0)),
  // Brazo sur: la piedra.
  ...ambos(6.55).flatMap((u, k) => [pone('sur', 'ace_guardian', u, junta(1 + k), 0, undefined, 1.08), pone('sur', 'ace_guardian', u, junta(4 - k), 0, undefined, 0.84)]), pone('sur', 'ace_felino', 0, medio(2), 0, 180), ...ambos(5.4).map((u) => pone('sur', 'oro_banca', u, medio(4), 0, 90)),
  // Brazo norte: el barro y los hilos.
  ...ambos(6.85).map((u) => pone('norte', 'ace_vasijas', u, junta(1), 0)), pone('norte', 'ace_telar', 6.3, junta(3), 0), pone('norte', 'ace_urnas', -6.7, junta(3), 0), pone('norte', 'ace_vasijas', 6.85, junta(5), 0), pone('norte', 'ace_urnas', -6.7, junta(5), 0), ...ambos(5.4).map((u) => pone('norte', 'oro_banca', u, medio(3), 0, -90)),
  // Detrás de la escalera, el café que da al jardín.
  pone('atras', 'oro_barra', 5.7, 32.2, 0),
  // Tercer piso: carnaval y música al sur, el siglo de la bicicleta al norte.
  pone('sur', 'ace_mascaras', 0, medio(1), 2, -90), pone('sur', 'ace_musica', 0, medio(3), 2, -90), pone('norte', 'ace_bici', 0, medio(0) + 1, 2, 90), pone('norte', 'ace_radio', -3.4, medio(2), 2), pone('norte', 'ace_chiva', 3.4, medio(2), 2),
  ...[1, 3, 5].map((i) => pone('frente', 'oro_banca', 0, medio(i), 2, 90)), ...[2, 5].map((i) => pone('sur', 'oro_banca', i === 2 ? -4.6 : 0, medio(i), 2, i === 2 ? 180 : -90)), pone('norte', 'oro_banca', 0, medio(4), 2, 0),
  // Fichas de sala junto a lo más visto.
  pone('sur', 'ace_atril', 1.9, medio(2) - 1.6, 0, -60), pone('norte', 'ace_atril', 4.5, junta(3) + 1.4, 0), pone('norte', 'ace_atril', 1.8, medio(0) + 1, 2, 90),
];
/** Las celdas del segundo piso, de la rotonda hacia afuera y primero la de la izquierda. */
const P = 'ace_celda_presa', H = 'ace_celda_hojas', M = 'ace_celda_mapa', R = 'ace_celda_hilos';
const LLENAS: Record<Brazo, string[]> = { frente: [P, M, H, P, R, P, P, H, M, R, P, P, H, M, P, R], sur: [R, P, P, R, M, H, R, P, H, R, P, M], norte: [H, M, P, H, H, P, M, P, P, R, H, P], atras: [P, P, H, R, P, M, R, P] };
export const CELDAS = (Object.keys(LLENAS) as Brazo[]).flatMap((b) => LLENAS[b].map((pieza, k) => { const s = k % 2 ? 1 : -1, i = (k >> 1) + (b === 'atras' ? 3 : 0), [x, f] = en(b, s * 4.94, medio(i)); return { pieza, x, f, giro: alPasillo(b, s), brazo: b, lado: s, tramo: i }; }));
/** Lo que frena en cada clase de celda, visto desde su puerta: x0, x1, f0, f1, alto. */
const ESTORBA: Record<string, [number, number, number, number, number][]> = { [P]: [[-1.79, -0.91, -1.9, 0.1, 0.66], [1.1, 1.7, -1.95, -1.45, 0.74], [1.33, 1.67, 0.03, 0.37, 0.5], [0.37, 0.73, -1.27, -0.93, 0.5]], [H]: [[-0.86, 0.66, -1.81, -1.1, 0.8]], [M]: [[0.75, 1.45, -1.7, -1, 1.25], [0.9, 1.8, 0.3, 0.8, 0.8], [-0.16, 0.46, -2.05, -1.45, 1.25]], [R]: [[-1.6, -0.6, -1.66, -0.94, 1.8], [0.4, 1.4, -1.66, -0.94, 1.8], [-0.45, 0.45, -1.8, -1.4, 0.52]] };
/** Cuadros del tercer piso: cuál, en qué brazo, a qué lado y en qué junta. */
export const CUADROS = ([...['sabana', 'tejedora', 'rio', 'frutas', 'noche', 'cafetal'].map((n, i) => [n, 'frente', -1, i + 1]), ...['tranvia', 'condor', 'boyero', 'plaza', 'salto', 'paramo'].map((n, i) => [n, 'frente', 1, i + 1]), ['baile', 'sur', 1, 3], ['gato', 'norte', -1, 4], ['colibri', 'norte', 1, 4]] as [string, Brazo, number, number][]).map(([n, b, s, i]) => { const [x, f] = en(b, s * 7.27, junta(i)); return { pieza: `ace_c_${n}`, x, f, giro: alPasillo(b, s), brazo: b, lado: s }; });
/** Mesitas del café de adentro, del taller de dibujo del tercer piso y de la terraza del patio. */
export const PATIO = { x: 24.8, f: 28, r: 5 }, CAFE: Point[] = ([[-5.4, 25.6], [-5.6, 29.6], [-5.3, 33.8], [0.1, 27.4], [-0.1, 31.4], [-5.5, 37.6], [5.6, 37.6]] as Point[]).map(([u, r]) => en('atras', u, r)), TALLER: Point[] = ([[-4.2, 26.4], [-4.4, 30.8], [-4.1, 35.2], [4.3, 28.4], [4.1, 33.2]] as Point[]).map(([u, r]) => en('atras', u, r));
export const TERRAZA: Point[] = ([[0, 0], [2.9, 1.5], [-2.7, 1.9], [1.4, -3], [-1.9, -2.7]] as Point[]).map(([x, f]) => [PATIO.x + x, PATIO.f + f]);

/** Las tres sillas de una mesita; adentro se quitan las que tocarían el muro. */
export const SILLA = 0.92;
export const sillas = ([x, f]: Point, i: number, dentro: boolean): Point[] => [0.4, 2.5, 4.6].map((g): Point => [x + Math.sin(g + i) * SILLA, f + Math.cos(g + i) * SILLA]).filter(([X]) => !dentro || Math.abs(X) < ADENTRO - 0.3);
/** Cuatro jardines iguales entre los brazos: canteros con las esquinas del centro cortadas, y una plazoleta en la mitad. */
export const JARDINES: [sx: number, sf: number][] = [[1, 1], [-1, 1], [1, -1], [-1, -1]];
export const CANTEROS: Ring[] = JARDINES.flatMap(([sx, sf]) => [-1, 1].flatMap((i) => [-1, 1].map((j): Ring => { const { x: cx, f: cf } = PATIO, x1 = i < 0 ? 11.6 : 38, f1 = j < 0 ? 11.6 : sf > 0 ? 42.5 : 46.2; return ([[cx + i * 1.5, cf + j * 5], [cx + i * 1.5, f1], [x1, f1], [x1, cf + j * 1.5], [cx + i * 5, cf + j * 1.5]] as Point[]).map(([x, f]): Point => [sx * x, sf * f]); })));
/** Bancos de las plazoletas, en la esquina cortada de cada cantero; el jardín de la terraza lleva mesas. */
export const BANCOS: [x: number, f: number, giro: number][] = JARDINES.flatMap(([sx, sf], n) => (n === 0 ? [] : [-1, 1].flatMap((i) => [-1, 1].map((j): [number, number, number] => [sx * (PATIO.x + i * 2.95), sf * (PATIO.f + j * 2.95), Math.atan2(-sx * i, -sf * j) / RAD]))));
export const FAROLAS: Point[] = [...JARDINES.flatMap(([sx, sf]) => [-1, 1].flatMap((i): Point[] => [[sx * (PATIO.x + i * 4.15), sf * (PATIO.f + i * 4.15)]])), ...[-1, 1].flatMap((s): Point[] => [[s * 21.2, 47.9], [s * 21.2, 56.2]])];
export const GIRO_JAGUAR = 40;
/** Lo que va en la mitad de cada plazoleta, aparte de la terraza. */
export const FUENTE: Point = [-PATIO.x, PATIO.f], JAGUAR: Point = [PATIO.x, -PATIO.f], CEIBA: Point = [-PATIO.x, -PATIO.f];
/** Bancas y materas de la explanada. */
export const MATERAS: [x: number, f: number, w: number, d: number][] = [-1, 1].flatMap((s): [number, number, number, number][] => [[s * 16.4, 50.4, 4, 2.4], [s * 16.4, 55.2, 4, 2.4]]), ASIENTOS: [x: number, f: number, giro: number][] = [-1, 1].flatMap((s): [number, number, number][] => [[s * 11.6, 51, 0], [s * 11.6, 55.4, 0]]);
const arboles = JARDINES.flatMap(([sx, sf], n) => ([[14.6, 17, 1.0], [33.4, 15.6, 1.15], [15.2, 39.4, 1.1], [33.8, 39, 0.95]] as const).map(([x, f, talla], k): [number, number, number, Species] => [sx * x, sf * f, talla, (['palma', 'sietecueros', 'nogal', 'chicala', 'cerezo', 'palma', 'urapan', 'sietecueros'] as const)[(n * 3 + k) % 8]]));
export const ARBOLES: [x: number, f: number, talla: number, especie: Species][] = [...arboles, [...CEIBA, 1.7, 'caucho'] as [number, number, number, Species], ...MATERAS.map(([x, f], i): [number, number, number, Species] => [x, f, 0.82, i % 2 ? 'palma' : 'palma'])];
/** Vendedores de la explanada. */
export const PUESTOS: [pieza: string, x: number, f: number, giro: number][] = [['ofi_obleas', -20.7, 51.4, 90], ['ofi_periodicos', 20.7, 51.4, -90]];
/** Radio del tronco a la altura del cuerpo. */
export const tronco = (talla: number, especie: Species) => (especie === 'caucho' ? 0.42 : 0.26) * talla + 0.06;
/** Matas y flores al borde de los canteros. */
const borde = CANTEROS.flatMap((r, n) => r.flatMap((p, k): [number, number, number, Species][] => { const q = r[(k + 1) % r.length], c = r.reduce((s, v): Point => [s[0] + v[0] / r.length, s[1] + v[1] / r.length], [0, 0] as Point), l = Math.hypot(q[0] - p[0], q[1] - p[1]), m = Math.floor(l / 1.9); return Array.from({ length: m }, (_, i) => { const t = (i + 0.5) / m, x = p[0] + (q[0] - p[0]) * t, f = p[1] + (q[1] - p[1]) * t, d = Math.hypot(c[0] - x, c[1] - f), g = 0.75 + ((i * 7 + k) % 3) * 0.12; return [x + ((c[0] - x) / d) * g, f + ((c[1] - f) / d) * g, 0.7 + ((i * 5 + n) % 4) * 0.1, (i + k + n) % 4 === 0 ? 'mata' : 'flores']; }); }));

/** Cuánto más alta queda la calle de afuera, a lo largo de la cerca: la loma sube hacia los cerros y hacia el sur. */
export const afuera = (x: number, f: number) => { const t = (x + 42) / 84, b = Math.max(0, Math.min(1, (f + 50) / 96)); return 2.05 * (1 - t) + 6.05 * t - b * (2.7 * (1 - t) + 5.85 * t); };
/** Tramos de la cerca: centro, giro y costado. */
export const TRAMOS: [x: number, f: number, giro: number][] = (() => { const out: [number, number, number][] = [], R = RECINTO, L = CERCA.tramo; for (let i = 0; i < 23; i++) for (const s of [-1, 1]) out.push([s * (R.x + 0.3), R.f1 - L * (i + 0.5), s * 90]); for (let i = 0; i < 20; i++) out.push([-42 + L * (i + 0.5), R.f0 - 0.3, 180]); return out; })();
export const GARITAS: Point[] = [[-1, 1], [1, 1], [-1, -1], [1, -1]].map(([a, b]): Point => [a * (RECINTO.x + 0.2), b > 0 ? RECINTO.f1 + 0.2 : RECINTO.f0 - 0.2]), REJAS: Point[] = [-1, 1].flatMap((s) => Array.from({ length: 7 }, (_, i): Point => [s * (12 + 4.2 * (i + 0.5)), RECINTO.f1 + 0.2]));

const girada = (x: number, f: number, g: number, x0: number, x1: number, f0: number, f1: number): Ring => { const s = Math.sin(g * RAD), c = Math.cos(g * RAD), q = (u: number, v: number): Point => [x + c * u + s * v, f - s * u + c * v]; return [q(x0, f0), q(x1, f0), q(x1, f1), q(x0, f1)]; };
function topes() {
  const { out, pon, redondo, anillo } = estorbos(), [, N1, N2] = PISOS, W = ADENTRO, A = AFUERA;
  const barra = (b: Brazo, u0: number, u1: number, r0: number, r1: number, top: number, base?: number) => { const [p, q] = [en(b, u0, r0), en(b, u1, r1)]; pon(p[0], q[0], p[1], q[1], top, base); };
  for (const b of Object.keys(BRAZOS) as Brazo[]) {
    const { tramos, fin } = BRAZOS[b], n0 = b === 'atras' ? 3 : 0;
    for (const s of [-1, 1]) {
      barra(b, s * W, s * A, NACE, fin + 0.9, ALERO);
      // Primer piso: un machón al comienzo de cada tramo.
      for (let i = 0; i < tramos; i++) barra(b, s * 2.82, s * 3.78, junta(i) - 0.48, junta(i) + 0.48, 4.5);
      // Segundo piso: el muro del corredor con una puerta por celda, y los muros entre ellas.
      for (let i = n0; i < tramos; i++) { barra(b, s * 2.06, s * 2.58, junta(i), medio(i) - 0.625, N1 + 4.2, N1 - 0.4); barra(b, s * 2.06, s * 2.58, medio(i) + 0.625, junta(i + 1), N1 + 4.2, N1 - 0.4); barra(b, s * 2.1, s * W, junta(i) - 0.16, junta(i) + 0.16, N1 + 4.2, N1 - 0.4); }
      if (b !== 'frente') { barra(b, s * 1.3, s * A, fin, fin + 0.9, ALERO); barra(b, s * 1, s * 1.34, fin - 0.85, fin + 0.5, 2.5); }
    }
    if (b !== 'frente') barra(b, -1.3, 1.3, fin, fin + 0.9, ALERO, 3.6);
  }
  // Los chaflanes, los machones de la rotonda y las barandas de los dos balcones.
  for (const sx of [-1, 1]) for (const sf of [-1, 1]) anillo([[W, NACE], [A, NACE], [NACE, A], [NACE, W]].map(([x, f]): Point => [sx * x, sf * f]), ALERO);
  esquinas(7.1).forEach(([x, f], k) => anillo(girada(x, f, (k + 0.5) * 45, -0.56, 0.56, -0.56, 0.56), ALERO)); const r0 = esquinas(VACIO - 0.05), r1 = esquinas(VACIO + 0.2); for (const z of [N1, N2]) r0.forEach((p, k) => { const j = (k + 1) % 8; anillo([p, r0[j], r1[j], r1[k]], z + 1.05, z - 0.5); });
  // El frente: macizo a los lados del portal, con las rejas abiertas contra el zaguán, y todo cerrado arriba.
  { const F = FRENTE; for (const s of [-1, 1]) { pon(s * 1.95, s * F.medio, BRAZOS.frente.fin, F.f + 0.1, 15.8); pon(s * 1.55, s * 1.95, F.f - 2.5, F.f - 0.4, 3.3); for (const [a, b] of [[2.85, 5.25], [9.75, 10.85]]) pon(s * a, s * b, F.f, F.f + 0.98, 15.8); } pon(-1.95, 1.95, BRAZOS.frente.fin, F.f, 15.8, 5.3); }
  // La escalera: cada tiro entre sus barandas, el fondo cerrado y el ojo del último piso.
  { const [a, c] = TIROS; for (const s of [-1, 1]) { for (let r = a.r - 0.25; r < llega(a); r += 1.5) { const q = Math.min(r + 1.5, llega(a)), arriba = q > c.r ? altura(c, q) + 1 : 0; barra('atras', s * 1.62, s * 1.8, r, q, Math.max(altura(a, q) + 1, arriba)); } barra('atras', s * 1.72, s * 1.84, OJOS[1][0] - 0.1, OJOS[1][1], N2 + 1.05, N2 - 0.4); } barra('atras', -1.62, 1.62, llega(a) - 0.12, llega(a), 5.4); barra('atras', -1.84, 1.84, OJOS[1][0] - 0.16, OJOS[1][0] - 0.04, N2 + 1.05, N2 - 0.4); }
  // Lo que se exhibe, las celdas y las mesas.
  redondo(0, 0, 2.16, 0.9); redondo(0, 0, 1.5, 2); for (const c of COSAS) { const [w, d, h, o = 0] = c.talla, z = PISOS[c.piso]; anillo(girada(c.x, c.f, c.giro, -w, w, o - d, o + d), z + h, z ? z - 0.3 : undefined); } for (const c of CELDAS) for (const [x0, x1, f0, f1, h] of ESTORBA[c.pieza]) anillo(girada(c.x, c.f, c.giro, x0, x1, f0, f1), N1 + h, N1 - 0.3);
  for (const [mesas, z, dentro] of [[CAFE, 0, true], [TERRAZA, 0, false], [TALLER, N2, true]] as const) mesas.forEach((m, i) => { const base = z ? z - 0.3 : undefined; redondo(...m, 0.4, z + 0.75, base); for (const q of sillas(m, i, dentro)) redondo(...q, 0.27, z + 0.92, base); });
  // Patios: la cerca, las garitas, la reja, los árboles y los muebles.
  for (const [x, f] of TRAMOS) { const lado = Math.abs(x) > RECINTO.x, z = afuera(x, f) + CERCA.alto; if (lado) pon(x - 0.34, x + 0.34, f - 2.1, f + 2.1, z); else pon(x - 2.1, x + 2.1, f - 0.34, f + 0.34, z); } for (const [x, f] of GARITAS) redondo(x, f, 1.45, afuera(x, f) + 6); for (const [x, f] of REJAS) pon(x - 2.1, x + 2.1, f - 0.3, f + 0.3, 2.9);
  for (const [x, f, t, e] of ARBOLES) redondo(x, f, tronco(t, e), 6); for (const [x, f] of FAROLAS) redondo(x, f, 0.22, 4); for (const [x, f, g] of BANCOS) anillo(girada(x, f, g, -1, 1, -0.32, 0.32), 0.95); for (const [x, f, g] of ASIENTOS) anillo(girada(x, f, g, -0.95, 0.95, -0.24, 0.24), 0.62);
  redondo(...FUENTE, 2.1, 1); for (const [, x, f] of PUESTOS) redondo(x, f, 0.7, 1.6); redondo(...CEIBA, 2, 0.62); anillo(girada(...JAGUAR, GIRO_JAGUAR, -1.03, 1.03, -0.5, 0.5), 1.4); for (const [x, f, w, d] of MATERAS) pon(x - w / 2, x + w / 2, f - d / 2, f + d / 2, 0.62); for (const s of [-1, 1]) pon(s * (EXPLANADA.x - 0.05), s * (EXPLANADA.x + 0.4), EXPLANADA.f0, GRADAS.f + GRADAS.n * GRADAS.huella, 0.75);
  return out;
}

/** Vueltas de los visitantes: la que entra, rodea el aerolito y mira los dos brazos; las que salen a los jardines; y la de la explanada. */
const jardin = (sx: number, sf: number): Ring => ([[10, 10], [39.6, 10], [39.6, sf > 0 ? 43.35 : 47.8], [10, sf > 0 ? 43.35 : 47.8]] as Point[]).map(([x, f]): Point => [sx * x, sf * f]);
const RONDAS: Ring[] = [
  [[0.9, 57], [0.9, 13], [1.2, 8], [2.4, 5.4], [5.4, 2.4], [8, 1.2], [13, 1.4], [33.5, 1.4], [33.5, -1.4], [13, -1.4], [8, -1.2], [5.4, -2.4], [2.4, -5.4], [-2.4, -5.4], [-5.4, -2.4], [-8, -1.2], [-13, -1.4], [-33.5, -1.4], [-33.5, 1.4], [-13, 1.4], [-8, 1.2], [-5.4, 2.4], [-2.4, 5.4], [-1.2, 8], [-0.9, 13], [-0.9, 57]],
  ...[1, -1].map((s): Ring => [[s * 8, 0.6], [s * 14, 1.9], [s * 34, 0.6], [s * 39, 0.6], [s * 39.4, 9.8], [s * 39.6, 43.5], [s * 10, 43.3], [s * 10, 10], [s * 38, 9.6], [s * 38.4, -0.6], [s * 34, -0.6], [s * 14, -1.9], [s * 8, -0.6]]),
  jardin(1, 1), jardin(-1, 1), jardin(1, -1), jardin(-1, -1),
  [[-20, 57.2], [-8, 56.8], [8, 57], [20, 57.2], [20, 52.8], [9.4, 52.8], [6.5, 50], [-6.5, 50], [-9.4, 52.8], [-20, 52.8]],
];
const PIEDRA = '#b9a98a', CLARA = '#d8c9aa', TEJA = '#b06a4a', P8 = esquinas(10.6);
export const PANOPTICO: Hito = {
  id: 'museo-nacional', mira: 'occidente', corre: 0, frente: -8, centro: [0, 5], radio: 74, anden: 'calado', llegada: [[0.8, 57], [0, 44]],
  cota: (crudo) => Math.max(...[-20, -11, 0, 11, 20].map((x) => crudo(x, 47.6))) + 0.3,
  pisos: [{ loma: 0.24, en: grada }, { en: piso }], altos, topes, huecos: [caja(-RECINTO.x, RECINTO.x, RECINTO.f0, RECINTO.f1)], rondas: RONDAS, andable: [caja(-42, 42, -50, 61)], cesped: CANTEROS,
  siembra: [...ARBOLES.map(([x, f, t, e]): [number, number, number, Species] => [x, f, t, e]), ...borde],
  bultos: [[-AFUERA, AFUERA, 9, 45, ALERO, PIEDRA, 0, TEJA], [-AFUERA, AFUERA, -40.9, -9, ALERO, PIEDRA, 0, TEJA], [9, 36.7, -AFUERA, AFUERA, ALERO, PIEDRA, 0, TEJA], [-36.7, -9, -AFUERA, AFUERA, ALERO, PIEDRA, 0, TEJA], [-FRENTE.medio, FRENTE.medio, 44, FRENTE.f, 15.8, CLARA, 0, CLARA], [-RECINTO.x, RECINTO.x, RECINTO.f0, RECINTO.f1, 0.06, '#c9bb9c'], [-EXPLANADA.x, EXPLANADA.x, RECINTO.f1, EXPLANADA.f1, 0.06, '#d6cbb4']],
  prismas: [[P8.map(([x, f]): Point => [x * 1.15, f * 1.15]), ALERO + 0.1, PIEDRA, 0, TEJA], [P8, 21.5, TEJA, ALERO, TEJA], [esquinas(2.5), 25.6, '#4f6b5a', 21, '#4f6b5a']],
};
/** Si un punto del museo cae en un cantero. */
export const enCantero = (x: number, f: number) => CANTEROS.some((r) => inside([x, f], r));
