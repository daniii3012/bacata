// La biblioteca Virgilio Barco: un caracol de ladrillo medio hundido en el parque. Por una pasarela se entra al vestíbulo redondo; de ahí se baja a la sala de lectura o se sube por la rampa que le da la vuelta hasta la cubierta. Dónde queda cada cosa, qué se pisa y qué estorba.
import type { Species } from '../arte/arboles.ts';
import { estorbos, rueda, type Crudo, type Hito } from './hito.ts';
import { inside, type Point, type Ring } from './plano.ts';

/** El origen es el centro del vestíbulo; `f` crece al occidente, `x` al sur y los ángulos van de `f` hacia `x`, en grados. El anillo da tres cuartos de vuelta y se abre al oriente, por donde se entra. */
export const GAJOS = 17, MEDIA = 135, GAJO = (2 * MEDIA) / GAJOS, EJE = (GAJOS - 1) / 2, RAD = Math.PI / 180;
/** Radios (piezas/hitos/barco.py). */
export const R = { vestibulo: 7.6, rampa: 8, baranda: 11.2, sala: 11.6, columna: 18.2, mezanine: 25, fachada: 33, fuera: 33.4, terraza: 36, agua: 41.5, muro: 42, lote: 50 };
/** Alturas: la sala queda hundida; encima van el mezanine, la terraza de afuera y la cubierta. */
export const SALA = -2.4, MEZANINE = 0.9, TERRAZA = 4, CUBIERTA = 5.8, TAMBOR = 8.5, AGUA = -2.72;
export const polar = (r: number, g: number): Point => [r * Math.sin(g * RAD), r * Math.cos(g * RAD)];
export const radio = (x: number, f: number) => Math.hypot(x, f), angulo = (x: number, f: number) => Math.atan2(x, f) / RAD;
/** Mitad de cada gajo y junta con el anterior. */
export const gajo = (i: number) => -MEDIA + GAJO * (i + 0.5), junta = (i: number) => -MEDIA + GAJO * i;
/** De un gajo al edificio: `u` a lo ancho y `r` desde el centro. */
export const enGajo = (g: number, u: number, r: number): Point => { const s = Math.sin(g * RAD), c = Math.cos(g * RAD); return [u * c + r * s, -u * s + r * c]; };

/** La rampa nace al lado norte de la entrada y llega a la cubierta después de tres cuartos de vuelta. */
export const LLEGA = 116, SALE: Point = [118.5, 132.5];
export const rampa = (g: number) => CUBIERTA * Math.max(0, Math.min(1, (g + MEDIA) / (LLEGA + MEDIA)));
/** La escalera que baja del vestíbulo a la sala, por el eje y por debajo de la rampa. */
export const BAJA = { medio: 1.7, r0: 12, n: 14, huella: 0.32 }, PASO = 1.7;
const bajada = (f: number) => (SALA / BAJA.n) * Math.max(0, Math.min(BAJA.n, Math.ceil((f - BAJA.r0) / BAJA.huella - 1e-6)));
/** Las dos escaleras de la sala al mezanine, pegadas al muro de cada punta: `u` se aleja del muro y `r` del centro. */
export const SUBE = { u0: 0.5, u1: 2.2, r0: 18.4, n: 22, huella: 0.3 };
/** De la cubierta a la terraza de afuera, por dos gajos. */
export const BAJAN = [5, 11], GRADAS = { medio: 1.05, n: 12, huella: 0.3 };
/** Gajos con puerta al agua, puente y escalera al parque. */
export const PUERTAS = [4, 8, 12], PUERTA = 1.1, PUENTE = 1.4, CORTE = { huella: 0.32, alza: 0.165 };
/** Gajos con lucernario sobre la cubierta; los demás llevan jardín. */
export const LUCERNARIOS = [0, 1, 2, 3, 4, 6, 7, 8];

/** El patio hundido de la entrada, la pasarela que lo cruza y la plazoleta de la llegada. */
export const PATIO = { f: -36 }, PASARELA = { medio: 2.1, muro: 0.35 }, PLAZA = { x: 36, f0: -50, f1: -36 };
/** Teatro al aire libre: seis gradas que miran al escenario, con tres escaleritas. */
export const TEATRO = { x: -14, f: -25.2, r: 4, n: 6, fondo: 0.9, alza: 0.4, pasillos: [-52, 0, 52], ancho: 0.62, lado: 9.7 };
export const ESPEJO = { x0: 6.5, x1: 20, f0: -33, f1: -26.5 }, SUBIDA = { x0: 22.4, f0: -36, f1: -34.2, n: 15, huella: 0.32, fin: 29 };

/** Distancia al muro de la punta, hacia adentro del edificio, y avance a lo largo de él. */
export function punta(x: number, f: number, s: number): { u: number; r: number } { const g = s * MEDIA * RAD, c = Math.cos(g), n = Math.sin(g); return { r: x * n + f * c, u: -s * (x * c - f * n) }; }
export const dePunta = (s: number, u: number, r: number): Point => { const g = s * MEDIA * RAD, c = Math.cos(g), n = Math.sin(g); return [r * n - s * u * c, r * c + s * u * n]; };
/** Altura del parque en el borde del lote, por ese lado. */
export const orilla = (x: number, f: number, crudo: Crudo) => { const k = (R.lote + 0.15) / Math.max(1e-6, radio(x, f)); return crudo(x * k, f * k) + 0.24; };
/** El talud que tapa la ciudad: sube desde el muro del agua y baja hasta el parque. */
export const talud = (x: number, f: number, crudo: Crudo) => { const t = Math.max(0, Math.min(1, (radio(x, f) - R.muro) / (R.lote - R.muro))); return 0.3 * (1 - t) + orilla(x, f, crudo) * t + 1.15 * Math.sin(Math.PI * t) ** 1.2; };
const corte = (r: number, tope: number) => Math.min(tope, SALA + Math.max(0, Math.ceil((r - R.agua) / CORTE.huella - 1e-6)) * CORTE.alza);
export const plaza = (x: number, f: number, crudo: Crudo) => { const t = Math.max(0, Math.min(1, (PLAZA.f1 - f) / 12)); return (crudo(x, Math.min(f, -48)) + 0.24) * t * t * (3 - 2 * t); };
/** Gradas del teatro: la banca y los escalones de los pasillos, que parten cada una en dos. */
export function grada(x: number, f: number) {
  const T = TEATRO, dx = x - T.x, df = f - T.f; if (df > 0 || Math.abs(dx) > T.lado || f < PATIO.f) return undefined; const r = Math.hypot(dx, df), k = (r - T.r) / T.fondo; if (k <= 0) return undefined; if (k >= T.n) return 0;
  const g = Math.atan2(dx, -df) / RAD, pasillo = T.pasillos.some((p) => Math.abs(Math.sin((g - p) * RAD)) * r < T.ancho), n = Math.floor(k) + 1; return SALA + n * T.alza - (pasillo && k % 1 < 0.5 ? T.alza / 2 : 0);
}
/** Muros que cierran las gradas a los lados: de dónde a dónde, contado desde el eje del teatro, y hasta qué altura. */
export const ALAS: [a: number, b: number, top: number][] = Array.from({ length: TEATRO.n }, (_, k): [number, number, number] => [TEATRO.r + k * TEATRO.fondo, k === TEATRO.n - 1 ? TEATRO.lado + 0.3 : TEATRO.r + (k + 1) * TEATRO.fondo, k === TEATRO.n - 1 ? 0.9 : SALA + (k + 1) * TEATRO.alza + 0.62]);
/** Lo de más abajo en cada punto. */
function piso(x: number, f: number, crudo: Crudo): number | undefined {
  const r = radio(x, f), g = angulo(x, f), a = Math.abs(g); if (f < PLAZA.f1) return f >= PLAZA.f0 && Math.abs(x) <= PLAZA.x ? plaza(x, f, crudo) : undefined;
  if (r < R.sala) { if (r < R.rampa || a >= MEDIA) return 0; return Math.abs(x) < PASO + 0.02 && f > 0 ? 0 : rampa(g); }
  if (a >= MEDIA) {
    if (Math.abs(x) <= PASARELA.medio + PASARELA.muro) return 0; const s = SUBIDA; if (f < s.f1 && x > s.x0 && x < s.fin) return Math.min(0, SALA + Math.ceil((x - s.x0) / s.huella - 1e-6) * (-SALA / s.n)); return grada(x, f) ?? SALA;
  }
  if (r < R.fuera) {
    if (f > 0 && Math.abs(x) < BAJA.medio && f < BAJA.r0 + BAJA.n * BAJA.huella) return bajada(f);
    for (const s of [-1, 1]) { const q = punta(x, f, s); if (q.u > SUBE.u0 - 0.1 && q.u < SUBE.u1 && q.r > SUBE.r0 && q.r < R.mezanine + 0.1) return SALA + Math.min(SUBE.n, Math.ceil((q.r - SUBE.r0) / SUBE.huella - 1e-6)) * ((MEZANINE - SALA) / SUBE.n); }
    return SALA;
  }
  if (r < R.terraza) return SALA;
  for (const i of PUERTAS) { const c = gajo(i) * RAD, u = x * Math.cos(c) - f * Math.sin(c), v = x * Math.sin(c) + f * Math.cos(c); if (v > 0 && Math.abs(u) < PUENTE) return v < R.agua ? SALA : r <= R.lote ? corte(v, orilla(...polar(R.lote, gajo(i)), crudo)) : undefined; }
  return r < R.agua ? AGUA : r <= R.lote ? talud(x, f, crudo) : undefined;
}
/** Lo que se pisa encima: la rampa sobre el paso, el mezanine, la cubierta y la terraza. */
function altos(x: number, f: number) {
  const r = radio(x, f), g = angulo(x, f); if (Math.abs(g) >= MEDIA || r < R.rampa || r > R.fuera) return []; if (r < R.sala) return Math.abs(x) < PASO + 0.02 && f > 0 ? [rampa(g)] : []; if (r <= R.mezanine) return [CUBIERTA];
  const out = r < R.fachada ? [MEZANINE, TERRAZA] : [TERRAZA]; for (const i of BAJAN) { const c = gajo(i) * RAD, u = x * Math.cos(c) - f * Math.sin(c), k = Math.ceil((r - R.mezanine) / GRADAS.huella - 1e-6); if (Math.abs(u) < GRADAS.medio && k < GRADAS.n && x * Math.sin(c) + f * Math.cos(c) > 0) out.push(CUBIERTA - (k * (CUBIERTA - TERRAZA)) / GRADAS.n); } return out;
}

/** Muebles: pieza, gajo, corrimiento a lo ancho, radio, altura, giro propio y lo que ocupa (medio ancho, medio fondo, alto). */
export type Mueble = { pieza: string; x: number; f: number; z: number; giro: number; talla: [number, number, number] };
const TALLAS: Record<string, [number, number, number]> = { vba_mesa: [1.65, 1.02, 0.9], vba_estante: [0.34, 2.05, 2.15], vba_bajo: [1.3, 0.34, 1.1], vba_poltronas: [1.42, 0.58, 0.8], vba_barra: [2.5, 0.62, 0.9], vba_mostrador: [1.7, 0.45, 1.1], vba_catalogo: [0.95, 0.4, 1.3] };
const mueble = (pieza: string, i: number, u: number, r: number, z: number, giro = 0): Mueble => { const g = gajo(i), [x, f] = enGajo(g, u, r); return { pieza, x, f, z, giro: g + giro, talla: TALLAS[pieza] }; };
const TODOS = Array.from({ length: GAJOS }, (_, i) => i), ENTRE = TODOS.slice(1, -1);
export const MUEBLES: Mueble[] = [
  ...ENTRE.filter((i) => i !== EJE).map((i) => mueble('vba_mesa', i, 0, 21.7, SALA)),
  ...ENTRE.flatMap((i) => [-1.95, 1.95].map((u) => mueble('vba_estante', i, u, 29.2, SALA))),
  ...ENTRE.filter((i) => Math.abs(i - EJE) > 1).map((i) => mueble(i % 3 === 0 ? 'vba_poltronas' : 'vba_bajo', i, 0, 15, SALA)),
  mueble('vba_mostrador', EJE - 1, 0, 15.4, SALA, 90), mueble('vba_catalogo', EJE + 1, 0, 15.4, SALA, -90),
  ...ENTRE.map((i) => mueble('vba_barra', i, 0, 26.2, MEZANINE)), ...ENTRE.filter((i) => i % 2 === 1).map((i) => mueble('vba_mesa', i, 0, 30.2, MEZANINE)), ...ENTRE.filter((i) => i % 2 === 0).map((i) => mueble('vba_bajo', i, 0, 30.4, MEZANINE)),
];
/** Materas de ladrillo de la cubierta: gajo, radio, medio ancho y medio fondo. */
export const MATERAS = TODOS.filter((i) => !LUCERNARIOS.includes(i) && !BAJAN.includes(i) && i < GAJOS - 2).flatMap((i) => [15.4, 21].map((r): [number, number, number, number] => [i, r, r < 18 ? 1.25 : 1.75, 0.9]));
/** Jardineras del patio: contorno de cada una. */
export const JARDINERAS: Ring[] = [
  [dePunta(1, -0.35, 13.6), dePunta(1, -0.35, 29.6), dePunta(1, -3.2, 29.6), dePunta(1, -3.2, 17.4)],
  [dePunta(-1, -0.35, 13.6), dePunta(-1, -0.35, 29.6), dePunta(-1, -3.2, 29.6), dePunta(-1, -3.2, 17.4)].reverse() as Ring,
  [[2.8, -14.5], [2.8, -33.6], [4.6, -33.6], [4.6, -15.4]], [[-4.2, -33.6], [-2.8, -33.6], [-2.8, -14.5], [-4.2, -15.2]].reverse() as Ring,
];
export const CAFE: Point[] = [[8.4, -20.4], [11.6, -22.8], [14.8, -23.8], [8.2, -23.8]], SILLA = 0.9;
export const sillas = ([x, f]: Point, i: number): Point[] => [0.4, 2.5, 4.6].map((g): Point => [x + Math.sin(g + i) * SILLA, f + Math.cos(g + i) * SILLA]);
export const FAROLAS: Point[] = [[-9, -37.6], [9, -37.6], [-22, -37.6], [22, -37.6], [-9, -47], [9, -47], [-22, -47], [22, -47]];
export const BANCOS: [x: number, f: number, giro: number][] = [-1, 1].flatMap((s): [number, number, number][] => [[s * 13, -43, 0], [s * 18, -43, 0], [s * 5.4, -40.5, -s * 90]]);
/** Árboles del talud y de la plazoleta. */
export const ARBOLES: [x: number, f: number, talla: number, especie: Species][] = [
  ...Array.from({ length: 24 }, (_, i) => -127 + i * 11.05).filter((g) => !PUERTAS.some((i) => Math.abs(g - gajo(i)) < 4.6)).map((g, k): [number, number, number, Species] => [...polar(45.6 + (k % 3) * 1.1, g), 0.85 + ((k * 7) % 5) * 0.08, (['nogal', 'sietecueros', 'urapan', 'cerezo', 'pino', 'chicala', 'caucho'] as const)[(k * 3) % 7]]),
  ...[-1, 1].flatMap((s): [number, number, number, Species][] => [[s * 15.5, -45.6, 1, 'urapan'], [s * 28, -41, 1.05, 'sietecueros'], [s * 31, -46.5, 0.95, 'cerezo']]),
];
type Mata = [x: number, f: number, talla: number, especie: Species, alza: number, fija: boolean];
/** Flores que asoman por el borde de la terraza, jardines de la cubierta y sombra del vestíbulo. */
const ALTAS: Mata[] = [
  ...Array.from({ length: 112 }, (_, i): Mata => [...polar(32.74, -133.4 + i * 2.4), 0.46 + ((i * 7) % 5) * 0.05, i % 3 === 1 ? 'flores' : 'mata', TERRAZA + 0.62, true]),
  ...MATERAS.flatMap(([i, r, w], n) => Array.from({ length: 6 }, (_, k): Mata => [...enGajo(gajo(i), (((k % 3) - 1) * w) / 1.75, r + (k < 3 ? -0.3 : 0.3)), 0.56 + ((k * 5 + n) % 4) * 0.09, (k + n) % 2 ? 'flores' : 'mata', CUBIERTA + 0.46, true])),
  ...Array.from({ length: 7 }, (_, k): Mata => [k ? 0.58 * Math.sin(k * 1.05) : 0, k ? 0.58 * Math.cos(k * 1.05) : 0, k ? 0.66 + (k % 3) * 0.1 : 1.15, k % 3 === 2 ? 'flores' : 'mata', 0.5, true]),
];
/** Setos y flores de los jardines del patio. */
const SETOS = JARDINERAS.flatMap((r, n): Mata[] => { const x0 = Math.min(...r.map((p) => p[0])), x1 = Math.max(...r.map((p) => p[0])), f0 = Math.min(...r.map((p) => p[1])), f1 = Math.max(...r.map((p) => p[1])), out: Mata[] = []; for (let x = x0, i = 0; x < x1; x += 0.92, i++) for (let f = f0, j = 0; f < f1; f += 0.92, j++) { const p: Point = [x + 0.3 * Math.sin(i * 5 + j * 3), f + 0.3 * Math.cos(i * 3 + j * 7)]; if (r.every((a, k) => { const b = r[(k + 1) % r.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return Math.abs((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / l > 0.42; }) && inside(p, r)) out.push([...p, 0.62 + ((i * 7 + j * 5 + n) % 5) * 0.09, (i * 2 + j + n) % 3 === 0 ? 'flores' : 'mata', SALA + 0.42, true]); } return out; });
const tronco = (t: number) => 0.3 * t + 0.06;

const girada = (x: number, f: number, g: number, w: number, d: number): Ring => [[-w, -d], [w, -d], [w, d], [-w, d]].map(([u, v]): Point => { const s = Math.sin(g * RAD), c = Math.cos(g * RAD); return [x + c * u + s * v, f - s * u + c * v]; });
/** Pedazo de anillo entre dos radios y dos ángulos. */
export const sector = (r0: number, r1: number, g0: number, g1: number): Ring => [polar(r0, g0), polar(r1, g0), polar(r1, g1), polar(r0, g1)];
function topes() {
  const { out, pon, redondo, anillo } = estorbos(), C = CUBIERTA, M = MEZANINE, T = TERRAZA;
  /** Muro curvo en pedazos de cinco grados, con la altura que toque en cada uno. */
  const curvo = (r0: number, r1: number, g0: number, g1: number, top: (g: number) => number, base?: number) => { const n = Math.ceil((g1 - g0) / 5); for (let k = 0; k < n; k++) { const p = g0 + ((g1 - g0) * k) / n, q = g0 + ((g1 - g0) * (k + 1)) / n; anillo(sector(r0, r1, p, q), top((p + q) / 2), base); } };
  const abre = (r: number, m: number) => Math.asin(m / r) / RAD;
  // Vestíbulo: el antepecho de la rampa por los dos lados, con el paso a la sala, y el tambor de arriba con su salida.
  for (const [r0, r1] of [[R.vestibulo, R.rampa], [R.baranda, R.sala]]) { const w = abre(r1, PASO), alto = r0 === R.vestibulo ? (g: number) => rampa(g) + 1.05 : () => TAMBOR, fin = r0 === R.vestibulo ? MEDIA : SALE[0]; curvo(r0, r1, -MEDIA, -w, alto); curvo(r0, r1, w, fin, alto); curvo(r0, r1, -w, w, alto, 2.35); }
  curvo(R.baranda, R.sala, SALE[0], SALE[1], () => C - 0.2); curvo(R.baranda, R.sala, SALE[1], MEDIA, () => TAMBOR); { const w = abre(R.sala, 1.6); curvo(R.baranda, R.sala, MEDIA, 180 - w, () => TAMBOR); curvo(R.baranda, R.sala, 180 + w, 360 - MEDIA, () => TAMBOR); }
  for (const s of [-1, 1]) pon(s * PASO, s * (PASO + 0.3), 7.7, R.sala, 2.3); { const [p, q] = [dePunta(1, 0, R.vestibulo), dePunta(1, 0, R.sala)], [v, w] = [dePunta(1, 0.25, R.sala), dePunta(1, 0.25, R.vestibulo)]; anillo([p, q, v, w], C + 1.1); }
  redondo(0, 0, 1.75, 0.72);
  // La escalera que baja, entre antepechos.
  for (const s of [-1, 1]) for (let k = 0; k < 4; k++) { const f0 = R.sala + k * 1.25, f1 = Math.min(f0 + 1.25, BAJA.r0 + BAJA.n * BAJA.huella); pon(s * BAJA.medio, s * (BAJA.medio + 0.25), f0, f1, Math.max(0.1, bajada(f0)) + 1); }
  // Muros de las dos puntas, con puerta bajo el mezanine, y la escalera pegada a cada uno.
  for (const s of [-1, 1]) {
    const muro = (r0: number, r1: number, u0: number, u1: number, top: number, base?: number) => anillo([dePunta(s, u0, r0), dePunta(s, u0, r1), dePunta(s, u1, r1), dePunta(s, u1, r0)], top, base);
    muro(R.sala, R.mezanine, 0, 0.4, C + 1); muro(R.mezanine, 29.4, 0, 0.4, T + 1); muro(29.4, 31.4, 0, 0.4, T + 1, 0.1); muro(31.4, R.fuera, 0, 0.4, T + 1);
    for (let k = 0; k < 6; k++) { const r0 = SUBE.r0 + k * 1.1, h = SALA + ((k + 1) / 6) * (M - SALA); muro(r0, r0 + 1.1, SUBE.u1, SUBE.u1 + 0.2, h + 0.95); }
  }
  // Mezanine, cubierta y terraza: sus antepechos.
  const hueco = (SUBE.u1 / R.mezanine) / RAD, w = abre(R.mezanine, GRADAS.medio); curvo(R.mezanine, R.mezanine + 0.2, -MEDIA + hueco, MEDIA - hueco, () => M + 1.02, M - 0.5);
  { const c = BAJAN.map(gajo), b = T - 0.6; curvo(R.mezanine - 0.25, R.mezanine, -MEDIA, c[0] - w, () => C + 1, b); curvo(R.mezanine - 0.25, R.mezanine, c[0] + w, c[1] - w, () => C + 1, b); curvo(R.mezanine - 0.25, R.mezanine, c[1] + w, MEDIA, () => C + 1, b);
    for (const g of c) for (const s of [-1, 1]) for (let k = 0; k < 3; k++) { const [x, f] = enGajo(g, s * (GRADAS.medio + 0.12), R.mezanine + 0.6 + k * 1.2); anillo(girada(x, f, g, 0.12, 0.6), C + 0.9 - (k * (C - T)) / 3, b); } }
  const q = PUERTAS.map(gajo), v = abre(R.fachada, PUERTA); [[-MEDIA, q[0] - v], [q[0] + v, q[1] - v], [q[1] + v, q[2] - v], [q[2] + v, MEDIA]].forEach(([g0, g1]) => curvo(R.fachada, R.fuera, g0, g1, () => M + 2.6)); curvo(32.3, R.fuera, -MEDIA, MEDIA, () => T + 0.95, T - 0.6); curvo(R.fachada, R.fuera, -MEDIA, MEDIA, () => T, 0.15);
  for (let i = 1; i < GAJOS; i++) for (const r of [R.columna, R.mezanine + 0.35]) redondo(...polar(r, junta(i)), 0.3, C - 0.4);
  for (const m of MUEBLES) anillo(girada(m.x, m.f, m.giro, m.talla[0], m.talla[1]), m.z + m.talla[2], m.z - 0.4);
  // Cubierta: lucernarios y materas.
  for (const i of LUCERNARIOS) { const [x, f] = enGajo(gajo(i), 0, 18); anillo(girada(x, f, gajo(i), 1.55, 3.3), C + 2.6, C - 0.5); } for (const [i, r, a, b] of MATERAS) { const [x, f] = enGajo(gajo(i), 0, r); anillo(girada(x, f, gajo(i), a, b), C + 0.75, C - 0.5); }
  // El agua y el talud, con los tres pasos.
  const u = abre(38, PUENTE), t = abre(R.muro, PUENTE); [[-MEDIA, q[0]], [q[0], q[1]], [q[1], q[2]], [q[2], MEDIA]].forEach(([g0, g1], k) => { const p0 = k ? u : 0, p1 = k < 3 ? u : 0; curvo(R.terraza, R.terraza + 0.4, g0 + p0, g1 - p1, () => SALA + 0.62); curvo(R.agua, R.muro, g0 + (k ? t : 0), g1 - (k < 3 ? t : 0), () => 1.2); });
  for (const g of q) for (const s of [-1, 1]) { for (const [r0, r1, top] of [[R.terraza, R.agua, SALA + 0.95], [R.agua, 46.8, 2], [46.8, R.lote, 1.2]]) { const [x, f] = enGajo(g, s * (PUENTE + 0.15), (r0 + r1) / 2); anillo(girada(x, f, g, 0.15, (r1 - r0) / 2), top); } }
  for (const s of [-1, 1]) { const m = (r0: number, r1: number, top: number) => anillo([dePunta(s, -0.2, r0), dePunta(s, -0.2, r1), dePunta(s, 0.2, r1), dePunta(s, 0.2, r0)], top); m(R.terraza, R.agua, SALA + 0.62); m(R.agua, R.lote, 2); }
  // Patio: pasarela, muro de contención, teatro, espejo de agua y jardines.
  const P = PASARELA, F = PATIO.f; for (const s of [-1, 1]) pon(s * P.medio, s * (P.medio + P.muro), F - 0.2, -11.3, 1);
  for (const [x0, x1] of [[-36, TEATRO.x - TEATRO.lado], [TEATRO.x + TEATRO.lado, -P.medio], [P.medio, SUBIDA.x0 + SUBIDA.n * SUBIDA.huella], [SUBIDA.fin, 36]]) pon(x0, x1, F - 0.3, F, 1);
  pon(SUBIDA.fin, SUBIDA.fin + 0.25, F, SUBIDA.f1 + 0.25, 1); for (let k = 0; k < 5; k++) pon(SUBIDA.x0 + k * 1.32, SUBIDA.x0 + (k + 1) * 1.32, SUBIDA.f1, SUBIDA.f1 + 0.25, Math.min(0, SALA + (k + 1) * 0.55) + 0.95);
  { const T = TEATRO; for (const s of [-1, 1]) { pon(T.x + s * T.lado, T.x + s * (T.lado + 0.3), F, T.f, 0.9); ALAS.forEach(([a, b, top]) => pon(T.x + s * a, T.x + s * b, T.f, T.f + 0.25, top)); } }
  { const e = ESPEJO; pon(e.x0, e.x1, e.f0, e.f1, SALA + 0.62); } for (const r of JARDINERAS) anillo(r, SALA + 1.1); CAFE.forEach((m, i) => { redondo(...m, 0.4, SALA + 0.75); for (const s of sillas(m, i)) redondo(...s, 0.27, SALA + 0.92); });
  for (const [x, f] of FAROLAS) redondo(x, f, 0.2, 4); for (const [x, f, g] of BANCOS) anillo(girada(x, f, g, 0.98, 0.32), 1.1); for (const [x, f, k] of ARBOLES) redondo(x, f, tronco(k), 7);
  return out;
}

const vuelta = (r: number, g0: number, g1: number, paso = 6): Ring => { const n = Math.ceil(Math.abs(g1 - g0) / paso); return Array.from({ length: n + 1 }, (_, k) => polar(r, g0 + ((g1 - g0) * k) / n)); };
/** Quien entra y le da la vuelta al vestíbulo, quien busca un libro, quien camina junto al agua y quien llega por la plazoleta. */
const RONDAS: Ring[] = [
  [[-0.9, -47], [-0.9, -6], ...vuelta(4.4, -160, 160, 20), [0.9, -6], [0.9, -47]],
  [...vuelta(19.5, -122, 122), ...vuelta(26.3, 122, -122)], [...vuelta(34.2, -128, 128), ...vuelta(35.3, 128, -128)], [[-34, -38.6], [34, -38.6], [34, -48.6], [-34, -48.6]],
];
const arco = (r: number, g0: number, g1: number, n: number): Ring => Array.from({ length: n + 1 }, (_, k) => polar(r, g0 + ((g1 - g0) * k) / n)), BARRO = '#c98a62', CLARO = '#d6cbb8', VERDE = '#7f9a55', TAJADA = 9;
const trozos = (r0: number, r1: number): Ring[] => Array.from({ length: TAJADA }, (_, k) => { const p = -MEDIA + (2 * MEDIA * k) / TAJADA, q = p + (2 * MEDIA) / TAJADA; return [...arco(r1, p, q, 3), ...arco(r0, q, p, 2)]; });
export const VIRGILIO_BARCO: Hito = {
  id: 'virgilio-barco', mira: 'occidente', corre: 0, frente: 0, centro: [0, 0], radio: 62, anden: 'calado',
  cota: (crudo) => crudo(0, -49) + 0.24, pisos: [{ en: piso }], altos, topes, huecos: [[...arco(R.lote - 0.15, -MEDIA, MEDIA, 54), [PLAZA.x - 0.15, PLAZA.f1], [PLAZA.x - 0.15, PLAZA.f0 + 0.15], [-PLAZA.x + 0.15, PLAZA.f0 + 0.15], [-PLAZA.x + 0.15, PLAZA.f1]]], andable: [], rondas: RONDAS,
  siembra: [...ARBOLES, ...SETOS, ...ALTAS],
  bultos: [], prismas: [...trozos(R.sala, R.mezanine).map((r): [Ring, number, string, number, string] => [r, CUBIERTA, BARRO, SALA, CLARO]), ...trozos(R.mezanine, R.fuera).map((r): [Ring, number, string, number, string] => [r, TERRAZA, BARRO, SALA, CLARO]), ...trozos(R.terraza, R.agua).map((r): [Ring, number, string, number, string] => [r, -0.1, '#86a7a8', -0.3, '#86a7a8']), ...trozos(R.muro, R.lote).map((r): [Ring, number, string, number, string] => [r, 0.8, VERDE, -1, VERDE]),
    [rueda(0, 0, R.sala, 20), TAMBOR, BARRO, 0, CLARO], [[[-2.4, -36], [2.4, -36], [2.4, -11], [-2.4, -11]], 3, CLARO, 0, CLARO], [[[-36, -50], [36, -50], [36, -36], [-36, -36]], 0.1, '#cfa182', -0.3, '#cfa182']],
};
export const suelo = piso;
