// La estación de Monserrate, abajo, sobre la Circunvalar: casona blanca de arcos y balcones verdes, taquilla, la nave por donde arranca el funicular y, un piso más arriba, la del teleférico.
// Dónde queda cada cosa, qué se pisa y qué estorba. `x` crece hacia el sur y `f` hacia la calle; la cota cero es el piso del corredor de arcos.
import type { Species } from '../arte/arboles.ts';
import { caja, estorbos, type Bulto, type Crudo, type Hito } from './hito.ts';
import { inside, type Point, type Ring } from './plano.ts';

const RAD = Math.PI / 180;
/** Medidas de las piezas (piezas/hitos/funicular.py). */
export const TERRAZA = -1.02, ALTO = 4.76;
export const CASONA = { x0: -2.4, x1: 22.4, fondo: -17.2, eje: -2, paso: 3, arcos: 8, columna: -0.35, muro: -3.7 }, CORREDOR = { x: 1.3, f: -9.6 };
/** Puertas del corredor a la sala, y arcos de la sala al andén. */
export const PUERTAS = [11.5, 14.5, 17.5], ENTRADAS = [6.9, 10.5, 14.1], TAQUILLA = { x0: 1.3, x1: 7.1, f: -9.1, vanos: [2.5, 5.5] };
export const GRADAS = { n: 6, alza: 0.17, huella: 0.32, x0: -2.55, x1: 22.4, f: 0.08 };
/** Escalera de la sala al piso de arriba: dos tramos en línea con su descanso. */
export const ESCALERA = { x: 1, f0: -13.6, f1: -10.4, n: 14, alza: 0.17, huella: 0.3, descanso: 1.1, fin: -9.4 };
export const ALA = { x0: -21.4, x1: -9.4, f0: -17.6, f1: -9 }, BALCON = { x0: -20.6, x1: -10.2, f: -7.75, puertas: [-16.7, -14.1] }, TORREON = { x0: -27, f0: -16, f1: -8.4 }, ANEXO = { x1: 30, f0: -14, f1: -4.4 };
/** Nave del funicular: `x0` es su costado norte, `u` cuenta desde la sala hacia el cerro. Mismo corte que la estación de arriba. */
export const NAVE = { x0: 5, ancho: 11, largo: 18, via: 7, anden: 4.86, foso: 9, sube: 2, alza: 0.15, huella: 0.338, n: 37 };
/** Estación del teleférico, girada para mirar a la cima. `p0` es la mitad de su muro de adentro. */
export const CABLE = { p0: [-15, -20.4] as Point, sesgo: 21, largo: 13, ancho: 10, rueda: 4.4, alto: 4.25 };
const E: Point = [-Math.sin(CABLE.sesgo * RAD), -Math.cos(CABLE.sesgo * RAD)], L: Point = [E[1], -E[0]];
/** Metros hacia la cima y metros de través, contados desde el costado sur de la estación del teleférico. */
export const enCable = (x: number, f: number): Point => { const a = x - CABLE.p0[0], b = f - CABLE.p0[1]; return [a * E[0] + b * E[1], CABLE.ancho / 2 + a * L[0] + b * L[1]]; };
export const deCable = (u: number, w: number): Point => [CABLE.p0[0] + E[0] * u + L[0] * (w - CABLE.ancho / 2), CABLE.p0[1] + E[1] * u + L[1] * (w - CABLE.ancho / 2)];
/** De dónde arranca cada vía y hacia dónde. `riel` es el lomo del riel dentro de la nave. */
export const VIA = { en: [NAVE.x0 + NAVE.via, CASONA.fondo - NAVE.sube + 0.3] as Point, hasta: 18, riel: (d: number) => -1 + 0.44 * Math.max(0, d - 0.3) }, RUEDA = deCable(CABLE.rueda, CABLE.ancho / 2);

/** Borde de la terraza sobre la calle, del norte al sur: por la punta norte queda a ras y hacia el sur gana muro. */
export const ORILLA: Point[] = [[-26, 13.8], [-20, 15], [-8, 17.6], [4, 20.5], [16, 23.7], [28.5, 27.4]], COSTADO = 30, RAMPA = { x0: -31, x1: -26 };
export const orilla = (x: number) => { for (let i = 1; i < ORILLA.length; i++) if (x <= ORILLA[i][0] || i === ORILLA.length - 1) { const [a, b] = [ORILLA[i - 1], ORILLA[i]]; return a[1] + ((b[1] - a[1]) * (x - a[0])) / (b[0] - a[0]); } return 0; };
/** Escalera de la calle a la terraza, metida entre dos muros. */
export const SUBIDA = { x0: 5, x1: 9.4, f: 15.4, n: 17, alza: 0.17, huella: 0.32 }, PIE = 0.95;
export const PLANTA: Ring = [[-26, -9.4], ...ORILLA, [COSTADO, orilla(COSTADO)], [COSTADO, -9.4]];
/** Tramos de muro con baranda, de norte a sur, con el paso de la escalera abierto. */
export const BORDES: [Point, Point][] = (() => {
  const l: Point[] = [...ORILLA, [COSTADO, orilla(COSTADO)], [COSTADO, ANEXO.f1]], en = (x: number): Point => [x, orilla(x)], o: [Point, Point][] = [];
  for (let i = 1; i < l.length; i++) { const [a, b] = [l[i - 1], l[i]]; if (a[0] < SUBIDA.x1 && b[0] > SUBIDA.x0) { if (a[0] < SUBIDA.x0) o.push([a, en(SUBIDA.x0)]); if (b[0] > SUBIDA.x1) o.push([en(SUBIDA.x1), b]); } else o.push([a, b]); } return o;
})();
/** Vestíbulo entre el ala y el teleférico: tapa el quiebre de las dos plantas. */
export const VESTIBULO: Ring = [[-19.67, -17.4], [-10.33, -17.4], deCable(0.1, 0), deCable(0.1, 10)];

/** Lo que hay en la terraza. */
export const MACETAS: Point[] = [[-23, 13.2], [-14, 15.1], [-4.2, 17.4], [3.4, 19.2], [11.2, 21.2], [19.4, 23.5], [26.6, 25.6], [-5.6, -8.6], [23.6, 2.4], [28.9, -3.3]];
export const JARDINERA = { x0: -20.8, x1: -10, f: -7.7 }, ALCORQUES: Point[] = [[-15.5, 6.6], [19.5, 12.4]];
export const FAROLAS: Point[] = [[-19, 14.2], [-8.6, 16.4], [14.4, 22.2], [23.6, 24.8], [-24.4, 0.6], [27.6, 5.4], [-3.4, 9.6], [10.4, 9.6]];
export const BANCOS: [x: number, f: number, giro: number][] = [[-11, 15.8, 194], [-17.4, 14.4, 193], [21.6, 23.2, 196], [-18.2, 3.4, 0], [19.5, 9.4, 180], [15.6, 12.4, -90]];
export const PUESTOS: [pieza: string, x: number, f: number, giro: number][] = [['ofi_obleas', 15.4, 20.4, 194], ['ofi_tintos', 0.4, 17.2, 193], ['ofi_dulces', 27.6, 9, -90], ['ofi_flores', 27.4, 13.2, -90], ['ofi_frutas', 27.2, 17.4, -90]];
export const AVISO: [x: number, f: number, giro: number] = [-7.4, 4.6, -20], CRUZ: Point = [-23.4, 8.6];
/** Bancas de la sala, la rueda vieja y las mesas del café. */
export const ESPERAS: [x: number, f: number, giro: number][] = [[20.9, -6.4, -90], [20.9, -9.2, -90], [9.4, -7, 0], [18.9, -16.2, 0]], RELIQUIA: Point = [19.2, -12.6], MESAS: Point[] = [[-19.4, -10.8], [-19.4, -13.6], [-12.2, -10.8], [-15.4, -11.2], [-19.6, -8.55], [-11.2, -8.55]], BARRA = { x0: -21, x1: -17.6, f: -16.2 };
/** Torniquetes: el centro de cada mueble; se pasa entre uno y otro. */
export const TORNIQUETES = [5.6, 6.8, 8, 9.2, 10.4], CONTROL = -14.4;

const entre = (v: number, a: number, b: number) => v >= a && v <= b;
const peldanos = (d: number) => { const s = ESCALERA, t = s.n * s.huella; if (d <= 0) return 0; if (d < t) return Math.ceil(d / s.huella); if (d < t + s.descanso) return s.n; return Math.min(2 * s.n, s.n + Math.ceil((d - t - s.descanso) / s.huella)); };
/** Piso hecho a mano sobre la cota cero. */
export function piso(x: number, f: number, crudo: Crudo): number | undefined {
  if (f < CASONA.fondo + 0.2) {
    const [u, w] = enCable(x, f); if (entre(u, 0, CABLE.largo) && entre(w, 0, CABLE.ancho)) return ALTO; if (inside([x, f], VESTIBULO)) return ALTO;
    const N = NAVE, v = x - N.x0, d = CASONA.fondo - f; if (entre(v, 0, N.ancho) && d <= N.largo) { if (d <= 0) return 0; if (v > N.anden && v < N.foso && d > N.sube) return -1.3 + 0.44 * (d - N.sube); return N.alza * Math.max(0, Math.min(N.n, Math.ceil((d - N.sube) / N.huella))); }
  }
  if (entre(x, ESCALERA.fin, ESCALERA.x) && entre(f, ESCALERA.f0, ESCALERA.f1)) return peldanos(ESCALERA.x - x) * ESCALERA.alza;
  if (entre(x, ALA.x0, ALA.x1) && entre(f, ALA.f0, ALA.f1)) return ALTO; if (entre(x, BALCON.x0, BALCON.x1) && entre(f, ALA.f1, BALCON.f)) return ALTO;
  if (entre(x, CORREDOR.x, CASONA.x1) && entre(f, CASONA.fondo, GRADAS.f)) return 0; if (entre(x, ESCALERA.x, CORREDOR.x) && entre(f, CASONA.fondo, CORREDOR.f)) return 0; if (entre(x, CASONA.x0 - 0.15, CASONA.x1) && entre(f, CORREDOR.f, GRADAS.f)) return 0;
  if (f > CORREDOR.f && x < GRADAS.x1) { const i = Math.ceil(Math.max(GRADAS.x0 - x, f - GRADAS.f) / GRADAS.huella); if (i > 0 && i < GRADAS.n) return -i * GRADAS.alza; }
  if (entre(x, SUBIDA.x0, SUBIDA.x1) && f > SUBIDA.f) { const i = Math.ceil((f - SUBIDA.f) / SUBIDA.huella); return i <= SUBIDA.n ? TERRAZA - i * SUBIDA.alza : f < orilla(x) + PIE ? crudo(x, f) + 0.22 : undefined; }
  if (entre(x, RAMPA.x0, RAMPA.x1) && entre(f, 4, 13.8)) { const k = (RAMPA.x1 - x) / (RAMPA.x1 - RAMPA.x0), s = k * k * (3 - 2 * k); return TERRAZA + (crudo(x, f) + 0.05 - TERRAZA) * s; }
  return inside([x, f], PLANTA) ? TERRAZA : undefined;
}

function topes() {
  const { out, pon, redondo, anillo } = estorbos(), C = CASONA, T = TERRAZA;
  // Arcos del frente y del costado, y los muros de la sala con sus puertas.
  for (let i = 0; i <= C.arcos; i++) redondo(C.eje + i * C.paso, C.columna, 0.33, 9); for (const f of [-3.35, -6.35]) redondo(C.eje, f, 0.33, 9);
  const corre = (cortes: [x: number, medio: number][], x0: number, x1: number, f0: number, f1: number, top: number, base?: number) => { let a = x0; for (const [x, m] of cortes) { pon(a, x - m, f0, f1, top, base); a = x + m; } pon(a, x1, f0, f1, top, base); };
  pon(TAQUILLA.x0, TAQUILLA.x1, TAQUILLA.f, C.muro, 9); corre(PUERTAS.map((x) => [x, 1.1]), TAQUILLA.x1, C.x1, C.muro - 0.4, C.muro, 9); pon(TAQUILLA.x0, TAQUILLA.x0 + 0.4, ESCALERA.f1, C.muro, 9); pon(C.x1 - 0.4, C.x1, C.fondo, 0, 9);
  corre(ENTRADAS.map((x) => [x, 1.4]), TAQUILLA.x0, C.x1, C.fondo, C.fondo + 0.4, 9);
  // Escalera: los dos muros y su pasamanos.
  pon(ALA.x1, CORREDOR.x + 0.4, ESCALERA.f1, CORREDOR.f, 9); pon(ALA.x1, CORREDOR.x + 0.4, C.fondo, ESCALERA.f0, 9);
  // Ala norte: abajo es maciza; arriba, el café con su balcón.
  pon(TORREON.x0, ALA.x0, TORREON.f0, TORREON.f1, 9); pon(ALA.x0, ALA.x1, ALA.f0, ALA.f1, ALTO - 0.05); pon(ALA.x1, C.x0, ALA.f0, ESCALERA.f0, 9);
  corre(BALCON.puertas.map((x) => [x, 0.65]), ALA.x0, ALA.x1, ALA.f1 - 0.4, ALA.f1, 9.4, ALTO); pon(ALA.x0, ALA.x0 + 0.4, ALA.f0, ALA.f1, 9.4, ALTO); pon(ALA.x1 - 0.4, ALA.x1, ESCALERA.f1, ALA.f1, 9.4, ALTO); pon(ALA.x1 - 0.4, ALA.x1, ALA.f0, ESCALERA.f0, 9.4, ALTO); corre([[-15, 1.2]], ALA.x0, ALA.x1, ALA.f0, ALA.f0 + 0.4, 9.4, ALTO);
  pon(BALCON.x0, BALCON.x1, BALCON.f - 0.1, BALCON.f, ALTO + 1.02, ALTO - 0.5); for (const x of [BALCON.x0, BALCON.x1 - 0.1]) pon(x, x + 0.1, ALA.f1, BALCON.f, ALTO + 1.02, ALTO - 0.5); pon(JARDINERA.x0, JARDINERA.x1, ALA.f1, JARDINERA.f, T + 1.5);
  // Vestíbulo y estación del teleférico: lo de abajo es macizo.
  const [v0, v1, v2, v3] = VESTIBULO; anillo(VESTIBULO, ALTO - 0.05); anillo([v1, v2, [v2[0] + 0.4, v2[1]], [v1[0] + 0.4, v1[1]]], 9.4); anillo([v0, v3, [v3[0] - 0.4, v3[1]], [v0[0] - 0.4, v0[1]]], 9.4);
  const cable = (u0: number, u1: number, w0: number, w1: number, top: number, base?: number) => anillo([deCable(u0, w0), deCable(u1, w0), deCable(u1, w1), deCable(u0, w1)], ALTO + top, base === undefined ? undefined : ALTO + base), c = CABLE;
  cable(0, c.largo, 0, c.ancho, -0.05); cable(0, c.largo, 0, 0.4, 7); cable(0, c.largo, 9.6, 10, 7); cable(0, 0.4, 0, 3.7, 7); cable(0, 0.4, 6.3, 10, 7); cable(c.largo - 0.5, c.largo, 0, 10, 7); for (const [a, b] of [[1.25, 4.25], [5.75, 8.75]]) cable(4.75, c.largo, a, b, 1.05, 0); cable(0.5, 1.1, 1, 3, 1.1, 0);
  // Nave del funicular.
  { const n = NAVE, P = (u0: number, u1: number, w0: number, w1: number, top: number) => pon(n.x0 + w0, n.x0 + w1, C.fondo - u0, C.fondo - u1, top); P(0, n.largo, -0.4, 0, 12); P(0, n.largo, n.ancho, n.ancho + 0.4, 12); P(n.largo - 0.5, n.largo, 0, n.ancho, 12); P(n.sube - 0.1, n.sube + 0.08, n.anden, n.foso + 0.1, 1); P(11.6, n.largo, n.anden - 0.08, n.anden + 0.06, 6.6); P(n.sube, n.largo, n.foso, n.foso + 0.06, 6.6); P(0.4, 1.1, 9.2, 10.6, 1.2); }
  // Espadaña y anexo.
  pon(C.x1, 26, -4.4, -1.2, 16); pon(C.x1, ANEXO.x1, ANEXO.f0, ANEXO.f1, 7); pon(GRADAS.x1, GRADAS.x1 + 0.5, -1.2, 2.2, 0.35);
  // Sala: control, bancas y la rueda vieja.
  for (const x of TORNIQUETES) pon(x - 0.14, x + 0.14, CONTROL - 0.55, CONTROL + 0.55, 1.05); pon(TAQUILLA.x0 + 3.9, TORNIQUETES[0] - 0.14, CONTROL - 0.05, CONTROL + 0.05, 1); pon(TORNIQUETES[4] + 0.14, 16.2, CONTROL - 0.05, CONTROL + 0.05, 1); pon(RELIQUIA[0] - 1.16, RELIQUIA[0] + 1.16, RELIQUIA[1] - 0.5, RELIQUIA[1] + 0.5, 2.6);
  for (const [x, f, g] of ESPERAS) { const [a, b] = Math.abs(g) === 90 ? [0.3, 1.1] : [1.1, 0.3]; pon(x - a, x + a, f - b, f + b, 0.5); } pon(BARRA.x0, BARRA.x1, BARRA.f - 0.35, BARRA.f + 0.35, ALTO + 1.1, ALTO); for (const [x, f] of MESAS) redondo(x, f, 0.36, ALTO + 0.8, ALTO);
  // Terraza: baranda sobre el muro, la escalera de la calle y lo que hay encima.
  const muro = (a: Point, b: Point) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n: Point = [((b[1] - a[1]) / l) * 0.42, (-(b[0] - a[0]) / l) * 0.42]; anillo([a, b, [b[0] + n[0], b[1] + n[1]], [a[0] + n[0], a[1] + n[1]]], T + 1); };
  for (const [a, b] of BORDES) muro(a, b);
  for (const x of [SUBIDA.x0 - 0.36, SUBIDA.x1]) pon(x, x + 0.36, SUBIDA.f, orilla(x), T + 1);
  for (const [x, f] of MACETAS) redondo(x, f, 0.48, T + 0.8); for (const [x, f] of FAROLAS) redondo(x, f, 0.22, T + 4); for (const [x, f] of ALCORQUES) { redondo(x, f, 1.25, T + 0.45); redondo(x, f, 0.3, T + 4); }
  const alzado = (x: number, f: number, g: number, m: number, n: number): Ring => { const a = g * RAD, c1 = Math.cos(a) * m, s1 = -Math.sin(a) * m, c2 = Math.sin(a) * n, s2 = Math.cos(a) * n; return [[x - c1 - c2, f - s1 - s2], [x + c1 - c2, f + s1 - s2], [x + c1 + c2, f + s1 + s2], [x - c1 + c2, f - s1 + s2]]; };
  for (const [x, f, g] of BANCOS) anillo(alzado(x, f, g, 0.95, 0.3), T + 0.5);
  for (const [, x, f] of PUESTOS) redondo(x, f, 0.85, T + 1.6); anillo(alzado(AVISO[0], AVISO[1], AVISO[2], 1.15, 0.17), T + 2.6); redondo(...CRUZ, 0.85, T + 5);
  return out;
}

type Arbol = [x: number, f: number, talla: number, especie: Species, alza?: number];
/** Árboles de la terraza, setos de la jardinera y el jardín que sube entre las dos naves. */
const SIEMBRA: Arbol[] = (() => {
  const o: Arbol[] = [[...ALCORQUES[0], 0.95, 'chicala', 0.7], [...ALCORQUES[1], 1, 'sietecueros', 0.7], [-30, -6, 1.25, 'nogal'], [-33, -14, 1.4, 'eucalipto'], [-33, 2, 1.05, 'sietecueros'], [35, -8, 1.3, 'pino'], [34, 6, 1.15, 'nogal'], [36, -22, 1.4, 'eucalipto'], [23, -24, 1.25, 'pino'], [29, -29, 1.4, 'eucalipto'], [-30, -30, 1.4, 'pino'], [0, -40, 1.35, 'eucalipto'], [-5, -33, 1.1, 'sietecueros']];
  const r = (i: number) => Math.abs((Math.sin(i * 12.9898) * 43758.5453) % 1); let k = 0; const echa = (x: number, f: number, talla: number, alza?: number) => { k++; o.push([x, f, talla + r(k) * 0.4, r(k + 0.5) < 0.42 ? 'flores' : 'mata', ...(alza === undefined ? [] : [alza])] as Arbol); };
  for (let x = JARDINERA.x0 + 0.5; x < JARDINERA.x1 - 0.2; x += 0.62) echa(x, -8.35, 0.45, 0.95);
  for (let f = -20; f > -36; f -= 1.7) for (const x of [-7.6, -5.2, -2.8, -0.4, 2]) if (r(x * 3 + f) < 0.72) echa(x + r(f + x) - 0.5, f + r(x - f) - 0.5, 0.75); for (let f = -18.6; f > -34; f -= 1.9) for (const x of [18.4, 20.8]) echa(x + r(f), f, 0.8);
  for (let x = -24; x < 28; x += 1.5) if (x < SUBIDA.x0 - 1 || x > SUBIDA.x1 + 1) echa(x, orilla(x) + 0.9 + r(x) * 0.3, 0.5); return o;
})();

/** Paseos de la gente por la terraza, los corredores y la sala. */
const RONDAS: Ring[] = [[[-22, 11], [-10, 13.4], [2, 14], [11.4, 14], [13, 18], [22, 20.4], [25, 14], [24, 5], [12, 4.4], [2, 6.6], [-6, 6.8], [-12, 3]], [[-24, 3], [-13, 1.6], [-6, 1.2], [-6, -4], [-5, 8], [-20, 9.6]], [[11.5, 3.6], [11.5, -2], [11.5, -6], [12.6, -11], [17.2, -10.4], [17.5, -6], [17.5, -2], [17.4, 3.4]], [[7.2, 13.4], [7.2, 21.4], [6.6, 21.4], [6.6, 13.4]]];
const CAL = '#efe9dc', TEJA = '#a9553a', VERDE = '#3d5a48', LADRILLO = '#a9714f', PIEDRA = '#cbb78f';
const BULTOS: Bulto[] = [[CASONA.x0, CASONA.x1, CASONA.fondo, 0, 9.9, CAL, -1.4, TEJA], [-0.7, 20.7, -15.5, -1.7, 2.6, CAL, 9.8, TEJA], [2.4, 17.6, -11.4, -5.8, 2.2, TEJA, 12.4], [-3.7, 12.9, 0, 1.2, 0.4, VERDE, 4.6], [22.4, 26, -4.4, -1.2, 11, CAL, -1.4], [22.6, 25.8, -3.3, -2.3, 6.4, CAL, 9.6], [22.4, 30, -14, -4.4, 6, CAL, -1.4, TEJA], [-9.4, -2.4, -17.6, -9.6, 10.6, LADRILLO, -1.4, TEJA], [-21.4, -9.4, -17.6, -9, 10.6, CAL, -1.4, TEJA], [-27, -21.4, -16, -8.4, 9.8, CAL, -1.4], [5, 16, -23.7, -17.2, 7, CAL, -1.4, TEJA], [5, 16, -29.7, -23.7, 9.6, CAL, -1.4, TEJA], [5, 16, -35.2, -29.7, 12, CAL, -1.4, TEJA]];

export const ESTACION: Hito = {
  id: 'funicular', mira: 'occidente', corre: 0, frente: 11, centro: [0, -4], radio: 48, llegada: [[6.4, 23.6], [6, 0]],
  // La terraza flota apenas sobre la explanada: así el foso de la vía no toca tierra.
  cota: (crudo) => crudo(0, -5) + 0.4 - TERRAZA,
  pisos: [{ en: piso }], topes, huecos: [], rondas: RONDAS,
  claros: [caja(3.6, 11, 14, 31), [[-29, 12], ...ORILLA.map(([x, f]): Point => [x, f + 1.3]), [32, 30], [32, -19], [18, -37.5], [3, -37.5], [2, -19], [-13, -37], [-24, -36], [-22, -19], [-29, -17]]],
  andable: [PLANTA, [[SUBIDA.x0, 14], [SUBIDA.x1, 14], [SUBIDA.x1, orilla(SUBIDA.x1) + PIE], [SUBIDA.x0, orilla(SUBIDA.x0) + PIE]], caja(RAMPA.x0, RAMPA.x1, 4, 13.8), caja(TORREON.x0, ANEXO.x1, ALA.f0, 0), caja(NAVE.x0, NAVE.x0 + NAVE.ancho, CASONA.fondo - NAVE.largo, CASONA.fondo), VESTIBULO, [deCable(0, 0), deCable(CABLE.largo, 0), deCable(CABLE.largo, CABLE.ancho), deCable(0, CABLE.ancho)]],
  bultos: BULTOS, prismas: [[[deCable(0, 0), deCable(CABLE.largo, 0), deCable(CABLE.largo, 10), deCable(0, 10)], ALTO + 8, CAL, -1.4, TEJA], [[...PLANTA], TERRAZA, PIEDRA, -5, '#c9a489']], siembra: SIEMBRA,
};
