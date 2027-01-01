// El santuario del 20 de Julio: la plazoleta de los domingos, el templo de ladrillo con su aguja, el camarín del Niño detrás del altar, la casa del patio y el colegio. Dónde queda cada cosa, qué se pisa y qué estorba.
// Medidas de piezas/hitos/julio.py.
import { caja, estorbos, type Crudo, type Hito } from './hito.ts';
import type { Point, Ring } from './plano.ts';

/** `f` corre hacia la plazoleta y nace en la fachada; `x` corre hacia el colegio. El piso del templo es la cota cero. */
export const LOTE = { x0: -15, x1: 55, f0: -53.5, f1: 41.5 }, ALZA = 0.15, HUELLA = 0.34, PLAZA = -3 * ALZA;
/** Andén alto de la fachada y el que corre al pie del colegio. */
export const ANDEN = { x0: -11.5, f: 3.4 }, PORTAL = { x: 37, f: 36 };
/** Templo: medio ancho por fuera y por dentro, eje de las columnas y tramos. */
export const MURO = 10.5, DENTRO = 9.85, EJE = 5, PIES = -5.6, TRAMO = 5.6, TRAMOS = 6, CABECERA = PIES - TRAMO * TRAMOS, MURAL = CABECERA - 5.4, TRAS = MURAL - 1.4;
export const PUERTA = 1.05, NARTEX = { medio: 3.9, f: 1.4, ala: 7.2, alaf: 0.8, porche: 2.5 }, TORRE = { f: -1, medio: 2.2 };
export const tramo = (i: number) => PIES - TRAMO * (i + 0.5);
/** Tramos con puerta a los lados; las del patio quedan abiertas. */
export const PUERTAS = [1, 4];
export const COLUMNAS: Point[] = Array.from({ length: TRAMOS + 1 }, (_, i) => PIES - TRAMO * i).flatMap((f): Point[] => [[-EJE, f], [EJE, f]]);
export const BANCAS = { x: 2.72, medio: 1.68, filas: Array.from({ length: 24 }, (_, i) => -8.9 - i * 1.16).filter((f) => PUERTAS.every((i) => Math.abs(f - tramo(i)) > 0.95)) };
export const PRESBITERIO = { z: 0.45, medio: 4.5, gradas: [0.72, 0.36, 0] }, ALTAR: Point = [0, CABECERA - 2.6];
/** Camarín: media rueda de vidrio detrás del altar. Se entra por un lado y se sale por el otro. */
export const CAMARIN = { f: TRAS + 0.6, r: 7.3, paso: 5.45 }, NINO: Point = [0, CAMARIN.f - 5.2], VELEROS: [number, number, number][] = [[-5, CAMARIN.f - 3.1, 62], [5, CAMARIN.f - 3.1, -62]];
/** Casa de tres pisos en torno al patio, con su zaguán. */
export const CASA = { x0: 10.6, x1: 41.5, hondo: 11, zaguan: [18.95, 21.55] as Point }, PATIO = { x0: 10.6, x1: 30, f0: -42, f1: -11 };
export const FUENTE: Point = [20.25, -26.5], DOMO = 9.4, PILARES: Point[] = [-1, 1].flatMap((s): Point[] => [[FUENTE[0] + s * 6.6, FUENTE[1] - 6.6], [FUENTE[0] + s * 6.6, FUENTE[1] + 6.6]]);
export const COLEGIO = { x0: 41.5, x1: 55, f0: LOTE.f0, f1: PORTAL.f, n: 19 };
/** Carpa blanca de las misas de afuera, sobre el andén del colegio. */
export const CARPA = { x: 36.4, f: 22, ancho: 9, largo: 8.4 };

type Puesto = [pieza: string, x: number, f: number, giro: number];
/** Los puestos hacen calle de honor hasta la puerta; los carritos se riegan por la plazoleta. */
export const PUESTOS: Puesto[] = [12.6, 17, 21.4, 25.8, 30.2].flatMap((f, i): Puesto[] => [[['div_ninos', 'div_velas', 'div_ninos', 'div_estampas', 'div_velas'][i], -5.4, f, 90], [['div_velas', 'div_ninos', 'div_estampas', 'div_ninos', 'div_estampas'][i], 5.4, f, -90]]);
export const CARRITOS: Puesto[] = [['ofi_obleas', 13.5, 31.5, 160], ['ofi_arepas', 19, 34.2, 180], ['ofi_tintos', 25.6, 30.6, 200], ['ofi_flores', -11.8, 14, 90], ['ofi_frutas', 31.2, 35.6, 190], ['ofi_dulces', 13.2, 9.6, 20], ['ofi_jugos', -11.6, 27, 100]];
export const POSTES: Point[] = [[11.2, 15.6], [27.6, 12.4], [11.2, 27.2], [28.6, 25.4], [-10.4, 20.4], [-10.4, 34]];
export const BANCOS: [x: number, f: number, giro: number][] = [[FUENTE[0] - 4.6, FUENTE[1], 90], [FUENTE[0] + 4.6, FUENTE[1], -90], [FUENTE[0], FUENTE[1] + 4.6, 180], [FUENTE[0], FUENTE[1] - 4.6, 0], [-14.2, 8.6, 90], [-14.2, 13.2, 90]];
export const MATERAS: Point[] = [[12, -12.6], [28.6, -12.6], [12, -40.4], [28.6, -40.4], [12, -22.4], [28.6, -21], [28.6, -32]];
/** Donde riegan maíz. */
export const MAIZ_JULIO: Point = [20.4, 19.6];

const grada = (d: number) => (d <= 0 ? 0 : Math.max(PLAZA, -ALZA * Math.ceil(d / HUELLA - 1e-6)));
/** Hasta dónde va el muro que aguanta la loma: por el norte y por el costado del cerro. */
export const MURALLA = { norte: 20, lado: 16.5 };
/** Altura de la plazoleta: pareja, y al fondo sube despacio hasta la acera. */
export function plazoleta(x: number, f: number, crudo: Crudo) { const L = LOTE, t = (f - 30) / (L.f1 - 30); if (t <= 0 || x < MURALLA.norte) return PLAZA; const k = Math.min(1, (x - MURALLA.norte) / 1.5); return PLAZA + t * k * Math.max(-0.15, Math.min(0.85, crudo(x, L.f1) + 0.24 - PLAZA)); }
export function piso(x: number, f: number, crudo: Crudo) {
  const L = LOTE, w = Math.abs(x), P = PRESBITERIO, C = CAMARIN; if (x < L.x0 || x > L.x1 || f < L.f0 || f > L.f1) return undefined;
  if (f <= 0 && w <= MURO) {
    if (w < P.medio && f > MURAL) { for (let i = 2; i >= 0; i--) if (f < CABECERA + P.gradas[i]) return ALZA * (i + 1); return 0; }
    return f >= TRAS || Math.hypot(x, f - C.f) < C.r + 0.5 ? 0 : PLAZA;
  }
  if (x > MURO && f <= 0) return 0;
  const A = Math.max(ANDEN.x0 - x, f - ANDEN.f, x < -MURO ? -0.9 - f : -9), B = Math.max(PORTAL.x - x, f - PORTAL.f), g = grada(Math.min(A, B)); return g > PLAZA ? g : plazoleta(x, f, crudo);
}

function topes() {
  const { out, pon, redondo, anillo } = estorbos(), N = NARTEX, T = TORRE, P = PRESBITERIO, C = CAMARIN, L = LOTE, A = 14;
  for (const s of [-1, 1]) {
    // Frente: el porche amarillo, el cuerpo de la torre, las alas y el muro con sus portones cerrados.
    pon(s * PUERTA, s * 1.75, N.f, N.porche, 5); pon(s * PUERTA, s * (N.medio + 0.1), -0.7, N.f + 0.12, A); pon(s * N.medio, s * (N.ala + 0.1), -0.7, N.alaf + 0.12, A); pon(s * N.ala, s * MURO, -0.7, 0.14, A);
    pon(s * 1.85, s * 2.55, T.f - T.medio - 0.3, T.f - T.medio + 0.4, A);
    // Muro del costado; del lado del patio dos puertas abiertas.
    const cortes = s > 0 ? PUERTAS.map(tramo) : []; let f = 0; for (const c of cortes) { pon(s * DENTRO, s * (MURO + 0.22), c + 1.12, f, A); f = c - 1.12; } pon(s * DENTRO, s * (MURO + 0.22), TRAS, f, A);
    // Del altar al camarín.
    pon(s * P.medio, s * C.paso, MURAL - 0.5, CABECERA + 0.42, 1.5); pon(s * C.r, s * MURO, TRAS - 0.1, TRAS + 0.5, A);
    for (const f of BANCAS.filas) pon(s * (BANCAS.x - BANCAS.medio), s * (BANCAS.x + BANCAS.medio), f - 0.24, f + 0.5, 0.95);
    redondo(s * 3.1, -7.5, 0.3, 1.1);
  }
  for (const [x, f] of COLUMNAS) pon(x - 0.42, x + 0.42, f - 0.42, f + 0.42, A); pon(-C.paso, C.paso, TRAS - 0.1, MURAL + 0.1, A);
  pon(ALTAR[0] - 1.4, ALTAR[0] + 1.4, ALTAR[1] - 0.5, ALTAR[1] + 0.5, P.z + 1.05); redondo(-3.4, CABECERA - 1.2, 0.36, P.z + 1.3);
  for (let i = 0; i < 16; i++) { const g = (k: number, r: number): Point => { const t = Math.PI + (Math.PI * k) / 16; return [r * Math.cos(t), C.f + r * Math.sin(t)]; }; anillo([g(i, C.r), g(i + 1, C.r), g(i + 1, C.r + 0.45), g(i, C.r + 0.45)], 8); }
  redondo(...NINO, 1.45, 3); for (const [x, f] of VELEROS) redondo(x, f, 0.85, 1.3);
  // Casa, patio y colegio.
  const K = CASA, [z0, z1] = K.zaguan; pon(K.x0, z0, -K.hondo - 0.15, 0.15, 12); pon(z1, K.x1, -K.hondo - 0.15, 0.15, 12); pon(PATIO.x1 - 0.15, K.x1, PATIO.f0, PATIO.f1, 12); pon(K.x0, K.x1, L.f0, PATIO.f0 + 0.15, 12); pon(COLEGIO.x0 - 0.1, L.x1, L.f0, COLEGIO.f1, 13);
  redondo(...FUENTE, 2.35, 1.2); for (const [x, f] of PILARES) redondo(x, f, 0.4, 11); for (const [x, f] of MATERAS) redondo(x, f, 0.55, 1.2);
  for (const s of [-1, 1]) for (const t of [-1, 1]) redondo(CARPA.x + s * (CARPA.ancho / 2 - 0.1), CARPA.f + t * (CARPA.largo / 2 - 0.1), 0.14, 4);
  for (const [, x, f, g] of PUESTOS) { const s = Math.sign(g); pon(x - s * 0.55, x + s * 0.62, f - 1.35, f + 1.35, 1.2); } for (const [, x, f] of CARRITOS) redondo(x, f, 0.72, 1.2); for (const [x, f] of POSTES) redondo(x, f, 0.24, 6);
  for (const [x, f, g] of BANCOS) { const l = g % 180 === 0; pon(x - (l ? 1 : 0.32), x + (l ? 1 : 0.32), f - (l ? 0.32 : 1), f + (l ? 0.32 : 1), 0.95); }
  // Muro de contención: aguanta la loma y nadie se descuelga por él.
  pon(L.x0, MURALLA.norte, L.f1 - 0.45, L.f1, 9); pon(L.x0, L.x0 + 0.45, MURALLA.lado, L.f1, 9);
  return out;
}

const RONDAS: Ring[] = [
  // Del templo: por la nave del medio al camarín y de vuelta por la del costado.
  [[0.6, 10], [0.6, 2], [0.5, -6.8], [0.4, CABECERA + 1.5], [6.3, CABECERA + 1.4], [6.35, CAMARIN.f - 1.4], [4, CAMARIN.f - 2.2], [0, CAMARIN.f - 2.4], [-4, CAMARIN.f - 2.2], [-6.35, CAMARIN.f - 1.4], [-6.9, CABECERA + 1.4], [-7, -6.9], [-4.4, -6.5], [-0.6, -6.5], [-0.6, 2], [-0.6, 10]],
  // La calle de honor y la vuelta a la plazoleta.
  [[1.4, 7], [1.5, 33.4], [-1.5, 33.4], [-1.4, 7]], [[-8.3, 7.2], [-8.4, 36.6], [8.6, 37], [8.4, 7.2]], [[9.6, 6.6], [33.4, 7], [34, 15], [22.6, 16.4], [22.4, 28.4], [9.4, 24]],
  // El andén de la casa, el zaguán y el patio.
  [[2.9, 3], [20.6, 2.9], [20.6, -12.4], [14.6, -14.4], [14, -24], [14.6, -38.6], [25.6, -38.8], [25.7, -33], [26.9, -29], [26.9, -24], [25.7, -20], [25.6, -14.8], [20, -12.6], [20, 2.3], [3.2, 2.6]],
  // El pasaje del costado del cerro.
  [[-13.6, 8.6], [-12.7, -3], [-12.7, -50], [-13.9, -50], [-13.9, -3], [-13.9, 4.6]],
];
const B = '#b56a4a', T = '#a85c3c', G = '#b9a892';
export const VEINTE_JULIO: Hito = {
  id: 'veinte-julio', mira: 'sur', /* La fachada mira al norte, a la plazoleta. */ lote: { pos: [-53, -795], giro: 188 }, corre: -20, frente: 6, centro: [20, -6], radio: 62, anden: 'calado',
  llegada: [[0.4, 33], [0, 0]], cota: (crudo) => Math.max(crudo(0, 0), crudo(20, 10), crudo(0, -40), crudo(20, -30)) + 0.24 - PLAZA, pisos: [{ en: piso }], topes, rondas: RONDAS,
  huecos: [caja(LOTE.x0 + 0.15, LOTE.x1 - 0.15, LOTE.f0 + 0.15, LOTE.f1 - 0.15)], andable: [caja(LOTE.x0, CASA.x0, LOTE.f0, LOTE.f1), caja(CASA.x0, COLEGIO.x0, -CASA.hondo, LOTE.f1), caja(PATIO.x0, PATIO.x1, PATIO.f0, PATIO.f1)],
  bultos: [[-MURO, MURO, TRAS, 0, 7.4, B, 0, T], [-5.6, 5.6, TRAS, -0.6, 5, B, 7.4, T], [-NARTEX.ala, NARTEX.ala, 0, NARTEX.alaf, 6.2, B], [-NARTEX.medio, NARTEX.medio, 0, NARTEX.f, 9, B], [-2.2, 2.2, -3.2, 1.2, 8.6, B, 9], [-4.3, 4.3, MURAL - 0.4, CABECERA - 0.4, 5.4, B, 12.4],
    [CASA.x0, CASA.x1, -CASA.hondo, 0, 11.4, B, 0, T], [PATIO.x1, CASA.x1, PATIO.f0, PATIO.f1, 11.4, B, 0, T], [CASA.x0, CASA.x1, LOTE.f0, PATIO.f0, 11.4, B, 0, T], [COLEGIO.x0 + 0.3, COLEGIO.x1, COLEGIO.f0, COLEGIO.f1, 12.9, '#a86a4e', 0, G]],
  prismas: [[[[-1.7, -2.7], [1.7, -2.7], [1.7, 0.7], [-1.7, 0.7]], 21, '#c9483c', 17.6], [[[-1.05, -2.05], [1.05, -2.05], [1.05, 0.05], [-1.05, 0.05]], 24.4, '#c9483c', 21], [[[-0.4, -1.4], [0.4, -1.4], [0.4, -0.6], [-0.4, -0.6]], 28, '#c9483c', 24.4], [Array.from({ length: 24 }, (_, i): Point => [FUENTE[0] + DOMO * 0.8 * Math.cos((i * Math.PI) / 12), FUENTE[1] + DOMO * 0.8 * Math.sin((i * Math.PI) / 12)]), 13.4, '#cfdde0', 11.4]],
};
