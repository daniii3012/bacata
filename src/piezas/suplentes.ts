// Suplentes: piezas republicanas armadas por código mientras llega la modelada. Si el archivo trae una con el mismo nombre, gana la modelada.
import * as THREE from 'three';
import { color, Marco, Masa, type Color, type Kit } from './kit.ts';
import type { Material } from './pintura.ts';

/** Punto de un perfil: cuánto sale del muro y a qué altura va. */
export type Perfil = [number, number][];
type P3 = [number, number, number];
export const CLARA = color('#fffaf1'), MIEL = color('#f7e4c7'), HONDA = color('#cfbaa5'), HIERRO = color('#8f9aa3'); const BLANCO: Color = [1, 1, 1], BRONCE = color('#bc884c'), LOSETA = color('#8d8478');

/** Perfil exacto de `rep_cornisa` en sus cortes: con él se cierran las esquinas a inglete. El tercer dato es el tono. */
const CORTE: [number, number, Color][] = [[0, 0, MIEL], [0.064, 0, MIEL], [0.088, 0.017, MIEL], [0.094, 0.045, MIEL], [0.136, 0.076, MIEL], [0.16, 0.076, MIEL], [0.172, 0.089, MIEL], [0.172, 0.116, MIEL], [0.16, 0.127, HONDA], [0.119, 0.127, HONDA], [0.119, 0.232, CLARA], [0.234, 0.232, CLARA], [0.249, 0.246, CLARA], [0.249, 0.264, CLARA], [0.23, 0.277, CLARA], [0.17, 0.277, CLARA], [0.13, 0.334, HONDA], [0.119, 0.347, HONDA], [0.119, 0.486, CLARA], [0.546, 0.486, CLARA], [0.557, 0.473, CLARA], [0.581, 0.473, CLARA], [0.595, 0.487, CLARA], [0.595, 0.537, CLARA], [0.606, 0.55, CLARA], [0.606, 0.575, CLARA], [0.593, 0.585, HONDA], [0.56, 0.585, HONDA], [0.56, 0.613, HONDA], [0.579, 0.629, MIEL], [0.601, 0.638, MIEL], [0.627, 0.669, MIEL], [0.639, 0.701, MIEL], [0.662, 0.719, MIEL], [0.687, 0.724, MIEL], [0.7, 0.737, MIEL], [0.7, 0.772, MIEL], [0.69, 0.785, MIEL], [0, 0.8, MIEL]];
/** Lo que queda detrás de la cornisa modelada y se ve cuando ella se apaga de lejos. */
export const FONDO: Perfil = [[0, 0.02], [0.05, 0.03], [0.1, 0.13], [0.1, 0.488], [0.53, 0.495], [0.54, 0.6], [0.66, 0.7], [0.66, 0.765], [0, 0.775]];
export const IMPOSTA: Perfil = [[0, 0], [0.05, 0.02], [0.05, 0.08], [0.09, 0.11], [0.09, 0.2], [0.15, 0.25], [0.15, 0.3], [0, 0.32]], FILETE: Perfil = [[0, 0], [0.05, 0.02], [0.05, 0.1], [0.08, 0.13], [0.08, 0.17], [0, 0.18]];
/** Perfil exacto de `rep_imposta`, para sus esquinas, y lo que queda detrás de ella. */
export const CORTE_IMPOSTA: Perfil = [[0, 0], [0.052, 0], [0.076, 0.017], [0.076, 0.043], [0.115, 0.063], [0.115, 0.089], [0.087, 0.099], [0.087, 0.175], [0.143, 0.175], [0.173, 0.201], [0.181, 0.224], [0.214, 0.23], [0.23, 0.245], [0.23, 0.293], [0.219, 0.305], [0, 0.32]], FONDO_IMPOSTA: Perfil = [[0, 0.01], [0.04, 0.02], [0.07, 0.11], [0.07, 0.19], [0.18, 0.24], [0.18, 0.29], [0, 0.305]];
export const REMATE: Perfil = [[0, 0], [0.07, 0.03], [0.07, 0.3], [0.16, 0.36], [0.16, 0.5], [0.3, 0.56], [0.3, 0.72], [0, 0.76]];

/** Moldura corrida: extruye un perfil a lo largo del muro. Los extremos pueden ir a inglete. */
export function corrida(m: Masa, k: Marco, perfil: readonly (readonly [number, number, Color?])[], z: number, x0: number | ((f: number) => number), x1: number | ((f: number) => number), mat: Material, c: Color, { tapas = true, suerte = 0.2, canto = 0.35 } = {}) {
  const A = typeof x0 === 'number' ? () => x0 : x0, B = typeof x1 === 'number' ? () => x1 : x1, sale = Math.max(...perfil.map((p) => p[0])) || 1, tono = (f: number, baja: boolean) => (baja ? 0.42 : 0.62) + (baja ? 0.25 : 0.38) * (f / sale);
  for (let i = 1; i < perfil.length; i++) {
    const [f, h] = perfil[i - 1], [g, j, pinta] = perfil[i], baja = j - h < Math.abs(g - f) * 0.4 && g > f, t: Color = !pinta ? c : mat === 'canteria' ? [pinta[0] * c[0], pinta[1] * c[1], pinta[2] * c[2]] : pinta, l = Math.hypot(g - f, j - h) || 1, normal: P3 = [(k.uy * (j - h)) / l, (f - g) / l, (k.ux * (j - h)) / l];
    m.cara([k.p(A(f), z + h, f), k.p(B(f), z + h, f), k.p(B(g), z + j, g), k.p(A(g), z + j, g)], mat, t, { ao: [tono(f, baja), tono(f, baja), tono(g, baja), tono(g, baja)], suerte, canto: baja ? 0 : canto, normal });
    if (!tapas || j - h < 1e-4) continue; const o = { ao: 0.8, suerte, normal: [k.ux, 0, -k.uy] as P3 }, u = { ...o, normal: [-k.ux, 0, k.uy] as P3 };
    m.cara([k.p(B(f), z + h, f), k.p(B(f), z + h, 0), k.p(B(g), z + j, 0), k.p(B(g), z + j, g)], mat, t, o).cara([k.p(A(f), z + h, 0), k.p(A(f), z + h, f), k.p(A(g), z + j, g), k.p(A(g), z + j, 0)], mat, t, u);
  }
}
/** Une dos tramos en una esquina saliente siguiendo el perfil de la cornisa modelada, o el que se le pase. */
export function inglete(m: Masa, a: Marco, b: Marco, z: number, perfil: readonly (readonly [number, number, Color?])[] = CORTE, c = MIEL, mat: Material = 'piedra') {
  const cruz = a.ux * b.uy - a.uy * b.ux, cos = a.ux * b.ux + a.uy * b.uy, t = Math.tan(Math.atan2(cruz, cos) / 2); if (!(t > 0.02) || t > 2.5) return;
  corrida(m, a, perfil, z, () => a.largo, (f) => a.largo + f * t, mat, c, { tapas: false }); corrida(m, b, perfil, z, (f) => -f * t, () => 0, mat, c, { tapas: false });
}
/** Sólido de revolución: balaustres y copas. `r` y altura de abajo hacia arriba. */
function torno(m: Masa, [x, z, f]: P3, perfil: Perfil, lados: number, mat: Material, c: Color) { for (let i = 1; i < perfil.length; i++) for (let s = 0; s < lados; s++) { const a = (s / lados) * Math.PI * 2, b = ((s + 1) / lados) * Math.PI * 2, [r, h] = perfil[i - 1], [q, j] = perfil[i], P = (g: number, u: number, v: number): P3 => [x + Math.cos(g) * u, z + v, f + Math.sin(g) * u]; m.cara([P(b, r, h), P(a, r, h), P(a, q, j), P(b, q, j)], mat, c, { ao: 0.62 + 0.38 * Math.min(1, (r + q) * 4), suerte: 0.2, canto: 0.2 }); } }

const PARED = new Marco([0, 0], [1, 0]);
/** Vidrio con su cuarto detrás. */
const vidrio = (m: Masa, x0: number, x1: number, z0: number, z1: number, f: number, k = 1) => m.cara([PARED.p(x0, z0, f), PARED.p(x1, z0, f), PARED.p(x1, z1, f), PARED.p(x0, z1, f)], 'vidrio', BLANCO, { uv: [[x0 * k + 0.5, z0], [x1 * k + 0.5, z0], [x1 * k + 0.5, z1], [x0 * k + 0.5, z1]] });
/** Marco de madera: dos parales y dos travesaños. */
function bastidor(m: Masa, x0: number, x1: number, z0: number, z1: number, f: number, g: number, d: number, mat: Material = 'pintada', c = BLANCO) { const o = { ao: 0.8, canto: 0.14 }; for (const x of [x0 + g / 2, x1 - g / 2]) m.caja(PARED, [x, (z0 + z1) / 2, f], [g, z1 - z0, d], mat, c, o); for (const z of [z0 + g / 2, z1 - g / 2]) m.caja(PARED, [(x0 + x1) / 2, z, f], [x1 - x0 - g * 2, g, d], mat, c, o); }
/** Dos hojas y montante con vidrio: lo que comparten ventanas y puertas. */
function hojas(m: Masa, w: number, alto: number, corte: number, fina: boolean, bajo = 0) {
  const r = w / 2; vidrio(m, -r, r, 0, alto, -0.16); bastidor(m, -r, r, 0, alto, -0.11, 0.07, 0.12); m.caja(PARED, [0, corte, -0.1], [w, 0.09, 0.13], 'pintada', BLANCO, { ao: 0.85, canto: 0.12 });
  for (const s of [-1, 1]) { const a = s < 0 ? -r + 0.07 : 0.004, b = s < 0 ? -0.004 : r - 0.07; bastidor(m, a, b, 0.07, corte - 0.045, -0.11, 0.06, 0.07); if (bajo) { m.caja(PARED, [(a + b) / 2, 0.07 + bajo / 2, -0.12], [b - a, bajo, 0.05], 'pintada', BLANCO, { ao: 0.75, canto: 0.12 }); if (fina) m.caja(PARED, [(a + b) / 2, 0.07 + bajo / 2, -0.09], [b - a - 0.2, bajo - 0.2, 0.03], 'pintada', BLANCO, { ao: 0.95, canto: 0.12 }); } if (fina) for (const t of [0.36, 0.68]) m.caja(PARED, [(a + b) / 2, bajo + (corte - bajo) * t, -0.125], [b - a, 0.028, 0.04], 'pintada', BLANCO, { ao: 0.85 }); }
  if (fina) { m.caja(PARED, [0, (corte + alto) / 2, -0.125], [0.03, alto - corte, 0.04], 'pintada', BLANCO, { ao: 0.85 }); m.caja(PARED, [0.05, corte * 0.5, -0.06], [0.02, 0.14, 0.03], 'hierro', BRONCE, { ao: 0.9 }); }
}
/** Jambas en dos planos, la de afuera más baja. */
const jambas = (m: Masa, r: number, z0: number, z1: number, fina: boolean) => { for (const s of [-1, 1]) { m.caja(PARED, [s * (r + 0.09), (z0 + z1) / 2, 0.02], [0.18, z1 - z0, 0.12], 'piedra', MIEL, { ao: 0.9, canto: 0.55, suerte: 0.2 }); if (fina) m.caja(PARED, [s * (r + 0.135), (z0 + z1) / 2, 0.09], [0.07, z1 - z0, 0.03], 'piedra', CLARA, { ao: 1, canto: 0.7, suerte: 0.25 }); } };
function repisa(m: Masa, r: number, fina: boolean) { corrida(m, PARED, [[0, -0.13], [0.1, -0.11], [0.1, -0.06], [0.17, -0.04], [0.17, 0], [-0.1, 0.015]], 0, -r - 0.27, r + 0.27, 'piedra', CLARA, { canto: 0.6 }); if (fina) for (const s of [-1, 1]) m.caja(PARED, [s * (r + 0.1), -0.21, 0.05], [0.14, 0.18, 0.1], 'piedra', MIEL, { ao: 0.7, canto: 0.5, suerte: 0.2 }); }

const HACER: Record<string, (m: Masa, fina: boolean) => void> = {
  rep_ventana_recta: (m, fina) => { hojas(m, 1.2, 2.1, 1.5, fina); jambas(m, 0.6, 0, 2.1, fina); repisa(m, 0.6, fina); m.caja(PARED, [0, 2.2, 0.03], [1.56, 0.2, 0.14], 'piedra', MIEL, { ao: 0.85, canto: 0.4, suerte: 0.2 }); if (fina) m.caja(PARED, [0, 2.2, 0.12], [0.2, 0.26, 0.06], 'piedra', CLARA, { canto: 0.7, suerte: 0.22 }); corrida(m, PARED, [[0.02, 0], [0.12, 0.02], [0.12, 0.05], [0.2, 0.09], [0.24, 0.1], [0.24, 0.15], [0, 0.19]], 2.3, -0.88, 0.88, 'piedra', CLARA, { canto: 0.6 }); },
  rep_puerta_balcon: (m, fina) => { hojas(m, 1.2, 2.7, 2.05, fina, 0.62); jambas(m, 0.6, 0, 2.7, fina); m.caja(PARED, [0, 2.8, 0.03], [1.56, 0.2, 0.14], 'piedra', MIEL, { ao: 0.85, canto: 0.4, suerte: 0.2 }); for (const s of [-1, 1]) if (fina) corrida(m, PARED, [[0, 0], [0.07, 0.04], [0.07, 0.12], [0.16, 0.24], [0.16, 0.26]], 2.66, s * 0.72 - 0.06, s * 0.72 + 0.06, 'piedra', CLARA); corrida(m, PARED, [[0.02, 0], [0.14, 0.02], [0.14, 0.05], [0.22, 0.09], [0.27, 0.1], [0.27, 0.16], [0, 0.2]], 2.9, -0.92, 0.92, 'piedra', CLARA, { canto: 0.6 }); },
  rep_ventana_arco: (m, fina) => {
    const r = 0.6, z = 1.7, n = fina ? 14 : 8, P = (a: number, q: number, f: number): P3 => PARED.p(Math.cos(a) * q, z + Math.sin(a) * q, f), at = (i: number) => (i / n) * Math.PI; hojas(m, 1.2, 2.3, z, false); jambas(m, r, 0, z, fina); repisa(m, r, fina);
    // Rosca del arco, intradós y las enjutas que tapan las esquinas del hueco.
    for (let i = 0; i < n; i++) { const a = at(i), b = at(i + 1), su = (i * 0.37) % 1; m.cara([P(a, r, 0.08), P(a, r + 0.18, 0.08), P(b, r + 0.18, 0.08), P(b, r, 0.08)], 'piedra', MIEL, { ao: 0.95, canto: 0.5, suerte: 0.14 + su * 0.14 }).cara([P(a, r + 0.18, 0.08), P(a, r + 0.18, 0), P(b, r + 0.18, 0), P(b, r + 0.18, 0.08)], 'piedra', CLARA, { ao: 0.8, suerte: 0.2 }).cara([P(b, r, 0.08), P(b, r, -0.16), P(a, r, -0.16), P(a, r, 0.08)], 'piedra', MIEL, { ao: 0.6, suerte: 0.2 }); const lado = Math.cos((a + b) / 2) >= 0 ? 1 : -1, esq = PARED.p(lado * r, z + r, 0.001); m.cara([P(a, r, 0.001), esq, P(b, r, 0.001)], 'panete', BLANCO, { ao: 0.9 }); }
    if (n % 2 === 0) m.cara([PARED.p(-r, z + r, 0.001), PARED.p(0, z + r, 0.001), PARED.p(r, z + r, 0.001), PARED.p(0, z + r + 0.001, 0.001)], 'panete', BLANCO); m.caja(PARED, [0, z + r + 0.1, 0.09], [0.2, 0.34, 0.16], 'piedra', CLARA, { canto: 0.7, suerte: 0.22 });
  },
  rep_zocalo: (m, fina) => { const filas = [[0, 0.45, 0.5], [0.45, 0.32, 0.75]]; for (const [z, h, w] of filas) for (let x = -0.75; x < 0.74; x += w) m.caja(PARED, [x + w / 2, z + h / 2 - 0.004, 0.02], [w - 0.02, h - 0.022, 0.13], 'piedra', x < 0 ? CLARA : MIEL, { ao: z ? 0.95 : 0.72, canto: 0.6, suerte: 0.1 + ((x + 2) * 0.31 + z) % 0.5 }); corrida(m, PARED, [[0, 0], [0.11, 0.02], [0.13, 0.06], [0.08, 0.13], [0, 0.14]], 0.76, -0.75, 0.75, 'piedra', CLARA, { tapas: false, canto: 0.6 }); if (fina) { m.caja(PARED, [0, 0.42, 0.092], [0.34, 0.2, 0.012], 'liso', color('#1c1917')); for (let i = 0; i < 6; i++) m.caja(PARED, [-0.14 + i * 0.056, 0.42, 0.104], [0.014, 0.2, 0.014], 'hierro', HIERRO); } },
  rep_vitrina: (m, fina) => {
    vidrio(m, -1.2, 1.2, 0.45, 2.8, -0.24, 0.26); bastidor(m, -1.2, 1.2, 0, 2.8, -0.16, 0.09, 0.16); m.caja(PARED, [0, 2.14, -0.15], [2.4, 0.08, 0.16], 'pintada', BLANCO, { canto: 0.12 }).caja(PARED, [-0.4, 0.27, -0.2], [1.5, 0.42, 0.12], 'pintada', BLANCO, { ao: 0.7, canto: 0.12 });
    // Puerta del local a la derecha, con su barra.
    bastidor(m, 0.36, 1.12, 0.02, 2.1, -0.19, 0.08, 0.07); vidrio(m, 0.36, 1.12, 0.1, 0.5, -0.235); m.caja(PARED, [0.34, 1.08, -0.15], [0.07, 2.06, 0.14], 'pintada', BLANCO, { canto: 0.12 }); if (!fina) return; m.caja(PARED, [0.47, 1.1, -0.12], [0.03, 0.42, 0.03], 'hierro', BRONCE).caja(PARED, [-0.4, 0.27, -0.13], [1.34, 0.26, 0.03], 'pintada', BLANCO, { canto: 0.12 }); for (const x of [-0.8, -0.4, 0, 0.4, 0.8]) m.caja(PARED, [x, 2.45, -0.2], [0.03, 0.56, 0.05], 'pintada', BLANCO);
    // Mercancía en la vitrina: cajas y telas que se adivinan.
    for (let i = 0; i < 7; i++) m.caja(PARED, [-1 + i * 0.18, 0.6 + ((i * 7) % 5) * 0.03, -0.225], [0.13, 0.22 + ((i * 5) % 4) * 0.07, 0.02], i % 2 ? 'tela' : 'liso', color(['#b04a3a', '#d9b45a', '#3f6f7f', '#efe3c8', '#6a3f5c', '#5f8a5a', '#c9783f'][i]), { ao: 0.6 });
  },
  rep_persiana: (m, fina) => { const n = fina ? 24 : 9, h = 2.62 / n; for (let i = 0; i < n; i++) m.cara([PARED.p(-1.2, i * h, -0.13), PARED.p(1.2, i * h, -0.13), PARED.p(1.2, i * h + h * 0.75, -0.1), PARED.p(-1.2, i * h + h * 0.75, -0.1)], 'liso', color('#d2cdbf'), { ao: [0.5, 0.5, 0.9, 0.9], canto: 0.4 }).cara([PARED.p(-1.2, i * h + h * 0.75, -0.1), PARED.p(1.2, i * h + h * 0.75, -0.1), PARED.p(1.2, (i + 1) * h, -0.13), PARED.p(-1.2, (i + 1) * h, -0.13)], 'liso', color('#bdb8ab'), { ao: 0.8 }); m.caja(PARED, [0, 2.7, -0.06], [2.4, 0.24, 0.24], 'pintada', BLANCO, { ao: 0.8, canto: 0.12 }); for (const s of [-1, 1]) m.caja(PARED, [s * 1.17, 1.3, -0.08], [0.07, 2.62, 0.1], 'hierro', HIERRO, { ao: 0.8 }); if (fina) m.caja(PARED, [0, 0.14, -0.075], [0.16, 0.05, 0.04], 'hierro', BRONCE); },
  rep_portada: (m, fina) => {
    // Portón de madera con tableros, montante de abanico y pilastras con entablamento.
    vidrio(m, -1.1, 1.1, 2.4, 3.2, -0.22, 0.28); m.caja(PARED, [0, 2.4, -0.16], [2.2, 0.12, 0.18], 'pintada', BLANCO, { canto: 0.12 }); bastidor(m, -1.1, 1.1, 2.4, 3.2, -0.18, 0.07, 0.1); for (const s of [-1, 1]) { m.caja(PARED, [s * 0.55, 1.18, -0.22], [1.09, 2.36, 0.08], 'pintada', BLANCO, { ao: 0.78, canto: 0.12 }); for (const [z, h] of fina ? [[0.42, 0.56], [1.18, 0.7], [1.96, 0.56]] : [[1.18, 1.9]]) m.caja(PARED, [s * 0.55, z, -0.17], [0.78, h, 0.05], 'pintada', BLANCO, { ao: 0.92, canto: 0.12 }).caja(PARED, [s * 0.55, z, -0.14], [0.5, h - 0.24, 0.03], 'pintada', BLANCO, { canto: 0.12 }); if (fina) m.caja(PARED, [s * 0.14, 1.14, -0.13], [0.05, 0.22, 0.06], 'hierro', BRONCE); }
    if (fina) for (let i = 1; i < 6; i++) { const a = (i / 6) * Math.PI, d = [Math.cos(a), Math.sin(a)], q: P3[] = [[-d[1] * 0.018, d[0] * 0.018], [d[1] * 0.018, -d[0] * 0.018]].flatMap(([u, v]) => [PARED.p(u + d[0] * 0.12, 2.46 + v + d[1] * 0.12, -0.17), PARED.p(u + d[0] * 0.74, 2.46 + v + d[1] * 0.74, -0.17)]); m.cara([q[2], q[3], q[1], q[0]], 'pintada', BLANCO, { normal: [0, 0, 1] }); }
    for (const s of [-1, 1]) { const x = s * 1.36; m.caja(PARED, [x, 1.62, 0.06], [0.42, 3.24, 0.2], 'piedra', MIEL, { ao: 0.9, canto: 0.5, suerte: 0.2 }).caja(PARED, [x, 0.3, 0.09], [0.5, 0.6, 0.24], 'piedra', CLARA, { ao: 0.8, canto: 0.6, suerte: 0.22 }); if (fina) m.caja(PARED, [x, 1.78, 0.165], [0.2, 2.1, 0.03], 'piedra', CLARA, { canto: 0.6, suerte: 0.26 }); corrida(m, PARED, [[0.16, 0], [0.22, 0.05], [0.22, 0.12], [0, 0.14]], 3.08, x - 0.26, x + 0.26, 'piedra', CLARA); }
    corrida(m, PARED, [[0, 0], [0.16, 0.01], [0.16, 0.16], [0.24, 0.2], [0.24, 0.26], [0.36, 0.33], [0.4, 0.34], [0.4, 0.42], [0, 0.47]], 3.22, -1.66, 1.66, 'piedra', MIEL, { canto: 0.5 }); m.caja(PARED, [0, 3.34, 0.17], [0.34, 0.42, 0.16], 'piedra', CLARA, { canto: 0.7, suerte: 0.22 }); m.caja(PARED, [0, -0.08, 0.1], [2.5, 0.16, 0.66], 'piedra', CLARA, { ao: 0.8, canto: 0.6, suerte: 0.2 });
  },
  rep_balaustrada: (m, fina) => { m.caja(PARED, [0, 0.07, -0.14], [1.5, 0.14, 0.26], 'piedra', MIEL, { ao: 0.75, canto: 0.5, suerte: 0.2 }); corrida(m, new Marco([0, 0.27], [1, 0.27]), [[0, 0], [0.26, 0], [0.29, 0.04], [0.29, 0.09], [0.24, 0.13], [0, 0.14]], 0.78, -0.75, 0.75, 'piedra', CLARA, { tapas: false, canto: 0.6 }); for (let i = 0; i < 5; i++) torno(m, [-0.6 + i * 0.3, 0.14, -0.14], fina ? [[0.07, 0], [0.07, 0.05], [0.045, 0.08], [0.09, 0.22], [0.085, 0.3], [0.04, 0.46], [0.065, 0.52], [0.065, 0.64]] : [[0.06, 0], [0.09, 0.24], [0.04, 0.46], [0.065, 0.64]], fina ? 10 : 5, 'piedra', CLARA); },
  // Costado del balcón corrido: arranca en el muro y muere contra la baranda.
  rep_balcon_cabo: (m, fina) => { const c = { ao: 0.9, canto: 0.3 }, f = 0.245; m.caja(PARED, [0, 0.963, f], [0.062, 0.05, 0.49], 'hierro', HIERRO, c); for (const z of [0.082, 0.19, 0.85]) m.caja(PARED, [0, z, f], [0.028, 0.026, 0.49], 'hierro', HIERRO, c); for (const y of fina ? [0.03, 0.135, 0.355, 0.46] : [0.03, 0.245]) m.caja(PARED, [0, 0.48, y], [0.024, 0.93, 0.024], 'hierro', HIERRO, c); if (!fina) return; m.caja(PARED, [0, 0.52, 0.245], [0.02, 0.66, 0.02], 'hierro', HIERRO, c).caja(PARED, [0, 0.52, 0.245], [0.05, 0.1, 0.08], 'hierro', HIERRO, c); },
  rep_copa: (m, fina) => { m.caja(PARED, [0, 0.13, 0], [0.5, 0.26, 0.5], 'piedra', MIEL, { ao: 0.85, canto: 0.6, suerte: 0.2 }); torno(m, [0, 0.26, 0], fina ? [[0.16, 0], [0.16, 0.05], [0.07, 0.11], [0.07, 0.17], [0.2, 0.28], [0.27, 0.44], [0.25, 0.54], [0.29, 0.58], [0.29, 0.62], [0.16, 0.66], [0.12, 0.74], [0.05, 0.8], [0, 0.88]] : [[0.16, 0], [0.07, 0.14], [0.27, 0.44], [0.28, 0.62], [0.1, 0.74], [0, 0.88]], fina ? 14 : 7, 'piedra', CLARA); },
};
/** Toldo de lona rayada con faldón de picos y brazos de hierro. */
export function toldo(m: Masa, k: Marco, x: number, z: number, tono: Color) {
  const n = 12, w = 2.5 / n, crema = color('#f2e8d2'); for (let i = 0; i < n; i++) { const a = x - 1.25 + i * w, b = a + w, c = i % 2 ? crema : tono, su = (i % 2) * 0.1 + 0.4; m.cara([k.p(a, z - 0.4, 1.1), k.p(b, z - 0.4, 1.1), k.p(b, z, 0.05), k.p(a, z, 0.05)], 'tela', c, { ao: 1, suerte: su }).cara([k.p((a + b) / 2, z - 0.6, 1.1), k.p(b, z - 0.54, 1.1), k.p(b, z - 0.4, 1.1), k.p(a, z - 0.4, 1.1), k.p(a, z - 0.54, 1.1)], 'tela', c, { ao: 0.9, suerte: su }); }
  for (const s of [-1, 1]) m.caja(k, [x + s * 1.22, z - 0.41, 0.57], [0.025, 0.025, 1.06], 'hierro', HIERRO);
}
/** Cuarto de máquinas y tanque para las azoteas. */
export function azotea(m: Masa, k: Marco, x: number, f: number, z: number, azar: () => number) { const w = 2 + azar() * 1.4, h = 1.9 + azar() * 0.7; m.caja(k, [x, z + h / 2, f], [w, h, w * 0.9], 'panete', color('#c7bda8'), { ao: 0.9, canto: 0.5 }).caja(k, [x, z + h + 0.06, f], [w + 0.24, 0.12, w * 0.9 + 0.24], 'piedra', LOSETA, { ao: 0.9 }); }

/** Completa el kit con lo que falte. Dice qué piezas quedaron de suplente. */
export function completar(kit: Kit): string[] {
  const van = Object.keys(HACER).filter((n) => !kit.formas.has(n)); for (const n of van) { const [a, b] = [true, false].map((fina): THREE.BufferGeometry => { const m = new Masa(); HACER[n](m, fina); return m.geometria(); }); kit.formas.set(n, { a, b }); } return van;
}
