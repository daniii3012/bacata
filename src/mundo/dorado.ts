// Aeropuerto El Dorado, con planta de «h» minúscula como la del real: un muelle largo que sigue de largo hacia la ciudad, el cuerpo del salón
// atravesado y otro muelle paralelo. Entre los dos queda una bahía de aviones, y en el rincón de afuera, los parqueaderos a donde llega la calle 26.
import { caja, estorbos, rueda, type Hito } from './hito.ts';
import type { Point, Ring } from './plano.ts';

/** Cuánto se corre el edificio del centro del lote, para que la avenida llegue al rincón. */
export const CORRE = -37, RETIRO = -60;
export const LOTE = { x0: -128, x1: 202, f0: 11.8, f1: 158 }, ALTO = 3.9, CALLE = -0.14, PISTA = -0.12, CABINA = 3.3;
export const SALON = { x: 84, f0: -6, f1: 44 }, SALAS = { x: 84, f0: -40, f1: -6 }, BALCON = 4, EQUIPAJE = { x: 60, f0: -38, f1: 0, raso: 3.5 };
/** Los dos muelles: eje, medio ancho y hasta dónde van. */
export const NORTE = { eje: 102, x0: 84, x1: 120, f0: -200, f1: 140 }, SUR = { eje: -102, x0: -120, x1: -84, f0: -180, f1: 20 }, MUELLES = [NORTE, SUR];
/** La cubierta ondulada, el techo curvo de las salas y la bóveda de los muelles. */
export const onda = (x: number, f: number) => 16.2 - 1.6 * Math.cos((2 * Math.PI * x) / 24) + 0.03 * f;
export const curva = (f: number) => 11 + 1.7 * Math.sin(((Math.PI / 2) * (f + 43)) / 38);
export const boveda = (v: number) => 11.21 + 1.9 * (1 - (v / 18) ** 2);
export const ENTRADAS = [-48, -24, 0, 24, 48], COLUMNAS: Point[] = [-72, -48, -24, 0, 24, 48, 72].flatMap((x): Point[] => [[x, 10], [x, 34]]);
export const ESCALERAS = [-12, 12], SUBE = { pie: 11.2, huella: 0.42, alza: 0.26, n: 15 };
/** Registro: tres aerolíneas a cada lado, ocho puestos cada una. */
export const AEROLINEAS = [{ id: 'condor', nombre: 'CÓNDOR', tono: '#c8372f' }, { id: 'muisca', nombre: 'MUISCA', tono: '#e0a52a' }, { id: 'paramo', nombre: 'PÁRAMO', tono: '#2f8a5f' }];
export const REGISTRO = { f: 17, x0: 32.6, paso: 1.9, n: 24 };
export const FILTROS = [-6, -2, 2, 6], FILTRO = -9;

/** Una puerta de embarque. Su marco tiene `u` a lo largo del ventanal y `v` hacia adentro; el puente y el avión salen hacia -v. */
export type Puerta = { n: number; giro: 0 | 90 | 270; x: number; f: number; linea: number; /** Hay avión. */ hay: boolean; /** Se puede subir. */ abierto?: boolean };
const puerta = (giro: 0 | 90 | 270, x: number, f: number, linea: number, hay = true, abierto = false): Omit<Puerta, 'n'> => ({ giro, x, f, linea, hay, abierto });
export const PUERTAS: Puerta[] = [
  puerta(0, 10, -40, 0, true, true), ...[-90, -130, -170].map((f, i) => puerta(90, 84, f, [1, 0, 2][i], i !== 1)), ...[-70, -110, -150].map((f, i) => puerta(270, -84, f, [2, 1, 0][i])),
  ...[130, 90, 50, 10, -30, -70, -110, -150].map((f, i) => puerta(270, 120, f, [0, 2, 1, 0, 2, 1, 0, 1][i], ![1, 4, 6].includes(i))), ...[-30, -70, -110, -150].map((f, i) => puerta(90, -120, f, [1, 2, 0, 1][i], i !== 2)),
].map((p, i) => ({ n: i + 1, ...p }));
const seno = (g: number) => (g === 90 ? 1 : g === 270 ? -1 : 0), coseno = (g: number) => (g ? 0 : 1);
/** Del marco de una puerta al del aeropuerto, y al revés. */
export const desde = (p: Pick<Puerta, 'giro' | 'x' | 'f'>, u: number, v: number): Point => [p.x + u * coseno(p.giro) + v * seno(p.giro), p.f - u * seno(p.giro) + v * coseno(p.giro)];
export const hacia = (p: Pick<Puerta, 'giro' | 'x' | 'f'>, x: number, f: number): Point => [(x - p.x) * coseno(p.giro) - (f - p.f) * seno(p.giro), (x - p.x) * seno(p.giro) + (f - p.f) * coseno(p.giro)];
/** Dentro del marco de su puerta: eje del puente, eje del avión, su nariz y dónde dobla el puente. */
export const PUENTE = -1.25, AVION = -9.15, NARIZ = -7.5, TRAMO = 12.7;
/** Sillas del avión, contadas desde la nariz. */
export const FILAS = Array.from({ length: 20 }, (_, i) => -8.7 - i * 0.8), ASIENTOS = [-1.44, -0.98, -0.54, 0.54, 0.98, 1.44];
export const ABIERTA = PUERTAS[0];

/** Ventanales de los muelles: giro, en qué x, desde y hasta qué f. */
export const VENTANALES: [giro: 90 | 270, x: number, f0: number, f1: number][] = [[270, 120, -200, 140], [90, 84, -200, -40], [90, 84, 44, 140], [270, -84, -180, -40], [90, -120, -180, 20]];
export const PILARES: Point[] = [...[-80, -60, -40, -20, 20, 40, 60, 80].map((x): Point => [x, -23]), ...MUELLES.flatMap((m) => Array.from({ length: (m.f1 - m.f0) / 20 - 1 }, (_, i): Point => [m.eje, m.f0 + 20 * (i + 1)]).filter(([, f]) => f < -41 || f > 1))];
export const BANDAS = [-36, 0, 36], BANDA = -20, APOYOS: Point[] = [-56, -26, -10, 10, 26, 56].flatMap((x): Point[] => [[x, -9], [x, -31]]), SALIDAS = [-18, 18];
/** Locales: qué venden, centro, fondo, altura y hacia dónde miran. En los muelles van espalda con espalda. */
export const TIENDAS: [cual: 'a' | 'b' | 'c', x: number, f: number, z: number, giro: number][] = [
  ...[20, 27, 34, 54, 61, 68].flatMap((x, i): [('a' | 'b' | 'c'), number, number, number, number][] => [[(['a', 'b', 'c'] as const)[i % 3], x, -6.25, ALTO, 180], [(['c', 'a', 'b'] as const)[i % 3], -x, -6.25, ALTO, 180]]),
  ['a', 65, 0.15, 0, 0], ['b', 72, 0.15, 0, 0], ['c', 79, 0.15, 0, 0], ['c', -65, 0.15, 0, 0], ['a', -72, 0.15, 0, 0], ['b', -79, 0.15, 0, 0],
  ...([[102, 110], [102, 30], [102, -110], [-102, -130]] as Point[]).flatMap(([x, f], i): [('a' | 'b' | 'c'), number, number, number, number][] => [[(['a', 'b', 'c', 'a'] as const)[i], x + 0.02, f, ALTO, 90], [(['b', 'c', 'a', 'c'] as const)[i], x - 0.02, f, ALTO, 270]]),
];
export const CAFES: [x: number, f: number, z: number, giro: number][] = [[44, -14.5, ALTO, 0], [-44, -14.5, ALTO, 0], [-60, 31, 0, 0], [60, 31, 0, 0], [102, 70, ALTO, 90], [102, -70, ALTO, 90], [-102, -90, ALTO, 90]];
/** Filas de sillas: centro, fondo, altura y giro. Miden 2,44 de ancho. */
export const SILLAS: [x: number, f: number, z: number, giro: number][] = [
  ...PUERTAS.flatMap((p) => [[5, 180], [8.3, 180], [9.2, 0]].flatMap(([v, g]) => [-24.6, -22, -19.4, -16.8].map((u): [number, number, number, number] => [...desde(p, u, v), ALTO, (p.giro + g) % 360]))),
  ...[-36, 36].flatMap((x) => [-1.3, 1.3].flatMap((u): [number, number, number, number][] => [[x + u, 38.6, 0, 0], [x + u, 37.7, 0, 180]])),
  // En la punta de cada muelle, mirando la pista.
  ...MUELLES.flatMap((m) => [-9, -6.4, 6.4, 9].map((v): [number, number, number, number] => [m.eje + v, m.f0 + 5, ALTO, 180])),
];
export const MATERAS: [x: number, f: number, z: number, giro: number][] = [...[-72, -28, 28, 72].map((x): [number, number, number, number] => [x, -18, ALTO, 0]), ...[-76, -58, -36, -14, 14, 36, 58, 76].map((x): [number, number, number, number] => [x, 51.6, 0, 0]), ...MUELLES.flatMap((m) => [-150, -50, 10, 90].filter((f) => f < m.f1 - 9).map((f): [number, number, number, number] => [m.eje, f, ALTO, 90]))];

/** Afuera: la vía que entra de la avenida, la isla, el parqueadero y sus separadores. */
export const VIA = { x0: 34, x1: 54 }, ISLA = { x0: -76, x1: 30, f0: 67, f1: 72 }, PARQUEO = { x0: -74, x1: 26, filas: [76.2, 92.8, 99.2, 115.8, 122.2, 138.8], fondo: 150 }, SEPARADORES = [96, 119], JARDIN = { x0: 56, x1: 75, f0: 60, f1: 156 }, LETRERO: Point = [65.5, 142];
export const FAROLAS: Point[] = [...[-70, -42, -14, 16].map((x): Point => [x, 69.5]), ...SEPARADORES.flatMap((f) => [-58, -24, 10].map((x): Point => [x, f])), ...[66, 94, 122].map((f): Point => [78, f])], ASTAS: Point[] = [[59, 134], [72, 134]], MASTILES: Point[] = [[0, -112], [0, -176], [178, 120], [178, 30], [-150, -184], [150, -184]];
export const TRACTORES: [x: number, f: number, giro: number][] = [[-20, -52, 90], [66, -62, 180], [-64, -94, 0], [128, 92, 0], [131, -106, 180], [-131, -96, 0], [34, -110, 90]];
export type Carro = { modelo: string; x: number; f: number; giro: number };
export const CARROS: Carro[] = [
  ...[-41, -35, -29, -8, -2, 4, 10, 26, 32].map((x): Carro => ({ modelo: 'zapatico', x, f: 55.4, giro: 270 })), { modelo: 'zonal', x: -66, f: 55.9, giro: 270 }, { modelo: 'zonal', x: 46, f: 55.9, giro: 270 },
  ...PARQUEO.filas.flatMap((f, j) => Array.from({ length: 31 }, (_, i): Carro | undefined => ((i * 7 + j * 5 + ((i * i) % 5)) % 13 < 7 && Math.floor(i / 2) % 7 !== j ? { modelo: ['compacto', 'sedan', 'campero', 'compacto', 'zapatico', 'sedan', 'ye', 'campero'][(i * 5 + j * 3) % 8], x: PARQUEO.x0 + 2 + i * 3.2, f, giro: j % 2 ? 0 : 180 } : undefined)).filter((c) => c !== undefined)),
];

/** Piso a ras de tierra. En la plataforma manda el terreno. */
export function piso(x: number, f: number): number | undefined {
  const L = LOTE; if (Math.abs(x) <= SALON.x + 0.2 && f >= SALAS.f0 - 0.2 && f <= 54) return 0; if (f < L.f0 || f > L.f1 || x < L.x0 || x > L.x1) return undefined;
  if (x > NORTE.x1 + 0.2) return CALLE; if (x > VIA.x1 || x < -SALON.x || f < 54) return 0; if (f < ISLA.f0) return CALLE;
  if (f < ISLA.f1) return x > ISLA.x0 && x < ISLA.x1 ? 0 : CALLE; if (x > PARQUEO.x0 && x < PARQUEO.x1 && SEPARADORES.some((s) => Math.abs(f - s) < 0.8)) return 0; return f > PARQUEO.fondo && x < VIA.x0 ? 0 : CALLE;
}
/** Lo que se pisa arriba: salas, muelles, balcón, escaleras, puentes y el avión abierto. */
export function altos(x: number, f: number): number[] {
  const out: number[] = [], a = Math.abs(x);
  if ((a <= SALAS.x && f >= SALAS.f0 && f <= BALCON) || MUELLES.some((m) => x >= m.x0 && x <= m.x1 && f >= m.f0 && f <= m.f1)) out.push(ALTO);
  for (const e of ESCALERAS) if (Math.abs(x - e) < 0.56 && f > BALCON && f < SUBE.pie) out.push(Math.min(ALTO, SUBE.alza * (Math.floor((SUBE.pie - f) / SUBE.huella) + 1)));
  for (const p of PUERTAS) {
    const [u, v] = hacia(p, x, f), d = -v; if (d < 0 || d > 34 || Math.abs(u) > 12) continue; const b = u - PUENTE;
    if (Math.abs(b) < 1.28 && d < 15.2) out.push(ALTO + (CABINA - ALTO) * Math.min(1, d / TRAMO)); else if (b > -6.1 && b < 1.28 && d > TRAMO && d < 15.2) out.push(CABINA);
    if (p.abierto && Math.abs(u - AVION) < 1.99 && v < NARIZ - 4.5 && v > NARIZ - 25.4) out.push(CABINA);
  }
  return out;
}
/** Cintas de la fila de registro, dos metros cada una. */
export const CINTAS: Point[] = [1, -1].flatMap((s) => [0, 1, 2].flatMap((l) => [21, 22.8, 24.6].flatMap((f, j) => [0, 1, 2, 3, 4].map((i): Point => [s * (36.4 + l * 15.2 + i * 2.1 + (j % 2) * 1.6), f]))));
/** Reja del borde de la plataforma, con la portería por donde se entra a pie. */
export const REJAS: [Point, Point][] = [[[120.2, 156.5], [128, 156.5]], [[134, 156.5], [201, 156.5]], [[201, 156.5], [201, 12]], [[-127.4, 156.5], [-127.4, 12]]];

function topes() {
  const { out, pon, redondo, anillo } = estorbos(), S = SALON, A = SALAS, par = (fn: (s: 1 | -1) => void) => { fn(1); fn(-1); }, z = ALTO - 0.3;
  /** Estorbo en el marco de una puerta. */
  const junto = (p: Puerta, u0: number, u1: number, v0: number, v1: number, top: number, base?: number) => { const [a, b] = [desde(p, u0, v0), desde(p, u1, v1)]; pon(a[0], b[0], a[1], b[1], top, base); }, bola = (p: Puerta, u: number, v: number, r: number, top: number, base?: number) => redondo(...desde(p, u, v), r, top, base);
  // Salón: fachada con sus puertas y costados.
  { let x = -S.x; for (const e of [...ENTRADAS, S.x + 3]) { pon(x, e - 3, S.f1 - 0.2, S.f1 + 0.2, 16); x = e + 3; } } for (const e of ENTRADAS) par((s) => pon(e + s * 1.6, e + s * 3, S.f1 - 0.2, S.f1 + 0.5, 3.2)); par((s) => pon(s * S.x - 0.2, s * S.x + 0.2, S.f0, S.f1, 16));
  // Abajo: los muelles son macizos; entre ellos, el equipaje y su muro hacia el salón.
  for (const m of MUELLES) pon(m.x0, m.x1, m.f0, m.f1, 3.6); par((s) => pon(s * EQUIPAJE.x, s * A.x, A.f0, 0.15, 3.6)); pon(-EQUIPAJE.x, EQUIPAJE.x, A.f0 - 0.2, EQUIPAJE.f0, 3.3);
  { let x = -EQUIPAJE.x; for (const e of [...SALIDAS, EQUIPAJE.x + 2.5]) { pon(x, e - 2.5, -0.15, 0.15, 3.6); x = e + 2.5; } }
  for (const [x, f] of APOYOS) redondo(x, f, 0.42, 3.5); for (const x of BANDAS) anillo([...Array.from({ length: 9 }, (_, i): Point => [x + 5 + 2.5 * Math.sin((Math.PI * i) / 8), BANDA + 2.5 * Math.cos((Math.PI * i) / 8)]), ...Array.from({ length: 9 }, (_, i): Point => [x - 5 - 2.5 * Math.sin((Math.PI * i) / 8), BANDA - 2.5 * Math.cos((Math.PI * i) / 8)])], 1.3); for (const [x, f] of COLUMNAS) redondo(x, f, 0.76, 5.5);
  // Balcón y escaleras.
  { let x = -S.x; for (const e of [...ESCALERAS, S.x + 0.56]) { pon(x, e - 0.56, BALCON - 0.14, BALCON, ALTO + 1.05, z); x = e + 0.56; } }
  for (const e of ESCALERAS) { par((s) => { for (let i = 0; i < 5; i++) { const f1 = 12.1 - i * 1.65, f0 = Math.max(BALCON, f1 - 1.65); pon(e + s * 0.57, e + s * 0.73, f0, f1, Math.min(ALTO, Math.max(0, (SUBE.pie - f0) * 0.62)) + 1.1); } }); pon(e - 0.56, e + 0.56, BALCON, BALCON + 0.12, ALTO - 0.5); }
  // Registro: mesones, tabique de atrás y las cintas.
  par((s) => { const x0 = s * (REGISTRO.x0 - 0.95), x1 = s * (REGISTRO.x0 + REGISTRO.paso * (REGISTRO.n - 1) + 0.95); pon(x0, x1, 15.1, 17.75, 1.2); pon(x0, x1, 14.5, 14.8, 3.4); }); for (const [x, f] of CINTAS) pon(x - 1.1, x + 1.1, f - 0.06, f + 0.06, 1.06);
  // Seguridad.
  for (const [x0, x1] of [[-A.x, -6.9], [8.9, A.x]]) pon(x0, x1, A.f1 - 0.15, A.f1 + 0.15, 12, z);
  for (const c of FILTROS) { par((s) => pon(c + s * 0.65, c + s * 0.79, FILTRO - 0.3, FILTRO + 0.3, ALTO + 2.3, z)); pon(c + 1.29, c + 2.77, FILTRO - 2.3, FILTRO + 2.3, ALTO + 1.4, z); pon(c + 2.77, c + 3.3, FILTRO - 0.1, FILTRO + 0.1, ALTO + 1.1, z); } pon(-7.1, -6.7, A.f1, FILTRO - 0.4, ALTO + 1.1, z);
  // Ventanales, con el hueco de cada puente, y las puntas de los muelles.
  { const b = desde(ABIERTA, PUENTE, 0)[0]; pon(-A.x, b - 1.25, A.f0 - 0.15, A.f0 + 0.15, 11, z); pon(b + 1.25, A.x, A.f0 - 0.15, A.f0 + 0.15, 11, z); }
  for (const [g, x, f0, f1] of VENTANALES) { let a = f0; for (const c of [...PUERTAS.filter((p) => p.giro === g && p.x === x).map((p) => desde(p, PUENTE, 0)[1]).filter((c) => c > f0 && c < f1).sort((p, q) => p - q), f1 + 1.25]) { pon(x - 0.15, x + 0.15, a, c - 1.25, 11, z); a = c + 1.25; } }
  for (const m of MUELLES) for (const f of [m.f0, m.f1]) pon(m.x0, m.x1, f - 0.15, f + 0.15, 11);
  for (const [x, f] of PILARES) redondo(x, f, 0.46, 11, z); for (const p of PUERTAS) { junto(p, -5.6, -3.8, 2.4, 3.2, ALTO + 1.15, z); bola(p, -3.4, 3.1, 0.14, ALTO + 1.1, z); }
  for (const [x, f, h, g] of SILLAS) { const [w, d] = g % 180 ? [0.34, 1.24] : [1.24, 0.34]; pon(x - w, x + w, f - d, f + d, h + 0.95, h - 0.3); } for (const [x, f, h, g] of CAFES) { const [w, d] = g ? [1.45, 2.75] : [2.75, 1.45]; pon(x - w, x + w, f - d, f + d, h + 1.15, h - 0.3); }
  for (const [, x, f, h, g] of TIENDAS) { const s = Math.sin((g * Math.PI) / 180), c = Math.cos((g * Math.PI) / 180), q = (u0: number, u1: number, v0: number, v1: number, top: number) => pon(x + u0 * c + v0 * s, x + u1 * c + v1 * s, f - u0 * s + v0 * c, f - u1 * s + v1 * c, h + top, h - 0.3); q(-3, 3, 0, 0.55, 3.4); q(1.15, 2.65, 0.7, 1.3, 1.05); par((e) => q(e * 2.88, e * 3, 0, 1.35, 3.4)); }
  for (const [x, f, h, g] of MATERAS) { const [w, d] = g ? [0.45, 1.3] : [1.3, 0.45]; pon(x - w, x + w, f - d, f + d, h + 1.3, h - 0.3); }
  // Puentes y aviones.
  for (const p of PUERTAS) {
    const b = PUENTE, e = -TRAMO, h = CABINA - 0.3, x = AVION, n = NARIZ;
    par((s) => junto(p, b + s * 1.2, b + s * 1.34, s < 0 ? e : e - 2.5, 0, 6.6, h)); junto(p, b - 5.3, b + 1.3, e - 2.57, e - 2.43, 6, h); junto(p, b - 5.3, b - 1.25, e - 0.07, e + 0.07, 6, h); bola(p, b, 0, 0.9, 0.9); par((s) => junto(p, b + s * 0.7, b + s * 1.4, -11.1, -10.1, 2.8)); if (!p.hay) { junto(p, b - 5.5, b - 5.2, e - 2.5, e, 6, h); continue; }
    if (p.abierto) { par((s) => { if (s > 0) { junto(p, x + 1.7, x + 2, n - 5.95, n - 2, 6, 2); junto(p, x + 1.7, x + 2, n - 36, n - 6.98, 6, 2); } else junto(p, x - 2, x - 1.7, n - 36, n - 2, 6, 2); junto(p, x + s * 0.34, x + s * 1.8, n + FILAS[19] - 0.4, n + FILAS[0] + 0.1, CABINA + 1.1, h); }); junto(p, x - 1.9, x + 1.9, n - 4.7, n - 0.3, 6, 2); junto(p, x - 1.9, x + 1.9, n - 36, n - 25.25, 6, 2); junto(p, x - 1.75, x - 0.45, n - 7.3, n - 7.2, 6, h); junto(p, x - 1.7, x - 0.5, n - 5.6, n - 4.8, 4.4, h); } else junto(p, x - 1.9, x + 1.9, n - 36, n - 0.3, 6, 2);
    par((s) => { junto(p, x + s * 4.7, x + s * 6.8, n - 15.2, n - 11.4, 3, 0.4); bola(p, x + s * 3.8, n - 17.9, 0.62, 2.8); }); bola(p, x, n - 5.1, 0.42, 2.3);
  }
  for (const [x, f] of FAROLAS) redondo(x, f, 0.2, 8); for (const [x, f] of ASTAS) redondo(x, f, 0.3, 11); for (const [x, f] of MASTILES) redondo(x, f, 0.5, 20); pon(LETRERO[0] - 8.7, LETRERO[0] + 8.7, LETRERO[1] - 0.85, LETRERO[1] + 0.85, 2.8);
  for (const [a, b] of REJAS) pon(a[0] - 0.12, b[0] + 0.12, Math.min(a[1], b[1]) - 0.12, Math.max(a[1], b[1]) + 0.12, 2.2);
  for (const [x, f, g] of TRACTORES) { if (g === 90) pon(x - 8, x + 1.3, f - 0.8, f + 0.8, 2); else { const s = g ? 1 : -1; pon(x - 0.8, x + 0.8, f - s * 1.3, f + s * 8, 2); } }
  return out;
}

/** Canteros con pasto: el jardín de la entrada y el del costado sur. */
export const CAMPO: [number, number, number, number][] = [[JARDIN.x0, JARDIN.x1, JARDIN.f0, JARDIN.f1], [-119, -87, 57, 152], [-119, -87, 23, 43]];
const avionEnCarta = (p: Puerta): Hito['bultos'] => { const q = (u0: number, u1: number, v0: number, v1: number): [number, number, number, number] => { const a = desde(p, AVION + u0, NARIZ + v0), b = desde(p, AVION + u1, NARIZ + v1); return [Math.min(a[0], b[0]), Math.max(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[1], b[1])]; }; return [[...q(-2, 2, -36, 0), 4, '#f3f4f2', 2], [...q(-17, 17, -22, -16), 0.5, '#ccd1d4', 2.8], [...q(-0.3, 0.3, -37, -31), 5.6, AEROLINEAS[p.linea].tono, 6]]; };
export const DORADO: Hito = {
  id: 'el-dorado', mira: 'oriente', corre: CORRE, frente: RETIRO, centro: [20, -40], radio: 268, anden: 'calado', llegada: [[32, 84], [6, 40]], cota: (crudo) => crudo(0, 0) + 0.17,
  pisos: [{ en: (x, f) => piso(x, f) }], altos, topes, huecos: [caja(LOTE.x0, LOTE.x1, LOTE.f0, LOTE.f1)], andable: [caja(-SALON.x, SALON.x, SALAS.f0, 54), caja(LOTE.x0, -SALON.x, 44, 56), caja(75, 84, 54, LOTE.f1)],
  rondas: [[[-82, 27], [-30, 27.4], [-27, 30], [27, 30], [30, 27.4], [82, 27], [82, 41], [-82, 41]], [[-124, 47.4], [82, 47.4], [82, 49.6], [-124, 49.6]], [[-27, 13], [-27, 27], [-6, 27], [-6, 13]], [[6, 13], [6, 27], [27, 27], [27, 13]], [[-52, -4.4], [52, -4.4], [52, -14.6], [-52, -14.6]], [[80, 52], [82.6, 52], [82.6, 154], [80, 154]]],
  cesped: CAMPO.map(([x0, x1, f0, f1]): Ring => caja(x0, x1, f0, f1)), siembra: [
    ...[[-94, 64, 1.2], [-110, 74, 1.4], [-98, 88, 1.1], [-112, 101, 1.3], [-94, 112, 1.2], [-108, 126, 1.4], [-95, 140, 1.1], [-113, 146, 1.2], [-96, 30, 1], [-110, 37, 1.1]].map(([x, f, t], i): [number, number, number, 'urapan' | 'acacia', number] => [x, f, t, i % 3 === 1 ? 'acacia' : 'urapan', 0.17]),
    ...[[59, 66], [72, 74], [60, 84], [71, 95], [59.5, 106], [72, 117], [59, 126], [-60, 69.6], [-28, 69.6], [2, 69.6], [26, 69.6]].map(([x, f]): [number, number, number, 'palma', number] => [x, f, 1.05, 'palma', 0.17]),
    ...SEPARADORES.flatMap((s) => [-70, -46, -36, -12, -2, 22].map((x): [number, number, number, 'acacia', number] => [x, s, 0.62, 'acacia', 0.17])), ...[-66, -40, -14, 12].map((x): [number, number, number, 'urapan', number] => [x, 154, 0.9, 'urapan', 0.17]),
  ],
  bultos: [[-SALON.x, SALON.x, SALON.f0, 54, 16, '#e9ecea', 0, '#f1f3f1'], [-SALAS.x, SALAS.x, SALAS.f0, SALAS.f1, 12, '#9fb0b6', 0, '#e4e7e6'], ...MUELLES.map((m): Hito['bultos'][number] => [m.x0, m.x1, m.f0, m.f1, 12, '#9fb0b6', 0, '#e4e7e6']), ...PUERTAS.filter((p) => p.hay).flatMap(avionEnCarta)],
};

/** La torre de control, aparte, al norte del terminal. */
export const TORRE: Hito = {
  id: 'torre-control', mira: 'oriente', corre: 0, frente: 0, centro: [0, 0], radio: 16, anden: true, cota: (crudo) => crudo(0, 0) + 0.16, pisos: [], topes: () => { const { out, pon } = estorbos(); pon(-7.6, 7.6, -7.6, 7.6, 4.1); pon(-3.2, 3.2, -3.2, 3.2, 62); return out; }, huecos: [], andable: [], rondas: [],
  bultos: [[-7.5, 7.5, -7.5, 7.5, 4, '#dcd8cf']], prismas: [[rueda(0, 0, 3, 12), 50, '#dcd8cf', 4], [rueda(0, 0, 5.9, 16), 55, '#e6e2d8', 50], [rueda(0, 0, 4.8, 12), 58.3, '#4f6470', 55], [rueda(0, 0, 5.8, 16), 59.5, '#f3f4f2', 58.3]],
};
