// Mirador de aviones: una loma de pasto con gradas de palo al borde de la pista sur, parqueadero de gravilla, comida y una plataforma de madera.
// El frente da a la calle: `f` crece hacia los carros y los aviones pasan del lado de -f.
import { caja, estorbos, type Hito } from './hito.ts';
import type { Point, Ring } from './plano.ts';

export const LOTE = { x: 42, f: 23 }, PISTA = -124;
/** La loma: falda que sube desde los carros, paso de la cresta y gradas que bajan hacia la pista. */
export const LOMA = { x0: -26, x1: 16, orilla: 4, pie: 5.5, c0: -2.5, c1: -4.5, alto: 1.75, n: 6, huella: 1.2, alza: 0.25 }, FIN = LOMA.c1 - LOMA.n * LOMA.huella;
const punta = (x: number) => Math.max(0, Math.min(1, (x - LOMA.x0 + LOMA.orilla) / LOMA.orilla, (LOMA.x1 + LOMA.orilla - x) / LOMA.orilla));
export function loma(x: number, f: number) {
  const L = LOMA, e = punta(x); if (!e || f >= L.pie || f <= FIN) return 0; if (f > L.c0) return (e * L.alto * (L.pie - f)) / (L.pie - L.c0); if (f >= L.c1) return e * L.alto; return e * (L.alto - L.alza * (Math.floor((L.c1 - f) / L.huella) + 1));
}
/** Filas de tablones para sentarse: borde de la grada, altura de donde se sienta uno y de donde pone los pies. */
export const FILAS = [0, 2, 4, 6].map((i) => ({ f: LOMA.c1 - i * LOMA.huella, z: LOMA.alto - i * LOMA.alza, pies: LOMA.alto - (i + 1) * LOMA.alza })).map((q) => ({ ...q, pies: Math.max(0, q.pies) })), TABLON = 0.12;
/** Tramos de tablón: quedan dos pasos libres para subir. */
export const TRAMOS: [number, number][] = [[-25, -12.4], [-10.8, 1.2], [2.8, 15]];
export const TARIMA = { x0: 24, x1: 38, f0: -15, f1: -5, z: 3 }, SUBIDA = { x: 30, ancho: 1, f: 0.04, huella: 0.42, alza: 0.25 }, PARALES: Point[] = [24.3, 28.7, 33.3, 37.7].flatMap((x): Point[] => [[x, -14.7], [x, -5.3]]);
export const altos = (x: number, f: number): number[] => { const T = TARIMA, S = SUBIDA; if (x >= T.x0 && x <= T.x1 && f >= T.f0 && f <= T.f1) return [T.z]; return Math.abs(x - S.x) < S.ancho && f < S.f && f > T.f1 ? [Math.min(T.z, S.alza * (Math.floor((S.f - f) / S.huella) + 1))] : []; };

export const PARQUEO = { x0: -41, x1: 19, f0: 6.4, f1: 19.4, fila: 12.6 };
export const CARROS: { modelo: string; x: number; f: number; giro: number }[] = ['campero', 'compacto', '', 'sedan', 'zapatico', 'compacto', 'ye', '', 'sedan', 'campero', 'compacto', '', 'sedan', 'compacto', 'campero', ''].map((modelo, i) => ({ modelo, x: -36 + i * 3.3, f: PARQUEO.fila, giro: 180 })).filter((c) => c.modelo);
export const PUESTOS: [pieza: string, x: number, f: number, giro: number, medio: number, hondo: number][] = [['gra_contenedor', 26, 15.6, 180, 3.05, 1.25], ['sal_perros', 33.1, 15.6, 180, 1.95, 1.2], ['sal_helados', 38.4, 15.6, 180, 1.95, 1.2]];
export const MESAS: Point[] = [[24.6, 8.4], [29.2, 6.3], [33.6, 9], [38.3, 6.4]], BAJO: Point[] = [[26.5, -10], [34.5, -8.6]];
export const CATALEJOS: [x: number, f: number, z: number][] = [[-14, -3.95, LOMA.alto], [4.6, -3.95, LOMA.alto], [26.5, -14.3, 3], [31, -14.3, 3], [35.5, -14.3, 3]], TRIPODES: [x: number, f: number, z: number][] = [[10.4, -3.8, LOMA.alto], [-7.4, -14, 0]];
export const SILLAS: [x: number, f: number, z: number, giro: number][] = [[-21.4, -3.5, LOMA.alto, 176], [-20.4, -3.6, LOMA.alto, 186], [-19.4, -3.4, LOMA.alto, 180], [20.6, -15.6, 0, 172], [21.6, -15.4, 0, 184], [-33.2, 3.6, 0, 180], [-32.2, 3.5, 0, 190]];
export const MANTAS: [cual: 'a' | 'b' | 'c', x: number, f: number, giro: number][] = [['a', -33, -15, 12], ['b', -20.5, -15.6, -8], ['c', -11.6, -18, 20], ['b', 3.4, -15.2, 5], ['a', 12.6, -17.8, -14], ['c', 27, -18.6, 9], ['a', 36, -18.4, -6]];
/** Cometas: quién la sostiene, cuánta cuerda le dio y hacia dónde la lleva el viento. */
export const COMETAS: { pieza: 'a' | 'b' | 'c'; x: number; f: number; z: number; cuerda: number; rumbo: number; sube: number }[] = [
  { pieza: 'a', x: -27, f: -18.4, z: 0, cuerda: 24, rumbo: 74, sube: 50 }, { pieza: 'b', x: -3.4, f: -19.2, z: 0, cuerda: 31, rumbo: 84, sube: 56 }, { pieza: 'c', x: 18.4, f: -19.4, z: 0, cuerda: 27, rumbo: 68, sube: 47 }, { pieza: 'a', x: -8, f: -3.3, z: LOMA.alto, cuerda: 38, rumbo: 79, sube: 60 }, { pieza: 'b', x: 13.4, f: -3.2, z: LOMA.alto, cuerda: 20, rumbo: 90, sube: 42 },
];
export const LETRERO: Point = [9, 20.9], TABLERO: Point = [21.6, 2.4], AVIONETA: Point = [-35.5, -5], MANGA: Point = [-39.4, -19.6], FAROLAS: Point[] = [[-30, 19.9], [-8, 19.9], [20.4, 17.6]], POSTES: Point[] = [[22.4, 11.6], [41, 11.6], [22.4, 3.2], [41, 3.2]];
export const REJA: [Point, Point][] = [[[-41.8, -22.3], [41.8, -22.3]], [[-41.8, -22.3], [-41.8, 6]], [[41.8, -22.3], [41.8, 19]]];
/** El prado de abajo, sin el pedazo que tapa cada manta. */
const PRADO: [number, number, number, number][] = [...MANTAS.map((m) => m[1]), 41.4 + 1.25].flatMap((x, i, xs): [number, number, number, number][] => { const de = i ? xs[i - 1] + 1.25 : -41.4, m = MANTAS[i]; return [[de, x - 1.25, -22, FIN - 0.3], ...(m ? [[x - 1.25, x + 1.25, -22, m[2] - 1.1], [x - 1.25, x + 1.25, m[2] + 1.1, FIN - 0.3]] as [number, number, number, number][] : [])]; }).filter((r) => r[3] - r[2] > 0.3);
/** Pasto: la falda, las gradas y el prado de las mantas. */
export const PASTO: [number, number, number, number][] = [[-29.6, 19.6, LOMA.c0 + 0.45, LOMA.pie - 0.3], ...Array.from({ length: LOMA.n }, (_, i): [number, number, number, number] => { const f1 = LOMA.c1 - i * LOMA.huella; return [-29.6, 19.6, f1 - LOMA.huella + (i % 2 ? 0.66 : 0.3), f1 - 0.26]; }), ...PRADO, [-41.4, -30.2, FIN, LOMA.pie - 0.3], [20.2, 23.3, FIN, -1.3]];

function topes() {
  const { out, pon, redondo } = estorbos(), T = TARIMA, S = SUBIDA, lado = (fn: (s: 1 | -1) => void) => { fn(1); fn(-1); };
  for (const [p, q] of REJA) pon(p[0] - 0.08, q[0] + 0.08, p[1] - 0.08, q[1] + 0.08, 2.1);
  for (const [x, f] of PARALES) pon(x - 0.13, x + 0.13, f - 0.13, f + 0.13, 2.7); const b = T.z - 0.3, h = T.z + 1.05;
  pon(T.x0, T.x0 + 0.12, T.f0, T.f1, h, b); pon(T.x1 - 0.12, T.x1, T.f0, T.f1, h, b); pon(T.x0, T.x1, T.f0, T.f0 + 0.12, h, b); pon(T.x0, S.x - S.ancho, T.f1 - 0.12, T.f1, h, b); pon(S.x + S.ancho, T.x1, T.f1 - 0.12, T.f1, h, b);
  lado((s) => { for (let i = 0; i < 4; i++) { const f1 = S.f - i * 1.26, f0 = f1 - 1.26; pon(S.x + s * S.ancho, S.x + s * (S.ancho + 0.1), f0, f1, Math.min(T.z, (S.f - f0) * 0.6) + 1); } }); pon(S.x - S.ancho, S.x + S.ancho, -4.9, -2.5, 1.5);
  for (const [, x, f, , m, d] of PUESTOS) pon(x - m, x + m, f - d, f + d, 2.9); for (const [x, f] of [...MESAS, ...BAJO]) redondo(x, f, 0.95, 1); for (const [x, f, z] of CATALEJOS) redondo(x, f, 0.24, z + 1.5, z - 0.3); for (const [x, f, z] of TRIPODES) redondo(x, f, 0.4, z + 1.6, z - 0.3);
  for (const [x, f, z] of SILLAS) pon(x - 0.32, x + 0.32, f - 0.32, f + 0.3, z + 0.9, z - 0.3); lado((s) => pon(LETRERO[0] + s * 3.5 - 0.12, LETRERO[0] + s * 3.5 + 0.12, LETRERO[1] - 0.2, LETRERO[1] + 0.6, 3.4)); pon(TABLERO[0] - 1.45, TABLERO[0] + 1.45, TABLERO[1] - 0.08, TABLERO[1] + 0.12, 2.2);
  redondo(...AVIONETA, 0.5, 4); redondo(...MANGA, 0.18, 6); for (const [x, f] of FAROLAS) redondo(x, f, 0.2, 8); for (const [x, f] of POSTES) redondo(x, f, 0.12, 4);
  return out;
}

export const MIRADOR: Hito = {
  id: 'mirador-aviones', mira: 'sur', corre: 0, frente: 0, centro: [0, 0], radio: 52, anden: 'calado', llegada: [[18.6, 21.4], [15, -20]], cota: (crudo) => crudo(0, 0) + 0.16,
  pisos: [{ en: (x, f) => (Math.abs(x) > LOTE.x || Math.abs(f) > LOTE.f ? undefined : loma(x, f)) }], altos, topes, huecos: [caja(-LOTE.x, LOTE.x, -LOTE.f, LOTE.f)], andable: [caja(-LOTE.x, LOTE.x, 5.5, LOTE.f), caja(20, LOTE.x, -1, 6)],
  rondas: [[[-40.6, 21.8], [4, 21.8], [4, 22.6], [-40.6, 22.6]], [[24.2, 1.2], [39.8, 1.2], [39.8, 4], [24.2, 4]], [[-40.4, -20.6], [40, -20.6], [40, -21.5], [-40.4, -21.5]], [[-24, -2.9], [14, -2.9], [14, -2.7], [-24, -2.7]]],
  cesped: PASTO.map(([x0, x1, f0, f1]): Ring => caja(x0, x1, f0, f1)), siembra: [[-39.4, 9.8, 1.2, 'urapan', 0.17], [40.2, -1.6, 1.1, 'urapan', 0.17], [22.3, -20.6, 0.7, 'acacia', 0.17], [-37.6, -11, 0.9, 'acacia', 0.17]],
  bultos: [[LOMA.x0, LOMA.x1, FIN, LOMA.pie, 1.4, '#a9bf7a', 0, '#b5ca86'], [TARIMA.x0, TARIMA.x1, TARIMA.f0, TARIMA.f1, 3, '#b98a5c', 0, '#c79b6c'], ...PUESTOS.map(([, x, f, , m, d], i): Hito['bultos'][number] => [x - m, x + m, f - d, f + d, 2.8, ['#1f8f8a', '#f0b92e', '#8fc4dc'][i]]), ...CARROS.map((c, i): Hito['bultos'][number] => [c.x - 0.9, c.x + 0.9, c.f - 2, c.f + 2, 1.3, ['#c5362c', '#4f86b8', '#e7b73a', '#efeadb', '#5d8a55'][i % 5]])],
};
