// Las Torres del Parque: tres abanicos de ladrillo que giran alrededor de una plaza de tablón y se escalonan hacia los cerros.
// Medidas desde el centro del lote: `x` al oriente de la trama y `f` al sur. Los ángulos van en grados, de oriente hacia el sur.
import type { Species } from '../arte/arboles.ts';
import { caja, estorbos, rueda, type Hito, type Prisma } from './hito.ts';
import { inside, type Point, type Ring } from './plano.ts';

/** Medidas de las piezas (piezas/hitos/torres.py). Los pisos miden hiladas enteras de ladrillo. */
export const PISO = 2.788, PIE = 3.672, RI = 15, RO = 27.5, DIENTE = 1.7, GAJO = 15, MEDIO = GAJO / 2;
export type Bajo = 'muro' | 'local' | 'portal' | 'paso';
/** `desde` es el ángulo del extremo alto y `va` hacia dónde baja. `aleta` es la junta donde sube la escalera. */
export type Torre = { id: 'A' | 'B' | 'C'; c: Point; z: number; desde: number; va: 1 | -1; pisos: number[]; bajos: Bajo[]; aleta: number };
export const PLAZA = 0.4, PATIO = -0.65, ALTA = 2.8;
export const TORRES: Torre[] = [
  { id: 'A', c: [-30, -20], z: PATIO, desde: -150, va: 1, pisos: [25, 25, 25, 20, 15, 12, 9, 6, 4], bajos: ['muro', 'portal', 'muro', 'local', 'paso', 'local', 'local', 'muro', 'muro'], aleta: 3 },
  { id: 'B', c: [22, -4], z: ALTA, desde: 80, va: -1, pisos: [34, 34, 34, 27, 21, 17, 13, 10, 7, 4], bajos: ['muro', 'portal', 'muro', 'muro', 'local', 'paso', 'local', 'muro', 'muro', 'muro'], aleta: 3 },
  { id: 'C', c: [-14, 20], z: PLAZA, desde: 160, va: -1, pisos: [29, 29, 29, 23, 17, 13, 10, 8, 5, 3], bajos: ['muro', 'portal', 'muro', 'local', 'local', 'paso', 'local', 'local', 'muro', 'muro'], aleta: 3 },
];
const RAD = Math.PI / 180;
export const polar = (c: Point, r: number, a: number): Point => [c[0] + r * Math.cos(a * RAD), c[1] + r * Math.sin(a * RAD)];
/** Ángulo del centro del gajo `i`. */
export const angulo = (t: Torre, i: number) => t.desde + t.va * (i + 0.5) * GAJO;
export const alturaDe = (pisos: number) => PIE + pisos * PISO;
/** Contorno de un gajo: por dentro va derecho y por fuera sale en diente hacia el ángulo menor. */
export function gajo(t: Torre, i: number): Ring { const a = angulo(t, i), [m, n] = [a - MEDIO, a + MEDIO]; return [polar(t.c, RI, m), polar(t.c, RO + DIENTE, m), polar(t.c, RO, n), polar(t.c, RI, n)]; }
const [A, B, C] = TORRES;
const arco = (c: Point, r: number, a0: number, a1: number, paso = 5): Point[] => { const n = Math.max(1, Math.round(Math.abs(a1 - a0) / paso)); return Array.from({ length: n + 1 }, (_, i) => polar(c, r, a0 + ((a1 - a0) * i) / n)); };
/** El borde de afuera de una torre, diente por diente, siempre de ángulo menor a mayor. */
const dientes = (t: Torre): Point[] => { const n = t.pisos.length, orden = Array.from({ length: n }, (_, i) => (t.va > 0 ? i : n - 1 - i)); return orden.flatMap((i) => [polar(t.c, RO + DIENTE, angulo(t, i) - MEDIO), polar(t.c, RO, angulo(t, i) + MEDIO)]); };
export const extremos = (t: Torre): [number, number] => { const b = t.desde + t.va * t.pisos.length * GAJO; return t.va > 0 ? [t.desde, b] : [b, t.desde]; };

/** Patio de la torre A: disco hundido con gradas en redondo del lado de la plaza. */
export const DISCO = { n: 7, huella: 0.4, alza: 0.15, a0: -15, a1: 140, r: RI + 7 * 0.4 };
/** Teatrino de la torre B: dieciséis gradas en arco desde la fuente hasta el pie de la torre. */
export const TEATRO = { n: 16, huella: 0.425, alza: 0.15, r: 5.5, alto: 5.5 + 16 * 0.425, a0: -70, a1: 80 };
/** Escalinata de occidente: dos tramos de ocho con descanso. */
export const SUBIDA = { x: -44, f0: 0, f1: 16, n: 16, alza: 0.147, huella: 0.42, descanso: 1.8, fin: -44 - 16 * 0.42 - 1.8 };
export const ANTEPLAZA = { x0: -62.5, x1: SUBIDA.fin, f0: -2, f1: 18 };
export const NORTE = { x0: 8, x1: 14, f0: -52.5, f1: -30 }, SUR = { x0: 17, x1: 22, f0: 32, f1: 52.5 };
export const LOTE = { x: 62.5, f: 52.5 };
/** Los tres pasos por debajo de las torres y lo que sigue afuera. */
export const PASOS = TORRES.map((t) => { const i = t.bajos.indexOf('paso'); return { t, i, a: angulo(t, i) }; });
/** Medio ancho libre de un paso a `r` metros del centro: se abre con el gajo. */
export const anchoPaso = (r: number) => r * Math.tan(MEDIO * RAD) - 0.3;
const SALE = RO + DIENTE;
/** Por fuera de cada paso: medio ancho, gradas y largo del camino hasta el borde. */
export const SALIDAS = PASOS.map(({ t, a }) => ({ t, a, w: 2.4, n: t.id === 'A' ? 5 : t.id === 'C' ? 7 : 0, largo: t.id === 'B' ? 11 : t.id === 'A' ? 3.2 : 3.5 }));
const enRayo = (c: Point, a: number, [x, f]: Point): Point => { const dx = x - c[0], df = f - c[1], u = Math.cos(a * RAD), v = Math.sin(a * RAD); return [dx * u + df * v, -dx * v + df * u]; };
const rayo = (c: Point, a: number, r: number, w: number): Point => { const u = Math.cos(a * RAD), v = Math.sin(a * RAD); return [c[0] + u * r - v * w, c[1] + v * r + u * w]; };
/** Planta de la caja de escaleras que sale en la junta de ángulo `j`. */
export const aletaDe = (t: Torre, j: number, metida = 0): Ring => { const w = 1.55 - metida, r = RO + 4.6; return [rayo(t.c, j, RO - 0.3, -w), ...Array.from({ length: 9 }, (_, i): Point => rayo(t.c, j, r + w * Math.sin((i * Math.PI) / 8), -w * Math.cos((i * Math.PI) / 8))), rayo(t.c, j, RO - 0.3, w)]; };
export const enSalida = (s: (typeof SALIDAS)[number], r: number, w: number): Point => rayo(s.t.c, s.a, r, w);

/** La plaza a nivel, sin el disco ni el teatrino, que llevan sus propias gradas. */
export const SUELO: Ring = [[-44, 30.9], [-44, polar(A.c, DISCO.r, DISCO.a1)[1]], ...arco(A.c, DISCO.r, DISCO.a1, DISCO.a0), polar(A.c, RO, -15), [NORTE.x0, NORTE.f1], [NORTE.x1, NORTE.f1], [21, -21], polar(B.c, RI, TEATRO.a0), polar(B.c, TEATRO.r, TEATRO.a0), ...arco(B.c, TEATRO.r, TEATRO.a0, TEATRO.a1, 10).slice(1), polar(B.c, RI, TEATRO.a1), polar(B.c, RO, 80), [24, 30], [SUR.x1, SUR.f0], [SUR.x0, SUR.f0], [17, 27.5], polar(C.c, SALE, 10), polar(C.c, RI, 10), ...arco(C.c, RI, 10, 160).slice(1), polar(C.c, RO, 160)];
/** Por dónde va el borde de la obra, en cuatro tramos: cada uno separa un pedazo de jardín. */
const A_OESTE = arco(A.c, RI + 0.2, DISCO.a1, 210);
const conSalida = (t: Torre): Point[] => {
  const s = SALIDAS.find((o) => o.t === t)!, m = s.a - MEDIO; return dientes(t).flatMap((p): Point[] => { const q = polar(t.c, SALE, m); if (Math.hypot(p[0] - q[0], p[1] - q[1]) > 0.01) return [p]; const L = SALE + s.largo; return [p, enSalida(s, SALE - 0.6, -s.w), enSalida(s, L, -s.w), enSalida(s, L, s.w), enSalida(s, RO + 0.6, s.w)]; });
};
const NOROCCIDENTE: Point[] = [[ANTEPLAZA.x0, ANTEPLAZA.f0], [ANTEPLAZA.x1, ANTEPLAZA.f0], [ANTEPLAZA.x1, SUBIDA.f0], [SUBIDA.x, SUBIDA.f0], polar(A.c, DISCO.r, DISCO.a1), ...A_OESTE, ...conSalida(A), [NORTE.x0, NORTE.f1], [NORTE.x0, NORTE.f0]];
const ORIENTE: Point[] = [[NORTE.x1, NORTE.f0], [NORTE.x1, NORTE.f1], [21, -21], polar(B.c, RI, -70), ...conSalida(B), [24, 30], [SUR.x1, SUR.f0], [SUR.x1, SUR.f1]];
const SUROCCIDENTE: Point[] = [[SUR.x0, SUR.f1], [SUR.x0, SUR.f0], [17, 27.5], ...conSalida(C), [-44, 30.9], [SUBIDA.x, SUBIDA.f1], [ANTEPLAZA.x1, SUBIDA.f1], [ANTEPLAZA.x1, ANTEPLAZA.f1], [ANTEPLAZA.x0, ANTEPLAZA.f1]];
/** Todo lo construido, en un solo contorno. */
export const OBRA: Ring = [...NOROCCIDENTE, ...ORIENTE, ...SUROCCIDENTE];
export const JARDINES: Ring[] = [[...NOROCCIDENTE, [-LOTE.x, -LOTE.f]], [...ORIENTE, [LOTE.x, LOTE.f], [LOTE.x, -LOTE.f]], [...SUROCCIDENTE, [-LOTE.x, LOTE.f]]];

/** Jardineras de la plaza: centro, medios lados y alto del brocal. La redonda es la de la torre C. */
export const ROTONDA = { c: C.c, r: 4.6, alto: 0.46 }, MATEROS: [x: number, f: number, a: number, b: number][] = [[-34.5, 5.5, 5, 1.5], [-6.5, -9.5, 1.5, 4.5], [5.5, 6, 4, 1.4]];
export const FUENTES: { c: Point; r: number; z: number }[] = [{ c: A.c, r: 4.3, z: PATIO }, { c: B.c, r: 3, z: PLAZA }];
export const FAROLAS: Point[] = [[-42.4, -2], [-42.4, 18], [-26, 1.5], [-17.5, -2.5], [2.5, -16], [15.5, -24], [8, 12], [20, 18], [-8, 8], [-30, 13.5], [-56, 0], [-56, 16], [NORTE.x0 + 0.7, -42], [SUR.x1 - 0.7, 43], ...[-120, -68, 175].map((a) => polar(A.c, 12.4, a)), ...[90, 124, 150].map((a) => polar(C.c, 12.8, a)), ...[-40, 5, 65].map((a) => polar(B.c, 14.35, a))];
export const BANCAS: [x: number, f: number, giro: number][] = [[-34.5, 8.1, 0], [-29.5, 8.1, 0], [-4, -11, 90], [-4, -7, 90], [5.5, 3.5, 180], [-38, 20, 90], [10, 18.5, 200], ...[-100, -70, -40].map((a): [number, number, number] => [...polar(A.c, 9.4, a), 270 - a]), ...[40, 75, 130].map((a): [number, number, number] => [...polar(C.c, 9, a), 270 - a])];
/** Mesas de los cafés, junto a los locales. */
export const MESAS: Point[] = [...[-105, -92, -52, -44].map((a) => polar(A.c, 12.2, a)), ...[112, 100, 68, 56].map((a) => polar(C.c, 12.1, a))];
export const PUESTOS: [pieza: string, x: number, f: number, giro: number][] = [['ofi_tintos', -38.5, 13.5, -60], ['ofi_libros', -20.5, 3.2, 0], ['ofi_flores', 13.5, 14.5, -30], ['ofi_obleas', -60.3, 15.9, 135], ['ofi_periodicos', 5.5, -24.5, 30]];
export const MATERAS: Point[] = [[-43, 1.6], [-43, 14.4], [13.4, -28.6], [8.6, -28.6], [17.9, 31], [21.1, 31], ...[-134, -127, 148].map((a) => polar(A.c, 13.6, a)), ...[144, 137, 30, 23].map((a) => polar(C.c, 13.8, a))];

type Arbol = [x: number, f: number, talla: number, especie: Species, alza?: number];
/** Alrededor crece un jardín alto, como el del parque de al lado; en la plaza, árboles de jardinera. */
export const ARBOLES: Arbol[] = [
  [-56, -24, 1.5, 'urapan'], [-52, -13, 1.2, 'sietecueros'], [-59, -40, 1.45, 'eucalipto'], [-48, -48, 1.3, 'nogal'], [-17, -50, 1.2, 'urapan'], [-1, -44, 1.5, 'nogal'], [4, -36, 1.05, 'sietecueros'], [-58, -8, 1.1, 'palma'],
  [20, -44, 1.5, 'urapan'], [27, -48, 1.25, 'eucalipto'], [22, -31, 1.1, 'caucho'], [38, -45, 1.4, 'nogal'], [50, -38, 1.35, 'pino'], [57, -26, 1.4, 'urapan'], [58, -12, 1.05, 'sietecueros'], [57, 9, 1.4, 'nogal'], [58, 24, 1.3, 'pino'], [47, 28, 1.5, 'urapan'], [36, 34, 1.2, 'caucho'], [51, 44, 1.4, 'eucalipto'], [38, 47, 1.3, 'nogal'], [27, 44, 1.1, 'sietecueros'],
  [11, 41, 1.25, 'urapan'], [5, 48.5, 1.2, 'nogal'], [-38, 45, 1.45, 'urapan'], [-49, 36, 1.4, 'nogal'], [-58, 45, 1.4, 'eucalipto'], [-57, 27, 1.2, 'caucho'], [-49.5, 23, 1.05, 'sietecueros'], [-59, 33, 1.1, 'palma'],
  [ROTONDA.c[0], ROTONDA.c[1], 1.2, 'urapan'], [-37.3, 5.5, 0.95, 'sietecueros'], [-31.6, 5.5, 0.9, 'sietecueros'], [-6.5, -12, 0.95, 'cerezo'], [-6.5, -7, 1, 'cerezo'], [5.5, 6, 0.95, 'chicala'],
];
const matas = (): Arbol[] => {
  const o: Arbol[] = [], azar = (i: number) => (Math.sin(i * 12.9898) * 43758.5453) % 1, r = (i: number) => Math.abs(azar(i)); let k = 0;
  const echa = (x: number, f: number, talla = 0.75) => { k++; o.push([x, f, talla + r(k) * 0.45, r(k + 0.5) < 0.24 ? 'flores' : 'mata']); };
  for (const t of TORRES) { const [a0, a1] = extremos(t), s = SALIDAS.find((q) => q.t === t)!; for (let a = a0 + 2; a < a1; a += 2.4) { if (Math.abs(a - s.a) < 9) continue; const p = polar(t.c, SALE + 0.75 + r(a) * 0.7, a); if (Math.abs(p[0]) < LOTE.x && Math.abs(p[1]) < LOTE.f) echa(...p, 0.85); } }
  for (let i = 0; i < 26; i++) { const a = i * 137.5, q = 0.9 + 3 * Math.sqrt((i + 0.5) / 26); echa(...polar(ROTONDA.c, q, a), 0.55); } for (const [x, f, a, b] of MATEROS) for (let i = 0; i < 16; i++) echa(x + (r(i + x) * 2 - 1) * (a - 0.5), f + (r(i * 3 + f) * 2 - 1) * (b - 0.5), 0.5);
  for (const f of [-7, -5.4, -3.8, 19.6, 21.2, 22.8, 24.4, 26, 27.6]) echa(-45.2, f, 0.9); for (let x = -52; x < -45; x += 1.3) { echa(x, SUBIDA.f0 - 1, 0.8); echa(x, SUBIDA.f1 + 1.1, 0.8); }
  return o;
};

const suave = (t: number) => { const k = Math.max(0, Math.min(1, t)); return k * k * (3 - 2 * k); };
const dentroDe = (x: number, f: number, r: { x0: number; x1: number; f0: number; f1: number }) => x >= r.x0 && x <= r.x1 && f >= r.f0 && f <= r.f1;
const angulos = (c: Point, x: number, f: number) => { let a = Math.atan2(f - c[1], x - c[0]) / RAD; if (a < -160) a += 360; return { r: Math.hypot(x - c[0], f - c[1]), a }; };
/** Sobre el terreno: hasta dónde se levanta lo que apenas lo tapa. */
export const ORILLA = 0.2;
/** Altura del suelo construido. `crudo` es el terreno debajo, contado desde la misma cota. */
export function suelo(x: number, f: number, crudo: (x: number, f: number) => number): number | undefined {
  if (Math.abs(x) > LOTE.x || Math.abs(f) > LOTE.f) return undefined; const libre = () => crudo(x, f) + ORILLA;
  // Por dentro de las torres y por los pasos se camina al nivel de cada una; afuera, gradas hasta el jardín.
  for (const s of SALIDAS) { const [r, w] = enRayo(s.t.c, s.a, [x, f]); if (Math.abs(w) > s.w || r < RO - 1 || r > SALE + s.largo) continue; if (r < SALE + 0.5) return s.t.z; if (!s.n) return s.t.z + (libre() - s.t.z) * suave((r - SALE - 0.5) / 6); const k = Math.ceil((r - SALE - 0.5) / 0.4); return k <= s.n ? s.t.z - k * 0.15 : Math.min(s.t.z - s.n * 0.15, s.t.z - s.n * 0.15 + (libre() - s.t.z + s.n * 0.15) * suave((r - SALE - 0.5 - s.n * 0.4) / 1.2)); }
  { const { r, a } = angulos(A.c, x, f); if (r <= RI + 0.2) return A.z; if (r < DISCO.r && a > DISCO.a0 && a < DISCO.a1) return A.z + DISCO.alza * Math.ceil((r - RI) / DISCO.huella); }
  { const { r, a } = angulos(B.c, x, f); if (a > TEATRO.a0 && a < TEATRO.a1 && r <= RI + 0.2) { if (r < TEATRO.r) return PLAZA; return Math.min(B.z, PLAZA + TEATRO.alza * (Math.floor((r - TEATRO.r) / TEATRO.huella) + 1)); } }
  for (const t of TORRES) for (let i = 0; i < t.pisos.length; i++) { const { r } = angulos(t.c, x, f); if (r > RI - 0.4 && r < SALE + 0.2 && inside([x, f], gajo(t, i))) return t.z; }
  if (dentroDe(x, f, ANTEPLAZA)) return libre(); if (x <= SUBIDA.x && x >= SUBIDA.fin && f >= SUBIDA.f0 && f <= SUBIDA.f1) { const d = SUBIDA.x - x, m = SUBIDA.n / 2, tramo = m * SUBIDA.huella, k = d < tramo ? Math.ceil(d / SUBIDA.huella) : d < tramo + SUBIDA.descanso ? m : m + Math.ceil((d - tramo - SUBIDA.descanso) / SUBIDA.huella); return PLAZA - Math.min(SUBIDA.n, k) * SUBIDA.alza; }
  if (dentroDe(x, f, NORTE)) return PLAZA + (libre() - PLAZA) * suave((NORTE.f1 - f) / 9); if (dentroDe(x, f, SUR)) return PLAZA + (libre() - PLAZA) * suave((f - SUR.f0) / 9);
  return inside([x, f], OBRA) ? PLAZA : undefined;
}

/** Brocales y muros de contención que bordean la plaza: de dónde a dónde, piso de cada lado y alto sobre la plaza. */
export type Muro = { a: Point; b: Point; alto: number; z: number };
const tramoDe = (pts: Point[], alto: number, z: number): Muro[] => pts.slice(1).map((b, i) => ({ a: pts[i], b, alto, z }));
export const MUROS: Muro[] = [
  ...tramoDe([[-44, 30.9], [-44, SUBIDA.f1 + 0.2]], 0.95, PLAZA), ...tramoDe([[-44, SUBIDA.f0 - 0.2], polar(A.c, DISCO.r, DISCO.a1)], 0.95, PLAZA), ...tramoDe([polar(A.c, DISCO.r + 0.1, DISCO.a1), polar(A.c, RI, DISCO.a1)], 1.35, PATIO), ...tramoDe(A_OESTE, 0.95, PATIO), ...tramoDe([polar(C.c, RO, 160), [-44, 30.9]], 0.95, PLAZA),
  ...tramoDe([polar(A.c, RO, -15), [NORTE.x0, NORTE.f1]], 0.6, PLAZA), ...tramoDe([[NORTE.x1, NORTE.f1], [21, -21], polar(B.c, RI, -70)], 1.3, PLAZA), ...tramoDe([polar(B.c, RO, 80), [24, 30], [SUR.x1, SUR.f0]], 1.5, PLAZA), ...tramoDe([[SUR.x0, SUR.f0], [17, 27.5], polar(C.c, SALE, 10)], 0.75, PLAZA),
  // Costados del teatrino: el muro va a la altura del corredor de arriba.
  ...[TEATRO.a0, TEATRO.a1].flatMap((a) => tramoDe([polar(B.c, TEATRO.alto, a), polar(B.c, RI, a)], 0.95, ALTA)),
];
function topes() {
  const { out, pon, redondo, anillo } = estorbos(), cinta = (a: Point, b: Point, w: number, top: number, base?: number) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, u = [(-(b[1] - a[1]) / l) * w, ((b[0] - a[0]) / l) * w]; anillo([[a[0] + u[0], a[1] + u[1]], [b[0] + u[0], b[1] + u[1]], [b[0] - u[0], b[1] - u[1]], [a[0] - u[0], a[1] - u[1]]], top, base); };
  for (const t of TORRES) {
    const paso = t.bajos.indexOf('paso'); t.pisos.forEach((n, i) => anillo(gajo(t, i), t.z + alturaDe(n), i === paso ? t.z + 2.9 : undefined));
    // El poyo de ladrillo que corre al pie de los muros del patio.
    t.bajos.forEach((b, i) => { if (b === 'muro') { const g = angulo(t, i); anillo([rayo(t.c, g, RI - 0.45, -1.88), rayo(t.c, g, RI - 0.45, 1.88), rayo(t.c, g, RI + 0.1, 1.93), rayo(t.c, g, RI + 0.1, -1.93)], t.z + 0.65); } });
    // Los muros del paso y la aleta de la escalera.
    const a = angulo(t, paso); for (const s of [-1, 1]) cinta(rayo(t.c, a, RI - 0.05, s * (anchoPaso(RI) + 0.2)), rayo(t.c, a, RO + (s < 0 ? DIENTE : 0), s * (anchoPaso(RO) + 0.2)), 0.2, t.z + PIE); anillo(aletaDe(t, t.desde + t.va * t.aleta * GAJO), t.z + alturaDe(t.pisos[0]) + 2 * PISO);
    // Los machones de la boca de afuera.
    for (const s of [-1, 1]) anillo([rayo(t.c, a, RO - 0.4, s * 2.6), rayo(t.c, a, SALE - 0.4, s * 2.6), rayo(t.c, a, SALE - 0.4, s * 3.7), rayo(t.c, a, RO - 0.4, s * 3.7)], t.z + PIE);
  }
  for (const m of MUROS) cinta(m.a, m.b, 0.2, m.z + m.alto); for (const s of SALIDAS) if (s.n) for (const w of [-1, 1]) cinta(enSalida(s, SALE - 0.6, w * (s.w - 0.02)), enSalida(s, SALE + s.largo, w * (s.w - 0.02)), 0.18, s.t.z + 0.6);
  // Alfajías de la escalinata y del teatrino, que bajan con las gradas.
  for (const f of [SUBIDA.f0, SUBIDA.f1]) for (let i = 0; i < 6; i++) { const x = (k: number) => SUBIDA.x + ((SUBIDA.fin - SUBIDA.x) * k) / 6; cinta([x(i), f], [x(i + 1), f], 0.24, PLAZA + 0.95 - (SUBIDA.n * SUBIDA.alza * i) / 6); }
  for (const a of [TEATRO.a0, TEATRO.a1]) for (let i = 0; i < 5; i++) { const r = (k: number) => TEATRO.r + ((TEATRO.alto - TEATRO.r) * k) / 5; cinta(polar(B.c, r(i), a), polar(B.c, r(i + 1), a), 0.2, PLAZA + 0.75 + ((ALTA - PLAZA) * (i + 1)) / 5); }
  for (const { c, r, z } of FUENTES) anillo(rueda(c[0], c[1], r, 20), z + 0.65); anillo(rueda(ROTONDA.c[0], ROTONDA.c[1], ROTONDA.r, 20), PLAZA + 0.65); for (const [x, f, a, b] of MATEROS) pon(x - a, x + a, f - b, f + b, PLAZA + 0.65);
  const alto = (x: number, f: number) => suelo(x, f, () => -2) ?? PLAZA; for (const [x, f] of FAROLAS) redondo(x, f, 0.2, alto(x, f) + 4); for (const [x, f] of MATERAS) redondo(x, f, 0.5, alto(x, f) + 1.2); for (const [x, f] of MESAS) redondo(x, f, 0.95, alto(x, f) + 0.8); for (const [, x, f] of PUESTOS) redondo(x, f, 0.92, alto(x, f) + 1.8);
  for (const [x, f, g] of BANCAS) { const u: Point = [Math.cos(g * RAD) * 1.05, -Math.sin(g * RAD) * 1.05]; cinta([x - u[0], f - u[1]], [x + u[0], f + u[1]], 0.26, alto(x, f) + 0.65); } for (const [x, f, talla] of ARBOLES) if (!enMatero(x, f)) redondo(x, f, 0.32 * talla, 14);
  return out;
}
export const enMatero = (x: number, f: number) => Math.hypot(x - ROTONDA.c[0], f - ROTONDA.c[1]) < ROTONDA.r || MATEROS.some(([a, b, w, d]) => Math.abs(x - a) < w && Math.abs(f - b) < d);

const RONDAS: Ring[] = [
  [[-58, 8], [-45, 8], [-38, 9.6], [-26, 10.6], ...arco(C.c, 7, 200, -60, 20), [-10.5, 6], [-16, 6], [-22, 5.4], [-28, 2.8], [-40, 2.8], [-45, 4.5], [-58, 4.5]],
  [[11, -50], [11, -31], [8, -22], [6, -14], [1, -5], [0, 2], [0, 9.2], [11, 9.5], [16, 13], [16.6, 18], [19.4, 27], [19.4, 50], [20.4, 50], [20.4, 27], [17, 17], [13, 2], [10, -14], [12, -31], [12, -50]],
  [polar(A.c, 19, 50), ...arco(A.c, 7, 50, -250, 20), polar(A.c, 19, 110)],
  [...arco(B.c, 12.9, -58, 70, 8), ...arco(B.c, 13.6, 70, -58, 8)],
];
/** Cuánto sube la tierra de las jardineras. */
const TIERRA = 0.36;
const LADRILLOS = ['#e0a27c', '#e7ad88'], CLARO = '#efc9ae', LEJOS = '#bd7450';
/** De cada torre, sus gajos y el cuarto redondo de arriba. */
const prismas = (): Prisma[] => [...TORRES.flatMap((t): Prisma[] => { const h = t.z + alturaDe(t.pisos[0]); return [...t.pisos.map((n, i): Prisma => [gajo(t, i), t.z + alturaDe(n) + 1, LADRILLOS[i % 2], -3, CLARO]), [rueda(...polar(t.c, 21.25, angulo(t, 1)), 4.4, 12), h + 6.4, '#d99772', h + 1, CLARO]]; }), [SUELO, PLAZA, '#ecd0b4', PLAZA - 0.1, '#f0d8bf']];
/** El macizo se mete detrás de los vidrios; solo se corre hacia los lados donde la culata queda a la vista. */
const macizos = (): Prisma[] => TORRES.flatMap((t): Prisma[] => {
  const out: Prisma[] = t.pisos.map((n, i) => { const a = angulo(t, i), libre = (k: number) => !(t.pisos[k] >= n), menor = i - t.va, mayor = i + t.va, m = a - MEDIO + (libre(menor) ? 1.2 : 0), q = a + MEDIO - (libre(mayor) ? 1.2 : 0); return [[polar(t.c, RI + 0.75, m), polar(t.c, RO + DIENTE - 0.7, m), polar(t.c, RO - 0.5, q), polar(t.c, RI + 0.75, q)], t.z + alturaDe(n) - 0.04, LEJOS, t.bajos[i] === 'paso' ? t.z + PIE : -4]; });
  const h = t.z + alturaDe(t.pisos[0]), j = t.desde + t.va * t.aleta * GAJO; out.push([rueda(...polar(t.c, 21.25, angulo(t, 1)), 4, 12), h + 4.7, LEJOS, h - 0.1], [aletaDe(t, j, 0.35), h + 2 * PISO - 0.05, LEJOS, -4]); return out;
});
export const TORRES_PARQUE: Hito = {
  id: 'torres-parque', mira: 'sur', corre: 0, frente: 0, centro: [0, 0], radio: 66, cota: (crudo) => crudo(0, 0),
  pisos: [{ en: (x, f, crudo) => { const h = suelo(x, f, crudo); return h !== undefined && enMatero(x, f) ? PLAZA + TIERRA : h; } }], topes, huecos: [OBRA], andable: [OBRA], prados: JARDINES, rondas: RONDAS, siembra: [...ARBOLES, ...matas()], bultos: [], prismas: prismas(), macizos: macizos(),
};
