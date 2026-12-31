// Estaciones de TransMilenio: vagones de techo bajo a dos aguas sobre plataforma, puente descubierto entre ellos, torniquetes y rampa. Se puede entrar.
// Las medidas generales (alero, cerchas cada cuatro metros, muro retirado del borde, franja del color de la troncal) vienen del simulador de TransMilenio, dibujadas de nuevo con estos materiales.
import * as THREE from 'three';
import { dress } from '../arte/aire.ts';
import type { Farol } from '../arte/detalle.ts';
import { CONVERSA, DE_PIE, type Quien, type Quieto, type Hacer } from '../arte/gente.ts';
import { cristal } from '../arte/materia.ts';
import type { Collider } from '../mundo/ciudad.ts';
import { dado } from '../mundo/lote.ts';
import type { Plan, Point, Ring } from '../mundo/plano.ts';
import { estacionesDeBus, FIN, RAMPA } from '../mundo/transmi.ts';
import { color, Marco, Masa, Tanda, type Color, type Kit, type Reparto } from './kit.ts';
import type { Pintura } from './pintura.ts';
import { cilindro, losa, plano, viga, type P3 } from './trazos.ts';

/** Media plataforma, alto del andén, alero y caballete sobre el andén, y largo de cada módulo. */
const W = 2.62, ALTO = 0.95, ALERO = 3.256, SUBE = 0.34, VUELO = 0.37, M = 4, MURO = 0.3, PASO = 1.55;
const ALUMINIO = color('#b9b9b2'), CUBIERTA = color('#b9c0bf'), OSCURO = color('#4f5354'), HIERRO = color('#666a69'), PERFIL = color('#918f88'), CEMENTO = color('#b3b6b0'), LOSETA = color('#c6c4bc'), NEGRO = color('#23282b'), AMARILLO = color('#e6b23a'), CAL = color('#dfe1db'), BOMBILLO = color('#fff1d2');
type Lado = 1 | -1;
/** Marco del muro de un lado: `x` corre a lo largo, `z` sube desde el andén y `f` sale hacia la calle desde el borde. */
const lado = (s: Lado, l = M) => (s > 0 ? new Marco([-l / 2, -W], [l / 2, -W]) : new Marco([l / 2, W], [-l / 2, W]));

/** Cercha: par, cuerda y celosía, con sus postes. Va en el borde de cada módulo. */
function cercha(m: Masa, x: number, fino: boolean) {
  for (const s of [1, -1] as Lado[]) {
    const k = lado(s), u = s > 0 ? x + M / 2 : M / 2 - x, c = -W, e = VUELO - 0.03;
    viga(m, k, u, [ALERO - 0.02, e], [ALERO + SUBE - 0.02, c], 0.1, 0.13, 'aluminio', OSCURO); if (!fino) { m.caja(k, [u, 1.62, -MURO - 0.02], [0.11, 3.24, 0.12], 'aluminio', PERFIL); continue; }
    viga(m, k, u, [ALERO - 0.4, -0.09], [ALERO + SUBE - 0.36, c], 0.075, 0.075, 'aluminio', HIERRO, { ao: 0.75 });
    const n = 4; for (let i = 0; i < n; i++) { const a = i / n, b = (i + 1) / n, y = (t: number, bajo: boolean) => ALERO + SUBE * t - (bajo ? 0.4 : 0.06), f = (t: number) => -0.09 + (c + 0.09) * t, p: [number, number] = [y(a, i % 2 === 0), f(a)], q: [number, number] = [y(b, i % 2 !== 0), f(b)]; if (p[0] < q[0]) viga(m, k, u, p, q, 0.045, 0.045, 'aluminio', ALUMINIO, { ao: 0.75 }); else viga(m, k, u, q, p, 0.045, 0.045, 'aluminio', ALUMINIO, { ao: 0.75 }); }
    // Poste con su cartela y su platina.
    m.caja(k, [u, 1.62, -MURO - 0.02], [0.11, 3.24, 0.12], 'aluminio', PERFIL, { canto: 0.4 }).caja(k, [u, 0.015, -MURO - 0.02], [0.24, 0.03, 0.24], 'aluminio', HIERRO, { canto: 0.4 }); viga(m, k, u, [2.42, -MURO - 0.06], [ALERO - 0.05, 0.16], 0.06, 0.07, 'aluminio', HIERRO);
    for (const y of [2.45, 2.62]) for (const d of [-0.03, 0.03]) m.caja(k, [u + d, y, -MURO + 0.045], [0.02, 0.02, 0.012], 'aluminio', NEGRO);
  }
}
/** Plataforma de un módulo: losetas, franja de precaución, labio con caucho y cuerpo de concreto metido hacia adentro. */
function anden(m: Masa, l: number, fino: boolean) {
  const k = lado(1, l), n = fino ? 7 : 1, p = fino ? Math.round(l / 0.66) : 1, w = (W * 2 - 0.9) / n; for (let i = 0; i < n; i++) for (let j = 0; j < p; j++) { const g = 0.93 + (((i * 0.618 + j * 0.382) * 7.3) % 1) * 0.12, h = l / p; losa(m, k, j * h + (fino ? 0.006 : 0), (j + 1) * h - (fino ? 0.006 : 0), -W * 2 + 0.45 + i * w + (fino ? 0.006 : 0), -W * 2 + 0.45 + (i + 1) * w - (fino ? 0.006 : 0), 0, 'concreto', [LOSETA[0] * g, LOSETA[1] * g, LOSETA[2] * g], { ao: 0.95, suerte: (i * 0.37 + j * 0.61) % 1 }); }
  if (fino) losa(m, k, 0, l, -W * 2 + 0.4, -0.4, -0.006, 'concreto', NEGRO, { ao: 0.6 });
  for (const s of [1, -1] as Lado[]) {
    const c = lado(s, l); losa(m, c, 0, l, -0.45, -0.12, 0.001, 'liso', AMARILLO, { ao: 0.95, canto: 0.2 }); losa(m, c, 0, l, -0.12, 0, 0, 'concreto', CEMENTO, { ao: 1, canto: 0.5 });
    if (fino) for (let j = 0; j < l / 0.1 - 0.5; j++) for (const f of [-0.36, -0.28, -0.2]) losa(m, c, 0.03 + j * 0.1, 0.075 + j * 0.1, f - 0.022, f + 0.022, 0.007, 'liso', [AMARILLO[0] * 0.8, AMARILLO[1] * 0.8, AMARILLO[2] * 0.8], { canto: 0.6 });
    plano(m, c, 0, l, -0.27, 0, 0, 'concreto', CEMENTO, { ao: [0.6, 0.6, 1, 1], canto: 0.3 }); losa(m, c, 0, l, -0.3, 0, -0.27, 'concreto', CEMENTO, { ao: 0.4 }, true); plano(m, c, 0, l, -2.6, -0.27, -0.3, 'concreto', [0.27, 0.28, 0.26], { ao: [0.5, 0.5, 0.55, 0.55] });
    m.caja(c, [l / 2, -0.1, 0.02], [l, 0.12, 0.045], 'liso', NEGRO, { canto: 0.3 }); if (fino) for (let j = 0; j < l / M; j++) for (const d of [1, 3]) m.caja(c, [j * M + d, -1.05, -0.24], [0.16, 1.5, 0.12], 'concreto', [0.33, 0.34, 0.32], { ao: 0.6 });
  }
}
/** Techo de un módulo: lámina engargolada, caballete translúcido, canaleta, alero y las dos hileras de lámparas. */
function techo(m: Masa, fino: boolean) {
  const claro = 0.5, H = W + VUELO, y = (f: number) => ALERO + SUBE * (1 - (W + f) / H) + 0.05; for (const s of [1, -1] as Lado[]) {
    const k = lado(s), P = (x: number, f: number, d = 0): P3 => k.p(x, y(f) + d, f), a = VUELO, b = -W + claro; m.cara([P(0, a), P(M, a), P(M, b), P(0, b)], 'aluminio', CUBIERTA, { ao: 1, uv: [[0, 0], [M, 0], [M, a - b], [0, a - b]] }).cara([P(0, b, -0.07), P(M, b, -0.07), P(M, a, -0.07), P(0, a, -0.07)], 'aluminio', CAL, { ao: [0.82, 0.82, 0.95, 0.95], luz: 0.03 });
    if (fino) for (let i = 0; i < 9; i++) { const x = 0.25 + i * 0.5 - 0.25 + (i === 8 ? -0.02 : 0.02); m.cara([P(x - 0.016, a, 0.045), P(x + 0.016, a, 0.045), P(x + 0.016, b, 0.045), P(x - 0.016, b, 0.045)], 'aluminio', CAL, { canto: 0.8 }).cara([P(x + 0.016, a), P(x + 0.016, b), P(x + 0.016, b, 0.045), P(x + 0.016, a, 0.045)].reverse() as P3[], 'aluminio', PERFIL, { ao: 0.8 }).cara([P(x - 0.016, b), P(x - 0.016, a), P(x - 0.016, a, 0.045), P(x - 0.016, b, 0.045)].reverse() as P3[], 'aluminio', PERFIL, { ao: 0.8 }); }
    m.cara([P(0, b, 0.03), P(M, b, 0.03), k.p(M, ALERO + SUBE + 0.13, -W), k.p(0, ALERO + SUBE + 0.13, -W)], 'liso', [0.6, 0.68, 0.66], { canto: 0.2, luz: 0.05 }).cara([k.p(0, ALERO + SUBE, -W), k.p(M, ALERO + SUBE, -W), P(M, b, -0.05), P(0, b, -0.05)], 'liso', [0.72, 0.8, 0.8], { luz: 0.1 });
    // Canaleta y alero pintado.
    m.caja(k, [M / 2, ALERO - 0.03, VUELO + 0.05], [M, 0.21, 0.1], 'aluminio', OSCURO, { canto: 0.5 }); m.caja(k, [M / 2, ALERO - 0.115, VUELO + 0.102], [M, 0.035, 0.008], 'metal', [0.95, 0.95, 0.95], { canto: 0.2 });
    m.caja(k, [M / 2, ALERO - 0.24, -0.62], [M - 0.17, 0.07, 0.24], 'aluminio', PERFIL).caja(k, [M / 2, ALERO - 0.283, -0.62], [M - 0.32, 0.03, 0.17], 'luz', BOMBILLO, { ao: 1, luz: 0.55 });
    if (fino) for (const x of [0.6, M - 0.6]) m.caja(k, [x, ALERO - 0.1, -0.62], [0.02, 0.22, 0.02], 'aluminio', HIERRO);
  }
}
/** Muro de un lado: marco de aluminio, franja del color de la troncal y, según el módulo, dos puertas corredizas o paños con celosía al pie. */
function muro(m: Masa, puertas: boolean, fino: boolean) {
  for (const s of [1, -1] as Lado[]) {
    const k = lado(s), f = -MURO, barra = (x: number, z: number, w: number, h: number, d = 0.07, c: Color = ALUMINIO, ff = f) => m.caja(k, [x, z, ff], [w, h, d], 'aluminio', c, { canto: 0.35 });
    // Dintel, riel de las puertas, antetecho y canto rojo.
    barra(M / 2, 2.31, M, 0.21, 0.2, PERFIL); barra(M / 2, 2.44, M, 0.06, 0.13, OSCURO); barra(M / 2, 3.12, M, 0.06, 0.08, PERFIL); if (fino) for (const x of [1, 2, 3]) barra(x, 2.78, 0.04, 0.64, 0.06, PERFIL);
    const banda = (a: number, b: number) => { for (const d of [0.045, -0.045]) m.caja(k, [(a + b) / 2, 1.075, f + d], [b - a, 0.15, 0.012], 'aluminio', CAL).caja(k, [(a + b) / 2, 1.075, f + d * 1.2], [b - a, 0.108, 0.012], 'metal', [0.95, 0.95, 0.95], { canto: 0.1 }); };
    const pano = (a: number, b: number) => { barra((a + b) / 2, 0.08, b - a, 0.15, 0.1, HIERRO); barra((a + b) / 2, 0.98, b - a, 0.05); if (fino) for (let i = 0; i < 9; i++) m.caja(k, [(a + b) / 2, 0.2 + i * 0.086, f], [b - a, 0.052, 0.022], 'aluminio', i % 2 ? ALUMINIO : PERFIL, { ao: 0.85, canto: 0.5 }); else for (const g of [1, -1]) { const c = g > 0 ? k : k; plano(m, c, a, b, 0.15, 0.96, f + 0.012 * g, 'aluminio', PERFIL, { ao: 0.8 }); } banda(a, b); for (const x of [a, b]) barra(x, 1.15, 0.06, 2.2); };
    if (!puertas) { pano(0.06, M / 3); pano(M / 3, (M * 2) / 3); pano((M * 2) / 3, M - 0.06); continue; }
    // Puertas: jambas negras, cuatro hojas y su umbral de acero.
    for (const c of [1.06, 2.94]) { for (const d of [-0.76, 0.76]) barra(c + d, 1.1, 0.075, 2.2, 0.16, OSCURO); m.caja(k, [c, 0.012, f + 0.1], [1.46, 0.02, 0.3], 'aluminio', ALUMINIO, { canto: 0.6 }); for (const h of [-0.365, 0.365]) { const x = c + h, g = f + (h > 0 ? 0.012 : -0.012); for (const e of [-0.345, 0.345]) m.caja(k, [x + e, 1.11, g], [0.045, 2.14, 0.045], 'aluminio', e * h < 0 ? NEGRO : ALUMINIO, { canto: 0.3 }); for (const z of [0.09, 2.15]) m.caja(k, [x, z, g], [0.68, z < 1 ? 0.14 : 0.07, 0.045], 'aluminio', ALUMINIO, { canto: 0.4 }); if (fino) { for (const e of [0.03, -0.03]) m.caja(k, [x, 1.075, g + e], [0.64, 0.07, 0.006], 'metal', [0.95, 0.95, 0.95]); m.caja(k, [x - Math.sign(h) * 0.24, 1.32, g + 0.034], [0.022, 0.3, 0.022], 'aluminio', CAL, { canto: 0.8 }); } }
      if (fino) m.caja(k, [c, 2.31, f + 0.11], [0.3, 0.09, 0.02], 'liso', NEGRO).caja(k, [c, 2.31, f + 0.122], [0.05, 0.035, 0.006], 'luz', color('#7be08a'), { ao: 1, luz: 0.6 }); }
    for (const [a, b] of [[0.06, 0.26], [1.86, 2.14], [3.74, M - 0.06]]) { barra((a + b) / 2, 1.1, b - a, 2.2, 0.06, PERFIL); banda(a, b); }
  }
}
/** Vidrios de un módulo, en las mismas coordenadas: van aparte porque se ve a través de ellos. */
function vidriera(puertas: boolean): [Lado, number, number, number, number, number][] {
  const out: [Lado, number, number, number, number, number][] = []; for (const s of [1, -1] as Lado[]) { out.push([s, 0.06, M - 0.06, 2.47, 3.1, -MURO]); if (puertas) for (const c of [1.06, 2.94]) for (const h of [-0.365, 0.365]) out.push([s, c + h - 0.33, c + h + 0.33, 0.15, 2.12, -MURO + (h > 0 ? 0.012 : -0.012)]); else out.push([s, 0.06, M - 0.06, 1.0, 2.2, -MURO]); } return out;
}
/** Baranda del puente descubierto. */
function baranda(m: Masa, l: number, f: number, fino: boolean, w = W) {
  for (const s of [1, -1] as Lado[]) {
    const k = s > 0 ? new Marco([-l / 2, -w], [l / 2, -w]) : new Marco([l / 2, w], [-l / 2, w]), n = Math.max(1, Math.round(l / 1.6)); for (let i = 0; i <= n; i++) m.caja(k, [Math.min(l - 0.03, Math.max(0.03, (i * l) / n)), 0.56, f], [0.06, 1.12, 0.08], 'aluminio', OSCURO, { canto: 0.4 });
    for (const h of [0.2, 0.71]) m.caja(k, [l / 2, h, f], [l, 0.045, 0.05], 'aluminio', PERFIL, { canto: 0.5 }); m.caja(k, [l / 2, 1.13, f], [l, 0.06, 0.075], 'aluminio', CAL, { canto: 0.7 });
    if (fino) for (let j = 0; j < 7; j++) m.caja(k, [l / 2, 0.28 + j * 0.115, f], [l, 0.03, 0.014], 'aluminio', ALUMINIO, { ao: 0.9, canto: 0.5 });
  }
}
/** Hastial: el testero abierto del vagón con su marco y la caja del letrero. */
function cabo(m: Masa, fino: boolean) {
  cercha(m, 0, true); const k = new Marco([0, W], [0, -W]), a = MURO + 0.05, b = W * 2 - a; m.caja(k, [W, 2.56, 0], [b - a, 0.46, 0.14], 'aluminio', OSCURO, { canto: 0.4 }); m.caja(k, [W, 2.81, 0], [b - a, 0.03, 0.17], 'metal', [0.95, 0.95, 0.95]);
  if (fino) for (const x of [a + 0.4, b - 0.4]) m.caja(k, [x, 3.0, 0], [0.04, 0.4, 0.04], 'aluminio', HIERRO);
}
/** Portal de entrada: marquesina, muros de vidrio y mapa. */
function entrada(m: Masa, l: number, fino: boolean) {
  for (const s of [1, -1] as Lado[]) { const k = lado(s, l); for (const x of [0.05, l / 2, l - 0.05]) m.caja(k, [x, 1.45, -MURO], [0.1, 2.9, 0.1], 'aluminio', OSCURO, { canto: 0.4 }); m.caja(k, [l / 2, 0.08, -MURO], [l, 0.15, 0.1], 'aluminio', HIERRO).caja(k, [l / 2, 1.075, -MURO], [l, 0.12, 0.05], 'metal', [0.95, 0.95, 0.95]).caja(k, [l / 2, 2.86, -MURO], [l, 0.09, 0.12], 'aluminio', PERFIL); }
  const c = lado(1, l); m.caja(c, [l / 2, 3.03, -W], [l + 0.9, 0.17, W * 2 + 0.5], 'aluminio', ALUMINIO, { canto: 0.4 }).caja(c, [l / 2, 3.03, -W], [l + 0.98, 0.1, W * 2 + 0.58], 'metal', [0.95, 0.95, 0.95], { canto: 0.3 }); for (const f of [-W + 1.1, -W - 1.1]) m.caja(c, [l / 2, 2.93, f], [l - 0.6, 0.03, 0.2], 'luz', BOMBILLO, { ao: 1, luz: 0.6 });
  if (fino) for (const x of [0.2, l * 0.5, l - 0.2]) m.caja(c, [x, 2.93, -W], [0.08, 0.06, W * 2 - 0.4], 'aluminio', PERFIL);
}
/** Un tramo de rampa: concreto, bordillo y pasamanos doble. */
function rampa(m: Masa, l: number, fino: boolean) {
  const k = new Marco([-l / 2, -PASO], [l / 2, -PASO]); losa(m, k, 0, l, -PASO * 2, 0, 0, 'concreto', CEMENTO, { ao: 0.97 }); if (fino) for (let j = 0; j < l / 0.31; j++) losa(m, k, j * 0.31, j * 0.31 + 0.03, -PASO * 2 + 0.2, -0.2, 0.004, 'concreto', [0.42, 0.43, 0.41], { ao: 0.8 });
  for (const s of [1, -1] as Lado[]) { const c = s > 0 ? k : new Marco([l / 2, PASO], [-l / 2, PASO]); plano(m, c, 0, l, -1.3, 0, 0, 'concreto', CEMENTO, { ao: [0.55, 0.55, 0.95, 0.95] }); m.caja(c, [l / 2, 0.05, -0.06], [l, 0.1, 0.12], 'concreto', CEMENTO, { canto: 0.5 }).caja(c, [l / 2, 0.102, -0.06], [l, 0.008, 0.12], 'liso', AMARILLO); }
  baranda(m, l, -0.06, fino, PASO);
}
const FORMAS: Record<string, (m: Masa, fino: boolean) => void> = { tm_anden: (m, f) => anden(m, M, f), tm_techo: (m, f) => { techo(m, f); cercha(m, -M / 2, f); }, tm_puertas: (m, f) => muro(m, true, f), tm_panos: (m, f) => muro(m, false, f), tm_baranda: (m, f) => baranda(m, M, -0.16, f), tm_cabo: cabo, tm_entrada: (m, f) => entrada(m, 5, f), tm_rampa: (m, f) => rampa(m, RAMPA / 3, f) };
export const ALCANCES_TRANSMI = { ...Object.fromEntries(Object.keys(FORMAS).map((n) => [n, { cerca: 34, lejos: n === 'tm_techo' || n === 'tm_anden' ? 1300 : 420, sombra: true }])), est_torniquetes: { cerca: 22, lejos: 90, sombra: false }, est_taquilla: { cerca: 22, lejos: 160, sombra: true }, est_totem: { cerca: 24, lejos: 420, sombra: true } };

/** Los tres muebles de un juego de torniquetes: entre uno y otro se pasa, por encima no. */
export const torniquetes = (k: Marco, x: number, z: number): Collider[] => [-1.34, -0.34, 0.66].map((c) => ({ ring: [k.planta(x + c - 0.05, -0.43), k.planta(x + c + 0.05, -0.43), k.planta(x + c + 0.05, 0.43), k.planta(x + c - 0.05, 0.43)], top: z + 1.05 }));
/** Letreros de toda la red en una sola lámina: nombre de cada estación, tableros de destino y el mapa. */
export function rotulos(plan: Plan, nombres: { nombre: string; linea: string; tinta: string }[]) {
  const c = document.createElement('canvas'), A = 2048, B = 3072, g = c.getContext('2d')!; c.width = A; c.height = B; g.fillStyle = '#1b2227'; g.fillRect(0, 0, A, B); const sitio = new Map<string, [number, number, number, number]>(), guarda = (n: string, x: number, y: number, w: number, h: number) => sitio.set(n, [(x + 1) / A, 1 - (y + h - 1) / B, (x + w - 1) / A, 1 - (y + 1) / B]);
  g.textBaseline = 'middle'; nombres.forEach(({ nombre, linea, tinta }, i) => { const x = (i % 2) * 1024, y = Math.floor(i / 2) * 64; g.fillStyle = '#1d252b'; g.fillRect(x, y, 1024, 64); g.fillStyle = tinta; g.fillRect(x, y + 57, 1024, 7); g.beginPath(); g.arc(x + 40, y + 29, 23, 0, 7); g.fill(); g.fillStyle = '#fff'; g.textAlign = 'center'; g.font = '700 32px "Helvetica Neue", Arial, sans-serif'; g.fillText(linea, x + 40, y + 31); g.textAlign = 'left'; g.font = '600 42px "Helvetica Neue", Arial, sans-serif'; g.fillText(nombre, x + 80, y + 31, 900); guarda(`n:${linea}:${nombre}`, x, y, 1024, 64); if (!sitio.has(`s:${linea}`)) guarda(`s:${linea}`, x + 8, y + 1, 64, 56);
    // El mismo nombre para el tótem, que se lee de abajo hacia arriba.
    if (i >= 52) return; const a = 896 + (i % 4) * 288, b = 2304 + Math.floor(i / 4) * 58; g.fillStyle = '#efe7d2'; g.fillRect(a, b, 288, 58); g.fillStyle = tinta; g.fillRect(a, b, 14, 58); g.fillStyle = '#22292d'; g.font = '700 33px "Helvetica Neue", Arial, sans-serif'; g.fillText(nombre, a + 28, b + 31, 246); guarda(`t:${linea}:${nombre}`, a, b, 288, 58); });
  const DESTINOS = ['B74  Portal Norte      2 min', 'H75  Portal Usme      5 min', 'K86  Portal El Dorado   3 min', 'G43  Portal Sur        8 min', 'C15  Portal Suba      4 min', 'D22  Portal 80        1 min']; DESTINOS.forEach((t, i) => { const x = (i % 2) * 1024, y = 2112 + Math.floor(i / 2) * 64; g.fillStyle = '#0b0d0e'; g.fillRect(x, y, 1024, 64); g.fillStyle = '#ffab2e'; g.font = '700 40px Menlo, monospace'; g.fillText(t.replace(/ {3,}/, '   '), x + 22, y + 33, 980); guarda(`d:${i}`, x, y, 1024, 64); });
  g.save(); g.globalCompositeOperation = 'multiply'; g.fillStyle = 'rgba(20,16,10,.55)'; for (let x = 0; x < A; x += 6) g.fillRect(x, 2112, 1.6, 192); for (let y = 2112; y < 2304; y += 6) g.fillRect(0, y, A, 1.6); g.restore();
  // Mapa de la red, con la ciudad tal como quedó.
  { const x = 0, y = 2304, w = 640, h = 768; g.fillStyle = '#f2f1ea'; g.fillRect(x, y, w, h); g.fillStyle = '#c62b2b'; g.fillRect(x, y, w, 62); g.fillStyle = '#fff'; g.font = '700 36px "Helvetica Neue", Arial, sans-serif'; g.fillText('Mapa de la red', x + 24, y + 33); const ejes = new Map(plan.avenues.map((a) => [a.id, a.line])), P = (p: Point): Point => [x + 330 + p[0] * 0.088, y + 440 - p[1] * 0.088]; g.lineJoin = g.lineCap = 'round'; for (const paso of [0, 1]) for (const l of plan.lines) for (const r of l.trazado ? [l.trazado] : (l.ejes ?? []).map((e) => ejes.get(e)!)) { g.strokeStyle = paso ? l.color : '#fff'; g.lineWidth = paso ? 7 : 11; g.beginPath(); r.forEach((p, i) => { const q = P(p); if (i) g.lineTo(...q); else g.moveTo(...q); }); g.save(); g.beginPath(); g.rect(x, y + 62, w, h - 62); g.clip(); g.beginPath(); r.forEach((p, i) => { const q = P(p); if (i) g.lineTo(...q); else g.moveTo(...q); }); g.stroke(); g.restore(); } for (const l of plan.lines) for (const s of l.paradas) { const [a, b] = P(s.pos); if (b < y + 70 || b > y + h - 8) continue; g.fillStyle = '#fff'; g.strokeStyle = '#2a3136'; g.lineWidth = 2.4; g.beginPath(); g.arc(a, b, s.tipo === 'portal' ? 7 : 4.4, 0, 7); g.fill(); g.stroke(); } guarda('mapa', x, y, w, h); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.generateMipmaps = true; const material = new THREE.MeshLambertMaterial({ map: t }); material.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += diffuseColor.rgb * (.08 + .75 * uDark);'); }; material.customProgramCacheKey = () => 'rotulos'; dress(material); return { sitio, material };
}
export type Rotulos = ReturnType<typeof rotulos>;

/** Láminas y vidrios sueltos que se van juntando en una sola malla. */
export class Hojas {
  private p: number[] = []; private n: number[] = []; private uv: number[] = []; private i: number[] = [];
  /** Cuadrilátero antihorario visto de frente. */
  poner(q: P3[], uv: number[][]) { const a = new THREE.Vector3(...q[1]).sub(new THREE.Vector3(...q[0])), b = new THREE.Vector3(...q[3]).sub(new THREE.Vector3(...q[0])), n = a.cross(b).normalize(), k = this.p.length / 3; for (const [j, v] of q.entries()) { this.p.push(...v); this.n.push(n.x, n.y, n.z); this.uv.push(...uv[j]); } this.i.push(k, k + 1, k + 2, k, k + 2, k + 3); }
  letrero(q: P3[], [u0, v0, u1, v1]: [number, number, number, number]) { this.poner(q, [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]); }
  malla(material: THREE.Material, sombra = false) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2)); g.setIndex(this.i); const m = new THREE.Mesh(g, material); m.castShadow = sombra; m.receiveShadow = true; return m; }
}

type Tramo = { x: number; y: number; dx: number; dy: number; z: number };
export type Estaciones = { grupo: THREE.Group; faroles: Farol[]; gente: Quieto[]; choques: Collider[]; rutas: Ring[]; techos: { ring: Ring; z: number }[] };
export function transmilenio(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto, letras: Rotulos, vidrios: Hojas, avisos: Hojas): Estaciones {
  const grupo = new THREE.Group(), faroles: Farol[] = [], gente: Quieto[] = [], choques: Collider[] = [], rutas: Ring[] = [], techos: Estaciones['techos'] = [], t = plan.terrain, tanda = new Tanda(kit), pisos = new Map<string, ((x: number, y: number) => number | undefined)[]>(), pintado = new Masa(); grupo.name = 'transmilenio';
  for (const [n, f] of Object.entries(FORMAS)) { const a = new Masa(), b = new Masa(); f(a, true); f(b, false); kit.formas.set(n, { a: a.geometria(), b: b.geometria() }); }
  const colores = new Map(plan.lines.map((l) => [l.id, l.color]));
  for (const s of estacionesDeBus(plan)) {
    const azar = dado(`estacion ${s.nombre}`), tinta = color(colores.get(s.linea) ?? '#d3222a'), { eje, ancho, pie, w, cebra } = s;
    const base = (d: number): Tramo => { const q = eje.sample(pie + d * w); return { x: q.x, y: q.y, dx: q.dx * w, dy: q.dy * w, z: t.crudo(q.x, q.y) }; };
    /** `d` va en metros desde el pie de la rampa hacia adentro, en negativo. */
    const suave = (d: number) => (base(d - 3).z + base(d).z * 2 + base(d + 3).z) / 4, F = -RAMPA, piso = (d: number) => (d >= F ? suave(F) + ALTO + ((base(0).z + 0.07 - suave(F) - ALTO) * (d - F)) / RAMPA : suave(d) + ALTO);
    const punto = (d: number, lat: number, h: number): P3 => { const q = base(d); return [q.x + q.dy * lat, piso(d) + h, -(q.y - q.dx * lat)]; }, planta = (d: number, lat: number): Point => { const q = base(d); return [q.x + q.dy * lat, q.y - q.dx * lat]; };
    /** Matriz de un módulo entre dos puntos del eje: sigue la pendiente sin ladear los postes. */
    const m = (a: number, b: number, largo: number, dz = 0) => { const p = punto(a, 0, 0), q = punto(b, 0, 0), l = Math.hypot(q[0] - p[0], q[2] - p[2]) || 1, ux = (q[0] - p[0]) / l, uz = (q[2] - p[2]) / l, e = l / largo; return new THREE.Matrix4().set(ux * e, 0, -uz, (p[0] + q[0]) / 2, (q[1] - p[1]) / largo, 1, 0, (p[1] + q[1]) / 2 + dz, uz * e, 0, ux, (p[2] + q[2]) / 2, 0, 0, 0, 1); };
    const pon = (n: string, a: number, b: number, largo = M, extra = {}) => tanda.poner(n, m(a, b, largo), { a: tinta, suerte: azar(), ...extra });
    // Muros invisibles: el borde de la plataforma, sus testeros y los pasamanos de la rampa.
    const frena = (a: number, b: number, lat: number, alto = 4.4) => { const p = planta(a, lat - 0.09), q = planta(b, lat - 0.09), r = planta(b, lat + 0.09), v = planta(a, lat + 0.09), z = Math.max(piso(a), piso(b)); choques.push({ ring: [p, q, r, v], top: z + alto }); };
    const vagon = (hasta: number, n: number, trae: (i: number) => boolean) => { for (let i = 0; i < n; i++) { const b = hasta - i * M, a = b - M, puertas = trae(i); pon('tm_anden', a, b); pon('tm_techo', a, b, M, { luz: 0.03 }); pon(puertas ? 'tm_puertas' : 'tm_panos', a, b);
        for (const [l, x0, x1, z0, z1, f] of vidriera(puertas)) { const lat = l * (W + f), d0 = l > 0 ? a + x0 : b - x0, d1 = l > 0 ? a + x1 : b - x1; vidrios.poner([punto(d0, lat, z0), punto(d1, lat, z0), punto(d1, lat, z1), punto(d0, lat, z1)], [[x0 + i * M, z0], [x1 + i * M, z0], [x1 + i * M, z1], [x0 + i * M, z1]]); }
        for (const l of [1, -1]) frena(a, b, l * (W - MURO)); if (i % 2 === 0) { const q = punto((a + b) / 2, 0, 2.85); faroles.push([q[0], q[1], q[2], 0.62, false]); }
        // Nombre en el alero, hacia las dos calzadas.
        if (i % 3 === 1) for (const l of [1, -1]) { const c = (a + b) / 2, h = 1.84, lat = l * (W + VUELO + 0.106); avisos.letrero([punto(c - h * l, lat, ALERO - 0.33), punto(c + h * l, lat, ALERO - 0.33), punto(c + h * l, lat, ALERO - 0.1), punto(c - h * l, lat, ALERO - 0.1)], letras.sitio.get(`n:${s.linea}:${s.nombre}`)!); } }
      const a = hasta - n * M; for (const d of [hasta, a]) { tanda.poner('tm_cabo', m(d - 0.5, d + 0.5, 1), { a: tinta, suerte: 0.5 }); const h = 1.95, z = 2.56, alto = 0.122; for (const q of [1, -1]) { const e = d + q * 0.075; avisos.letrero([punto(e, h * q, z - alto), punto(e, -h * q, z - alto), punto(e, -h * q, z + alto), punto(e, h * q, z + alto)], letras.sitio.get(`n:${s.linea}:${s.nombre}`)!); } }
      // Tablero de destinos colgado a la mitad.
      const c = hasta - n * M * 0.5, h = 1.42; { const z0 = 2.5; for (const q of [1, -1]) avisos.letrero([punto(c + q * 0.06, h * q, z0 - 0.09), punto(c + q * 0.06, -h * q, z0 - 0.09), punto(c + q * 0.06, -h * q, z0 + 0.09), punto(c + q * 0.06, h * q, z0 + 0.09)], letras.sitio.get(`d:${Math.floor(azar() * 6)}`)!); const p = planta(c, -1.6), r = planta(c, 1.6), k = new Marco(p, r, piso(c)); pintado.caja(k, [1.6, 2.5, 0], [2.96, 0.27, 0.112], 'liso', NEGRO, { canto: 0.4 }); for (const x of [0.7, 2.5]) pintado.caja(k, [x, 2.9, 0], [0.03, 0.56, 0.03], 'aluminio', HIERRO); }
      const caja: Ring = [planta(hasta, -W), planta(hasta, W), planta(a, W), planta(a, -W)]; techos.push({ ring: caja, z: piso(c) + ALERO - 0.3 });
    };
    // Entrada: rampa, taquilla, torniquetes; luego vagón, puente y vagón.
    for (let i = 0; i < 3; i++) pon('tm_rampa', F + (i * RAMPA) / 3, F + ((i + 1) * RAMPA) / 3, RAMPA / 3); for (const l of [1, -1]) { frena(F, 0, l * (PASO - 0.06), 1.1); frena(F - 5, F, l * (W - MURO)); const p = planta(F, l * PASO), q = planta(F, l * W); choques.push({ ring: [p, q, planta(F - 0.15, l * W), planta(F - 0.15, l * PASO)], top: piso(F) + 1.2 }); const k = l > 0 ? new Marco(p, q, piso(F)) : new Marco(q, p, piso(F)); for (const h of [0.45, 0.8, 1.12]) pintado.caja(k, [(W - PASO) / 2, h, 0], [W - PASO, 0.05, 0.06], 'aluminio', h > 1 ? CAL : PERFIL, { canto: 0.5 }); plano(pintado, k, 0, W - PASO, -1.4, 0, 0, 'concreto', CEMENTO, { ao: 0.8 }); }
    tanda.poner('tm_anden', m(F - 5, F, M), { suerte: azar() }); pon('tm_entrada', F - 5, F, 5); for (const l of [1, -1]) for (const [x0, x1] of [[0.1, 2.45], [2.55, 4.9]]) { const d0 = l > 0 ? F - 5 + x0 : F - x0, d1 = l > 0 ? F - 5 + x1 : F - x1; vidrios.poner([punto(d0, l * (W - MURO), 0.15), punto(d1, l * (W - MURO), 0.15), punto(d1, l * (W - MURO), 2.8), punto(d0, l * (W - MURO), 2.8)], [[x0, 0.15], [x1, 0.15], [x1, 2.8], [x0, 2.8]]); }
    { const q = base(F - 4.1), k = new Marco([q.x, q.y], [q.x + q.dy, q.y - q.dx], piso(F - 4.1)); tanda.poner('est_torniquetes', k.m(-0.35, 0, 0), { suerte: azar() }); choques.push(...torniquetes(k, -0.35, piso(F - 4.1))); for (const [a, b] of [[-W + MURO, -1.92], [1.12, W - MURO]]) { for (const h of [0.15, 1.0]) pintado.caja(k, [(a + b) / 2, h, 0], [b - a, 0.06, 0.06], 'aluminio', PERFIL, { canto: 0.5 }); for (const x of [a, b]) pintado.caja(k, [x, 0.52, 0], [0.06, 1.04, 0.06], 'aluminio', OSCURO, { canto: 0.4 }); const [p, r] = [planta(F - 4.1, a), planta(F - 4.1, b)], [v, z] = [planta(F - 4.0, b), planta(F - 4.0, a)]; choques.push({ ring: [p, r, v, z], top: piso(F) + 1.1 }); vidrios.poner([k.p(a, 0.18), k.p(b, 0.18), k.p(b, 0.97), k.p(a, 0.97)], [[a, 0.2], [b, 0.2], [b, 1], [a, 1]]); }
      // Taquilla contra un costado, mirando a la rampa, y el mapa en el otro.
      const p = base(F - 2.3), c = new Marco([p.x, p.y], [p.x + p.dy, p.y - p.dx], piso(F - 2.3)); tanda.poner('est_taquilla', c.m(1.22, 0, 0, { giro: Math.PI, escala: [0.86, 0.97, 0.86] }), { a: tinta, luz: 0.05, suerte: azar() }); choques.push({ ring: [planta(F - 3.2, 0.2), planta(F - 1.4, 0.2), planta(F - 1.4, 2.3), planta(F - 3.2, 2.3)], top: piso(F) + 2.6 });
      const [d0, d1] = [F - 3.1, F - 1.9], lat = -(W - MURO) + 0.09, tras = new Marco(planta(d0, lat - 0.025), planta(d1, lat - 0.025), piso(F - 2.5)); pintado.caja(tras, [0.6, 1.44, 0], [1.3, 1.54, 0.04], 'aluminio', OSCURO, { canto: 0.4 }); avisos.letrero([punto(d0, lat, 0.72), punto(d1, lat, 0.72), punto(d1, lat, 2.16), punto(d0, lat, 2.16)], letras.sitio.get('mapa')!); }
    { const h = 1.95; for (const g of [1, -1]) { const e = g > 0 ? F + 0.5 : F - 5.5; avisos.letrero([punto(e, h * g, 2.92), punto(e, -h * g, 2.92), punto(e, -h * g, 3.164), punto(e, h * g, 3.164)], letras.sitio.get(`n:${s.linea}:${s.nombre}`)!); } }
    vagon(F - 5, 6, (i) => i % 2 === 1); const p0 = F - 5 - 24; pon('tm_anden', p0 - 6, p0); for (const l of [1, -1]) frena(p0 - 6, p0, l * (W - 0.16), 1.2); pon('tm_baranda', p0 - 6, p0); vagon(p0 - 6, 7, (i) => i % 2 === 0);
    { const [a, b, c, d] = [planta(FIN, -W), planta(FIN, W), planta(FIN - 0.16, W), planta(FIN - 0.16, -W)]; choques.push({ ring: [a, b, c, d], top: piso(FIN) + 4 }); const k = new Marco(planta(FIN, -W + MURO), planta(FIN, W - MURO), piso(FIN)), l = (W - MURO) * 2, atras = new Marco(b, a, piso(FIN)); plano(pintado, atras, 0, W * 2, -2, 0, 0, 'concreto', CEMENTO, { ao: [0.6, 0.6, 1, 1] }); for (const h of [0.08, 0.98, 2.2]) pintado.caja(k, [l / 2, h, 0], [l, h < 0.5 ? 0.15 : 0.06, 0.08], 'aluminio', ALUMINIO, { canto: 0.4 }); for (let i = 0; i <= 3; i++) pintado.caja(k, [(i * l) / 3, 1.1, 0], [0.06, 2.2, 0.08], 'aluminio', PERFIL, { canto: 0.4 }); vidrios.poner([k.p(0, 0.15), k.p(l, 0.15), k.p(l, 2.2), k.p(0, 2.2)], [[0, 0.15], [l, 0.15], [l, 2.2], [0, 2.2]]); }
    // Tótem al pie de la rampa y cebra si no hay cruce.
    { const q = base(-0.6), k = new Marco([q.x, q.y], [q.x + q.dy, q.y - q.dx], base(-0.6).z + 0.05); tanda.poner('est_totem', k.m(PASO + 0.62, 0, 0), { a: tinta, suerte: azar() });
      { const c = PASO + 0.62, [u0, v0, u1, v1] = letras.sitio.get(`t:${s.linea}:${s.nombre}`)!; for (const e of [1, -1]) { const cara = (w: number, a: number, b: number, f: number): P3[] => [k.p(c - (w / 2) * e, a, f * e), k.p(c + (w / 2) * e, a, f * e), k.p(c + (w / 2) * e, b, f * e), k.p(c - (w / 2) * e, b, f * e)]; avisos.poner(cara(0.392, 2.262, 4.234, 0.147), [[u0, v1], [u0, v0], [u1, v0], [u1, v1]]); avisos.letrero(cara(0.351, 4.463, 4.781, 0.152), letras.sitio.get(`s:${s.linea}`)!); } } choques.push({ ring: [[-0.3, -0.25], [0.3, -0.25], [0.3, 0.25], [-0.3, 0.25]].map(([a, b]) => k.planta(PASO + 0.62 + a, b)), top: q.z + 5 }); faroles.push([...((v) => [v[0], v[1], v[2]] as [number, number, number])(k.p(PASO + 0.62, 3.4)), 0.5, false]); }
    if (cebra && ancho > 12) for (const l of [1, -1]) for (let y = 1.9; y < ancho / 2 - 0.6; y += 1.1) { const f = (a: number, b: number): P3 => { const p = planta(1.4 + a, l * (y + b)); return [p[0], t.crudo(...p) + 0.075, -p[1]]; }, q = [f(-1.5, 0), f(1.5, 0), f(1.5, 0.5), f(-1.5, 0.5)]; pintado.cara(q, 'liso', CAL, { ao: 0.95, normal: [0, 1, 0] }); }
    // Quien espera, quien conversa y quien va de una punta a la otra.
    const QUIENES: Quien[] = ['oficinista', 'ejecutiva', 'estudiante', 'universitaria', 'senora', 'abuelo', 'obrero', 'colegiala', 'colegial', 'rapera', 'madre', 'domiciliario', 'hincha', 'roquero', 'abuela', 'artista'], quien = () => QUIENES[Math.floor(azar() * QUIENES.length)], pone = (d: number, lat: number, mira: Point, pose: number, hace?: Hacer) => { const p = planta(d, lat); gente.push({ x: p[0], y: p[1], z: piso(d) + 0.01, turn: -Math.atan2(mira[0] - p[0], mira[1] - p[1]), quien: quien(), pose, hace }); };
    for (const [hasta, n, trae] of [[F - 5, 6, 1], [p0 - 6, 7, 0]] as const) for (let i = trae; i < n; i += 2) for (const l of [1, -1]) for (const c of [1.06, 2.94]) if (azar() < 0.42) { const d = hasta - i * M - c, cola = 1 + Math.floor(azar() * 2.6); for (let j = 0; j < cola; j++) pone(d + (azar() - 0.5) * 0.7, l * (W - MURO - 0.62 - j * 0.62), planta(d, l * 6), DE_PIE, 'bus'); }
    for (let i = 0; i < 2; i++) { const d = p0 + 3 + azar() * 16, l = azar() < 0.5 ? 1 : -1, a = planta(d, l * 0.4), b = planta(d + 0.8, l * 0.5); pone(d, l * 0.4, b, CONVERSA); pone(d + 0.8, l * 0.5, a, DE_PIE); }
    { const p = planta(F - 3.35, -0.7); gente.push({ x: p[0], y: p[1], z: piso(F - 3.35) + 0.01, turn: -Math.atan2(planta(F, -0.7)[0] - p[0], planta(F, -0.7)[1] - p[1]), quien: 'celador', pose: DE_PIE }); }
    { const r: Ring = []; for (let d = F - 6.5; d > FIN + 2; d -= 4) r.push(planta(d, 0.5)); for (let d = FIN + 2; d < F - 6; d += 4) r.push(planta(d, -0.5)); rutas.push(r); }
    // Piso para quien camina: plataforma y rampa.
    const dentro = (x: number, y: number) => { const q = eje.nearest(x, y), d = (q.where - pie) * w; if (d > 0.05 || d < FIN - 0.1 || q.distance > W + 0.02 || (d > F && q.distance > PASO)) return undefined; return piso(Math.max(FIN, Math.min(0, d))); }, celdas = new Set<string>(); for (let d = FIN; d <= 0; d += 4) for (const l of [-3, 3]) { const p = planta(d, l); celdas.add(`${Math.floor(p[0] / 24)},${Math.floor(p[1] / 24)}`); } for (const c of celdas) (pisos.get(c) ?? pisos.set(c, []).get(c)!).push(dentro);
  }
  t.parches.push({ alza: 0, en(x, y) { const l = pisos.get(`${Math.floor(x / 24)},${Math.floor(y / 24)}`); if (l) for (const f of l) { const z = f(x, y); if (z !== undefined) return z; } return undefined; } });
  reparto.sumar('transmilenio', tanda); const fijo = pintado.malla(pinta.material); fijo.name = 'transmilenio'; grupo.add(fijo); return { grupo, faroles, gente, choques, rutas, techos };
}
