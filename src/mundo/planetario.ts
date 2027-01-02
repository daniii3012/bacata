// El Planetario: un edificio bajo y redondo de piedra junto al parque, con el teatro de estrellas en la mitad, el museo del espacio alrededor y la terraza encima.
// El frente da al occidente: `f` crece hacia la calle y `x` hacia el sur. Los ángulos van de `f` hacia `x`, en grados, desde el centro del edificio.
import { caja, estorbos, type Hito } from './hito.ts';
import type { Point, Ring } from './plano.ts';

export const LOTE = { x: 29, f: 33 }, C: Point = [0, -4], RAD = Math.PI / 180;
/** Radios: la pantalla mide veintitrés metros de lado a lado. */
export const R = { pantalla: 11.45, teatro: 12.4, tambor: 13, dentro: 25.4, fuera: 26 };
/** Alturas: el piso de adentro queda ocho escalones arriba de la plazoleta. */
export const SALA = 2, CIELO_RASO = 6.3, TERRAZA = 6.75, PRETIL = 7.8, PUERTA = 2.5;
/** La media naranja de afuera y la de la pantalla: altura del centro y radio. */
export const CASCO = { z: 2.2, r: 13 }, PANTALLA = { z: 3.4, r: 11.53, orilla: 4.6 };
export const polar = (r: number, g: number): Point => [C[0] + r * Math.sin(g * RAD), C[1] + r * Math.cos(g * RAD)];
export const radio = (x: number, f: number) => Math.hypot(x - C[0], f - C[1]);
export const sector = (r0: number, r1: number, p: number, q: number): Ring => [polar(r0, p), polar(r1, p), polar(r1, q), polar(r0, q)];
const ang = (x: number, f: number) => Math.atan2(x - C[0], f - C[1]) / RAD;

/** El nicho de la entrada: muro recto con vidrieras, atrio y escalinata. */
export const NICHO = { x: 11.25, f: 14, atrio: 21.6 }, ALERO = { x: 9.5, f: 24, ancho: 12.9, atras: 18.8, z0: 6, z1: 7.15 }, ESCALINATA = { x: 7, f: 21.6, n: 8, huella: 0.42, alza: 0.25 }, VIDRIERA = 6.4, ENTRADAS = [-3.6, 0, 3.6];
export const ALA = Math.atan2(NICHO.x, Math.sqrt(R.fuera ** 2 - NICHO.x ** 2)) / RAD;
/** Las gradas que suben del parque a la terraza, abiertas al cielo por el costado norte. */
export const GRADAS = { medio: 3.6, x0: -25.9, n: 27, huella: 0.34, alza: 0.25, paso: 1.3 }, DESCANSO = GRADAS.x0 + GRADAS.n * GRADAS.huella;
export const enGradas = (x: number, f: number) => Math.abs(f - C[1]) < GRADAS.medio && x < 0 && radio(x, f) > R.teatro && radio(x, f) < R.fuera + 0.1;
export const grada = (x: number) => (x < GRADAS.x0 ? 0 : Math.min(TERRAZA, GRADAS.alza * (Math.floor((x - GRADAS.x0) / GRADAS.huella) + 1)));
/** Por dónde se corta un anillo de radio `r` contra las gradas. */
export const borde = (r: number) => Math.asin(Math.min(1, (GRADAS.medio + 0.15) / r)) / RAD;

/** Teatro: butacas en ruedos, con cuatro pasillos, alrededor del proyector. */
export const RUEDOS = [4.7, 5.85, 7, 8.15, 9.3, 10.3], PASILLOS = [0, 90, 180, 270], PUERTAS = [0, 180];
export const BUTACAS: [x: number, f: number, g: number][] = RUEDOS.flatMap((r) => { const n = Math.floor((2 * Math.PI * r) / 0.68); return Array.from({ length: n }, (_, i): number => (i * 360) / n + 180 / n).filter((g) => PASILLOS.every((p) => Math.abs(Math.sin((g - p) * RAD)) * r > 0.85 || Math.cos((g - p) * RAD) < 0)).map((g): [number, number, number] => [...polar(r, g), g + 180]); });

/** Museo del espacio: cinco salas abiertas al corredor, y al final la biblioteca de astronomía. */
export const TABIQUES = [62, 95, 128, 161, 194, 227], CORREDOR = 19.4;
export const PIEZAS: [pieza: string, r: number, g: number, medio: number, alto: number][] = [['pla_luna', 22.3, 78, 1.15, 3], ['pla_rover', 22.5, 111, 1.75, 1.6], ['pla_cohete', 22.4, 144, 1, 4], ['pla_traje', 22.7, 169, 0.65, 2.2], ['pla_traje', 22.7, 186, 0.65, 2.2], ['pla_meteorito', 22, 202, 0.55, 1.5], ['pla_meteorito', 22.6, 211, 0.55, 1.5], ['pla_meteorito', 22, 220, 0.55, 1.5]];
export const ESTANTES: [r: number, g: number][] = [[23.2, 233], [23.2, 241.5]], LECTURA: Point[] = [polar(16.6, 246)], MOSTRADOR: Point = [14.6, 11.6], CAFE: Point[] = [polar(20.6, -48), polar(22.4, -58), polar(17.4, -60), polar(21, -70)], CONSOLA: Point = polar(11.2, 158);
export const TELESCOPIOS: Point[] = [[20, 62], [21, 100], [19.5, 140], [21.5, 200]].map(([r, g]) => polar(r, g)), BANCAS: [number, number, number][] = [[-5.4, 15, 0], [5.4, 15, 0]], SABIO: Point = [20.5, 23.4], BANCOS: [number, number, number][] = [[16.6, 27.6, 60], [-17, 27.4, -60]];
/** Pasto en gajos, desde el sendero que rodea el muro hasta la orilla del lote; quedan libres la entrada y el pie de las gradas. */
const orilla = (g: number): Point => { const s = Math.sin(g * RAD), c = Math.cos(g * RAD), r = Math.min((LOTE.x - 0.1) / Math.max(1e-6, Math.abs(s)), (c > 0 ? 25.3 - C[1] : LOTE.f - 0.1 + C[1]) / Math.max(1e-6, Math.abs(c))); return polar(r, g); };
const esquina = (x: number, f: number) => (Math.atan2(x - C[0], f - C[1]) / RAD + 360) % 360, CORTES = [...Array.from({ length: 24 }, (_, i) => 27 + (i * 233) / 23), 280, 290, 300, 310, 320, 333, ...[-1, 1].flatMap((s) => [esquina(s * (LOTE.x - 0.1), 25.3), esquina(s * (LOTE.x - 0.1), -LOTE.f + 0.1)])].sort((p, q) => p - q);
export const PRADOS: Ring[] = CORTES.slice(1).map((q, i): [number, number] => [CORTES[i], q]).filter(([p, q]) => q - p > 0.2 && !(p > 258 && q < 282)).map(([p, q]): Ring => [polar(27.5, p), orilla(p), orilla(q), polar(27.5, q)]);

export function piso(x: number, f: number): number | undefined {
  if (Math.abs(x) > LOTE.x || Math.abs(f) > LOTE.f) return undefined; if (enGradas(x, f)) return grada(x);
  if (Math.abs(x) < NICHO.x + 0.25 && f > NICHO.f - 1 && f < NICHO.atrio) return SALA; if (radio(x, f) < R.fuera) return SALA;
  const E = ESCALINATA; if (Math.abs(x) < E.x && f >= E.f && f < E.f + E.n * E.huella) return Math.max(0, SALA - E.alza * (Math.floor((f - E.f) / E.huella) + 1)); return 0;
}
export const altos = (x: number, f: number): number[] => { const r = radio(x, f); return r > R.tambor - 0.3 && r < R.fuera && !enGradas(x, f) && !(Math.abs(x) < NICHO.x && f > NICHO.f) ? [TERRAZA] : []; };

function topes() {
  const { out, pon, redondo, anillo } = estorbos(), T = TERRAZA, N = NICHO, E = ESCALINATA, G = GRADAS;
  const curvo = (r0: number, r1: number, p: number, q: number, top: number, base?: number) => { const n = Math.max(1, Math.ceil((q - p) / 6)); for (let i = 0; i < n; i++) anillo(sector(r0, r1, p + ((q - p) * i) / n, p + ((q - p) * (i + 1)) / n), top, base); };
  // Muro de afuera, con su pretil; y el tambor del teatro, que arriba es el arranque de la cúpula.
  curvo(R.dentro, R.fuera, ALA, 270 - borde(R.fuera), PRETIL); curvo(R.dentro, R.fuera, -90 + borde(R.fuera), -ALA, PRETIL);
  const a = Math.asin(1.1 / R.tambor) / RAD; for (const p of PUERTAS) curvo(R.teatro, R.tambor, p - a, p + a, 15, SALA + PUERTA); curvo(R.teatro, R.tambor, a, 180 - a, 15); curvo(R.teatro, R.tambor, 180 + a, 360 - a, 15);
  // El nicho: vidrieras con tres puertas, costados y baranda del atrio.
  const xs = [-N.x, ...ENTRADAS.flatMap((e) => [e - 0.95, e + 0.95]), N.x]; for (let i = 0; i < xs.length; i += 2) pon(xs[i], xs[i + 1], N.f - 0.4, N.f, PRETIL); pon(-N.x, N.x, N.f - 0.4, N.f, PRETIL, SALA + PUERTA);
  for (const s of [-1, 1]) { pon(s * N.x, s * (N.x + 0.5), N.f - 0.4, N.atrio, s > 0 ? SALA + 1.05 : SALA + 1.05); pon(s * N.x, s * (N.x + 0.5), N.f - 0.4, 19.5, PRETIL); pon(s * E.x, s * (N.x + 0.5), N.atrio - 0.3, N.atrio, SALA + 1.05); for (let i = 0; i < 4; i++) pon(s * E.x, s * (E.x + 0.45), E.f + i * 0.84, E.f + (i + 1) * 0.84, SALA - i * 0.5 + 0.6); }
  // Gradas: antepechos a lado y lado hasta el descanso, donde se abre a la terraza.
  for (const s of [-1, 1]) pon(G.x0 + 0.2, DESCANSO - 0.1, C[1] + s * G.medio, C[1] + s * (G.medio + 0.3), PRETIL);
  // Debajo del descanso el corredor termina en muro.
  for (const s of [-1, 1]) pon(DESCANSO - 0.1, -R.teatro, C[1] + s * G.medio, C[1] + s * (G.medio + 0.3), T - 0.1);
  for (const g of TABIQUES) { const p = polar(CORREDOR, g), q = polar(R.dentro, g), d = [Math.cos(g * RAD) * 0.11, -Math.sin(g * RAD) * 0.11]; anillo([[p[0] - d[0], p[1] - d[1]], [q[0] - d[0], q[1] - d[1]], [q[0] + d[0], q[1] + d[1]], [p[0] + d[0], p[1] + d[1]]], CIELO_RASO - 0.1); }
  const alto = (v: number) => SALA + v, redonda = (x: number, f: number, r: number, h: number) => redondo(x, f, r, alto(h), SALA - 0.5);
  redonda(C[0], C[1], 1.95, 2.8); for (const [x, f] of BUTACAS) redonda(x, f, 0.3, 1.05); redonda(...CONSOLA, 0.85, 1.3); for (const [, r, g, m, h] of PIEZAS) redonda(...polar(r, g), m, h);
  for (const [r, g] of ESTANTES) for (const d of [-1.4, 0, 1.4]) redonda(...polar(r + d * 0.9, g), 0.5, 2.1); for (const p of LECTURA) redonda(...p, 1.3, 1); redonda(...MOSTRADOR, 1.35, 1.1); for (const p of CAFE) redonda(...p, 0.95, 1);
  for (const [x, f] of BANCAS) pon(x - 1, x + 1, f - 0.3, f + 0.3, alto(0.5)); for (const p of TELESCOPIOS) redondo(...p, 0.5, T + 1.6, T - 0.4); redondo(...SABIO, 1.05, 4.6); for (const [x, f] of BANCOS) redondo(x, f, 0.8, 0.9);
  return out;
}

const vuelta = (r: number, p: number, q: number, paso = 12): Ring => { const n = Math.ceil((q - p) / paso); return Array.from({ length: n + 1 }, (_, i) => polar(r, p + ((q - p) * i) / n)); };
export const PLANETARIO: Hito = {
  id: 'planetario', mira: 'occidente', corre: 0, frente: 0, centro: [0, 0], radio: 46, anden: 'calado', llegada: [[2, 31.6], [0, 0]], cota: (crudo) => crudo(0, 20) + 0.34,
  pisos: [{ en: piso }], altos, topes, huecos: [caja(-LOTE.x, LOTE.x, -LOTE.f, LOTE.f)], andable: [caja(-LOTE.x, LOTE.x, 25.4, LOTE.f), caja(-13, 13, 12, 25.4), caja(-LOTE.x, -20, -8.6, 0.6), vuelta(R.fuera + 1.3, 0, 345, 15)],
  rondas: [[[-27, 29], [26, 29], [26, 31.4], [-27, 31.4]], [...vuelta(17.4, 30, 222), ...vuelta(18.6, 30, 222).reverse()]],
  cesped: PRADOS, siembra: [[-24, 20, 1.3, 'urapan', 0.17], [25.4, 15.5, 1.2, 'pino', 0.17], [-25.6, -28.6, 1.3, 'eucalipto', 0.17], [25.4, -28, 1.3, 'urapan', 0.17], [-16, 23.4, 1, 'palma', 0.17], [14.6, 22.6, 0.8, 'sietecueros', 0.17]],
  bultos: [], prismas: [[R.fuera, 7.6, '#e6d3a4', '#a9aaa4'], [12.2, 11.5, '#f4f2ea', '#ffffff'], [8.5, 14, '#f7f5ee', '#ffffff'], [4.6, 15.2, '#faf8f2', '#ffffff']].map(([r, h, c, q]) => [Array.from({ length: 30 }, (_, i) => polar(r as number, i * 12)), h as number, c as string, 0, q as string]),
};
