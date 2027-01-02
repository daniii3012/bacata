// Salitre Mágico: el parque de diversiones. Una avenida desde la taquilla hasta la carpa, la rueda y el avión a un lado, la montaña rusa al otro y el trencito dándole la vuelta a todo.
// `x` corre a la derecha de quien entra por la 63 y `f` hacia la calle.
import { estorbos, type Crudo, type Hito, type Prisma, type Tope } from './hito.ts';
import { Carrilera, rizo, type P3 } from './montana.ts';
import type { Point, Ring } from './plano.ts';

export const RAD = Math.PI / 180, LOTE = { x: 81, f: 59.5 }, REJA = { x: 79.6, n: -58.2, s: 57 };
export const ENTRADA = { medio: 6, f0: 53.6, f1: 57, ancho: 17 }, TORNIQUETES = [-4.4, -2.2, 0, 2.2, 4.4];
export const RUEDA = { x: -46, f: -30, r: 22, z: 24.8, n: 24, cuelga: 2.1, x0: -59, x1: -33, f0: -41, f1: -18 };
export const ANDEN = { x0: -50.5, x1: -41.5, f0: -28.7, f1: -23, z: 0.6, n: 3 }, PASO = 0.3;

// La montaña rusa: sube por oriente, cae por el norte y vuelve por el medio con dos rizos.
const LZ = 1.2, A: P3 = [31, -28.4, 2.4], r1 = rizo(A, 1, 10, 5, 2.8), a1 = r1[r1.length - 1], B: P3 = [a1[0] + 4.6, a1[1], 2.4], r2 = rizo(B, 1, 10, 5, 2.8), b1 = r2[r2.length - 1];
export const GUIA: P3[] = [[30, -8, LZ], [42, -8, LZ], [54, -8, LZ], [62, -10, 1.5], [67.4, -15.6, 2], [68.5, -22.5, 3.2], [68.5, -33, 13.3], [68.5, -43.4, 23.4], [66.6, -48.6, 25.6], [61.2, -51, 25.6], [54.5, -51, 24], [47, -51, 17.4], [39, -51, 8], [31, -50.8, 3.2], [23, -49.2, 3.4], [16.4, -44.4, 7.4], [14, -37.6, 10.4], [16.8, -31.6, 8], [23, -28.8, 3.6], ...r1, [a1[0] + 2.3, a1[1], 2.4], ...r2, [b1[0] + 4, b1[1] + 0.1, 2.6], [60, -31.4, 4], [63, -26.4, 6], [60, -21.4, 6.6], [54, -19.8, 5], [46.5, -19.6, 7.4], [39, -19.6, 4], [31, -20, 2.6], [23.4, -20.2, 3], [17.4, -17.8, 3.2], [15.2, -13.4, 2.4], [17.8, -9.2, 1.6], [23.6, -8, LZ]];
export const MONTANA = new Carrilera(GUIA, { sube: [5, 8], rizos: [[19, 18 + r1.length], [20 + r1.length, 19 + r1.length + r2.length]], brio: 0.68 }), CERCO = { x0: 11.5, x1: 73.4, f0: -53.4, f1: -2.8 }, ESTACION = { x0: 29, x1: 52, f0: -6.5, f1: -2.8, z: 1.05, n: 6, g0: 37, g1: 43.5 }, CARROS = { n: 5, paso: 2.3, sobre: 0.18 };
/** Arcos que sostienen cada rizo: el centro, las patas y la punta. */
export const ARCOS = [{ x: 36.2, f: -29.6, z: 18.2, pata: 4.9 }, { x: 47.2, f: -32.5, z: 18.5, pata: 4.9 }];
/** Parales: cada tantos metros, donde no haya riel por debajo. */
export const PARALES: { x: number; f: number; z: number; s: number }[] = (() => { const q = MONTANA.puntos, out: { x: number; f: number; z: number; s: number }[] = []; let ultimo = -9; for (let i = 0; i < q.length; i++) { const { p, n } = q[i], s = i * MONTANA.paso; if (s - ultimo < 4.4 || n[2] < 0.52 || p[2] < 1.15) continue; if (q.some((o, j) => Math.abs(j - i) > 8 && Math.abs(j - i) < q.length - 8 && Math.hypot(o.p[0] - p[0], o.p[1] - p[1]) < 1.5 && o.p[2] < p[2])) continue; out.push({ x: p[0] - n[0] * 0.62, f: p[1] - n[1] * 0.62, z: p[2] - n[2] * 0.62, s }); ultimo = s; } return out; })();

// El trencito: un óvalo de esquinas redondas por dentro de la reja.
const esquina = (x: number, f: number, g: number, r = 10): P3[] => [0, 30, 60, 90].map((a) => [x + r * Math.sin((g + a) * RAD), f + r * Math.cos((g + a) * RAD), 0.34]);
export const TREN = new Carrilera([[-20, 50.6, 0.34], [0, 50.6, 0.34], [30, 50.6, 0.34], [52, 50.6, 0.34], ...[...esquina(66.4, 40.6, 0)], [76.4, 14, 0.34], [76.4, -14, 0.34], ...esquina(70.8, -50.1, 90, 5.6), [30, -55.7, 0.34], [-10, -55.7, 0.34], [-44, -55.7, 0.34], ...esquina(-66.4, -45.7, 180), [-76.4, -14, 0.34], [-76.4, 14, 0.34], ...esquina(-66.4, 40.6, 270), [-44, 50.6, 0.34]], { calma: 2.6, suaviza: 30 });
export const PARADA = { x0: -36, x1: -20, f0: 46.6, f1: 49.8, z: 0.3 };

/** El jet parqueado: la nariz mira a la calle y se sube por la puerta de adelante. */
export const AVION = { x: -50, cola: 1, nariz: 31, eje: 4, r: 1.7, piso: 2.72, medio: 1.16, f0: 9.4, f1: 27.6, puerta: 26.4, n: 14, x1: -44.2 }, PASTO: Ring = [[-72, -13], [-31, -13], [-31, 40], [-72, 40]];
/** Sillas del avión: una a un lado del pasillo y dos al otro. */
export const FILAS = Array.from({ length: 16 }, (_, i) => 10.3 + i * 0.92), PASILLO: [number, number] = [-0.56, 0.2];
export const CARRUSEL = { x: 0, f: 10, r: 5.6, reja: 7, n: 16 }, VOLADORAS = { x: 26, f: 19, z: 7.3, r: 4.1, cuelga: 4.2, n: 16, reja: 9.4 }, BARCO = { x: 58, f: 15, z: 9.4, x0: 46.5, x1: 69.5, f0: 10.2, f1: 19.8 }, CHOCONES = { x0: 31, x1: 54, f0: 33, f1: 47, z: 0.2, borde: 1.6, n: 11 };
export const CARPA = { x: -10, f: -28, medio: 9 }, MESAS: Point[] = [[-14.5, -32.5], [-10, -33.4], [-5.5, -32.5], [-15, -27.6], [-5, -27.6], [-12.4, -23.4], [-7.6, -23.4], [5, -24], [5.4, -30.5], [5, -37]];
/** Casetas: cuál, dónde y hacia dónde atiende. */
export const CASETAS: [pieza: string, x: number, f: number, giro: number][] = [['sal_crispetas', -18, 43, 90], ['sal_tiro', -18, 35.4, 90], ['sal_pesca', -18, 27.8, 90], ['sal_algodon', 16.5, 44, 270], ['sal_perros', 16.5, 36.4, 270], ['sal_argollas', 16.5, 28.8, 270], ['sal_perros', -21.6, -28, 90], ['sal_helados', -10, -40.6, 0]];
export const GLOBOS: Point[] = [[-11.8, 21.4], [11.4, -5.2]], FAROLAS: Point[] = [[-9, 47], [9, 47], [-9.4, 37], [9.4, 37], [-9.4, 24], [10.4, 25], [-10.5, 0], [10.5, 2], [-17, -10.5], [4.6, -16.6], [10, -40], [-29.4, 30], [-29.4, 14], [40, 27], [66, 30], [70, 4], [-28, -46], [-66, -46]], BANCAS: [x: number, f: number, giro: number][] = [[-9.6, 31, 90], [9.6, 31.4, 270], [-9.6, 17, 90], [-10.4, 5, 90], [12.8, 12.6, 270], [-24, -14, 0], [22, 2, 180], [46, 4, 0], [34, 29.6, 0], [60, 29, 180]];
export const ARBOLES: [number, number, number, 'palma' | 'urapan' | 'caucho' | 'eucalipto' | 'pino' | 'sietecueros' | 'acacia', number][] = [[-11, 51.8, 0.9, 'palma', 0], [11, 51.8, 0.95, 'palma', 0], [-24, 54.4, 1, 'palma', 0], [24, 54.4, 0.9, 'palma', 0], [-69, 36, 0.9, 'urapan', 0], [-69, 22, 1, 'eucalipto', 0], [-69.5, 8, 0.9, 'caucho', 0], [-69, -9, 1, 'urapan', 0], [-35, 37, 0.7, 'sietecueros', 0], [-34, -9, 0.7, 'acacia', 0], [-70, -26, 1, 'pino', 0], [-71, -38, 1.05, 'eucalipto', 0], [-64, -50, 1, 'pino', 0], [-48, -50.4, 0.9, 'urapan', 0], [-28, -50.6, 1, 'eucalipto', 0], [-12, -50.5, 0.95, 'pino', 0], [4, -50.2, 0.9, 'urapan', 0], [70.6, 42, 0.9, 'urapan', 0], [71, 28, 0.9, 'sietecueros', 0], [62, 42, 0.8, 'acacia', 0], [71.5, 6, 0.8, 'caucho', 0]];

const rect = (x0: number, x1: number, f0: number, f1: number): Ring => [[x0, f0], [x1, f0], [x1, f1], [x0, f1]];
/** Escalones que bajan hacia la calle desde el borde `f1` de una tarima. */
const baja = (f: number, f1: number, n: number, z: number) => (f > f1 && f < f1 + PASO * (n - 1) ? (z * (n - 1 - Math.floor((f - f1) / PASO))) / n : undefined);
export const loma = (x: number, f: number, crudo: Crudo) => (f < -33 ? Math.max(0, crudo(x, f) + 0.21) : f > 57.3 ? (crudo(x, f) + 0.05) * Math.min(1, (f - 57.3) / 2) : 0);
/** La escalerilla del avión, en la fracción de su largo. */
export const escalerilla = (x: number, f: number) => { const a = AVION.x + 1.75; return Math.abs(f - AVION.puerta) < 0.62 && x > a && x < AVION.x1 ? (AVION.piso * Math.min(AVION.n, Math.ceil(((AVION.x1 - x) / (AVION.x1 - a)) * AVION.n))) / AVION.n : undefined; };
export function piso(x: number, f: number, crudo: Crudo): number | undefined {
  if (Math.abs(x) > LOTE.x || Math.abs(f) > LOTE.f) return undefined; const T = ANDEN, E = ESTACION, C = CHOCONES, P = PARADA;
  if (x > T.x0 && x < T.x1) { if (f > T.f0 && f <= T.f1) return T.z; const z = baja(f, T.f1, T.n, T.z); if (z !== undefined) return z; }
  if (x > E.x0 && x < E.x1 && f > E.f0 && f <= E.f1) return E.z; if (x > E.g0 && x < E.g1) { const z = baja(f, E.f1, E.n, E.z); if (z !== undefined) return z; }
  if (x > C.x0 && x < C.x1 && f > C.f0 && f < C.f1) return C.z; if (x > P.x0 && x < P.x1 && f > P.f0 - 0.35 && f < P.f1) return f > P.f0 ? P.z : P.z / 2; if (Math.hypot(x - CARRUSEL.x, f - CARRUSEL.f) < CARRUSEL.r + 0.05) return 0.35;
  return escalerilla(x, f) ?? loma(x, f, crudo);
}
export const altos = (x: number, f: number): number[] => { const A = AVION, u = x - A.x; return (Math.abs(u) < A.medio + 0.1 && f > A.f0 && f < A.f1) || (u > 0 && u <= 1.78 && Math.abs(f - A.puerta) < 0.5) ? [A.piso] : []; };

/** Reja de tubo entre dos puntos. */
export const REJAS: [Point, Point][] = (() => {
  const E = ENTRADA.ancho + ENTRADA.medio, R = RUEDA, C = CERCO, B = BARCO, S = ESTACION, caja = (x0: number, x1: number, f0: number, f1: number, g0: number, g1: number): [Point, Point][] => [[[x0, f0], [x1, f0]], [[x0, f0], [x0, f1]], [[x1, f0], [x1, f1]], [[x0, f1], [g0, f1]], [[g1, f1], [x1, f1]]], aro = (x: number, f: number, r: number, n: number, abre: number): [Point, Point][] => Array.from({ length: n }, (_, i): [Point, Point] => [0, 1].map((e) => { const g = (abre + (360 * (i + e + 0.5)) / n) * RAD; return [x + r * Math.sin(g), f + r * Math.cos(g)] as Point; }) as [Point, Point]).slice(0, n - 1);
  return [[[-REJA.x, REJA.n], [REJA.x, REJA.n]], [[-REJA.x, REJA.n], [-REJA.x, REJA.s]], [[REJA.x, REJA.n], [REJA.x, REJA.s]], [[-REJA.x, REJA.s], [-E, REJA.s]], [[E, REJA.s], [REJA.x, REJA.s]], ...caja(R.x0, R.x1, R.f0, R.f1, -48.5, -43.5), ...caja(C.x0, C.x1, C.f0, C.f1, S.g0, S.g1), ...caja(B.x0, B.x1, B.f0, B.f1, 56.8, 59.2), ...aro(CARRUSEL.x, CARRUSEL.f, CARRUSEL.reja, 18, 0), ...aro(VOLADORAS.x, VOLADORAS.f, VOLADORAS.reja, 22, 0)];
})();

function topes(): Tope[] {
  const { out, pon, redondo, anillo } = estorbos(), E = ENTRADA, girada = (x: number, f: number, g: number, a: number, b: number, top: number, base?: number) => { const c = Math.cos(g * RAD), s = Math.sin(g * RAD); anillo([[-a, -b], [a, -b], [a, b], [-a, b]].map(([u, v]): Point => [x + c * u + s * v, f - s * u + c * v]), top, base); };
  for (const [a, b] of REJAS) { const l = Math.hypot(b[0] - a[0], b[1] - a[1]); girada((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, Math.atan2(-(b[1] - a[1]), b[0] - a[0]) / RAD, l / 2, 0.07, a[1] > 56 || b[1] > 56 || Math.abs(a[0]) > 79 ? 2.3 : 1.15); }
  for (const s of [-1, 1]) { pon(Math.min(s * E.medio, s * (E.medio + E.ancho)), Math.max(s * E.medio, s * (E.medio + E.ancho)), E.f0, E.f1, 6); } for (const x of TORNIQUETES) pon(x - 0.34, x + 0.34, 54.6, 56, 1.15);
  // Rueda: el borde del andén, las patas y los motores.
  const T = ANDEN; pon(T.x0, T.x1, T.f0 - 0.1, T.f0 + 0.05, T.z + 1.05); for (const x of [T.x0, T.x1]) pon(x - 0.06, x + 0.06, T.f0, T.f1, T.z + 1); pon(T.x0, -48.6, T.f1 - 0.1, T.f1, T.z + 1); pon(-43.4, T.x1, T.f1 - 0.1, T.f1, T.z + 1); for (const s of [-1, 1]) for (const t of [-1, 1]) pon(RUEDA.x + s * 9.6 - 1, RUEDA.x + s * 9.6 + 1, RUEDA.f + t * 7.4 - 1, RUEDA.f + t * 7.4 + 1, 6);
  // Montaña rusa: la plataforma con su baranda, el riel del embarque y los parales.
  const S = ESTACION; pon(S.x0, S.x1, S.f0 - 0.08, S.f0 + 0.04, S.z + 1); for (const x of [S.x0, S.x1]) pon(x - 0.06, x + 0.06, S.f0, S.f1, S.z + 1.05); pon(S.x0, S.g0, S.f1 - 0.1, S.f1, S.z + 1.05); pon(S.g1, S.x1, S.f1 - 0.1, S.f1, S.z + 1.05); for (const x of [30.2, 36, 44.6, 50.8]) { redondo(x, -3.4, 0.14, 5); redondo(x, -11.1, 0.14, 5); }
  for (const p of PARALES) redondo(p.x, p.f, 0.22, p.z); for (const c of ARCOS) for (const s of [-1, 1]) redondo(c.x, c.f + s * c.pata, 0.3, 4); { const q = MONTANA.puntos; for (let i = 0; i < q.length; i += 3) if (q[i].p[2] < 2.2) redondo(q[i].p[0], q[i].p[1], 0.8, q[i].p[2] + 0.1); }
  // Avión: panza, alas, motores, tren de aterrizaje, paredes de la cabina y sillas.
  const V = AVION, v = V.x; for (const s of [-1, 1]) { const u = (a: number, b: number): [number, number] => [v + Math.min(s * a, s * b), v + Math.max(s * a, s * b)], P: [number, number, number][] = s > 0 ? [[V.f0, V.puerta - 0.5, 0], [V.puerta + 0.5, V.f1, 0]] : [[V.f0, V.f1, 0]]; for (const [a, b] of P) pon(...u(V.medio, 1.72), a, b, 5.7, 2.3); redondo(v + s * 2.3, 14, 0.5, 2.6); anillo([[v + s * 1.3, 20], [v + s * 12.4, 10], [v + s * 12.4, 7.4], [v + s * 1.3, 11.6]], 3.4, 2.5); pon(...u(1.3, 2.9), 4, 8.2, 5.6, 3.5); }
  redondo(v, 26.6, 0.35, 2.4); pon(v - 1.2, v + 1.2, V.f0 - 0.1, V.f0 + 0.05, 5, 2.4); pon(v - 1.2, v + 1.2, V.f1 - 0.05, V.f1 + 0.1, 5, 2.4); for (const f of FILAS) { pon(v - 1.16, v + PASILLO[0], f - 0.2, f + 0.3, V.piso + 1.05, V.piso - 0.1); pon(v + PASILLO[1], v + 1.16, f - 0.2, f + 0.3, V.piso + 1.05, V.piso - 0.1); }
  for (let i = 0; i < 6; i++) { const a = v + 1.75, l = (V.x1 - a) / 6, x = a + l * i, z = (V.piso * (V.x1 - x)) / (V.x1 - a); for (const s of [-1, 1]) pon(x, x + l, V.puerta + s * 0.66 - 0.05, V.puerta + s * 0.66 + 0.05, z + 0.95, z > 2.6 ? z - 1 : undefined); }
  redondo(CARRUSEL.x, CARRUSEL.f, CARRUSEL.r - 0.3, 4); redondo(VOLADORAS.x, VOLADORAS.f, 1.6, 9); const C = CHOCONES; for (const [a, b, c, d] of [[C.x0 + C.borde, C.x1 - C.borde, C.f0 + C.borde - 0.2, C.f0 + C.borde], [C.x0 + C.borde, C.x1 - C.borde, C.f1 - C.borde, C.f1 - C.borde + 0.2], [C.x0 + C.borde - 0.2, C.x0 + C.borde, C.f0 + C.borde, C.f1 - C.borde], [C.x1 - C.borde, C.x1 - C.borde + 0.2, C.f0 + C.borde, C.f1 - C.borde]]) pon(a, b, c, d, C.z + 0.75);
  for (const x of [C.x0 + 0.4, (C.x0 + C.x1) / 2, C.x1 - 0.4]) for (const f of [C.f0 + 0.4, C.f1 - 0.4]) redondo(x, f, 0.2, 5); for (const s of [-1, 1]) { pon(BARCO.x + s * 6.2 - 1, BARCO.x + s * 6.2 + 1, BARCO.f - 2.8, BARCO.f + 2.8, 0.62); for (const t of [-1, 1]) { redondo(BARCO.x + s * 5, BARCO.f + t * 2.6, 0.5, 8); redondo(BARCO.x + s * 4.4, BARCO.f + t * 2.5, 0.28, 8); } } pon(BARCO.x - 5.6, BARCO.x + 5.6, BARCO.f - 1.1, BARCO.f + 1.1, 2.6);
  for (const s of [-1, 1]) for (const t of [-1, 1]) redondo(CARPA.x + s * CARPA.medio, CARPA.f + t * CARPA.medio, 0.2, 4); for (const s of [-1, 1]) redondo(CARPA.x + s * 4, CARPA.f, 0.16, 8); for (const [x, f] of MESAS) redondo(x, f, 0.95, 1); for (const [, x, f, g] of CASETAS) girada(x, f, g, 1.9, 1.15, 3.2);
  for (const [x, f] of GLOBOS) redondo(x, f, 0.5, 2.2); for (const [x, f] of FAROLAS) redondo(x, f, 0.16, 5); for (const [x, f, g] of BANCAS) girada(x, f, g, 0.95, 0.3, 0.86); for (const [x, f, , t] of ARBOLES) redondo(x, f, t === 'palma' ? 0.22 : 0.34, 4); const P = PARADA; for (const x of [P.x0 + 0.5, -28, P.x1 - 0.5]) redondo(x, P.f0 + 0.3, 0.12, 4); for (const s of [-1, 1]) pon(-28 + s * 5 - 1.3, -28 + s * 5 + 1.3, P.f0 + 0.24, P.f0 + 0.66, P.z + 0.8);
  return out;
}
const banda = (p: P3, w: number, h: number): [Ring, number, number] => [rect(p[0] - w, p[0] + w, p[1] - w, p[1] + w), p[2] + h, p[2] - h];
export const SALITRE: Hito = {
  id: 'salitre-magico', mira: 'sur', corre: 0, frente: 0, centro: [0, 0], radio: 104, anden: 'calado', llegada: [[0, 58.6], [0, 20]], cota: (crudo) => crudo(0, 0) + 0.21, pisos: [{ en: piso }], altos, topes, huecos: [rect(-LOTE.x, LOTE.x, -LOTE.f, LOTE.f)], andable: [rect(-LOTE.x, LOTE.x, -LOTE.f, LOTE.f)],
  rondas: [[[-6, 44], [-6.8, 30], [-9, 12], [-6, -4], [-3, -14], [7.6, -14], [8.2, 6], [12.5, 24], [7, 34], [6, 46]], [[20, 6], [20, 0], [44, 2.4], [62, 2], [71, 8], [70, 24], [44, 28.6], [39, 20], [37.6, 8]], [[-22, -10], [-26, 20], [-26, 38], [-22.6, 20], [-20, -8], [-20, -16], [-28, -44], [-62, -44], [-62, -16], [-36, -15.4]].map(([x, f]): Point => [x, f])],
  siembra: ARBOLES.map(([x, f, t, e]): [number, number, number, typeof e, number] => [x, f, t, e, 0.2]), cesped: [PASTO, rect(-71, 10, -53.6, -43), rect(13, 72.6, -52.6, -12)],
  bultos: [], prismas: [
    ...[-1, 1].map((s): Prisma => [rect(Math.min(s * 6, s * 23), Math.max(s * 6, s * 23), 53.6, 57), 5.4, '#c0673c', 0]), [rect(-6.4, 6.4, 54.6, 55.6), 8.4, '#2f7fae', 5.6], [rect(CHOCONES.x0, CHOCONES.x1, CHOCONES.f0, CHOCONES.f1), 5.6, '#c9443a', 4.6], [rect(ESTACION.x0, ESTACION.x1, -10, ESTACION.f1), 5, '#3f6fb0', 4.2],
    [rect(AVION.x - 1.5, AVION.x + 1.5, 3, 31), 5.4, '#e9e5da', 2.4, '#c0392b'], [[[AVION.x - 12.4, 8], [AVION.x, 13], [AVION.x + 12.4, 8], [AVION.x + 12.4, 10], [AVION.x, 20], [AVION.x - 12.4, 10]], 3.2, '#dcdcd6', 2.8], [rect(AVION.x - 0.3, AVION.x + 0.3, 1, 5), 10.4, '#c0392b', 5],
    ...Array.from({ length: 32 }, (_, i): Prisma => { const g = (i * 11.25) * RAD, x = RUEDA.x + RUEDA.r * Math.sin(g), z = RUEDA.z - RUEDA.r * Math.cos(g); return [rect(x - 2, x + 2, RUEDA.f - 1, RUEDA.f + 1), z + 1.2, i % 2 ? '#f0ede2' : '#c0392b', z - 1.2]; }), ...[-1, 1].map((s): Prisma => [[[RUEDA.x + s * 9.6 - 0.8, RUEDA.f - 1], [RUEDA.x + s * 9.6 + 0.8, RUEDA.f - 1], [RUEDA.x + s * 9.6 + 0.8, RUEDA.f + 1], [RUEDA.x + s * 9.6 - 0.8, RUEDA.f + 1]], 12, '#eeeae0', 0]), [rect(RUEDA.x - 1.4, RUEDA.x + 1.4, RUEDA.f - 2, RUEDA.f + 2), 26.2, '#eeeae0', 23.4],
    ...MONTANA.puntos.filter((_, i) => i % 5 === 0).map((q): Prisma => { const [r, top, base] = banda(q.p, 1.1, 0.45); return [r, top, '#e2b236', base]; }), ...PARALES.filter((_, i) => i % 2 === 0).map((p): Prisma => [rect(p.x - 0.25, p.x + 0.25, p.f - 0.25, p.f + 0.25), p.z, '#eceae2', 0]),
    [[[CARPA.x - 9, CARPA.f - 9], [CARPA.x + 9, CARPA.f - 9], [CARPA.x + 9, CARPA.f + 9], [CARPA.x - 9, CARPA.f + 9]], 4.6, '#f2efe6', 3.4], [rect(CARPA.x - 5, CARPA.x + 5, CARPA.f - 2, CARPA.f + 2), 7, '#f6f3ea', 4.6], ...[CARRUSEL, VOLADORAS].map((c, i): Prisma => [Array.from({ length: 14 }, (_, k): Point => [c.x + 5.4 * Math.sin((k * Math.PI) / 7), c.f + 5.4 * Math.cos((k * Math.PI) / 7)]), i ? 8.6 : 5.6, i ? '#e2b236' : '#c9443a', i ? 7.2 : 3.6]),
  ],
};
