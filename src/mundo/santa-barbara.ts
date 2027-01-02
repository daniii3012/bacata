// La iglesia de Santa Bárbara: la torre sobre el atrio, la nave que se camina hasta el retablo y las dos casas que la acompañan. Medidas de piezas/hitos/barbara.py.
import type { Species } from '../arte/arboles.ts';
import { caja, estorbos, type Hito } from './hito.ts';
import type { Point, Ring } from './plano.ts';

/** `f` corre hacia la plaza y nace en el frente; el piso de la nave es la cota cero. */
export const PIES = -7, TRAMO = 3.9, TRAMOS = [0, 1, 2, 3, 4, 5, 6].map((i) => PIES - TRAMO * (i + 0.5)), CABECERA = PIES - TRAMO * 7, FONDO = CABECERA - 5;
export const NAVE = { dentro: 6.6, fuera: 7.5, coro: -6.5 }, TORRE = { f: 0.5, medio: 2.7, atras: -4.9, puerta: 1.15 };
/** Umbral de losa a todo lo ancho y sus cuatro gradas hasta el atrio. */
export const UMBRAL = { x: 7.9, f: 1.5, n: 4, alza: 0.15, huella: 0.36 }, PRESBITERIO = { z: 0.45, gradas: [0.72, 0.36, 0] };
export const BANCAS = { x: 3.35, medio: 1.75, f: -9.6, paso: 1.18, n: 17 }, ALTAR: Point = [0, CABECERA - 2.1], RETABLO = FONDO + 0.04;
/** Las casas: dónde queda la puerta de cada una. */
export const CASAS = { ancho: 12.4, hondo: 10, puertas: [-12.25, 9] };

const B = UMBRAL.n * UMBRAL.alza;
function piso(x: number, f: number) {
  const w = Math.abs(x), U = UMBRAL, P = PRESBITERIO;
  if (f > U.f) { const i = Math.ceil((f - U.f) / U.huella - 1e-6); return w < U.x && i < U.n ? -i * U.alza : undefined; }
  if (f > -0.9) return w < U.x ? 0 : undefined; if (w > NAVE.fuera || f < FONDO - 0.9) return undefined;
  for (let i = 2; i >= 0; i--) if (f < CABECERA + P.gradas[i]) return 0.15 * (i + 1); return 0;
}

function topes() {
  const { out, pon, redondo } = estorbos(), N = NAVE, T = TORRE, P = PRESBITERIO.z;
  for (const s of [-1, 1]) {
    // Frente: machones de la torre, muro con su puerta cerrada, costados y fondo.
    pon(s * T.puerta, s * T.medio, -0.36, T.f + 0.4, 20); pon(s * T.medio, s * N.fuera, -0.95, 0.12, 7); pon(s * 2.1, s * T.medio, T.atras, -0.35, 20); pon(s * 1.55, s * T.medio, T.atras, T.atras + 0.5, 20);
    pon(s * 1.02, s * 1.3, -1.5, -0.34, 2.8); pon(s * N.dentro, s * (N.fuera + 0.1), FONDO - 0.9, -0.9, 6.6);
    // Muro del coro, con sus tres arcos.
    pon(s * 1.65, s * 3.6, PIES, N.coro, 9); pon(s * 5.5, s * N.dentro, PIES, N.coro, 9);
    for (let i = 0; i < BANCAS.n; i++) { const b = BANCAS.f - i * BANCAS.paso; pon(s * (BANCAS.x - BANCAS.medio), s * (BANCAS.x + BANCAS.medio), b - 0.24, b + 0.5, 0.95); }
    // Las casas son cuerpos cerrados.
    pon(s * N.fuera, s * (N.fuera + CASAS.ancho), -CASAS.hondo, 0.06, 7);
    // Canto del umbral: por el lado no se sube.
    pon(s * (UMBRAL.x - 0.1), s * (UMBRAL.x + 0.2), 0.05, UMBRAL.f, -0.02); for (let i = 1; i < UMBRAL.n; i++) pon(s * (UMBRAL.x - 0.1), s * (UMBRAL.x + 0.2), UMBRAL.f + UMBRAL.huella * (i - 1), UMBRAL.f + UMBRAL.huella * i, -UMBRAL.alza * i - 0.02);
  }
  for (const s of [-1, 1]) redondo(s * 2.4, -7.6, 0.3, 1.1);
  for (const [x, f, t] of ARBOLES) redondo(x, f, 0.26 * t + 0.06, 5);
  CASAS.puertas.forEach((x) => pon(x - 1, x + 1, 0, 1.3, 0.1));
  pon(-5.7, 5.7, FONDO - 0.9, RETABLO + 1.2, 7); pon(-N.dentro, N.dentro, FONDO - 0.9, FONDO + 0.05, 7); pon(ALTAR[0] - 1.35, ALTAR[0] + 1.35, ALTAR[1] - 0.55, ALTAR[1] + 0.55, P + 1.1); redondo(5.2, CABECERA - 1.2, 0.36, P + 0.95); redondo(-4.3, CABECERA - 1.3, 0.42, P + 1.5);
  return out;
}

/** Los huertos de atrás, a los lados de la nave. */
export const HUERTOS: Ring[] = [-1, 1].map((s) => caja(s * 9.2, s * 19, FONDO - 0.4, -CASAS.hondo - 1.4));
export const ARBOLES: [x: number, f: number, talla: number, especie: Species][] = [-1, 1].flatMap((s, i): [number, number, number, Species][] => [[s * 15.4, -16.5, 1, i ? 'cerezo' : 'sietecueros'], [s * 12.2, -23, 1.15, 'nogal'], [s * 16, -29.5, 1.05, i ? 'sietecueros' : 'pimiento'], [s * 12.6, -36, 1.2, 'cipres']]);
const RONDAS: Ring[] = [[[0.9, 2.3], [0.7, 1], [0.7, -5.6], [0.9, -8], [0.9, -29.6], [-0.9, -29.6], [-0.9, -8], [-0.7, -5.6], [-0.7, 1], [-0.9, 2.3]], [[5.85, -8], [5.85, -31], [-5.85, -31], [-5.85, -8]]];
export const SANTA_BARBARA: Hito = {
  id: 'santa-barbara-iglesia', mira: 'occidente', corre: 0, frente: 23, centro: [0, -17], radio: 34, anden: 'calado', llegada: [[0.6, 13.6], [0, 0]],
  // Cuatro gradas sobre el atrio de la plaza.
  cesped: HUERTOS, siembra: [...ARBOLES, ...HUERTOS.flatMap((r, n) => Array.from({ length: 26 }, (_, i): [number, number, number, Species] => { const [a, b] = [r[0], r[2]], t = ((i * 7.3) % 26) / 26; return [i % 2 ? a[0] + 0.7 + (i % 3) * 0.3 : b[0] - 0.7 - (i % 3) * 0.3, a[1] + 0.8 + (b[1] - a[1] - 1.6) * t, 0.6 + ((i * 5 + n) % 4) * 0.1, i % 3 === 0 ? 'flores' : 'mata']; }))],
  cota: (crudo) => crudo(0, -2) + 0.24 + B, pisos: [{ en: piso }], topes, rondas: RONDAS,
  huecos: [[[-19.9, -CASAS.hondo], [-NAVE.fuera, -CASAS.hondo], [-NAVE.fuera, FONDO - 0.9], [NAVE.fuera, FONDO - 0.9], [NAVE.fuera, -CASAS.hondo], [19.9, -CASAS.hondo], [19.9, 3.62], [-19.9, 3.62]]], andable: [caja(-NAVE.dentro, NAVE.dentro, FONDO, 0)],
  bultos: [[-2.7, 2.7, -4.9, 0.5, 9.3, '#f7f2e6'], [-2.4, 2.4, -4.6, 0.2, 7.6, '#f7f2e6', 9.3], [-2.2, 2.2, -4.4, 0, 6.2, '#f7f2e6', 16.9], [-1.5, 1.5, -3.7, -0.7, 2.2, '#dca653', 23.1], [-0.4, 0.4, -2.6, -1.8, 2.4, '#f7f2e6', 25.3],
    [-7.5, 7.5, FONDO - 0.9, -0.1, 6.6, '#f7f2e6', 0, '#b0603f'], [-4.6, 4.6, FONDO - 0.9, -0.1, 2, '#b0603f', 6.6], [-1.8, 1.8, FONDO - 0.9, -0.1, 1.4, '#b0603f', 8.6], [-19.9, -7.5, -10, 0, 7.9, '#f0d3a2', 0, '#b0603f'], [7.5, 19.9, -10, 0, 5.3, '#f2c795', 0, '#b0603f']],
};
