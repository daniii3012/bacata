// El Museo del Oro: el cofre de mármol que vuela sobre el vestíbulo de vidrio, la escalera que se angosta, las cuatro salas y el cuarto redondo de la Ofrenda. Dónde queda cada cosa, qué se pisa y qué estorba.
import { caja, estorbos, type Hito } from './hito.ts';
import type { Point, Ring } from './plano.ts';

/** Medidas de las piezas (piezas/hitos/museo.py). El origen es la esquina de abajo del mármol, sobre el eje de la escalera corrido a la mitad del frente; `f` crece hacia el parque. */
export const CUBO = { x0: -22, x1: 14, f0: -44, f1: 0, z0: 4.7, z1: 21.6 }, VESTIBULO = { x0: -17, x1: 17.6, f0: -16.5, f1: -5, alto: 4.5 }, ANEXO = { x0: 17.6, x1: 27, f0: -44, f1: -3, z1: 14.6 }, CAFE = { x0: 17.9, x1: 26.6, f1: -3.3, puerta: [-12.2, -9.4] };
export const TERRAZA = { x0: -22, x1: 27, f1: 4.4 }, GRADAS = { f: 4.4, huella: 0.36, alza: 0.17, n: 7 }, PUERTA = { x: -4, media: 1.95 };
/** Escalera de perspectiva forzada: abajo mide 7,4 m y arriba 5. */
export const ESCALERA = { x: -4, f: -16.5, huella: 0.3, alza: 0.17, n: 28, descanso: 1.2, abajo: 3.7, arriba: 2.5 }, ALTO = ESCALERA.n * ESCALERA.alza, LLEGA = ESCALERA.f - ESCALERA.n * ESCALERA.huella - ESCALERA.descanso;
export const HALL = { x0: -8, x1: 0, f0: -31.2 }, SALAS = { norte: [-21.4, -10.4], sur: [2.4, 13.4], f0: -43.4, medio: [-30.8, -30.4], f1: -17.3, alto: 4.4 }, PASO = [-30.2, -27.8], CRUCES = { norte: [-20.6, -18.2], sur: [10.2, 12.6] };
export const OFRENDA = { x: -4, f: -37.5, vidrio: 5.3, fondo: 5.8, pozo: 1.35, media: 1.2 }, SALIDA = { x0: 6.9, x1: 9.3, f: -44, rellano: 1.3, huella: 0.32, n: 5 };
export const COLUMNAS: Point[] = [[-13, -9.5], [6, -9.5], [14.4, -9.5]];
/** Vitrinas de pared: cuál, dónde va su espalda y hacia dónde miran. */
export const VITRINA = { ancho: 3.6, hondo: 0.8, alto: 2.95 }, VITRINAS: [tipo: string, x: number, f: number, giro: number][] = [
  ['taller', -21.4, -20.4, 90], ['discos', -21.4, -25, 90], ['zinu', -18.6, -17.3, 180], ['calima', -13.6, -17.3, 180], ['quimbaya', -10.4, -20.6, -90], ['taller', -10.4, -25, -90],
  ['tolima', -21.4, -35.2, 90], ['quimbaya', -21.4, -40, 90], ['tairona', -18.4, -43.4, 0], ['calima', -13.4, -43.4, 0], ['zinu', -10.4, -33.4, -90], ['discos', -10.4, -41.2, -90],
  ['aves', 13.4, -34.8, -90], ['tairona', 13.4, -39.8, -90], ['tolima', 2.4, -33.2, 90], ['zinu', 2.4, -41.2, 90], ['tunjos', 13.4, -20.6, -90], ['tunjos', 13.4, -25.4, -90], ['caracoles', 2.4, -20.4, 90], ['aves', 2.4, -25.2, 90]];
/** Vitrinas sueltas, con lo que guardan y su medio lado. */
export const URNAS: [tipo: string, x: number, f: number, media: number][] = [['mascara', -15.9, -27.2, 0.45], ['casco', -13.4, -36.6, 0.45], ['ceramica', -15.9, -40.2, 0.45], ['murcielago', 7.9, -36.4, 0.45], ['balsa', 7.9, -23.4, 0.95]];
export const MESA = { x: -15.9, f: -22.9, w: 2.4, d: 1 }, TARIMA = { x: -16.6, f: -36, w: 1.3, d: 3.4 };
export const BANCAS: [x: number, f: number, giro: number][] = [[-10.6, -13.6, 0], [-14.4, -7, 0], [7.9, -19.4, 180], [7.9, -27.2, 0], [5.2, -42.9, 0]];
export const TAQUILLA = { x: 9.6, f: -13.9, w: 5.2, d: 0.9 }, TIENDA: [x: number, f: number, w: number, d: number][] = [[-14.6, -12.9, 1.9, 0.9]], BARRA = { x: 22.2, f: -13.6, w: 6, d: 0.8 }, MESITAS: Point[] = [[20, -5.6], [24.4, -5.4], [22.2, -8.2], [25.2, -9.4]];
export const JARDINERAS: [x: number, f: number, w: number, d: number][] = [[-17.5, 1.2, 5, 1.5], [9.5, 1.2, 5, 1.5], [21.5, 1.2, 5, 1.5]];

/** Medio ancho de la escalera a cierta profundidad. */
export const angosta = (f: number) => ESCALERA.abajo + ((ESCALERA.arriba - ESCALERA.abajo) * (ESCALERA.f - f)) / (ESCALERA.f - LLEGA);
/** Cuántos peldaños se han subido al llegar a `f`. */
export function peldano(f: number) { const E = ESCALERA, d = E.f - f, medio = (E.n / 2) * E.huella; if (d <= 0) return 0; if (d <= medio) return Math.ceil(d / E.huella - 1e-6); if (d <= medio + E.descanso) return E.n / 2; return Math.min(E.n, E.n / 2 + Math.ceil((d - medio - E.descanso) / E.huella - 1e-6)); }
function piso(x: number, f: number) {
  const V = VESTIBULO, C = CUBO;
  if (f > V.f1 - 0.1) return x >= TERRAZA.x0 && x <= TERRAZA.x1 && f <= TERRAZA.f1 ? 0 : undefined;
  if (f > V.f0) return x > V.x0 - 0.2 && x < ANEXO.x1 - 0.2 ? 0 : undefined;
  if (f > LLEGA && Math.abs(x - ESCALERA.x) < angosta(f) + 0.05) return peldano(f) * ESCALERA.alza;
  return x > C.x0 + 0.3 && x < C.x1 - 0.3 && f > C.f0 ? ALTO : undefined;
}
const grada = (x: number, f: number) => { const G = GRADAS, i = Math.ceil((f - G.f) / G.huella - 1e-6); return x >= TERRAZA.x0 && x <= TERRAZA.x1 && i > 0 && i <= G.n ? -i * G.alza : undefined; };
/** La salida de atrás baja unos peldaños hasta la calle de arriba. */
const atras = (x: number, f: number) => { const S = SALIDA, d = S.f - f; if (x < S.x0 - 0.7 || x > S.x1 + 0.7 || d < 0) return undefined; if (d <= S.rellano) return ALTO; const i = Math.ceil((d - S.rellano) / S.huella - 1e-6); return i <= S.n ? ALTO - i * ESCALERA.alza : undefined; };

const giro = (x: number, f: number, g: number, a: number, h: number): Ring => { const s = Math.sin((g * Math.PI) / 180), c = Math.cos((g * Math.PI) / 180), q = (u: number, v: number): Point => [x + c * u + s * v, f - s * u + c * v]; return [q(-a, 0), q(a, 0), q(a, h), q(-a, h)]; };
const espejo = (r: Ring): Ring => r.map(([x, f]): Point => [2 * ESCALERA.x - x, f]);
function topes() {
  const { out, pon, redondo, anillo } = estorbos(), V = VESTIBULO, C = CUBO, A = ANEXO, S = SALAS, H = HALL, O = OFRENDA, M = C.z1, P = PUERTA;
  // Vidrio del vestíbulo con la puerta abierta en el eje de la escalera, y el café.
  pon(V.x0 - 0.1, P.x - P.media, V.f1 - 0.12, V.f1 + 0.12, 4.5); pon(P.x + P.media, A.x0, V.f1 - 0.12, V.f1 + 0.12, 4.5); for (const s of [-1, 1]) pon(P.x + s * (P.media + 0.04), P.x + s * (P.media - 0.04), V.f1 - 1.35, V.f1, 2.6);
  pon(V.x0 - 0.16, V.x0 + 0.16, V.f0, V.f1 + 0.1, 4.5); pon(V.x0, ESCALERA.x - ESCALERA.abajo, V.f0 - 0.8, V.f0, M); pon(ESCALERA.x + ESCALERA.abajo, A.x1, V.f0 - 0.8, V.f0, M); pon(A.x0 - 0.1, CAFE.x0 + 0.1, V.f0, CAFE.puerta[0], 14); pon(A.x0 - 0.1, CAFE.x0 + 0.1, CAFE.puerta[1], A.f1, 14); pon(A.x0, A.x1, A.f1 - 0.35, A.f1, 14); pon(CAFE.x1, A.x1, V.f0, A.f1, 14);
  for (const [x, f] of COLUMNAS) redondo(x, f, 0.42, 4.5);
  // Lo macizo a los lados de la escalera y del hall.
  const lado: Ring = [[S.norte[1], V.f0], [ESCALERA.x - ESCALERA.abajo, V.f0], [ESCALERA.x - ESCALERA.arriba, LLEGA], [H.x0, LLEGA], [H.x0, PASO[1]], [S.norte[1], PASO[1]]], jamba = caja(S.norte[1], H.x0, H.f0 - 0.7, PASO[0]); for (const r of [lado, espejo(lado), jamba, espejo(jamba)]) anillo(r, M); pon(H.x0, H.x1, H.f0 - 0.7, H.f0, M);
  // Contorno del cofre, con la salida de atrás, y el edificio nuevo.
  pon(C.x0, S.norte[0], C.f0, S.f1 + 0.8, M); pon(C.x0, V.x0, S.f1, V.f0, M); pon(C.x0, SALIDA.x0, C.f0, S.f0, M); pon(SALIDA.x1, C.x1, C.f0, S.f0, M); pon(S.sur[1], A.x1, C.f0, V.f0 - 0.7, M);
  // Muros entre salas.
  pon(S.norte[0], CRUCES.norte[0], S.medio[0], S.medio[1], M); pon(CRUCES.norte[1], S.norte[1], S.medio[0], S.medio[1], M); pon(S.sur[0], CRUCES.sur[0], S.medio[0], S.medio[1], M); pon(CRUCES.sur[1], S.sur[1], S.medio[0], S.medio[1], M);
  for (const x of [S.norte[1], S.sur[0] - 0.6]) { pon(x, x + 0.6, O.f + O.media, H.f0, M); pon(x, x + 0.6, S.f0, O.f - O.media, M); }
  // La Ofrenda: un anillo de vitrina con dos bocas, y el pozo del centro.
  { const a0 = Math.asin(O.media / O.vidrio), n = 7, R = O.vidrio + 0.95; for (const s of [0, 1]) for (let i = 0; i < n; i++) { const t = (k: number) => s * Math.PI + a0 + ((Math.PI - 2 * a0) * k) / n, q = (k: number, r: number): Point => [O.x + r * Math.cos(t(k)), O.f + r * Math.sin(t(k))]; anillo([q(i, O.vidrio), q(i + 1, O.vidrio), q(i + 1, R), q(i, R)], M); } redondo(O.x, O.f, O.pozo + 0.1, ALTO + 0.95); }
  for (const [, x, f, g] of VITRINAS) anillo(giro(x, f, g, VITRINA.ancho / 2, VITRINA.hondo), ALTO + VITRINA.alto); for (const [, x, f, m] of URNAS) pon(x - m, x + m, f - m, f + m, ALTO + 2.3);
  pon(MESA.x - MESA.w / 2, MESA.x + MESA.w / 2, MESA.f - MESA.d / 2, MESA.f + MESA.d / 2, ALTO + 1.05); pon(TARIMA.x - TARIMA.w / 2, TARIMA.x + TARIMA.w / 2, TARIMA.f - TARIMA.d / 2, TARIMA.f + TARIMA.d / 2, ALTO + 2.2);
  for (const [x, f, g] of BANCAS) { const z = f < V.f0 ? ALTO : 0; anillo(giro(x, f, g, 0.95, 0.24), z + 0.62); anillo(giro(x, f, g + 180, 0.95, 0.24), z + 0.62); }
  for (const { x, f, w, d } of [TAQUILLA, BARRA]) pon(x - w / 2, x + w / 2, f - d / 2, f + d / 2, 1.1); for (const [x, f, w, d] of TIENDA) pon(x - w / 2, x + w / 2, f - d / 2, f + d / 2, 0.95); pon(V.x0 + 0.3, -9, V.f0, V.f0 + 0.45, 2.4); pon(CAFE.x0 + 0.1, CAFE.x1, V.f0, V.f0 + 0.5, 2.6); for (const [x, f] of MESITAS) redondo(x, f, 0.42, 0.75);
  for (const [x, f, w, d] of JARDINERAS) pon(x - w / 2, x + w / 2, f - d / 2, f + d / 2, 0.5);
  for (const s of [SALIDA.x0 - 0.76, SALIDA.x1 + 0.64]) pon(s, s + 0.12, SALIDA.f - SALIDA.rellano - 0.3, SALIDA.f, ALTO + 0.95);
  return out;
}

/** Vueltas de los visitantes: la de quien sube por la escalera y hace el circuito completo, y las del vestíbulo y la plaza. */
const RONDAS: Ring[] = [
  [[-3, 2], [-3.1, -8], [-2.6, -16], [-2.8, -26.6], [-2, -29], [4, -29], [6, -29.4], [11.4, -28.6], [11.4, -32.4], [10, -37.6], [4.6, -38.6], [2, -37.5], [-1.6, -36.2], [-4, -35.2], [-7, -37], [-9.6, -37.5], [-12, -38.4], [-14.9, -38.4], [-14.9, -33.6], [-16, -32], [-19.4, -32.2], [-19.4, -28.8], [-17.4, -25], [-13.4, -25], [-12.4, -28.8], [-7, -29], [-5.4, -26.6], [-5.4, -16], [-4.9, -8], [-5, 2]],
  [[-8, -7.4], [-8, -11.4], [-12.6, -11.6], [-12.6, -14.9], [-8.4, -14.9], [-5, -11], [2, -12], [5.6, -13.4], [5, -11.6], [11, -11.6], [16.4, -11.4], [16.4, -7], [10, -7]],
  [[-20, 3.4], [-12, 3], [-4, 3.2], [5, 3], [15.6, 3.2], [25, 3.2], [25.4, -1], [15.6, -1.4], [5, -2.6], [-4, -2.2], [-13, -1.6], [-20.6, -1.4]],
];
const MARMOL = '#ece6d8', PIEDRA = '#cfc3ab', TECHO = '#b9b3a6';
export const MUSEO: Hito = {
  id: 'museo-oro', mira: 'occidente', corre: 0, frente: 21, llegada: [[-4, 5], [-4, -10]], centro: [2, -19], radio: 42, anden: 'calado',
  cota: (crudo) => Math.max(...[-20, -4, 10, 25].map((x) => crudo(x, -4.6))) + 0.25,
  pisos: [{ loma: 0.24, en: grada }, { loma: 0.24, en: atras }, { en: piso }], topes, huecos: [caja(VESTIBULO.x0 - 0.1, ANEXO.x1 - 0.1, VESTIBULO.f0 - 3.5, ANEXO.f1 - 0.1)], rondas: RONDAS,
  andable: [caja(-28, 28, -48, 6)],
  bultos: [[CUBO.x0, CUBO.x1, CUBO.f0, CUBO.f1, CUBO.z1, MARMOL, CUBO.z0, TECHO], [-21.4, 14, -44, -16.5, 4.7, PIEDRA], [-17, 17.6, -16.5, -5, 4.7, '#5f7278'], [ANEXO.x0, ANEXO.x1, ANEXO.f0, ANEXO.f1, ANEXO.z1, PIEDRA, 0, TECHO], [14, 17.6, -44, -6, 13, '#6f848a'], [TERRAZA.x0, TERRAZA.x1, -5, TERRAZA.f1, 0.1, '#d6cdbb']],
};
/** Cuánto brilla la Ofrenda a los `t` segundos de haber entrado: oscuridad, encendida de un lado al otro, un rato completa y otra vez a oscuras. */
export function enOfrenda(t: number) { const c = t % 58, suave = (k: number) => k * k * (3 - 2 * k); return c < 4 ? 0.02 : c < 27 ? 0.02 + 0.98 * suave((c - 4) / 23) : c < 47 ? 1 : c < 54 ? 1 - 0.98 * suave((c - 47) / 7) : 0.02; }
