// La basílica de Lourdes: su plaza, seis gradas, tres puertas, naves, girola y la capilla azul del fondo. Dónde queda cada cosa, qué se pisa y qué estorba.
import type { Species } from '../arte/arboles.ts';
import { caja, estorbos, type Bulto, type Hito } from './hito.ts';
import type { Point, Ring } from './plano.ts';

/** Medidas de las piezas (piezas/hitos/lourdes.py y lourdes_nave.py). */
export const EJES = [-11.6, -18.6, -25.6, -32.6, -39.6], G0 = EJES[4], TRAMOS = [-15.1, -22.1, -29.1, -36.1], ANTE = -8.1, CAPILLA = TRAMOS[3], NAVE = { medio: 4.9, pilar: 5.2, muro: 11.2, fuera: 11.9, pies: -4.55 };
export const PUERTAS: [x: number, f: number, medio: number][] = [[0, -1.2, 1.5], [-8.5, -4.55, 1.15], [8.5, -4.55, 1.15]];
export const GRADAS = { n: 5, alza: 0.15, huella: 0.36, f: 2.42, x: 14.6 }, ALTAR = { centro: G0 + 1.2, radios: [7.2, 6.84, 6.48, 6.12], medio: 4.72, z: 0.6, mesa: -36.9 };
/** Capilla del fondo: medio ancho, primera grada y dónde empieza su piso alto. */
export const VIRGEN = { x: 3.3, f: G0 - 8.53, gradas: [0, 1, 2, 3].map((i) => G0 - 9.08 - 0.36 * i), piso: G0 - 10.48, fondo: G0 - 16.9, z: 0.6 };
export const BANCAS = { x: 2.5, medio: 1.75, f: -14.2, paso: 1.1, n: 13 };
const FUERA: Point[] = [[11.9, G0], [4, G0 - 8.8], [4, G0 - 15.4], [2, G0 - 17.6]], DENTRO: Point[] = [[11.2, G0], [3.3, G0 - 8.53], [3.3, G0 - 15.13], [1.67, G0 - 16.9]];
const SALA: Point[] = [[11.32, 2.9], [13.05, 2.9], [14.65, 1.17], [14.65, -1.17], [13.05, -2.9], [11.32, -2.9]], CASCO: Point[] = [[11.9, 3.46], [13.36, 3.46], [15.36, 1.47], [15.36, -1.47], [13.36, -3.46], [11.9, -3.46]];
/** La plaza, de las gradas a la calle, en metros del frente. */
export const PLAZA = { x: 29.4, f0: 4.9, f1: 40.6 };
export const ARBOLES: [x: number, f: number, talla: number, especie: Species][] = [[-24.5, 9.5, 1.5, 'nogal'], [-25, 18, 1.35, 'urapan'], [-24.2, 26.5, 1.5, 'nogal'], [-24.6, 35, 1.25, 'urapan'], [25, 10.5, 1.15, 'urapan'], [24.8, 30.5, 1.2, 'nogal']], FAROLAS: Point[] = [[-10.5, 12], [10.5, 12], [-10.5, 24], [10.5, 24], [-10.5, 36], [10.5, 36]];
/** Jardineras a los lados de la iglesia: x al centro, medio ancho y de dónde a dónde. */
export const JARDINES: [x: number, medio: number, f0: number, f1: number][] = [-1, 1].flatMap((s) => [[s * 17.9, 1.3, -31.5, -4], [s * 10.2, 1.4, -58.5, -50.5]] as [number, number, number, number][]);
export const BANCOS: [x: number, f: number, lado: number][] = [[-10.5, 15, 1], [-10.5, 21, 1], [-10.5, 27, 1], [-10.5, 33, 1], [10.5, 15, -1], [10.5, 21, -1], [10.5, 27, -1], [10.5, 33, -1]], REJAS: Point[] = [-1, 1].flatMap((s) => [0, 1].map((i): Point => [s * (16.1 + 3 * i), -1.2]));
export const PUESTOS: [pieza: string, x: number, f: number, giro: number][] = [['ofi_obleas', 17.2, 14.5, -90], ['ofi_flores', -16.4, 7.6, 60], ['ofi_tintos', 5.6, 30.5, -120], ['ofi_perros', 17.6, 25.5, -90], ['ofi_lustrabotas', -17.4, 21, 90], ['ofi_libros', -17.6, 29.5, 90], ['ofi_jugos', 17.4, 34.5, -90]];

/** Medio ancho por dentro de la girola y la capilla del fondo en `f`. */
export function ancho(f: number, r = DENTRO) { for (let i = 0; i < 3; i++) if (f <= r[i][1] && f >= r[i + 1][1]) return r[i][0] + ((r[i + 1][0] - r[i][0]) * (r[i][1] - f)) / (r[i][1] - r[i + 1][1]); return f > r[0][1] ? r[0][0] : 0; }
/** Altura del presbiterio: cuatro gradas en arco y el piso del altar hasta los apoyos del ábside. */
function presbiterio(w: number, f: number) {
  if (f < G0 + 0.1) return f > G0 - 2.9 && w < ALTAR.medio - (2.52 * (G0 + 0.1 - f)) / 3 ? ALTAR.z : 0; if (w > ALTAR.medio) return 0;
  for (let i = 3; i >= 0; i--) if (f < ALTAR.centro + Math.sqrt(ALTAR.radios[i] ** 2 - w * w)) return 0.15 * (i + 1); return 0;
}
function piso(x: number, f: number) {
  const w = Math.abs(x); if (f > GRADAS.f) return undefined; if (f > -5.6) return w < GRADAS.x ? 0 : undefined;
  if (f > G0) return w < NAVE.muro + 0.4 || (Math.abs(f - CAPILLA) < 3.1 && w < 15 - Math.max(0, Math.abs(f - CAPILLA) - 1.2)) ? (f < -30 ? presbiterio(w, f) : 0) : undefined;
  if (w > ancho(f) + 0.4 || f < VIRGEN.fondo - 0.4) return undefined; if (f > VIRGEN.f) return presbiterio(w, f);
  if (f < VIRGEN.piso) return VIRGEN.z; for (let i = 3; i >= 0; i--) if (w < 1.89 && f < VIRGEN.gradas[i]) return 0.15 * (i + 1); return 0;
}
const grada = (x: number, f: number) => { const i = Math.ceil((f - GRADAS.f) / GRADAS.huella - 1e-6); return i > 0 && i <= GRADAS.n && Math.abs(x) < GRADAS.x + 0.3 * i ? -i * GRADAS.alza : undefined; };

/** Curva de la baranda delante del altar, a un lado y otro del paso. */
export const BARANDA = Array.from({ length: 9 }, (_, i): Point => { const x = 0.95 + (3.6 * i) / 8; return [x, ALTAR.centro + Math.sqrt(7.75 ** 2 - x * x)]; });
function topes() {
  const { out, pon, redondo, anillo } = estorbos(), N = NAVE, cinta = (a: Point, b: Point, w: number, top: number) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(-(b[1] - a[1]) / l) * w, ((b[0] - a[0]) / l) * w]; anillo([[a[0] + u[0], a[1] + u[1]], [b[0] + u[0], b[1] + u[1]], [b[0] - u[0], b[1] - u[1]], [a[0] - u[0], a[1] - u[1]]], top); };
  for (const s of [-1, 1]) {
    // Frente de la torre: jambas en escalera, pilares del gablete, machones y muro del nártex.
    for (let k = 0; k < 5; k++) pon(s * (1.5 + 0.22 * k), s * (1.72 + 0.22 * k), -1.45, -1.12 + 0.24 * k, 16); pon(s * 2.4, s * 3.36, -1.45, 0.57, 16); pon(s * 3.19, s * 5.36, -1.45, 1.11, 19); pon(s * 5.2, s * 6.41, -2.11, 0.06, 19); pon(s * 5.2, s * 6.36, -4.6, -2.94, 13); pon(s * N.pilar - s * 0.1, s * 5.4, -3.1, -1.9, 12);
    pon(s * 3.2, s * 5.36, -11.72, -1.45, 10); for (let k = 0; k < 4; k++) pon(s * (1.75 + 0.26 * k), s * (2.01 + 0.26 * k), -10.94 - 0.225 * k, -10.7, 7); pon(s * 2.79, s * 5.3, -11.74, -10.7, 17);
    // Portadas menores, punta y muro de los lados.
    const [x, f, m] = PUERTAS[2]; for (const q of [-1, 1]) { for (let k = 0; k < 4; k++) pon(s * x + q * (m + 0.2 * k), s * x + q * (m + 0.2 + 0.2 * k), f - 0.3, f + 0.05 + 0.23 * k, 11); pon(s * x + q * 1.7, s * x + q * 2.45, f - 0.3, -3.04, 11); } pon(s * 10.9, s * 12.2, f - 0.3, -3.55, 11); pon(s * 5.3, s * 6.45, f - 0.3, -3.55, 11); pon(s * 10.65, s * 11.3, -5.95, -4.6, 11);
    pon(s * 10.77, s * 13.93, -5.06, -3.14, 12); pon(s * 11.39, s * 13.31, -5.68, -2.52, 12); pon(s * 11.09, s * 13.61, -5.36, -2.84, 12);
    pon(s * N.muro, s * 12.06, CAPILLA + 2.75, -5, 10.5); pon(s * N.muro, s * 12.06, G0, CAPILLA - 2.75, 10.5);
    for (const e of EJES) { pon(s * 11.9, s * 13.21, e - 0.71, e + 0.71, 10.4); pon(s * 10.65, s * N.muro, e - 0.74, e + 0.74, 5.6); redondo(s * N.pilar, e, 1.04, 12); redondo(s * 4.68, e, 0.58, 12); }
    for (let i = 0; i < 5; i++) { const q = (r: Point[], j: number): Point => [s * r[j][0], CAPILLA + r[j][1]]; anillo([q(SALA, i), q(SALA, i + 1), q(CASCO, i + 1), q(CASCO, i)], 9.6); }
    // Cabecera: muros de la girola, haces, capilla del fondo y su baranda.
    for (let i = 0; i < 3; i++) anillo([[s * DENTRO[i][0], DENTRO[i][1]], [s * DENTRO[i + 1][0], DENTRO[i + 1][1]], [s * (FUERA[i + 1][0] + 0.12), FUERA[i + 1][1]], [s * (FUERA[i][0] + 0.16), FUERA[i][1]]], 9.8);
    redondo(s * 7.18, G0 - 4.2, 0.28, 5.6); redondo(s * 3.38, G0 - 8.46, 0.46, 5.6); redondo(s * 2.3, G0 - 3.1, 1.02, 12); redondo(s * 2.05, G0 - 2.66, 0.58, 12); redondo(s * 3.2, VIRGEN.f - 3.4, 0.44, 5.6);
    pon(s * 1.89, s * 2.11, VIRGEN.f - 2.07, VIRGEN.f - 0.33, 1.6); pon(s * 2.05, s * 3.3, VIRGEN.piso - 0.07, VIRGEN.piso + 0.07, 1.56);
    // Barandas del altar, bancas, floreros y lo que cuelga de las rejas.
    for (let i = 0; i < 8; i++) cinta([s * BARANDA[i][0], BARANDA[i][1]], [s * BARANDA[i + 1][0], BARANDA[i + 1][1]], 0.07, 1); pon(s * 4.71, s * 4.85, G0 + 1, G0 + 4.6, 1.6); cinta([s * 4.05, G0 - 1], [s * 3, G0 - 2.15], 0.07, 1.6); redondo(s * 2.3, -36.6, 0.3, 2.4);
    for (let i = 0; i < BANCAS.n; i++) { const b = BANCAS.f - i * BANCAS.paso; pon(s * (BANCAS.x - BANCAS.medio), s * (BANCAS.x + BANCAS.medio), b - 0.24, b + 0.5, 0.95); }
    // Canto del atrio y de las gradas: por el lado no se suben.
    pon(s * 14.2, s * 14.62, -5.75, GRADAS.f, -0.02); for (let i = 1; i < 4; i++) pon(s * (14.2 + 0.3 * i), s * (14.62 + 0.3 * i), GRADAS.f + GRADAS.huella * (i - 1), GRADAS.f + GRADAS.huella * i, -GRADAS.alza * i - 0.02);
    pon(s * 14.6, s * 20.6, -1.37, -1.03, 1.9); redondo(s * 3.75, -12.35, 0.34, 1);
  }
  for (const [x, f, m] of PUERTAS) for (const s of [-1, 1]) pon(x + s * m, x + s * (m + 0.24), f - 0.97 * m, f, 3);
  pon(-1.3, 1.3, G0 - 3.02, G0 - 2.88, 1.6); pon(5.36, 6.5, ANTE - 1.5, ANTE + 1.5, 3.8); pon(-1.7, 1.7, ALTAR.mesa - 0.6, ALTAR.mesa + 0.6, 1.6); redondo(-3.2, -34.9, 0.42, 1.8); redondo(3.7, -36.2, 0.4, 2.4); redondo(3.7, -36.2, 0.94, 4.6, 1.85); pon(-1.92, 1.92, -41.9, -41.6, 2.2); pon(-1.42, 1.42, -41.6, -40.68, 1.5); pon(-1.85, 1.85, VIRGEN.fondo - 0.1, -55.3, 6);
  for (const [x, m, f0, f1] of JARDINES) pon(x - m, x + m, f0, f1, 0.1); for (const [x, f] of ARBOLES) redondo(x, f, 0.42, 6); for (const [x, f] of BANCOS) pon(x - 0.35, x + 0.35, f - 1, f + 1, 0.2); for (const [x, f] of FAROLAS) redondo(x, f, 0.22, 4); for (const [, x, f] of PUESTOS) redondo(x, f, 0.92, 1.6);
  return out;
}

const RONDAS: Ring[] = [[[-7, 37], [0, 38], [7.4, 36], [7.6, 22], [7, 8], [0, 7], [-7.4, 8], [-7.6, 22]], [[14, 37], [14, 28], [13.6, 9], [21, 8], [21.4, 20], [21, 37]], [[0, 12], [0.3, 1.6], [0, -2], [0, -12.6], [0, -29.6], [-0.4, -12.8], [-0.4, 1.6], [-7, 1.4], [-8.4, 9]],
  [[8.5, 6], [8.5, -5.4], [8, -13], [7.8, -30], [7.8, -39], [6.4, -43], [4.6, -45], [0, -46.4], [-4.6, -45], [-6.4, -43], [-7.8, -39], [-7.8, -30], [-8, -13], [-8.5, -5.4], [-8.5, 1], [0, 1.6], [8.5, 1]]];
const ORO = '#e2c184', CLARA = '#efdfb8', TEJA = '#a88a74';
export const LOURDES: Hito = {
  id: 'lourdes', mira: 'occidente', corre: 0, frente: 27.7, llegada: [[0, 9], [0, 0]], centro: [0, -8], radio: 52, anden: true,
  // Seis gradas sobre el nivel de la plaza.
  cota: (crudo) => crudo(0, 5) + 0.24 + 0.9,
  pisos: [{ loma: 0.24, en: grada }, { en: piso }], topes, huecos: [], rondas: RONDAS,
  siembra: [...ARBOLES, ...[-1, 1].flatMap((s) => [[s * 17.9, -11, 0.85, 'sietecueros', 0.5], [s * 17.9, -24.5, 0.9, 'cerezo', 0.5], [s * 10.2, -54.5, 0.95, 'sietecueros', 0.5], ...Array.from({ length: 26 }, (_, i) => [s * (17.3 + ((i * 7) % 5) * 0.3), -4.7 - i * 1.04, 0.62 + ((i * 3) % 4) * 0.09, i % 3 ? 'mata' : 'flores', 0.52]), ...Array.from({ length: 7 }, (_, i) => [s * (9.6 + ((i * 7) % 5) * 0.3), -51.2 - i * 1.1, 0.7, i % 3 ? 'mata' : 'flores', 0.52])] as [number, number, number, Species, number][])],
  andable: [caja(-GRADAS.x, GRADAS.x, NAVE.pies, GRADAS.f), caja(-NAVE.muro, NAVE.muro, G0, NAVE.pies), caja(-14, 14, CAPILLA - 2, CAPILLA + 2), caja(-7, 7, G0 - 4, G0), caja(-VIRGEN.x, VIRGEN.x, G0 - 15, G0 - 4)],
  bultos: [[-14.6, 14.6, -5, 2.4, 0.1, CLARA], [-5.4, 5.4, -10.6, 0, 19, ORO, 0, CLARA], [-4.2, 4.2, -9.4, -1.2, 16, CLARA, 19], [-3.4, 3.4, -8.7, -1.9, 3.5, CLARA, 35], ...([-1, 1].flatMap((s) => [[s * 5.4, s * 13.6, -11, -3.6, 12, ORO, 0, TEJA], [s * 11.4, s * 13.3, -5, -3.1, 7.5, CLARA, 12], [s * 3.4, s * 6.2, -1.9, 0.9, 6, CLARA, 19], [s * 3.4, s * 6.2, -11.5, -8.7, 6, CLARA, 19], [s * 2.6, s * 4.2, -2.7, -1.1, 10.5, CLARA, 35], [s * 2.6, s * 4.2, -9.5, -7.9, 10.5, CLARA, 35], [s * 11.9, s * 15.2, CAPILLA - 3, CAPILLA + 3, 10, ORO, 0, TEJA]] as Bulto[])),
    [-11.9, 11.9, G0, -10.6, 10.6, ORO, 0, TEJA], [-5.75, 5.75, G0, -10.6, 7.4, CLARA, 10.6, TEJA], [-2.6, 2.6, G0, -10.6, 2.2, TEJA, 18], [-8, 8, G0 - 4.4, G0, 10.6, ORO, 0, TEJA], [-4.2, 4.2, G0 - 3.4, G0, 7.4, CLARA, 10.6, TEJA], [-4, 4, G0 - 17, G0 - 4.4, 10.4, ORO, 0, TEJA]],
};
