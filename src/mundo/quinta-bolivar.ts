// Quinta de Bolívar: la portada, el camino entre árboles, la casa baja con corredores, el patio y los jardines que trepan. Solo medidas: no dibuja nada.
import { inside, Path, type Plan, type Point, type Ring } from './plano.ts';

export const ID = 'quinta-bolivar';
/** La casa mira a la ciudad y el cerro queda detrás. `x` corre hacia la derecha de quien llega y `f` hacia la calle; el cero es el eje del camino, casi al pie de la casa. */
const RAD = Math.PI / 180, RUMBO = 290, ORIGEN: Point = [611.29, 316.3];
/** Altura del piso de la casa. Todo lo demás se cuenta desde ahí. */
export const COTA = 72;
/** La Circunvalar pasa sesgada por detrás: orilla de su andén y eje del muro que la sigue. */
export const orilla = (x: number) => -38.7 - 0.212 * x, espalda = (x: number) => -38.1 - 0.212 * x;
/** Lote completo con sus andenes: ahí la calle deja el hueco y el suelo lo pone la Quinta. */
export const LOTE = { x0: -32.4, x1: 22.4, f1: 38 };
export const CONTORNO: Ring = [[LOTE.x0, LOTE.f1], [LOTE.x1, LOTE.f1], [LOTE.x1, orilla(LOTE.x1)], [LOTE.x0, orilla(LOTE.x0)]];
/** Tapia que cierra el jardín: eje de cada lado y grueso. */
export const TAPIA = { x0: -30, x1: 20, f1: 27, grueso: 0.46 };
/** Desde aquí hacia la calle el antejardín es andén. */
export const ACERA_F = 36.1;
export type Tramo = { f0: number; f1: number; z0: number; z1: number; pasos?: number };
/** Del umbral de la portada al pie de la casa: planos suaves y dos tramos de gradas. */
export const CAMINO = { medio: 2.7, bordillo: 0.3, tramos: [{ f0: 26.7, f1: 20.5, z0: -6.06, z1: -5.6 }, { f0: 20.5, f1: 16.18, z0: -5.6, z1: -3.62, pasos: 12 }, { f0: 16.18, f1: 11.3, z0: -3.62, z1: -3.25 }, { f0: 11.3, f1: 6.98, z0: -3.25, z1: -1.27, pasos: 12 }, { f0: 6.98, f1: 3.5, z0: -1.27, z1: -1.155 }] as Tramo[] };
export const GRADAS_CASA = { medio: 2.7, f0: 3.5, pasos: 7, huella: 0.34, alza: 0.165 };
export const PORTADA = { f: 27, z: -6.06, medio: 1.45, pasos: 4, huella: 0.36, alza: 0.16, ancho: 2.7 };
export const PLAZOLETA = { x0: -11, x1: 15, f0: 28.33, f1: 38 }, plazoletaZ = (x: number, f: number) => -6.7 - (Math.max(0, f - 28.69) / 9.31) * (0.55 + 0.0167 * (x - 3));
/** Casa: cuerpo con corredores, muro de la crujía del frente, patio, alas y comedor. */
export const CASA = { corredor: 15.6, frente: 1.46, muro: 13.2, crujia: -1.3, fondo: -7.4, ala: 8.2, comedor: 6.2, atras: -17.4, fin: -23.4 };
export const PATIO_Z = -0.12, ALTO_Z = 1.6, CALLEJON = 18.1, ANDEN = { f0: 5.9, f1: 3.1, z: -1.2 };
export const ALTO = { x0: -16.6, x1: 18.6, f0: -26.3, f1: -32.45 }, ESCALERA = { medio: 1.35, f0: -25.4, pasos: 10, huella: 0.31 };
export const BANO = { x: -9.4, f: -28.7, ancho: 6.2, fondo: 3.2, alza: 0.48 }, ALBERCA = { x: 9.6, f: -30, a: 4.3, b: 1.9, borde: 0.55, agua: -0.36 };
export const MIRADOR = { x: -25.2, f: -26.5, r: 2.3, z: 6.9 };

/** Altura del camino del eje. `corrido` da la rampa que pasa por la nariz de las gradas. */
export function caminoZ(f: number, corrido = false): number {
  for (const t of CAMINO.tramos) if (f <= t.f0 && f >= t.f1) { const u = (t.f0 - f) / (t.f0 - t.f1); return t.pasos && !corrido ? t.z0 + ((t.z1 - t.z0) * Math.min(t.pasos, Math.floor(u * t.pasos + 1e-9) + 1)) / t.pasos : t.z0 + (t.z1 - t.z0) * u; }
  return f > 0 ? CAMINO.tramos[0].z0 : CAMINO.tramos.at(-1)!.z1;
}
/** Callejones a los lados de la casa: suben del jardín al patio de atrás. */
export const costadoZ = (f: number) => ANDEN.z + 1.1 * Math.max(0, Math.min(1, (ANDEN.f1 - f) / (ANDEN.f1 - CASA.fin)));

export type Grada = { z: number; ring: Ring };
/** Escalera de jardín: contrahuella pareja y huella según el largo que haya. */
function subir(eje: Ring, z0: number, z1: number, medio: number): Grada[] {
  const p = new Path(eje), n = Math.max(1, Math.round(Math.abs(z1 - z0) / 0.16)), w = p.length / n, canto = (q: number): [Point, Point] => { const a = p.sample(Math.max(0, q - 0.9)), b = p.sample(Math.min(p.length, q + 0.9)), c = p.sample(q), l = Math.hypot(b.x - a.x, b.y - a.y), m: Point = [(b.y - a.y) / l, -(b.x - a.x) / l]; return [[c.x + m[0] * medio, c.y + m[1] * medio], [c.x - m[0] * medio, c.y - m[1] * medio]]; };
  return Array.from({ length: n }, (_, i) => { const [a, b] = canto(i * w), [c, d] = canto((i + 1) * w); return { z: z0 + ((z1 - z0) * (z1 > z0 ? i + 1 : i)) / n, ring: [a, b, d, c] }; });
}
/** Senderos de piedra: dos rodean el jardín de adelante y otro sube por el monte hasta el mirador y baja a la terraza de la alberca. */
export const SENDAS: { eje: Ring; z0: number; z1: number; medio: number }[] = [
  { eje: [[-2.75, 24.4], [-6.5, 23.8], [-11.2, 21], [-14.6, 16], [-16.2, 10.5], [-16.8, 5.8]], z0: caminoZ(24.4), z1: ANDEN.z, medio: 0.8 },
  { eje: [[2.75, 24.4], [6.5, 23.8], [11, 21], [14.2, 16], [16, 10.5], [16.8, 5.8]], z0: caminoZ(24.4), z1: ANDEN.z, medio: 0.8 },
  { eje: [[-17.9, 4.5], [-21, 3.4], [-23.6, -1.6], [-24.2, -8], [-23, -14], [-24.2, -20], [-25, -24.3]], z0: ANDEN.z, z1: MIRADOR.z, medio: 0.78 },
  { eje: [[-25.2, -28.7], [-23.4, -30.3], [-20.6, -31], [-16.5, -31]], z0: MIRADOR.z, z1: ALTO_Z, medio: 0.78 },
];
export const GRADAS: Grada[] = SENDAS.flatMap((s) => subir(s.eje, s.z0, s.z1, s.medio));
const gradaEn = GRADAS.map((g) => { const xs = g.ring.map((p) => p[0]), fs = g.ring.map((p) => p[1]), c = [Math.min(...xs), Math.max(...xs), Math.min(...fs), Math.max(...fs)]; return (x: number, f: number) => x >= c[0] && x <= c[1] && f >= c[2] && f <= c[3] && inside([x, f], g.ring); });
export const enAlberca = (x: number, f: number, k = 0) => { const u = Math.abs(x - ALBERCA.x) / (ALBERCA.a + k), v = Math.abs(f - ALBERCA.f) / (ALBERCA.b + k); return Math.max(u, v, (u + v) / 1.42) < 1; };
const escalon = (f: number) => -0.1 + ((ALTO_Z + 0.1) * Math.min(ESCALERA.pasos, Math.floor((ESCALERA.f0 - f) / ESCALERA.huella) + 1)) / ESCALERA.pasos;

/** Piso hecho a mano, en metros sobre la casa, o nada si ahí manda el jardín. */
export function pisoEn(x: number, f: number): number | undefined {
  const w = Math.abs(x), C = CASA, P = PORTADA, G = GRADAS_CASA;
  if (f > P.f + 0.25) {
    if (w < P.ancho && f < P.f + 0.25 + P.pasos * P.huella) return P.z - P.alza * Math.floor((f - P.f - 0.25) / P.huella);
    return x >= PLAZOLETA.x0 && x <= PLAZOLETA.x1 && f >= PLAZOLETA.f0 && f <= PLAZOLETA.f1 ? plazoletaZ(x, f) : undefined;
  }
  if (f > 26.7) return w < P.medio + 0.3 ? P.z : undefined;
  if (f > G.f0 && w <= CAMINO.medio) return caminoZ(f);
  if (f <= G.f0 && f > C.frente && w < G.medio) return -1.155 + G.alza * Math.min(G.pasos, Math.floor((G.f0 - f) / G.huella) + 1);
  if (f <= C.frente && f >= C.fin && w <= C.corredor) {
    if (f >= C.fondo) return 0; if (w > C.muro) return costadoZ(f);
    return w < C.ala && (f > C.atras || w > C.comedor) ? PATIO_Z : 0;
  }
  if (f <= ANDEN.f0 && f > ANDEN.f1 && w <= CALLEJON) return ANDEN.z;
  if (w <= CALLEJON && f <= ANDEN.f1 && f > C.fin) return w > C.corredor || f > C.frente ? costadoZ(f) : undefined;
  if (f <= C.fin && f > ALTO.f0 && w <= CALLEJON) return w < ESCALERA.medio && f < ESCALERA.f0 ? escalon(f) : -0.1;
  if (f <= ALTO.f0 && f >= ALTO.f1 && x >= ALTO.x0 && x <= ALTO.x1) {
    if (w < ESCALERA.medio && f > ESCALERA.f0 - ESCALERA.pasos * ESCALERA.huella) return escalon(f);
    const u = Math.abs(x - BANO.x); if (u < BANO.ancho / 2 && f < BANO.f && f > BANO.f - BANO.fondo) return ALTO_Z + BANO.alza; if (u < 0.8 && f >= BANO.f && f < BANO.f + 0.64) return ALTO_Z + BANO.alza * (f < BANO.f + 0.32 ? 2 / 3 : 1 / 3);
    return enAlberca(x, f) ? ALTO_Z + ALBERCA.agua - 0.5 : ALTO_Z;
  }
  if (Math.hypot(x - MIRADOR.x, f - MIRADOR.f) < MIRADOR.r) return MIRADOR.z;
  if (w > 2.7) for (let i = 0; i < GRADAS.length; i++) if (gradaEn[i](x, f)) return GRADAS[i].z;
  return undefined;
}

/** Muros de piedra que sostienen el cerro: de `a` a `b`, con la tierra alta del lado del monte. */
export type Sosten = { a: Point; b: Point; z0: [number, number]; z1: [number, number] };
export const SOSTENES: Sosten[] = [
  { a: [-CALLEJON, ANDEN.f1], b: [-CALLEJON, ALTO.f0], z0: [ANDEN.z, -0.1], z1: [-0.35, 2.5] },
  { a: [ALTO.x0, ALTO.f0], b: [ALTO.x0, -30.1], z0: [ALTO_Z, ALTO_Z], z1: [3.4, 3.4] },
  { a: [ALTO.x0, ALTO.f1], b: [ALTO.x1, ALTO.f1], z0: [ALTO_Z, ALTO_Z], z1: [5.2, 3.8] },
  { a: [-CALLEJON - 0.5, ALTO.f0], b: [ALTO.x0, ALTO.f0], z0: [-0.1, -0.1], z1: [2.5, 3.4] },
];
export const GRUESO = 0.5;

export type Quinta = { z: number; F: Point; U: Point; punto(x: number, f: number): Point; local(p: Point): [x: number, f: number] };
export const MARCO: Quinta = (() => { const F: Point = [Math.sin(RUMBO * RAD), Math.cos(RUMBO * RAD)], U: Point = [-F[1], F[0]], [cx, cy] = ORIGEN; return { z: COTA, F, U, punto: (x, f) => [cx + U[0] * x + F[0] * f, cy + U[1] * x + F[1] * f], local: ([x, y]) => [(x - cx) * U[0] + (y - cy) * U[1], (x - cx) * F[0] + (y - cy) * F[1]] }; })();
export const quinta = (plan: Plan): Quinta | undefined => (plan.places.some((p) => p.id === ID) ? MARCO : undefined);
/** Hueco que deja la calle, en metros del mundo. */
export const huecoDe = (plan: Plan): Ring[] => (quinta(plan) ? [CONTORNO.map((p) => MARCO.punto(...p))] : []);

/** Suelo de tierra: una membrana tensada entre los pisos, los muros y la ladera de afuera. La cuadrícula se corta justo en cada muro. */
export type Manto = { xs: number[]; fs: number[]; h: Float32Array; piso: Uint8Array; en(x: number, f: number): number };
const reglas = (a: number, b: number, cortes: number[], paso: number) => { const c = [...new Set([a, ...cortes.filter((v) => v > a + 0.05 && v < b - 0.05), b])].sort((p, q) => p - q); return c.flatMap((p, i) => { if (i === c.length - 1) return [p]; const n = Math.max(1, Math.round((c[i + 1] - p) / paso)); return Array.from({ length: n }, (_, k) => p + ((c[i + 1] - p) * k) / n); }); };
function tensar(xs: number[], fs: number[], fijo: (x: number, f: number, orilla: boolean) => [z: number, clase: number] | undefined, parte: (x: number, f: number) => number): Manto {
  const n = xs.length, m = fs.length, h = new Float32Array(n * m), piso = new Uint8Array(n * m);
  for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const q = fijo(xs[i], fs[j], !i || !j || i === n - 1 || j === m - 1), k = j * n + i; h[k] = q ? q[0] : parte(xs[i], fs[j]); piso[k] = q ? q[1] : 0; }
  for (let v = 0; v < 500; v++) for (let par = 0; par < 2; par++) for (let j = 1; j < m - 1; j++) for (let i = 1 + ((j + par) % 2); i < n - 1; i += 2) { const k = j * n + i; if (piso[k]) continue; const a = 1 / (xs[i] - xs[i - 1]), b = 1 / (xs[i + 1] - xs[i]), c = 1 / (fs[j] - fs[j - 1]), d = 1 / (fs[j + 1] - fs[j]); h[k] += ((h[k - 1] * a + h[k + 1] * b + h[k - n] * c + h[k + n] * d) / (a + b + c + d) - h[k]) * 1.85; }
  const lugar = (l: number[], v: number) => { let a = 0, b = l.length - 2; while (a < b) { const q = (a + b + 1) >> 1; if (l[q] <= v) a = q; else b = q - 1; } return a; };
  return { xs, fs, h, piso, en(x, f) { const X = Math.max(xs[0], Math.min(xs[n - 1], x)), Y = Math.max(fs[0], Math.min(fs[m - 1], f)), i = lugar(xs, X), j = lugar(fs, Y), u = (X - xs[i]) / (xs[i + 1] - xs[i]), v = (Y - fs[j]) / (fs[j + 1] - fs[j]), k = j * n + i; return (h[k] * (1 - u) + h[k + 1] * u) * (1 - v) + (h[k + n] * (1 - u) + h[k + n + 1] * u) * v; } };
}
export type Suelos = { dentro: Manto; frente: Manto; /** Altura de andén, plazoleta, jardín o piso, en metros sobre la casa. */ en(x: number, f: number): number; fuera(x: number, f: number): number };
const suelos = new WeakMap<object, Suelos>();
export function suelo(plan: Plan): Suelos {
  const ya = suelos.get(plan.terrain); if (ya) return ya; const T = TAPIA, C = CASA, g = T.grueso / 2, natural = (x: number, f: number) => plan.terrain.crudo(...MARCO.punto(x, f)) - COTA, lim = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
  /** Nivel del jardín contra la tapia: sigue la ladera, pero el muro sostiene lo que sobra. */
  const borde = (x: number, f: number) => { if (f <= espalda(x) + 0.7) return natural(x, espalda(x)) - 2.8; if (x > 0) { const eje = f > ANDEN.f0 ? ANDEN.z - ((f - ANDEN.f0) / 18.5) * 4.7 : f > ALTO.f0 ? costadoZ(f) : ALTO_Z + 0.3 + Math.max(0, ALTO.f1 - f) * 0.32; return lim(natural(x, f), eje - 1.2, eje + (f > ALTO.f0 ? 1 : 0.2)); } return x < -29 ? natural(x, f) - 0.15 : Math.max(-6.1, natural(x, f)); };
  const cx = [...[CAMINO.medio, CAMINO.medio + CAMINO.bordillo, GRADAS_CASA.medio, C.corredor, CALLEJON].flatMap((v) => [-v, v]), -CALLEJON - GRUESO, ALTO.x0 - GRUESO, ALTO.x0, ALTO.x1], cf = [ANDEN.f0, ANDEN.f1, C.frente, C.fin, ALTO.f0, ALTO.f0 - GRUESO, ALTO.f1, ALTO.f1 - GRUESO, GRADAS_CASA.f0];
  const dentro = tensar(reglas(T.x0 + g, T.x1 - g, cx, 0.6), reglas(espalda(T.x1) - 0.4, T.f1 - g, cf, 0.6), (x, f, filo) => {
    if (f <= espalda(x) + 0.55) return [borde(x, f), 2]; const p = pisoEn(x, f) ?? (Math.abs(f - ALTO.f0) < 0.01 && Math.abs(x) <= CALLEJON + 0.01 ? pisoEn(x * 0.999, f + 0.02) : undefined); if (p !== undefined && !(f > ANDEN.f0 && Math.abs(x) > CAMINO.medio) && !(x < -CALLEJON - 0.01)) return [p - 0.05, 1]; if (p !== undefined) return [p - 0.17, 3];
    for (const s of SOSTENES) { const [a, b] = [s.a, s.b], l = Math.hypot(b[0] - a[0], b[1] - a[1]), u = ((x - a[0]) * (b[0] - a[0]) + (f - a[1]) * (b[1] - a[1])) / (l * l), d = Math.abs((x - a[0]) * (b[1] - a[1]) - (f - a[1]) * (b[0] - a[0])) / l; if (u > -0.02 && u < 1.02 && d < GRUESO + 0.02) return [s.z1[0] + (s.z1[1] - s.z1[0]) * u - 0.12, 2]; }
    return filo ? [borde(x, f), 2] : undefined;
  }, natural);
  // Bajo cada peldaño la tierra se rebaja lo que haga falta: entre punto y punto de la cuadrícula podía asomar.
  for (let vez = 0; vez < 4; vez++) for (const p of GRADAS) for (const u of [0.04, 0.35, 0.65, 0.96]) for (const v of [0.04, 0.5, 0.96]) { const [a, b, c, d] = p.ring, m = (e: 0 | 1) => (a[e] * (1 - u) + b[e] * u) * (1 - v) + (d[e] * (1 - u) + c[e] * u) * v, x = m(0), f = m(1); if (f > T.f1 - g) continue; const sobra = dentro.en(x, f) - (p.z - 0.03); if (sobra <= 0) continue; const { xs, fs, h } = dentro, i = Math.max(0, xs.findIndex((q) => q > x) - 1), j = Math.max(0, fs.findIndex((q) => q > f) - 1); for (const k of [j * xs.length + i, j * xs.length + i + 1, (j + 1) * xs.length + i, (j + 1) * xs.length + i + 1]) h[k] -= sobra; }
  const L = LOTE, P = PLAZOLETA, frente = tensar(reglas(L.x0, L.x1, [P.x0, P.x1, -PORTADA.ancho, PORTADA.ancho], 0.8), reglas(T.f1 + g, L.f1, [P.f0], 0.7), (x, f, filo) => { const p = pisoEn(x, f); return p !== undefined ? [p - 0.05, 1] : filo ? [Math.abs(x) < PORTADA.ancho + 1 && f < P.f0 ? -6.72 : natural(x, f) + (f < P.f0 && x > P.x0 && x < P.x1 ? 0.02 : 0.07), 2] : undefined; }, natural);
  const fuera = (x: number, f: number) => natural(x, f) + 0.17;
  const q: Suelos = { dentro, frente, fuera, en(x, f) { if (f > T.f1 + g) return pisoEn(x, f) ?? (x < T.x0 - g || x > T.x1 + g || f > ACERA_F ? fuera(x, f) : frente.en(x, f)); if (x < T.x0 - g || x > T.x1 + g || f < espalda(x) - g) return fuera(x, f); return pisoEn(x, f) ?? dentro.en(x, f); } }; suelos.set(plan.terrain, q); return q;
}
export const enLote = (x: number, f: number) => x > LOTE.x0 && x < LOTE.x1 && f < LOTE.f1 && f > orilla(x);

/** Tapia por pasos: cada tramo sube con la ladera. `z` es donde termina la cal, `pie` hasta dónde baja la piedra y `base` su nivel del lado más alto. */
export type Paso = { a: Point; b: Point; z: number; pie: number; base: number };
export function tapia(plan: Plan): Paso[] {
  const s = suelo(plan), T = TAPIA, m = PORTADA.ancho, e0 = espalda(T.x0), e1 = espalda(T.x1), out: Paso[] = [];
  for (const [p, q, hacia] of [[[T.x0, T.f1], [-m, T.f1], [0, 1]], [[m, T.f1], [T.x1, T.f1], [0, 1]], [[T.x1, T.f1], [T.x1, e1], [1, 0]], [[T.x1, e1], [T.x0, e0], [-0.2, -1]], [[T.x0, e0], [T.x0, T.f1], [-1, 0]]] as [Point, Point, Point][]) {
    const l = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.max(1, Math.round(l / 2.4)), en = (u: number): Point => [p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u], trasera = hacia[1] < 0;
    for (let i = 0; i < n; i++) { const a = en(i / n), b = en((i + 1) / n), z = [a, en((i + 0.5) / n), b].flatMap((c) => [0.34, -0.34].map((g) => s.en(c[0] + hacia[0] * g, c[1] + hacia[1] * g))), base = Math.max(...z); out.push({ a, b, base, z: Math.ceil((base + (trasera ? 1.95 : 2.35)) / 0.12) * 0.12, pie: Math.min(...z) - 0.7 }); }
  }
  return out;
}

/** Muros de la casa por su eje: [x0, f0, x1, f1, grueso, puertas [distancia, ancho]]. */
const PAREDES: [number, number, number, number, number, [number, number][]][] = [
  [-13.2, -1.55, 13.2, -1.55, 0.5, [[9.3, 1.3], [13.2, 2.3], [17.1, 1.3]]], [-13.2, -7.15, 13.2, -7.15, 0.5, [[2.5, 1.2], [13.2, 2.3], [23.9, 1.35]]], [-12.95, -1.3, -12.95, -23.4, 0.5, []], [12.95, -1.3, 12.95, -23.4, 0.5, []],
  [-2.05, -1.8, -2.05, -6.9, 0.3, [[2.55, 1.25]]], [2.05, -1.8, 2.05, -6.9, 0.3, [[2.55, 1.25]]], [-9.5, -1.8, -9.5, -6.9, 0.3, [[2.55, 1.05]]], [9.5, -1.8, 9.5, -6.9, 0.3, [[2.55, 1.05]]],
  [-8.45, -7.4, -8.45, -23.4, 0.5, [[3.1, 1.15], [11.6, 1.15]]], [-13.2, -23.15, -8.2, -23.15, 0.5, [[2.5, 1.3]]], [8.2, -23.15, 13.2, -23.15, 0.5, [[2.5, 1.3]]], [-12.7, -15.2, -8.7, -15.2, 0.3, [[2.9, 1.05]]],
  [-6.2, -17.65, 6.2, -17.65, 0.5, [[6.2, 1.6]]], [-6.2, -23.15, 6.2, -23.15, 0.5, [[6.2, 1.5]]], [-5.95, -17.4, -5.95, -23.4, 0.5, []], [5.95, -17.4, 5.95, -23.4, 0.5, []],
];
/** Muebles: pieza, sitio, giro en grados y huella propia [x0, x1, f0, f1]; sin huella no estorban. */
export type Mueble = [pieza: string, x: number, f: number, giro: number, huella?: [number, number, number, number], alza?: number];
export const MUEBLES: Mueble[] = [
  ['qui_consola', -1.86, -6.1, 90, [-0.65, 0.65, -0.02, 0.42]], ['qui_baul', 1.6, -6.1, -90, [-0.55, 0.55, -0.28, 0.28]],
  ['qui_sofa', -7.4, -6.42, 0, [-1.05, 1.05, -0.4, 0.4]], ['qui_velador', -6.4, -3.1, 0, [-0.45, 0.45, -0.45, 0.45]], ['qui_silla', -7.3, -2.7, 115, [-0.22, 0.22, -0.25, 0.22]], ['qui_silla', -5.5, -2.75, -110, [-0.22, 0.22, -0.25, 0.22]], ['qui_piano', -8.98, -2.86, 90, [-0.9, 0.9, -0.36, 0.95]], ['qui_consola', -2.24, -6.1, -90, [-0.65, 0.65, -0.02, 0.42]],
  ['qui_escritorio', -11.3, -3.9, 180, [-0.78, 0.78, -0.4, 0.4]], ['qui_silla', -11.3, -3.1, 180, [-0.22, 0.22, -0.25, 0.22]], ['estante_libros', -12.62, -4.35, 90, [-0.6, 0.6, -0.1, 0.35]],
  ['qui_cama', 7.4, -6.86, 0, [-0.9, 0.9, 0, 2.15]], ['qui_baul', 2.56, -6.1, 90, [-0.55, 0.55, -0.28, 0.28]], ['qui_armario', 5.7, -1.84, 180, [-0.78, 0.78, 0, 0.58]], ['qui_silla', 8.8, -2.5, -140, [-0.22, 0.22, -0.25, 0.22]],
  ['qui_consola', 12.66, -4.4, -90, [-0.65, 0.65, -0.02, 0.42]], ['qui_baul', 10.05, -2.5, 90, [-0.55, 0.55, -0.28, 0.28]],
  ['qui_fogon', -12.68, -11.8, 90, [-1.55, 1.55, 0, 1]], ['moya', -12.35, -14.5, 0, [-0.35, 0.35, -0.35, 0.35]], ['moya', -11.6, -14.6, 60, [-0.35, 0.35, -0.35, 0.35]], ['canasto', -12.3, -8, 20, [-0.3, 0.3, -0.3, 0.3]], ['guacales', -9.3, -7.95, 0, [-0.5, 0.5, -0.35, 0.35]],
  ['barril', -12.2, -16.1, 0, [-0.35, 0.35, -0.35, 0.35]], ['barril', -12.2, -17, 40, [-0.35, 0.35, -0.35, 0.35]], ['barril', -11.4, -16.1, 80, [-0.35, 0.35, -0.35, 0.35]], ['moya', -9.2, -22.4, 0, [-0.35, 0.35, -0.35, 0.35]], ['canasto', -12.2, -22.2, 0, [-0.3, 0.3, -0.3, 0.3]], ['canasto', -12.25, -21.4, 50, [-0.3, 0.3, -0.3, 0.3]],
  ['qui_canon', 11.1, -9.8, -90, [-0.55, 0.55, -1.5, 1]], ['qui_canon', 11.1, -13.7, -90, [-0.55, 0.55, -1.5, 1]], ['qui_canon', 11.1, -17.6, -90, [-0.55, 0.55, -1.5, 1]],
  ['qui_mesa', 0, -20.4, 0, [-2.5, 2.5, -0.6, 0.6]], ...[-2, -1, 0, 1, 2].flatMap((x): Mueble[] => [['qui_silla', x, -19.5, 180, [-0.22, 0.22, -0.25, 0.22]], ['qui_silla', x, -21.3, 0, [-0.22, 0.22, -0.25, 0.22]]]), ['qui_armario', -5.68, -20.4, 90, [-0.78, 0.78, 0, 0.58]], ['qui_consola', 5.68, -20.4, -90, [-0.65, 0.65, -0.02, 0.42]],
  ['qui_cuadro', -7.4, -6.89, 0, undefined, 1.95], ['qui_cuadro', 3.3, -6.89, 0, undefined, 1.85], ['qui_cuadro', -9.66, -6.1, -90, undefined, 1.75], ['qui_cuadro', 9.66, -6.1, 90, undefined, 1.75], ['qui_cuadro', 1.89, -6.1, -90, undefined, 1.75], ['qui_cuadro', -1.9, -22.89, 0, undefined, 2], ['qui_cuadro', 1.9, -22.89, 0, undefined, 2],
  ['qui_arana', -5.8, -4.35, 0, undefined, 3.5], ['qui_arana', 5.6, -4.35, 0, undefined, 3.5], ['qui_arana', 0, -20.4, 0, undefined, 3.55],
];
export const FUENTE = { x: 0, f: 33.2 }, MONUMENTO = { x: -8.6, f: 32.6, giro: 90 }, ALJIBE = { x: 0, f: -12.4, r: 0.86 }, BANDERAS: [string, number, number][] = [['mon_bandera_col', -9.7, 29.6], ['mon_bandera_bog', -9.7, 35.7]];
export const BANCAS: [number, number, number][] = [[-5.4, 29.2, 0], [5.4, 29.2, 0], [9.4, 29.2, 0], [13.9, 33, -90], [3.2, -31.75, 0], [16.4, -31.6, 0], [-4.6, -31.8, 0]];
export const FAROLES: [number, number][] = [[-4.2, 36.6], [4.2, 36.6], [-3.35, 18.6], [3.35, 18.6], [-3.35, 12.2], [3.35, 12.2], [-3.7, 5.2], [3.7, 5.2], [-15, -27], [2.6, -27], [17.6, -31.6]];
const corchete = (x0: number, x1: number, f0: number, f1: number): Ring => [[Math.min(x0, x1), Math.min(f0, f1)], [Math.max(x0, x1), Math.min(f0, f1)], [Math.max(x0, x1), Math.max(f0, f1)], [Math.min(x0, x1), Math.max(f0, f1)]];
/** Baranda redonda del mirador, sin los dos pasos por donde entra y sale el sendero. */
export const RUEDO = Array.from({ length: 18 }, (_, i) => { const a = (i * 20 + 10) * RAD, b = a + 20 * RAD, P = (g: number): Point => [MIRADOR.x + (MIRADOR.r - 0.14) * Math.sin(g), MIRADOR.f + (MIRADOR.r - 0.14) * Math.cos(g)]; return [P(a), P(b)] as [Point, Point]; }).filter(([a, b]) => { const x = (a[0] + b[0]) / 2, f = (a[1] + b[1]) / 2; return Math.hypot(x + 25, f + 24.3) > 1.05 && Math.hypot(x + 25.2, f + 28.7) > 1.05; });
export type Tope = { ring: Ring; top: number; base?: number };
export function topes(plan: Plan): Tope[] {
  const out: Tope[] = [], pon = (x0: number, x1: number, f0: number, f1: number, top: number, base?: number) => out.push({ ring: corchete(x0, x1, f0, f1), top, ...(base === undefined ? {} : { base }) }), C = CASA;
  const muro = (a: Point, b: Point, g0: number, g1: number, top: number, base?: number) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n: Point = [(b[1] - a[1]) / l, -(b[0] - a[0]) / l], P = (q: Point, g: number): Point => [q[0] + n[0] * g, q[1] + n[1] * g]; out.push({ ring: [P(a, g0), P(b, g0), P(b, g1), P(a, g1)], top, ...(base === undefined ? {} : { base }) }); };
  for (const p of tapia(plan)) muro(p.a, p.b, -TAPIA.grueso / 2, TAPIA.grueso / 2, p.z + 0.3);
  for (const s of [-1, 1]) { pon(s * PORTADA.medio, s * PORTADA.ancho, 26.54, 27.46, PORTADA.z + 5); pon(s * 1.28, s * 1.42, 25.2, 26.55, PORTADA.z + 2.6); }
  for (const [x0, f0, x1, f1, g, puertas] of PAREDES) { const l = Math.hypot(x1 - x0, f1 - f0), en = (d: number): Point => [x0 + ((x1 - x0) * d) / l, f0 + ((f1 - f0) * d) / l]; let d = 0; for (const [c, w] of [...puertas, [l, 0]] as [number, number][]) { if (c - w / 2 > d + 0.05) muro(en(d), en(c - w / 2), -g / 2, g / 2, 3.9); d = c + w / 2; } }
  // Barandas del corredor y de la galería.
  for (const s of [-1, 1]) { pon(s * 2.2, s * C.corredor, 1.12, 1.28, 1); pon(s * 15.27, s * 15.43, -7.2, 1.28, 1); pon(s * C.muro, s * 15.43, -7.23, -7.07, 1); } pon(8.32, 8.52, -20.65, -10.13, 1);
  for (const s of [-1, 1]) pon(s * GRADAS_CASA.medio, s * (GRADAS_CASA.medio + 0.34), C.frente, 3.6, -0.01);
  for (const f of [-7.5, -23.28]) pon(8.3, 8.54, f - 0.12, f + 0.12, 2.8);
  for (const s of SOSTENES) { const n = Math.ceil(Math.hypot(s.b[0] - s.a[0], s.b[1] - s.a[1]) / 2.5), d = 1; for (let i = 0; i < n; i++) { const P = (u: number): Point => [s.a[0] + (s.b[0] - s.a[0]) * u, s.a[1] + (s.b[1] - s.a[1]) * u]; muro(P(i / n), P((i + 1) / n), 0, d * GRUESO, Math.max(s.z1[0] + ((s.z1[1] - s.z1[0]) * i) / n, s.z1[0] + ((s.z1[1] - s.z1[0]) * (i + 1)) / n) + 0.2); } }
  // Pretil de la terraza, alberca, baño y mirador.
  for (const [a, b] of [[ALTO.x0, -1.62], [1.62, ALTO.x1]]) pon(a, b, ALTO.f0 - 0.34, ALTO.f0, ALTO_Z + 0.5); for (const s of [-1, 1]) pon(s * ESCALERA.medio, s * 1.62, -28.5, ESCALERA.f0, ALTO_Z + 0.5);
  borde().forEach(([a, b]) => muro(a, b, 0, ALBERCA.borde, ALTO_Z + 0.45));
  { const B = BANO, z = ALTO_Z + B.alza; for (const s of [-1, 1]) { pon(B.x + (s * B.ancho) / 2, B.x + s * (B.ancho / 2 - 0.36), B.f - B.fondo, B.f, z + 3); pon(B.x + s * 0.76, B.x + (s * B.ancho) / 2, B.f - 0.44, B.f, z + 0.95); } pon(B.x - B.ancho / 2, B.x + B.ancho / 2, B.f - B.fondo, B.f - B.fondo + 0.36, z + 3); pon(B.x - 1.85, B.x + 1.85, B.f - 2.56, B.f - 0.9, z + 0.5); }
  for (const [a, b] of RUEDO) muro(a, b, -0.14, 0.14, MIRADOR.z + 0.95);
  for (const [, x, f, giro, h] of MUEBLES) if (h) { const g = giro * RAD, P = (u: number, v: number): Point => [x + u * Math.cos(g) + v * Math.sin(g), f - u * Math.sin(g) + v * Math.cos(g)]; out.push({ ring: [P(h[0], h[2]), P(h[1], h[2]), P(h[1], h[3]), P(h[0], h[3])], top: 1.2 }); }
  pon(MONUMENTO.x - 1.3, MONUMENTO.x + 1.3, MONUMENTO.f - 1.3, MONUMENTO.f + 1.3, plazoletaZ(MONUMENTO.x, MONUMENTO.f) + 5);
  return out;
}
/** Borde ochavado de la alberca, con el agua hacia adentro. */
export function borde(): [Point, Point][] { const { x, f, a, b } = ALBERCA, k = 0.42, p: Ring = [[-a, -b * (1 - k * 1.2)], [-a, b * (1 - k * 1.2)], [-a + b * k * 1.2, b], [a - b * k * 1.2, b], [a, b * (1 - k * 1.2)], [a, -b * (1 - k * 1.2)], [a - b * k * 1.2, -b], [-a + b * k * 1.2, -b]].map(([u, v]): Point => [x + u, f + v]); return p.map((q, i) => [p[(i + 1) % 8], q] as [Point, Point]); }

export type Planta = { x: number; y: number; z: number; size: number; kind: 'mata' | 'flores' | 'nogal' | 'sietecueros' | 'chicala' | 'cerezo' | 'yuca' | 'junco' | 'acacia' | 'palma' | 'cipres' | 'urapan' | 'pimiento' };
const azar = (i: number, j: number) => { const v = Math.sin(i * 12.9898 + j * 78.233) * 43758.5453; return v - Math.floor(v); };
/** Donde se puede sembrar, con `m` metros de aire: jardín de verdad, ni piso ni muro. */
export function hayTierra(x: number, f: number, m = 0.3) {
  const T = TAPIA, g = T.grueso / 2 + m; if (f > T.f1) return enLote(x, f) && x > LOTE.x0 + 2.2 && x < LOTE.x1 - 2.2 && f > T.f1 + g && f < LOTE.f1 - 1.9 && (x < PLAZOLETA.x0 - m || x > PLAZOLETA.x1 + m) && pisoEn(x, f) === undefined;
  if (x < T.x0 + g || x > T.x1 - g || f > T.f1 - g || f < espalda(x) + g + 0.1) return false; if (Math.abs(x) < CASA.corredor + 0.4 && f < CASA.frente && f > ALTO.f0) return false;
  for (const [a, b] of [[0, 0], [m, 0], [-m, 0], [0, m], [0, -m]]) if (pisoEn(x + a, f + b) !== undefined) return false;
  return !SOSTENES.some((s) => { const l = Math.hypot(s.b[0] - s.a[0], s.b[1] - s.a[1]), u = ((x - s.a[0]) * (s.b[0] - s.a[0]) + (f - s.a[1]) * (s.b[1] - s.a[1])) / (l * l), d = Math.abs((x - s.a[0]) * (s.b[1] - s.a[1]) - (f - s.a[1]) * (s.b[0] - s.a[0])) / l; return u > -0.03 && u < 1.03 && d < GRUESO + m; });
}
/** Árboles viejos y su sombra: por ellos el jardín se siente cerrado desde la calle. */
export const ARBOLES: [number, number, Planta['kind'], number][] = [
  [-6.4, 18.4, 'nogal', 0.95], [7, 17.4, 'urapan', 0.8], [-9, 9.4, 'sietecueros', 1.05], [9.6, 9, 'nogal', 0.85], [-19.6, 19.6, 'urapan', 0.95], [-25, 14, 'nogal', 0.9], [-20.4, 9.8, 'cerezo', 0.95], [-26.6, 4.6, 'acacia', 0.9], [17.7, 21.8, 'cerezo', 0.95], [-26.6, 23.2, 'pimiento', 0.95], [-13, 24, 'chicala', 0.95], [12.6, 24, 'sietecueros', 0.95],
  [-27.6, -6, 'nogal', 0.9], [-20.4, -5, 'chicala', 0.9], [-27.6, -15, 'urapan', 0.8], [-20.6, -11.5, 'palma', 1], [-20.5, -20, 'sietecueros', 0.95], [-28, -22, 'cerezo', 0.85], [-13.6, -34.6, 'nogal', 0.75], [-5, -35, 'sietecueros', 0.9], [3, -36, 'urapan', 0.75], [10.4, -36.8, 'chicala', 0.9], [16.4, -38, 'nogal', 0.8], [-20.4, 32.4, 'urapan', 0.8], [-27, 33.6, 'nogal', 0.85], [-14, 31, 'cerezo', 0.8], [18, 32.6, 'pimiento', 0.95],
];
export function siembra(plan: Plan): Planta[] {
  if (!quinta(plan)) return []; const s = suelo(plan), out: Planta[] = [], pon = (x: number, f: number, kind: Planta['kind'], size: number, hondo = 0.04) => { const p = MARCO.punto(x, f); out.push({ x: p[0], y: p[1], z: COTA + s.en(x, f) - hondo, size, kind }); };
  for (const [x, f, k, t] of ARBOLES) if (hayTierra(x, f, 0.5)) pon(x, f, k, t, 0.12);
  // Bordes floridos a los dos lados del camino y al pie del corredor.
  for (const q of [-1, 1]) { for (let i = 0; i < 46; i++) for (let j = 0; j < 2; j++) { const f = 26 - i * 0.44, x = q * (3.42 + j * 0.62 + azar(i, j + q) * 0.2); if (hayTierra(x, f, 0.28)) pon(x, f, azar(i + j * 7, q) < (j ? 0.55 : 0.8) ? 'flores' : 'mata', 0.62 + azar(j, i + q) * 0.4); } for (let i = 0; i < 20; i++) { const x = q * (4.4 + i * 0.62), f = 6.55 + azar(i, q) * 0.3; if (hayTierra(x, f, 0.25)) pon(x, f, 'flores', 0.6 + azar(q, i) * 0.3); } }
  // Sotobosque: helechos, matas y flores donde haya tierra.
  for (let i = 0; i < 37; i++) for (let j = 0; j < 58; j++) { const x = -31 + i * 1.42 + (azar(i, j) - 0.5) * 1.2, f = 37 - j * 1.42 + (azar(j + 3, i) - 0.5) * 1.2; if (!hayTierra(x, f, 0.42) || (Math.abs(x) < 4.6 && f > 0)) continue; const r = azar(i + 11, j + 5); if (r < 0.22) continue; pon(x, f, r < 0.62 ? 'mata' : r < 0.86 ? 'flores' : r < 0.95 ? 'junco' : 'yuca', 0.6 + azar(j, i + 40) * 0.65); }
  // Matas en las materas del patio y helechos que se asoman a la alberca.
  for (const [x, f] of MATERAS) pon(x, f, azar(x, f) < 0.6 ? 'flores' : 'mata', 0.55, -0.42);
  return out;
}
/** Materas de barro del patio y del corredor. */
export const MATERAS: [number, number][] = [[-7.4, -8.2], [7.2, -8.2], [-7.4, -12.4], [-7.4, -16.6], [-5.4, -16.9], [-2, -16.9], [2, -16.9], [5.4, -16.9], [-3, -7.95], [3, -7.95], [-2.75, 0.85], [2.75, 0.85], [-9.2, 0.85], [9.2, 0.85], [-14.8, 0.65], [14.8, 0.65], [-15.9, -26.9], [18, -26.9], [4.5, -26.8], [14.6, -26.8]];
/** Vueltas de los visitantes: el camino, el patio, el corredor y la terraza. */
export const RONDAS: Ring[] = [[[1.6, 30.4], [1.1, 26], [1.5, 14], [1.5, 4], [1.2, 0], [-1.2, 0], [-1.5, 4], [-1.5, 14], [-1.1, 26], [-1.6, 30.4]], [[-2.4, -9.6], [2.4, -9.6], [5.2, -12.4], [2.6, -15.4], [-2.6, -15.4], [-5.2, -12.4]], [[4, 0.2], [13.6, 0.2], [14.3, -0.4], [14.3, -6], [13.9, -6], [13.8, -0.3], [4, -0.5]], [[-6.2, 35.8], [6.6, 35.8], [11.4, 34], [9, 30.6], [-5.8, 30.6]]];
