// El Palacio de Justicia: terraza sobre la Plaza, portada abierta al patio, dos alas y el bloque alto. Dónde queda cada cosa, qué se pisa y qué estorba.
import { caja, estorbos, type Hito } from './hito.ts';
import type { Ring } from './plano.ts';

/** Medidas de las piezas (piezas/hitos/justicia.py). */
export const ALA = { x: 43.5, medio: 18.5, f: -2, fondo: -62, boca: 9.8, hondo: 2.4, columna: 5.5 }, PORTADA = { x: 15, boca: 9.3, fondo: -20, adelante: -5.4, atras: -14.6 }, MAYOR = { x: 38, f: -40, portico: 22.2, vidriera: -43.7, columnas: [3.7, 11.1, 18.5] };
export const TERRAZA = { x0: -53.3, x1: 53.5, borde: 9, baranda: 51.6 }, GRADAS = { x: 6, f: 1.2, huella: 0.34, alza: 0.165, n: 23 }, PATIO = 25, REJA = -1.2;
export const MATERAS: [x: number, f: number, lado: number][] = [[-14, -25.5, 1], [-14, -33, 1], [14, -25.5, -1], [14, -33, -1]], ASTAS: [number, number][] = [[-40.6, 4.2], [-37.4, 4.2]], FAROLAS: [number, number][] = [[-21.5, -29], [21.5, -29], [-28, 6.4], [28, 6.4]];
export const PASAMANO = { alto: 0.9, desde: GRADAS.f + 0.1, hasta: GRADAS.f + GRADAS.n * GRADAS.huella - 0.4, baja: (GRADAS.n - 1.2) * GRADAS.alza };

function piso(x: number, f: number) {
  const T = TERRAZA, G = GRADAS, w = Math.abs(x);
  if (f > ALA.f) { if (x < T.x0 || x > T.x1 || f > T.borde) return undefined; return w < G.x && f > G.f + 1e-3 ? undefined : 0; }
  if (w < PATIO) return f > MAYOR.vidriera - 0.1 ? 0 : undefined;
  return Math.abs(w - ALA.x) < ALA.boca && f > ALA.f - ALA.hondo ? 0 : undefined;
}
const grada = (x: number, f: number) => { const G = GRADAS, i = Math.ceil((f - G.f) / G.huella - 1e-6); return Math.abs(x) <= G.x && i > 0 && i <= G.n ? -i * G.alza : undefined; };

function topes() {
  const { out, pon, redondo } = estorbos(), A = ALA, P = PORTADA, M = MAYOR, T = TERRAZA, G = GRADAS;
  for (const s of [-1, 1]) {
    pon(s * (A.x - A.medio), s * (A.x + A.medio), A.fondo, A.f - A.hondo, 19); for (const k of [-1, 1]) { pon(s * A.x + k * A.boca, s * A.x + k * A.medio, A.f - A.hondo - 0.1, A.f, 19); redondo(s * A.x + k * A.columna, A.f - 0.95, 0.62, 12.4); }
    pon(s * P.boca, s * P.x, P.adelante, 0.05, 19); pon(s * P.boca, s * P.x, P.fondo, P.atras, 19); pon(s * P.x, s * PATIO, REJA - 0.08, REJA + 0.08, 4.5);
    pon(s * M.portico, s * M.x, M.vidriera, M.f, 27); for (const x of M.columnas) redondo(s * x, M.f - 0.75, 0.58, 4.6);
    // Muro de la terraza: desde la Plaza frena entero; arriba queda la baranda de bolardos.
    pon(s * G.x, s * (G.x + 0.44), G.f - 0.2, T.borde, 0.72); pon(s * (G.x - 0.34), s * (G.x - 0.26), PASAMANO.desde, PASAMANO.desde + 0.6, PASAMANO.alto);
  }
  pon(-M.x, M.x, A.fondo, M.vidriera, 27); pon(T.x0, -G.x, T.borde - 0.4, T.borde, 0.72); pon(G.x, T.baranda, T.borde - 0.4, T.borde, 0.72); pon(T.baranda, T.x1, T.borde - 0.3, T.borde, 0); pon(T.x0, T.x0 + 0.42, A.f, T.borde, 0.72);
  // Pasamanos del medio, que baja con las gradas.
  { const n = 6, L = PASAMANO.hasta - PASAMANO.desde; for (let i = 0; i < n; i++) pon(-0.05, 0.05, PASAMANO.desde + (L * i) / n, PASAMANO.desde + (L * (i + 1)) / n, PASAMANO.alto - (PASAMANO.baja * i) / n); }
  for (const [x, f, s] of MATERAS) { pon(x - 0.66, x + 0.66, f - 2.1, f + 2.1, 0.72); pon(x + s * 0.66, x + s * 1.28, f - 2, f + 2, 0.48); }
  for (const [x, f] of ASTAS) redondo(x, f, 0.2, 9); for (const [x, f] of FAROLAS) redondo(x, f, 0.2, 4);
  return out;
}

const RONDAS: Ring[] = [[[49, 4], [30, 3.6], [8.6, 0.6], [3, -3], [2.6, -21], [3, -30], [9, -38], [0, -39], [-9, -38], [-3, -29], [-2.6, -21], [-3, -3], [8, 0.6], [30, 1.8], [49, 1.6]], [[-51, 6.6], [-30, 4.6], [-9, 4], [-7.4, -0.4], [7.4, -0.6], [9, 5], [30, 3.8], [50, 3], [30, 0.4], [9.2, 0.7], [0, -1.8], [-9.2, 0.7], [-30, 0.6], [-51, 0]]];
const PIEDRA = '#e2cf9f', SOMBRA = '#bfae86', AZOTEA = '#a39c8d';
export const PALACIO: Hito = {
  id: 'palacio-justicia', mira: 'sur', corre: 0, frente: 31, llegada: [[2, 24], [0, 0]], centro: [0, -26], radio: 82, anden: true,
  // La terraza empalma a ras con la Plaza por el oriente, donde la loma es más alta.
  cota: (crudo) => Math.max(...[-2, 0, 3, 6, 9].map((f) => crudo(TERRAZA.x1, f))) + 0.24 + 0.06,
  pisos: [{ loma: 0.24, en: grada }, { en: piso }], topes, huecos: [], rondas: RONDAS,
  andable: [caja(TERRAZA.x0, TERRAZA.x1, ALA.f, TERRAZA.borde), caja(-PATIO, PATIO, MAYOR.vidriera, 0), ...[-1, 1].map((s) => caja(s * ALA.x - ALA.boca, s * ALA.x + ALA.boca, ALA.f - ALA.hondo, 0))],
  bultos: [[-62, -25, -62, -2, 19.2, PIEDRA, 0, AZOTEA], [25, 62, -62, -2, 19.2, PIEDRA, 0, AZOTEA], [-38, 38, -62, -40, 30.4, PIEDRA, 0, AZOTEA], [-15, -9.3, -20, 0, 12.4, PIEDRA], [9.3, 15, -20, 0, 12.4, PIEDRA], [-15, 15, -20, 0, 6.8, PIEDRA, 12.4, AZOTEA], [-5, 5, -15, -5, 1.8, '#7f97aa', 19.2], [-53.3, -6, -2, 9, 0.1, SOMBRA], [6, 53.5, -2, 9, 0.1, SOMBRA], [-25, 25, -40, -2, 0.1, SOMBRA]],
};
