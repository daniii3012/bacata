// El estadio El Campín: un óvalo de cuatro arcos con dos anillos de gradas, la galería de las escaleras amarillas y la tribuna occidental techada. Dónde queda cada cosa, qué se pisa y qué estorba.
import { estorbos, type Crudo, type Hito } from './hito.ts';
import type { Point, Ring } from './plano.ts';

export const RAD = Math.PI / 180;
export type Lado = 'occidente' | 'sur' | 'oriente' | 'norte';
/** Cada costado es un arco: centro, rumbo de su eje, radio en la baranda de la cancha y en cuántos gajos se parte. Los centros quedan a 24 y 32 metros: por eso los arcos empalman sin quiebre. */
export const COSTADOS: { lado: Lado; c: Point; dir: number; R: number; n: number; paso: number; desde: number }[] = [
  { lado: 'occidente', c: [0, -32], dir: 0, R: 79, n: 19, paso: 0, desde: 0 }, { lado: 'sur', c: [24, 0], dir: 90, R: 39, n: 15, paso: 0, desde: 0 }, { lado: 'oriente', c: [0, 32], dir: 180, R: 79, n: 19, paso: 0, desde: 0 }, { lado: 'norte', c: [-24, 0], dir: 270, R: 39, n: 15, paso: 0, desde: 0 },
];
{ let g = 0; for (const s of COSTADOS) { s.paso = (2 * Math.atan2(s.R === 79 ? 24 : 32, s.R === 79 ? 32 : 24)) / RAD / s.n; s.desde = g; g += s.n; } }
export const GAJOS = 68, LOTE = { x: 112.5, f: 90 };
/** Un gajo del óvalo: `v` corre por su cuerda desde el centro y `t` se aleja de la cancha. */
export type Gajo = { g: number; i: number; s: (typeof COSTADOS)[number]; medio: number; h: number };
export const gajo = (g: number): Gajo => { const k = ((g % GAJOS) + GAJOS) % GAJOS, s = COSTADOS.find((c) => k >= c.desde && k < c.desde + c.n)!, i = k - s.desde; return { g: k, i, s, medio: (s.dir + (i - (s.n - 1) / 2) * s.paso) * RAD, h: (s.paso / 2) * RAD }; };
export const TODOS = Array.from({ length: GAJOS }, (_, g) => gajo(g));
/** Ancho del gajo a `t` metros de la baranda. */
export const ancho = (q: Gajo, t: number) => 2 * (q.s.R + t) * Math.sin(q.h);
export const en = (q: Gajo, v: number, t: number): Point => { const d = (q.s.R + t) * Math.cos(q.h), s = Math.sin(q.medio), c = Math.cos(q.medio); return [q.s.c[0] + s * d + c * v, q.s.c[1] + c * d - s * v]; };
/** La punta izquierda del gajo `g`, donde va una costilla, y hacia dónde mira. */
export const filo = (g: number, t: number): { p: Point; rumbo: number } => { const q = gajo(g); return { p: en(q, -ancho(q, t) / 2, t), rumbo: q.medio - q.h }; };
export function donde(x: number, f: number): { q: Gajo; t: number; v: number; w: number } {
  const lado = (f >= 0 ? Math.abs(Math.atan2(x, f + 32)) <= Math.atan2(24, 32) : Math.abs(Math.atan2(x, 32 - f)) <= Math.atan2(24, 32)) ? (f >= 0 ? 0 : 2) : x > 0 ? 1 : 3, s = COSTADOS[lado], dx = x - s.c[0], df = f - s.c[1], r = Math.hypot(dx, df);
  let a = Math.atan2(dx, df) - s.dir * RAD; while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; const i = Math.max(0, Math.min(s.n - 1, Math.floor(a / RAD / s.paso + s.n / 2))), q = gajo(s.desde + i), e = a - (q.medio - s.dir * RAD), d = Math.atan2(Math.sin(e), Math.cos(e)), t = (r * Math.cos(d)) / Math.cos(q.h) - s.R;
  return { q, t, v: r * Math.sin(d), w: ancho(q, t) };
}
export const aro = (t: number, paso = 1): Ring => TODOS.filter((q) => q.g % paso === 0).map((q) => filo(q.g, t).p);

/** Gradas: dónde empieza la primera, su fondo, su contrahuella y cuántas son. La silla abatida es un escalón más. */
export const BAJA = { t0: 0.4, z0: 1.5, fondo: 0.8, alza: 0.36, n: 20 }, ALTA = { t0: 19.05, z0: 9, fondo: 0.8, alza: 0.46, n: 14 }, SILLA = { fondo: 0.36, alto: 0.42 };
export const PASILLO = { t0: 16.4, t1: 18.8, z: 8.4 }, GALERIA = { t0: 23.3, t1: 27.7, z: 8.4 }, BORDE = 30.25, MURO = 17, TECHO = 19.9;
export const filaZ = (a: typeof BAJA, i: number) => a.z0 + a.alza * i, filaT = (a: typeof BAJA, i: number) => a.t0 + a.fondo * i;
/** Bocas a la cancha, una por costado, a ras de la plaza; y los gajos por donde se sale de la galería a las gradas. */
export const esBoca = (q: Gajo) => q.i === (q.s.n - 1) / 2, esVomitorio = (q: Gajo) => q.i % 3 === (q.s.n === 19 ? 0 : 1), esEscalera = (q: Gajo) => (q.s.n === 19 ? q.i === 5 || q.i === 13 : q.i === 3 || q.i === 11), esTechada = (q: Gajo) => q.s.lado === 'occidente' && q.i >= 3 && q.i <= 15;
/** Medio paso del túnel, hasta qué fila va descubierto y su cielo raso. */
export const TUNEL = { medio: 1.8, filas: 5, t: 4.4, cielo: 3 }, VOMITORIO = { medio: 1.1, filas: 5, t: 23.05 }, PASO = 0.55;
/** Escalinata de la cancha a la primera fila: un gajo a la derecha de cada boca. */
export const esGradita = (q: Gajo) => q.i === (q.s.n - 1) / 2 + 2, GRADITA = { medio: 0.8, t: -1.8, n: 6 };
/** Escalera de la plaza a la galería: dos tramos pegados, en metros desde el centro de su gajo. */
export const ESCALERA = { a: [29.4, 30.7], b: [28, 29.3], medio: 3, descanso: 1.2, z: 4.2, n: 20 };
/** El pasillo entre sillas va en un filo sí y otro no: a qué distancia queda este punto del suyo. */
export const alPasillo = (q: Gajo, v: number, w: number) => (q.g % 2 === 0 ? v + w / 2 : w / 2 - v);

export const CANCHA = { x: 46, f: 29.5 };
export const TORRES: { p: Point; rumbo: number }[] = COSTADOS.map((s) => filo(s.desde, 35));
/** Puestos de la plazoleta: pieza, lugar y hacia dónde dan. */
export const PUESTOS: [pieza: string, x: number, f: number, giro: number][] = [
  ['cam_camisetas', -26, 86.6, 180], ['cam_camisetas', -18.5, 87, 180], ['cam_banderas', -11, 87.2, 180], ['cam_camisetas', 14, 87.2, 180], ['cam_banderas', 21.5, 87, 180], ['cam_camisetas', 29, 86.5, 180],
  ['cam_camisetas', 84, 62, 228], ['cam_banderas', 90, 55, 232], ['cam_camisetas', -84, 62, 132], ['cam_banderas', -90, 55, 128], ['cam_camisetas', 106.5, -12, 270], ['cam_banderas', 106.8, -20, 270], ['cam_camisetas', -106.5, 12, 90], ['cam_banderas', -106.8, 20, 90],
];
export const CARRITOS: [x: number, f: number, giro: number][] = [[40, 84, 180], [-38, 84.4, 180], [103.5, 14, 270], [-103.5, -14, 90], [78, -66, 315], [-78, -66, 45]];
export const PALMAS: Point[] = [[100, 80], [106, 72], [93, 85], [-100, 80], [-106, 72], [-93, 85], [100, -80], [106, -72], [-100, -80], [-106, -72], [94, -84], [-94, -84]];
/** Vallas de luces al borde de la cancha: todo el costado de oriental, menos la boca, y detrás de los arcos. */
export const VALLAS: [x: number, f: number, giro: number][] = [...Array.from({ length: 14 }, (_, i): [number, number, number] => [(i - 6.5) * 4.05 + (i < 7 ? -2.2 : 2.2), -33.4, 0]), ...[-1, 1].flatMap((s) => [-11.5, -7.4, 7.4, 11.5].map((f): [number, number, number] => [s * 50.2, f, s > 0 ? 270 : 90]))];
/** Casetas de taquilla, a lado y lado de la puerta principal. */
export const TAQUILLAS: [number, number, number][] = [[-46, 84.6, 0], [46, 84.6, 0]];

const peldano = (k: number, n: number, z: number) => (z * Math.max(0, Math.min(n, Math.floor(k * n) + 1))) / n;
/** En metros de la escalera de este gajo, si el punto cae en ella: a qué altura va. */
function escalon(x: number, f: number): number[] {
  for (const q of TODOS) if (esEscalera(q)) {
    const [cx, cf] = en(q, 0, 0), s = Math.sin(q.medio), c = Math.cos(q.medio), dx = x - cx, df = f - cf, t = dx * s + df * c, v = dx * c - df * s, E = ESCALERA; if (t < GALERIA.t1 - 0.4 || t > E.a[1] + 0.05 || Math.abs(v) > E.medio + E.descanso) continue;
    if (v < -E.medio) return t > E.b[0] ? [E.z] : []; if (v > E.medio) return t <= E.b[1] + 0.05 ? [E.z * 2] : [];
    if (t > (E.a[0] + E.b[1]) / 2) return [peldano((E.medio - v) / (2 * E.medio), E.n, E.z)]; if (t > E.b[0] - 0.05) return [E.z + peldano((v + E.medio) / (2 * E.medio), E.n, E.z)];
  }
  return [];
}
function fila(a: typeof BAJA, q: Gajo, t: number, v: number, w: number) { const i = Math.floor((t - a.t0) / a.fondo), z = filaZ(a, i); return t - filaT(a, i) > a.fondo - SILLA.fondo ? z + (alPasillo(q, v, w) > PASO ? SILLA.alto : a.alza / 2) : z; }
/** Lo que se pisa de primero: cancha, túneles, primer anillo y plaza. */
export function piso(x: number, f: number, crudo: Crudo): number | undefined {
  if (Math.abs(x) > LOTE.x || Math.abs(f) > LOTE.f) return undefined; const { q, t, v, w } = donde(x, f);
  if (t < BAJA.t0) { if (esGradita(q) && Math.abs(v) < GRADITA.medio && t > GRADITA.t) return peldano((t - GRADITA.t) / (BAJA.t0 - GRADITA.t), GRADITA.n, BAJA.z0); return 0; }
  if (t > MURO) return t < 31 ? 0 : Math.max(0, crudo(x, f) + 0.21); if (esBoca(q) && Math.abs(v) < TUNEL.medio + 0.1) return 0;
  return t < PASILLO.t0 ? fila(BAJA, q, t, v, w) : PASILLO.z;
}
export function altos(x: number, f: number): number[] {
  const { q, t, v, w } = donde(x, f), out: number[] = []; if (t < 0 || t > 31.2) return out;
  if (esBoca(q) && Math.abs(v) < TUNEL.medio + 0.1 && t > TUNEL.t && t <= MURO) out.push(t < PASILLO.t0 ? fila(BAJA, q, t, v, w) : PASILLO.z);
  const paso = alPasillo(q, v, w) < PASO, hueco = esVomitorio(q) && Math.abs(v) < VOMITORIO.medio + 0.08;
  if (t > MURO && t < ALTA.t0) out.push(paso && t > PASILLO.t1 - 0.3 ? PASILLO.z + (t > PASILLO.t1 - 0.02 ? 0.4 : 0.2) : PASILLO.z); if (hueco && t >= ALTA.t0 && t < GALERIA.t0) out.push(PASILLO.z); if (t >= GALERIA.t0 - 0.05 && t < GALERIA.t1 + 0.3) out.push(GALERIA.z);
  if (t >= ALTA.t0 && t < BORDE && !(hueco && t < VOMITORIO.t)) out.push(fila(ALTA, q, t, v, w)); if (t > GALERIA.t1 - 0.4) out.push(...escalon(x, f)); return out;
}
/** Cuadro del gajo entre dos distancias y dos puntos de su cuerda. */
export const cuadro = (q: Gajo, v0: number, v1: number, t0: number, t1: number): Ring => [en(q, v0, t0), en(q, v1, t0), en(q, v1, t1), en(q, v0, t1)];
const lleno = (q: Gajo, t0: number, t1: number): Ring => [en(q, -ancho(q, t0) / 2, t0), en(q, ancho(q, t0) / 2, t0), en(q, ancho(q, t1) / 2, t1), en(q, -ancho(q, t1) / 2, t1)];
/** Una banda del gajo cortada en un hueco de medio ancho `m` y centro `c`. */
const cortada = (q: Gajo, t0: number, t1: number, c: number, m: number): Ring[] => { const w = ancho(q, t0) / 2; return [cuadro(q, -w, c - m, t0, t1), cuadro(q, c + m, w, t0, t1)]; };
function topes() {
  const { out, pon, redondo, anillo } = estorbos(), M = TUNEL.medio, V = VOMITORIO.medio;
  for (const q of TODOS) {
    const w0 = ancho(q, 0) / 2, w1 = ancho(q, PASILLO.t1) / 2, filoPar = q.g % 2 === 0 ? -1 : 1, libre = (r: Ring, top: number, base?: number) => anillo(r, top, base);
    // Baranda de la cancha y su boca o su escalinata.
    if (esBoca(q) || esGradita(q)) for (const r of cortada(q, 0, 0.35, 0, esBoca(q) ? M : GRADITA.medio)) libre(r, 2.35); else libre(lleno(q, 0, 0.35), 2.35);
    if (esGradita(q)) for (const s of [-1, 1]) libre(cuadro(q, s * (GRADITA.medio + 0.06) - 0.06, s * (GRADITA.medio + 0.06) + 0.06, GRADITA.t, 0), 2);
    if (esBoca(q)) { for (const s of [-1, 1]) { const a = s * (M + 0.12); libre(cuadro(q, a - 0.12, a + 0.12, 0, TUNEL.t), 3.9); libre(cuadro(q, a - 0.12, a + 0.12, TUNEL.t, MURO + 0.2), TUNEL.cielo); } libre(cuadro(q, -M, M, TUNEL.t, TUNEL.t + 0.15), 4.3, TUNEL.cielo); for (const r of cortada(q, MURO, MURO + 0.25, 0, M)) libre(r, 8); } else libre(lleno(q, MURO, MURO + 0.25), 8);
    // Frente del segundo anillo: se corta en la boca de la galería y en el pasillo de escalones, que va en un filo.
    { const e = filoPar * (w1 - PASO), tramos: [number, number][] = filoPar < 0 ? [[e, w1]] : [[-w1, e]]; for (const [a, b] of tramos) if (esVomitorio(q)) { libre(cuadro(q, a, -V, PASILLO.t1, ALTA.t0), 10.1, 8); libre(cuadro(q, V, b, PASILLO.t1, ALTA.t0), 10.1, 8); } else libre(cuadro(q, a, b, PASILLO.t1, ALTA.t0), 10.1, 8); }
    if (esVomitorio(q)) { for (const s of [-1, 1]) libre(cuadro(q, s * (V + 0.1) - 0.1, s * (V + 0.1) + 0.1, ALTA.t0, VOMITORIO.t), 11.6, 8); libre(cuadro(q, -V, V, VOMITORIO.t, VOMITORIO.t + 0.15), 12.3, 11); for (const r of cortada(q, VOMITORIO.t, GALERIA.t0, 0, V)) libre(r, 10.9, 8); } else libre(lleno(q, VOMITORIO.t, GALERIA.t0), 10.9, 8);
    // Antepecho de la galería, abierto donde llega la escalera; remate de arriba.
    const E = ESCALERA, tras = (o: number) => esEscalera(gajo(q.g + o)), wg = ancho(q, GALERIA.t1) / 2, llega = E.medio + E.descanso / 2; if (esEscalera(q) && llega + 0.6 > wg) libre(cuadro(q, -wg, E.medio, GALERIA.t1, GALERIA.t1 + 0.25), 9.45, 8); else if (esEscalera(q)) for (const r of cortada(q, GALERIA.t1, GALERIA.t1 + 0.25, llega, 0.6)) libre(r, 9.45, 8); else if (tras(-1) && llega + 0.6 > wg) libre(cuadro(q, -wg + Math.max(0, llega + 0.6 - wg) + 0.05, wg, GALERIA.t1, GALERIA.t1 + 0.25), 9.45, 8); else libre(lleno(q, GALERIA.t1, GALERIA.t1 + 0.25), 9.45, 8);
    libre(lleno(q, BORDE, BORDE + 0.25), 17, 13);
    // A ras de plaza: columnas, pies de las patas en V y la reja parda entre ellas.
    { const { p } = filo(q.g, 19.3); redondo(p[0], p[1], 0.48, 7.6); } if (!esBoca(q)) { const p = en(q, 0, 27.3); redondo(p[0], p[1], 0.5, 7.6); if (!esEscalera(q)) libre(lleno(q, 27.2, 27.4), 2.7); }
    if (esEscalera(q)) {
      const za = (v: number) => (E.z * (E.medio - v)) / (2 * E.medio), zb = (v: number) => E.z + (E.z * (v + E.medio)) / (2 * E.medio), n = 8, m = E.medio, d = E.descanso; for (let k = 0; k < n; k++) { const a = -m + (2 * m * k) / n, b = a + (2 * m) / n, alta = za(a), baja = za(b); for (const t of [E.a[0] - 0.05, E.a[1] + 0.05]) libre(cuadro(q, a, b, t - 0.05, t + 0.05), t < 30 ? zb(b) + 0.9 : alta + 0.95, baja < 2.1 ? undefined : baja - 0.2); libre(cuadro(q, a, b, E.b[0] - 0.12, E.b[0] - 0.02), zb(b) + 0.95, zb(a) - 0.2); }
      libre(cuadro(q, -m - d - 0.1, -m - d, E.b[0] - 0.1, E.a[1] + 0.1), E.z + 1, E.z - 0.3); for (const t of [E.b[0] - 0.07, E.a[1] + 0.05]) libre(cuadro(q, -m - d, -m, t - 0.05, t + 0.05), E.z + 1, E.z - 0.3); libre(cuadro(q, m + d, m + d + 0.1, GALERIA.t1, E.b[1] + 0.1), E.z * 2 + 1, E.z * 2 - 0.3); libre(cuadro(q, m, m + d, E.b[1], E.b[1] + 0.1), E.z * 2 + 1, E.z * 2 - 0.3); for (const v of [-m - d + 0.1, m + d - 0.1]) { const p = en(q, v, E.a[1] - 0.15); if (v < 0) redondo(p[0], p[1], 0.16, 4); }
    }
  }
  // Puerta principal: dos machones y el muro del letrero, que pasa por encima.
  { const q = gajo(9); for (const s of [-1, 1]) anillo(cuadro(q, s * 4.3 - 0.9, s * 4.3 + 0.9, 29.2, 33), 9); } for (const g of [9 + 19 - 2, 9 + 34, 7 + 53]) { const q = gajo(g); for (const s of [-1, 1]) anillo(cuadro(q, s * 2.9 - 0.45, s * 2.9 + 0.45, 27.2, 29), 6.5); }
  for (const { p } of TORRES) redondo(p[0], p[1], 1.9, 30); for (const g of [3, 16]) { const q = gajo(g), w = -ancho(q, 34) / 2; anillo(cuadro(q, w - 1.4, w + 1.4, 32.6, 35.4), 24); }
  // Cancha: los arcos, las bancas de los equipos.
  for (const s of [-1, 1]) { for (const f of [-3.66, 3.66]) redondo(s * CANCHA.x, f, 0.1, 2.4); pon(s * (CANCHA.x + 2.1) - 0.1, s * (CANCHA.x + 2.1) + 0.1, -3.7, 3.7, 2); pon(s * 12 - 4.6, s * 12 + 4.6, 34.2, 35.9, 2.3); }
  for (const [x, f, g] of VALLAS) mueble(x, f, g, 2, 0.16, 0.94);
  for (const [, x, f, g] of PUESTOS) mueble(x, f, g, 1.35, 0.75, 2.4); for (const [x, f, g] of CARRITOS) mueble(x, f, g, 0.95, 0.6, 1.7); for (const [x, f, g] of TAQUILLAS) mueble(x, f, g, 3.1, 1.5, 3.4);
  function mueble(x: number, f: number, g: number, a: number, b: number, top: number) { const c = Math.cos(g * RAD), s = Math.sin(g * RAD); anillo([[-a, -b], [a, -b], [a, b], [-a, b]].map(([u, v]): Point => [x + c * u + s * v, f - s * u + c * v]), top); }
  return out;
}
export const COLOR: Record<Lado, string> = { occidente: '#c8a13a', sur: '#b8392f', oriente: '#d9aa38', norte: '#2f5596' };
export const CAMPIN: Hito = {
  id: 'el-campin', mira: 'occidente', corre: 0, frente: 0, centro: [0, 0], radio: 146, anden: 'calado', llegada: [[0, 88], [0, 60]],
  cota: (crudo) => crudo(0, 0) + 0.21, pisos: [{ en: piso }], altos, topes, huecos: [[[-LOTE.x, -LOTE.f], [LOTE.x, -LOTE.f], [LOTE.x, LOTE.f], [-LOTE.x, LOTE.f]]], andable: [[[-LOTE.x, -LOTE.f], [LOTE.x, -LOTE.f], [LOTE.x, LOTE.f], [-LOTE.x, LOTE.f]]],
  rondas: [aro(38.4, 2), [...aro(22.4, 2)].reverse()],
  siembra: PALMAS.map(([x, f], i): [number, number, number, 'palma', number] => [x, f, 0.85 + (i % 3) * 0.12, 'palma', 0.2]),
  bultos: [], prismas: [[aro(0), 0.2, '#6f9a4c', -0.3], ...TODOS.flatMap((q): [Ring, number, string, number, string?][] => { const c = COLOR[q.s.lado]; return [[lleno(q, 0.2, 8), 4, '#b9b2a4', 0, c], [lleno(q, 8, 17), 7.6, '#b9b2a4', 0, c], [lleno(q, 19, 25), 12.4, '#c9bfa6', 8, c], [lleno(q, 25, 31), 15.4, '#c9bfa6', 9, c], ...(esTechada(q) ? [[lleno(q, 16, 36.4), 25, '#8f979a', 22.6, '#c9ced0'] as [Ring, number, string, number, string]] : [[lleno(q, 23, 31.3), 19.6, '#8f979a', 18.8, '#bcc1c2'] as [Ring, number, string, number, string]])]; })],
};
