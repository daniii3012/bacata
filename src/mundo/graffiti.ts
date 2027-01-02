// Distrito Graffiti: una manzana de bodegas partida por un pasaje, con patio, silos y un taller abierto. Aquí está la planta: qué se pisa, qué estorba y dónde va cada mural.
import { caja, estorbos, rueda, type Hito } from './hito.ts';
import type { Point } from './plano.ts';

export const LOTE = { x: 52, f: 34, frente: 31.9 }, CALZADA = 3.6, CUNETA = -0.12, PASAJE = 6.5;
export type Techo = 'diente' | 'plana' | 'aguas';
export type Bodega = { id: string; x0: number; x1: number; f0: number; f1: number; alto: number; techo: Techo };
export const BODEGAS: Bodega[] = [
  { id: 'telares', x0: -49.4, x1: -PASAJE, f0: -31.4, f1: -9.5, alto: 11.4, techo: 'diente' }, { id: 'torre', x0: -49.4, x1: -29, f0: -9.5, f1: 11.5, alto: 16.4, techo: 'plana' }, { id: 'taller', x0: -49.4, x1: -PASAJE, f0: 11.5, f1: 31.4, alto: 8.8, techo: 'diente' },
  { id: 'imprenta', x0: PASAJE, x1: 49.4, f0: 5, f1: 31.4, alto: 13.4, techo: 'plana' }, { id: 'molino', x0: 24, x1: 49.4, f0: -13, f1: 5, alto: 10.4, techo: 'aguas' }, { id: 'pinturas', x0: PASAJE, x1: 49.4, f0: -31.4, f1: -13, alto: 12, techo: 'aguas' },
];
export const bodega = (id: string) => BODEGAS.find((b) => b.id === id)!;
/** El taller donde se guardan las latas: un salón que da al pasaje por una persiana levantada y al patio por una puerta. */
export const TALLER = { x0: -26, x1: -PASAJE - 0.3, f0: 11.8, f1: 31.1, porton: { f: 20.5, medio: 2.3, alto: 4.5 }, puerta: { x: -12, medio: 0.6, alto: 2.3 } };
export const SILOS: [x: number, f: number, mural: string][] = [[11.6, -8.2, 'lata'], [11.6, 0.5, 'mazorca'], [17.6, -3.9, 'poporo']], SILO = { r: 3.1, alto: 18 };

/** Cada mural: nombre, centro de su muro, a qué altura arranca, ancho, alto y hacia dónde mira. */
export type Mural = [nombre: string, x: number, f: number, z: number, ancho: number, alto: number, giro: number];
const E = PASAJE, O = -PASAJE;
export const MURALES: Mural[] = [
  ['bachue', -29, 1, 0.5, 20.4, 14.9, 90], ['ballena', -17.8, -9.5, 4.3, 16.6, 6.5, 0], ['campesino', O, -14.1, 0.35, 7.8, 10.5, 90], ['astronauta', O, -25.1, 0.35, 10.9, 10.4, 90],
  ['jaguar', E, 24.4, 0.35, 11.6, 12.6, 270], ['letras', E, 12, 6.3, 11.8, 5.75, 270], ['orquidea', E, -25.2, 0.35, 11, 10.5, 270], ['distrito', 28, 31.4, 4.95, 38, 8.16, 0], ['condor', -28, 31.4, 0.35, 24.2, 8.1, 0],
  ['audifonos', -49.4, 1, 0.6, 15.6, 14.9, 270], ['geometria', -49.4, -20.4, 4.9, 12.6, 6.1, 270], ['buseta', 49.4, 18.6, 0.5, 13, 12.4, 90], ['geometria', -14, -31.4, 4.9, 12.6, 6.1, 180], ['ballena', 30, -31.4, 4.95, 17.6, 6.9, 180],
];
/** Persianas pintadas: dibujo, centro, hacia dónde miran. Miden 4,4 por 4,4. */
export const PUERTAS: [dibujo: number, x: number, f: number, giro: number][] = [
  [0, E, 15, 270], [1, E, 9, 270], [2, E, -16.3, 270], [3, O, 27.7, 90], [5, O, 14.4, 90],
  [4, 12, 31.4, 0], [1, 20, 31.4, 0], [5, 40, 31.4, 0], [2, -49.4, 17, 270], [0, -49.4, 26, 270], [3, -49.4, -15.4, 270], [4, -49.4, -25.4, 270], [5, 49.4, -4, 90], [3, 49.4, -19, 90], [0, 49.4, -26, 90],
  [1, -36, -31.4, 180], [2, -28, -31.4, 180], [4, -11, -31.4, 180], [5, -17, -31.4, 180], [0, 13, -31.4, 180], [3, 26, -31.4, 180], [2, 34, -31.4, 180],
];
/** Bombas y firmas sueltas: nombre, centro, altura del centro, ancho y rumbo. */
export const SUELTAS: [nombre: string, x: number, f: number, z: number, ancho: number, giro: number][] = [
  ['bomba-0', O, 14.4, 6, 4.2, 90], ['bomba-3', O, 28, 6, 4, 90], ['bomba-1', E, -16.3, 6.6, 4.6, 270], ['bomba-4', E, 18, 1.6, 0.1, 270], ['bomba-2', 24, -9, 2.1, 4.4, 270], ['bomba-5', 24, 0.6, 2.2, 4.6, 270], ['bomba-4', 24, -4.2, 5.4, 5.6, 270], ['bomba-1', 30, 31.4, 1.7, 4.4, 0], ['bomba-3', -44.6, 31.4, 2, 4.4, 0], ['bomba-0', -11, 31.4, 2.2, 4, 0],
  ['bomba-5', -49.4, 21.5, 6.1, 5, 270], ['bomba-2', -49.4, -20.4, 1.9, 4.2, 270], ['bomba-4', 49.4, 8, 2.2, 5, 90], ['bomba-0', 49.4, -9.5, 2, 4, 90], ['bomba-3', 49.4, -22.6, 6.4, 5.4, 90], ['bomba-1', -43.4, -31.4, 2, 4.6, 180], ['bomba-5', -32, -31.4, 7.4, 6, 180], ['bomba-2', 19.4, -31.4, 2, 4.6, 180], ['bomba-4', 42, -31.4, 2.2, 5, 180],
  ['firma-0', O, 17.45, 1.6, 1.3, 90], ['firma-3', O, 24.4, 1.8, 1.9, 90], ['firma-5', E, 5.84, 2, 1.5, 270], ['firma-9', E, 12, 3.4, 1.2, 270], ['firma-7', 24, -11.8, 3.8, 1.9, 270], ['firma-12', 24, 3.6, 4.6, 2.1, 270], ['firma-4', 24, -5, 1.5, 2, 270], ['firma-8', -8.6, 11.5, 3.1, 1.9, 180], ['firma-11', -22, 11.5, 3.6, 2.2, 180],
  ['firma-1', 8.4, 31.4, 1.9, 2, 0], ['firma-6', 24.4, 31.4, 2.9, 2.2, 0], ['firma-10', 35.8, 31.4, 1.5, 1.9, 0], ['firma-13', 45.6, 31.4, 2, 2.2, 0], ['firma-14', -40.9, 31.4, 1.5, 1.2, 0], ['firma-15', -49.4, 29.6, 2, 1.9, 270], ['firma-3', -49.4, 12.9, 2.1, 1.9, 270], ['firma-8', -49.4, -29.6, 2.3, 1.8, 270], ['firma-5', 49.4, 28.6, 2, 2.4, 90], ['firma-9', 49.4, -15.4, 2, 1.8, 90], ['firma-0', -23, -31.4, 2.3, 2.2, 180], ['firma-6', -7.9, -31.4, 2, 1.4, 180], ['firma-12', 8.6, -31.4, 2, 1.8, 180], ['firma-2', 30, -31.4, 2.1, 2, 180],
];
/** El muro libre del patio: lo que se pinta ahí se queda. */
export const LIBRE = { x0: -28.2, x1: -7.4, f: -9.5, z0: 0.3, z1: 3.7, paso: 2.1, corre: 3.4 };

/** Trastos: pieza, lugar, altura y giro en grados; y lo que mide para quien choca con ellos (medio ancho, medio fondo, alto). */
export type Trasto = [pieza: string, x: number, f: number, z: number, giro: number, mide?: [number, number, number]];
export const TRASTOS: Trasto[] = [
  ['contenedor', -18, 9.6, 0, 180, [3.05, 1.25, 2.6]], ['contenedor_b', -17, 9.6, 2.62, 184], ['elevador', 4.9, -21.6, 0, 90, [1.25, 0.7, 2]], ['andamio', 23.1, -4.2, 0, 90, [2.7, 0.75, 4.2]], ['mesa', -21.4, 4.4, 0, 20, [0.95, 0.95, 0.75]], ['mesa', -16, 3.6, 0, -14, [0.95, 0.95, 0.75]], ['mesa', -11.6, 5.6, 0, 34, [0.95, 0.95, 0.75]], ['banca', -26.6, -2, 0, 90, [0.95, 0.3, 0.5]], ['banca', -26.6, 4, 0, 90, [0.95, 0.3, 0.5]], ['banca', -5.4, 8, 0, 90, [0.95, 0.3, 0.5]], ['banca', 5.5, 20, 0, 270, [0.95, 0.3, 0.5]], ['banca', -5.5, -19.6, 0, 90, [0.95, 0.3, 0.5]],
  ['latas', -9.2, -8.5, 0, 12, [0.5, 0.35, 0.4]], ['latas', -25.5, -8.6, 0, -24, [0.5, 0.35, 0.4]], ['latas', 3.9, -19.4, 0, 60, [0.5, 0.35, 0.4]], ['baldes', -16.4, -8.8, 0, 30, [0.5, 0.35, 0.4]], ['baldes', 22.9, -8.5, 0, 80, [0.5, 0.35, 0.4]], ['baldes', 5.4, -25.4, 0, 0, [0.5, 0.35, 0.4]], ['parlante', -7.6, 2.6, 0, 250, [0.4, 0.35, 1.25]],
  ...([[-7.4, 10.4], [-27.8, 10.4], [-6.9, -8.8], [5.95, 24], [-6.05, 17.2], [22.9, -12.3], [5.9, -14.2]] as Point[]).map(([x, f]): Trasto => ['caneca', x, f, 0, x * 57, [0.27, 0.27, 1.1]]), ...([[-27.6, -8.2, 6], [22.6, 3.9, 3], [5.6, -29.2, 92]] as [number, number, number][]).map(([x, f, g]): Trasto => ['estibas', x, f, 0, g, [0.6, 0.5, 0.75]]),
  // El taller.
  ['estante', -25.5, 15.2, 0.02, 90, [1.25, 0.28, 2.2]], ['estante', -25.5, 18, 0.02, 90, [1.25, 0.28, 2.2]], ['estante', -25.5, 20.8, 0.02, 90, [1.25, 0.28, 2.2]], ['mesa_taller', -18.5, 16.4, 0.02, 0, [1.5, 0.62, 0.9]], ['mesa_taller', -18.5, 20.6, 0.02, 0, [1.5, 0.62, 0.9]], ['caballete', -12.4, 28.6, 0.02, 190, [0.5, 0.4, 1.8]], ['caballete', -15.6, 29, 0.02, 172, [0.5, 0.4, 1.8]], ['caballete', -9.4, 28.4, 0.02, 206, [0.5, 0.4, 1.8]], ['sofa', -23.6, 28.4, 0.02, 142, [1.05, 0.5, 0.7]], ['latas', -20.9, 29.8, 0.02, 15, [0.5, 0.35, 0.4]], ['latas', -15.6, 14, 0.02, 80, [0.5, 0.35, 0.4]], ['baldes', -10, 13.1, 0.02, 200, [0.5, 0.35, 0.4]], ['parlante', -25.3, 23.6, 0.02, 90, [0.35, 0.4, 1.25]], ['bicis', -8.3, 25.6, 0.02, 90, [0.9, 0.6, 1]],
];
/** Postes de la luz del pasaje. */
export const POSTES: Point[] = [[-4.25, 30], [4.25, 1.8], [-4.25, -10.6], [4.25, -29.4]], LAMPARAS: [x: number, f: number, z: number, giro: number][] = [[O, 20.5, 5.6, 90], [O, -19, 11.1, 90], [O, 9.9, 6.4, 90], [E, 18.2, 12.9, 270], [E, 30.6, 12.9, 270], [E, 6, 5.8, 270], [E, -19.4, 11.3, 270], [E, -30.8, 11.3, 270], [-29, 8, 15.9, 90], [-29, -6, 15.9, 90], [-26.6, -9.5, 11, 0], [-9, -9.5, 11, 0], [14, 31.4, 13, 0], [28, 31.4, 13, 0], [42, 31.4, 13, 0], [-36, 31.4, 8.5, 0], [-20, 31.4, 8.5, 0], [-49.4, 6, 15.9, 270], [-49.4, -4, 15.9, 270], [49.4, 23, 13, 90], [49.4, 14, 13, 90], [-14, -31.4, 11.1, 180], [30, -31.4, 11.6, 180]];

const dentro = (x: number, f: number) => x > TALLER.x0 && x < TALLER.x1 + 0.3 && f > TALLER.f0 - 0.3 && f < TALLER.f1;
export function piso(x: number, f: number): number | undefined {
  if (Math.abs(x) > LOTE.x || f < -LOTE.f || f > LOTE.frente) return undefined; if (dentro(x, f)) return 0.02; return Math.abs(x) < CALZADA ? CUNETA : 0;
}
function topes() {
  const { out, pon, redondo, anillo } = estorbos(), T = TALLER;
  for (const b of BODEGAS) pon(b.x0, b.id === 'taller' ? T.x0 : b.x1, b.f0, b.f1, b.alto);
  const h = bodega('taller').alto; pon(T.x0, O, T.f1, 31.4, h); for (const [a, b] of [[11.5, T.porton.f - T.porton.medio], [T.porton.f + T.porton.medio, 31.4]]) pon(T.x1, O, a, b, h); for (const [a, b] of [[T.x0, T.puerta.x - T.puerta.medio], [T.puerta.x + T.puerta.medio, O]]) pon(a, b, 11.5, T.f0, h); for (const f of [16.6, 26]) pon(-16.2, -15.8, f - 0.2, f + 0.2, h);
  for (const [x, f] of SILOS) anillo(rueda(x, f, SILO.r + 0.2, 16), SILO.alto);
  for (const [, x, f, z, g, m] of TRASTOS) if (m) { const a = (g * Math.PI) / 180, s = Math.sin(a), c = Math.cos(a); anillo(([[-m[0], -m[1]], [m[0], -m[1]], [m[0], m[1]], [-m[0], m[1]]] as Point[]).map(([u, v]): Point => [x + u * c + v * s, f - u * s + v * c]), z + m[2], z > 1 ? z : undefined); }
  for (const [x, f] of POSTES) redondo(x, f, 0.16, 9); return out;
}
const COLOR: Record<string, string> = { telares: '#a9583f', torre: '#d6c4a4', taller: '#a7a39b', imprenta: '#2f8f98', molino: '#4f7fa3', pinturas: '#b8674a' };
export const GRAFFITI: Hito = {
  id: 'distrito-graffiti', mira: 'sur', corre: 0, frente: 0, centro: [0, 0], radio: 54, anden: 'calado', llegada: [[0.6, 31.6], [-1, 0]],
  cota: (crudo) => crudo(0, 0), pisos: [{ en: (x, f) => piso(x, f) }], topes, huecos: [caja(-51.9, 51.9, -33.9, 31.8)], andable: [caja(-LOTE.x, LOTE.x, -LOTE.f, LOTE.f)],
  rondas: [[[-5, 30.4], [-5, 2], [-5, -31], [2.8, -31], [2.8, -17], [5.2, -13], [5.3, 3.4], [4.5, 6], [4.5, 30.4]], [[-9, 7.4], [-9, -6], [-24.6, -6], [-24.6, 7.2], [-14, 7.4]], [[7, -12.2], [15.5, -12.2], [20.6, -8.4], [21.5, -4], [20.4, 0.6], [15.4, 4.3], [7, 4.3], [6.9, -4]], [[-50.7, 32.6], [-50.7, -32.7], [50.7, -32.7], [50.7, 32.6]]],
  bultos: BODEGAS.map((b) => [b.x0, b.x1, b.f0, b.f1, b.alto, COLOR[b.id], undefined, b.techo === 'plana' ? '#8f8a82' : '#b9b2a4']), prismas: SILOS.map(([x, f, m]) => [rueda(x, f, SILO.r, 16), SILO.alto, { lata: '#e85a78', mazorca: '#f2b93a', poporo: '#d9a23a' }[m]!, 0]),
};
