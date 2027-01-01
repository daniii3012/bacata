// El Santuario del Carmen: plazoleta, escalinata a dos lados, tres puertas y la iglesia completa por dentro. Dónde queda cada cosa, qué se pisa y qué estorba.
import { caja, estorbos, type Bulto, type Hito } from './hito.ts';
import type { Point, Ring } from './plano.ts';

/** Medidas de las piezas (piezas/hitos/carmen.py y carmen_nave.py). */
export const EJES = [-8.6, -15.6, -22.6, -29.6, -39.4], TRAMOS = [-5.1, -12.1, -19.1, -26.1], CRUCE = -34.5, NAVE = { pilar: 4.9, muro: 11.2, pies: -1.6 }, BRAZO = { x: 12.75, f0: -29.6, f1: -39.1 };
export const PUERTAS: [x: number, medio: number][] = [[0, 1.35], [-9.62, 0.97], [9.62, 0.97]];
export const RELLANO = { x: 13.3, f: 2.2 }, BALCON = { x: 4.4, f: 6.2 }, GRADAS = { n: 20, alza: 0.165, huella: 0.33 }, MURETE = { x0: 13.3, x1: 13.62, baja: [[-0.4, 0.62], [2.2, 0.62], [9.6, -2.97]] as Point[] };
export const ALTAR = { z: 0.48, gradas: [-37.6, -37.96, -38.32], ancho: [4.9, 4.55, 4.2], pie: -39.4, medio: 4.75, centro: -45.6, r: 4.95 }, BANCAS = { x: 2.45, medio: 1.5, f: -10.4, paso: 1.06, n: 11 }, PULPITO: Point = [4.9, -22.6];
/** Lado de cada árbol, banca y farola de la plazoleta. */
export const ARBOLES: Point[] = [[-10.4, 14.6], [-10.4, 23.2], [10.4, 14.6], [10.4, 23.2]], BANCOS: [x: number, f: number, lado: number][] = [[-10.4, 18.9, 1], [10.4, 18.9, -1]], FAROLAS: Point[] = [[-6.4, 12.4], [6.4, 12.4], [-6.4, 25.4], [6.4, 25.4]];

/** Medio ancho del presbiterio en `f`, con su ábside de cinco lados. */
export function presbiterio(f: number) {
  if (f > ALTAR.centro) return ALTAR.medio; const v = Array.from({ length: 6 }, (_, i): Point => [ALTAR.r * Math.cos((i * Math.PI) / 5), ALTAR.centro - ALTAR.r * Math.sin((i * Math.PI) / 5)]);
  for (let i = 0; i < 2; i++) { const [a, b] = [v[i], v[i + 1]]; if (f <= a[1] && f >= b[1]) return a[0] + ((b[0] - a[0]) * (a[1] - f)) / (a[1] - b[1]); } return 0;
}
function piso(x: number, f: number) {
  const w = Math.abs(x); if (f > RELLANO.f) return w < BALCON.x && f < BALCON.f ? 0 : undefined; if (f > NAVE.pies) return w < RELLANO.x ? 0 : undefined;
  for (let i = 2; i >= 0; i--) if (f < ALTAR.gradas[i] && f > ALTAR.pie && w < ALTAR.ancho[i]) return (i + 1) * 0.16;
  if (f <= ALTAR.pie) return w < presbiterio(f) + 0.2 ? ALTAR.z : undefined;
  if (f < BRAZO.f0) return w < BRAZO.x ? 0 : undefined;
  return w < NAVE.muro + 0.3 || (w < 13 && TRAMOS.some((c) => Math.abs(f - c) < 2.4)) ? 0 : undefined;
}
const grada = (x: number, f: number) => { const w = Math.abs(x), i = Math.ceil((f - RELLANO.f) / GRADAS.huella - 1e-6); return w < RELLANO.x && i > 0 && i <= GRADAS.n && (w > BALCON.x || f > BALCON.f) ? -i * GRADAS.alza : undefined; };

function topes() {
  const { out, pon, redondo, anillo } = estorbos(), N = NAVE, B = BALCON;
  // Frente: lo macizo entre puerta y puerta, con las torrecillas y los contrafuertes.
  const bordes = [-13.5, ...[...PUERTAS].sort((a, b) => a[0] - b[0]).flatMap(([x, m]) => [x - m, x + m]), 13.5]; for (let i = 0; i < bordes.length; i += 2) pon(bordes[i], bordes[i + 1], N.pies, Math.abs(bordes[i] + bordes[i + 1]) > 20 ? -0.2 : 0.08, 16);
  for (const [x, m] of PUERTAS) for (const s of [-1, 1]) pon(x + s * m, x + s * (m + 0.24), -1.2 - 0.97 * m, N.pies, 3);
  for (const s of [-1, 1]) {
    pon(s * 3.3, s * 4.62, 0, 0.6, 16); redondo(s * 6, -0.62, 1.55, 16); pon(s * 11.8, s * 13.5, -1.9, 0.42, 12); redondo(s * N.pilar, -1.75, 0.68, 6);
    // Costados: la media pilastra entre capillas y cada capilla hasta la calle.
    TRAMOS.forEach((c, i) => { pon(s * N.muro, s * 12.74, c - 4.8, c - 2.2, 13); pon(s * 10.44, s * N.muro, c - 4.2, c - 2.8, 6); anillo([[s * 11.86, c - 2.75], [s * 13.52, c - 1.95], [s * 13.52, c + 1.95], [s * 11.86, c + 2.75]], 11); if (!i) pon(s * N.muro, s * 12.74, c + 2.2, c + 3.5, 13); });
    EJES.forEach((f, i) => redondo(s * N.pilar, f, i > 2 ? 1.02 : 0.88, 17));
    pon(s * 10.95, s * 13.72, -29.9, -28.9, 15); pon(s * BRAZO.x, s * 13.72, -40.1, -28.9, 15); pon(s * 5.1, s * 13.72, -40.1, BRAZO.f1, 15); pon(s * 11.55, s * BRAZO.x, CRUCE - 1.66, CRUCE + 1.66, 5); pon(s * 11.02, s * 11.55, CRUCE - 1.85, CRUCE + 1.85, 0.2);
    pon(s * ALTAR.medio, s * 11.86, -44.7, -40, 10); pon(s * ALTAR.medio, s * 10.3, -46.5, -44.6, 10);
    for (const x of [2.5, 4.42]) redondo(s * x, -7, 0.47, 4); pon(s * (B.x - 0.24), s * B.x, RELLANO.f + 0.05, B.f, 1.12);
    for (let i = 0; i < 13; i++) { const f = -0.4 + i * 0.77, z = Math.min(0.66, 0.66 - (f + 0.2 - 2.2) * 0.4853); pon(s * MURETE.x0, s * MURETE.x1, f, f + 0.77, z); } pon(s * 13.08, s * 13.84, 1.92, 2.68, 1.9); pon(s * 13.08, s * 13.84, 9.32, 10.08, -1.5);
    for (let i = 0; i < BANCAS.n; i++) { const f = BANCAS.f - i * BANCAS.paso; pon(s * (BANCAS.x - BANCAS.medio), s * (BANCAS.x + BANCAS.medio), f - 0.24, f + 0.5, 0.95); }
  }
  pon(-B.x, B.x, B.f - 0.22, B.f, 1.12);
  // Ábside, altar mayor, mesa, ambón y sedes.
  for (let i = 0; i < 5; i++) { const q = (r: number, k: number): Point => [r * Math.cos((k * Math.PI) / 5), ALTAR.centro - r * Math.sin((k * Math.PI) / 5)]; anillo([q(ALTAR.r - 0.05, i), q(ALTAR.r - 0.05, i + 1), q(5.85, i + 1), q(5.85, i)], 15); }
  pon(-3, 3, -50.4, -46.55, 9); for (const s of [-1, 1]) pon(s * 2.2, s * 3.25, -48.45, -47.4, 5); pon(-1.72, 1.72, -44.36, -42.84, 1.6); redondo(-3, -42.6, 0.4, 1.7); pon(2.25, 4.4, -45.2, -44.4, 1.7);
  { const [x, f] = PULPITO; redondo(x - 1.45, f, 0.44, 2.3); redondo(x - 1.45, f, 1, 6, 2.2); for (let i = 0; i < 10; i++) { const g = -1.15 + (1.75 * i) / 9 + Math.PI; redondo(x + 1.5 * Math.sin(g), f + 1.5 * Math.cos(g), 0.42, 0.3 + 0.22 * i, i > 7 ? 1.4 : undefined); } }
  for (const [x, f] of ARBOLES) redondo(x, f, 0.3, 5); for (const [x, f] of BANCOS) pon(x - 0.35, x + 0.35, f - 1, f + 1, 0.5); for (const [x, f] of FAROLAS) redondo(x, f, 0.2, 4);
  return out;
}

const RONDAS: Ring[] = [[[-8, 27.6], [0, 26.4], [8, 27.4], [8.4, 19], [8, 11.6], [2, 10.4], [-5, 11.4], [-8.2, 16]], [[8, 14], [8, 7], [7.4, 1.4], [1, 1.6], [0.4, -2], [0.4, -36], [-0.4, -36], [-0.5, -2], [-1, 1.8], [-7.6, 1.4], [-8, 7], [-8, 13.6], [0, 11]], [[9.6, 1.4], [9.6, -3], [8, -7], [7.8, -28], [8.6, -31.4], [2, -36.4], [-2, -36.4], [-8.6, -31.4], [-7.8, -28], [-8, -7], [-9.6, -3], [-9.6, 1.4]]];
const ROJO = '#b04a48', CAL = '#f0e4cc', TEJA = '#a8785a', COBRE = '#a5413a';
/** Cuerpo a franjas para la carta. */
const rayado = (x0: number, x1: number, f0: number, f1: number, alto: number, z = 0, techo = TEJA, n = Math.max(2, Math.round(alto / 1.9))): Bulto[] => Array.from({ length: n }, (_, i): Bulto => [x0, x1, f0, f1, alto / n, i % 2 ? CAL : ROJO, z + (alto * i) / n, techo]);
export const CARMEN: Hito = {
  id: 'santuario-carmen', mira: 'sur', corre: 0, frente: 12, llegada: [[5.2, 16], [0, 0]], centro: [0, -11], radio: 46, anden: true,
  // El piso queda por encima de la loma en todo el lote; por el lado bajo lo carga el pie de piedra.
  cota: (crudo) => crudo(13.5, 4) + 0.24 + 1.45,
  pisos: [{ loma: 0.24, en: grada }, { en: piso }], topes, huecos: [], rondas: RONDAS,
  andable: [caja(-RELLANO.x, RELLANO.x, NAVE.pies, RELLANO.f), caja(-BALCON.x, BALCON.x, RELLANO.f, BALCON.f), caja(-NAVE.muro, NAVE.muro, BRAZO.f0, NAVE.pies), caja(-BRAZO.x, BRAZO.x, ALTAR.pie, BRAZO.f0), caja(-ALTAR.medio, ALTAR.medio, -50, ALTAR.pie)],
  bultos: [...rayado(-13.5, 13.5, -29.6, 0, 13.4), ...rayado(-7.5, 7.5, -8, 0, 4.8, 13.4), ...rayado(-5.6, 5.6, -46, -8, 4.8, 13.4), ...rayado(-13.5, 13.5, -40, -29, 16.4), ...rayado(-11.8, 11.8, -46.4, -40, 10.2), ...rayado(-4.4, 4.4, -51, -46, 16.4), ...rayado(-4, 4, -8, 0, 16.6, 18.2), ...rayado(-3.1, 3.1, -7.1, -0.9, 6.2, 34.8, COBRE), [-2.2, 2.2, -6.2, -1.8, 3.4, COBRE, 41], [-1.2, 1.2, -5.2, -2.8, 4, COBRE, 44.4], ...rayado(-4.6, 4.6, -39.1, -29.9, 7.6, 17.2, COBRE), [-3, 3, -37.5, -31.5, 2.4, COBRE, 24.8], [-1, 1, -35.5, -33.5, 5, CAL, 27.2, COBRE], [-13.3, 13.3, 0, 2.2, 0.1, CAL], [-4.4, 4.4, 2.2, 6.2, 0.1, CAL]],
};
