// El santuario del 20 de Julio de cerca: la plazoleta con sus puestos, la fachada listada, la nave de capiteles dorados, el Niño en su camarín y el patio bajo el panal.
import type { Foco } from '../sonido/ambiente.ts';
import * as THREE from 'three';
import { DE_PIE, EN_BANCA, SENTADO, type Hacer, type Quien } from '../arte/gente.ts';
import { cristal } from '../arte/materia.ts';
import { cocido } from '../mundo/antejardin.ts';
import { situar } from '../mundo/hito.ts';
import type { Plan, Point } from '../mundo/plano.ts';
import { ALTAR, ANDEN, DOMO, ALZA, BANCAS, BANCOS, CABECERA, CAMARIN, CARPA, CARRITOS, CASA, COLEGIO, COLUMNAS, DENTRO, FUENTE, HUELLA, LOTE, MAIZ_JULIO, MATERAS, MURALLA, MURO, NINO, PATIO, piso, PLAZA, PORTAL, POSTES, PRESBITERIO, PUERTAS, PUESTOS, TORRE, TRAMO, TRAMOS, tramo, TRAS, VEINTE_JULIO, VELEROS } from '../mundo/veinte-julio.ts';
import { adentro, Armado, grande, type Montado } from './hito.ts';
import { color, Masa, type Color, type Kit, type Reparto } from './kit.ts';
import type { Pintura } from './pintura.ts';
import type { P3 } from './trazos.ts';

const RAD = Math.PI / 180, LOSA: Color[] = ['#cfc9bd', '#c4beb1', '#d8d2c6', '#bab4a7'].map(color), ROJA: Color[] = ['#c98d80', '#bd8174', '#d29a8d'].map(color), GRADA: Color[] = ['#a8604a', '#b56c54', '#9a5542'].map((c) => cocido(color(c))), TERRAZO: Color[] = ['#e6cfa4', '#d9bf92', '#eed9b2'].map(color), BARRO: Color[] = ['#c99a78', '#bd8d6b', '#d5a886'].map(color), CONCRETO = color('#c3bbab'), LADRILLO = cocido(color('#a8583c')), CAL = color('#eee6d2'), TEJA = color('#b0654a'), RAYA = color('#efe9da');
export const ALCANCES_JULIO = {
  div_fachada: grande(64, 5000), div_torre: grande(80, 9000), div_vano: grande(40, 4000), div_puerta: grande(40, 4000), div_testero: grande(56, 5000), div_camarin: grande(44, 2400), div_columna: adentro(26, 110), div_candelabro: adentro(20, 90), div_altar: adentro(18, 80), div_nino: adentro(24, 90), div_velero: adentro(12, 40), div_hojas: adentro(24, 160),
  div_casa: grande(44, 3600), div_casa_puerta: grande(44, 3600), div_casa_zaguan: grande(44, 3600), div_galeria: grande(34, 1400), div_galeria_zaguan: grande(34, 1400), div_colegio: grande(54, 3600), div_domo: grande(52, 5000), div_carpa: grande(40, 1600),
  div_ninos: { cerca: 15, lejos: 260, sombra: true }, div_velas: { cerca: 13, lejos: 260, sombra: true }, div_estampas: { cerca: 13, lejos: 260, sombra: true }, div_poste: grande(36, 900),
};
export function deJulio(plan: Plan): { maiz: Point; focos: Foco[] } {
  const s = situar(plan, VEINTE_JULIO)!, en = (tipo: Foco['tipo'], x: number, f: number, z: number, alcance: number, fuerza: number): Foco => { const p = s.punto(x, f); return { tipo, x: p[0], y: p[1], z: s.z + z, alcance, fuerza }; };
  return { maiz: s.punto(...MAIZ_JULIO), focos: [en('voces', 0, 16, 1.2, 30, 0.7), en('voces', 0, 29, 1.2, 28, 0.6), en('agua', FUENTE[0], FUENTE[1], 1, 18, 0.5)] };
}

export function veinteJulio(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto): Montado {
  const a = new Armado(plan, kit, VEINTE_JULIO, { div_torre: -0.5, div_fachada: -0.3, div_nino: 0.5, div_testero: 0.1, div_altar: 0.3, div_columna: 0.2, div_camarin: 0.25, div_domo: 0.2 }), { k, obra, pisos } = a, L = LOTE, K = CASA, crudo = (x: number, f: number) => plan.terrain.crudo(...a.s.punto(x, f)) - a.s.z, z = (x: number, f: number) => piso(x, f, crudo) ?? 0, suerte = (i: number, j: number) => ((((i * 5 + j * 3) % 17) + 17) % 17) / 17;
  // Templo.
  a.pon('div_fachada', 0, 0); a.pon('div_torre', 0, TORRE.f);
  // El tramo de los pies se acorta para no asomar por la cara de la fachada.
  for (let i = -1; i < TRAMOS; i++) for (const s of [-1, 1]) { const p = PUERTAS.includes(i); a.pon(p ? 'div_puerta' : 'div_vano', 0, i < 0 ? tramo(i) - 0.22 : tramo(i), 0, s > 0 ? 0 : Math.PI, i < 0 ? { escala: [1, 1, 1 - 0.44 / TRAMO] } : {}); if (p && s < 0) a.pon('div_hojas', -MURO + 0.3, tramo(i), 0, -90 * RAD, { a: [1, 1, 1] }); }
  for (const [x, f] of COLUMNAS) a.pon('div_columna', x, f, 0, x > 0 ? 0 : Math.PI); a.pon('div_testero', 0, CABECERA); a.pon('div_altar', ...ALTAR, PRESBITERIO.z); a.pon('lou_ambon', -3.4, CABECERA - 1.2, PRESBITERIO.z);
  for (let i = 0; i < TRAMOS; i += 2) a.pon('div_candelabro', 0, tramo(i), 12, 0, { luz: 0.5 }); for (let i = 1; i < TRAMOS; i += 2) for (const s of [-1, 1]) a.pon('div_candelabro', s * 7.4, tramo(i), 6.6, 0, { luz: 0.5, escala: [0.62, 0.62, 0.62] });
  for (const f of BANCAS.filas) for (const s of [-1, 1]) a.pon('lou_banca', s * BANCAS.x, f); for (const s of [-1, 1]) a.pon('lou_pila', s * 3.1, -7.5);
  a.pon('div_camarin', 0, CAMARIN.f); a.pon('div_nino', ...NINO); for (const [x, f, g] of VELEROS) a.pon('div_velero', x, f, 0, g * RAD, { luz: 0.5 });
  // Casa de tres pisos: frente, patio y costado de atrás.
  const nf = 8, wf = (K.x1 - K.x0) / nf; for (let i = 0; i < nf; i++) a.pon(i === 2 ? 'div_casa_zaguan' : i === 3 || i === 5 ? 'div_casa_puerta' : 'div_casa', K.x0 + wf * (i + 0.5), 0, 0, 0, { escala: [wf / 3.8, 1, 1] });
  const np = 5, wp = (PATIO.x1 - PATIO.x0) / np, nl = 8, wl = (PATIO.f1 - PATIO.f0) / nl; for (let i = 0; i < np; i++) { const x = PATIO.x0 + wp * (i + 0.5); a.pon(i === 2 ? 'div_galeria_zaguan' : 'div_galeria', x, PATIO.f1, 0, Math.PI, { escala: [wp / 3.8, 1, 1] }); a.pon('div_galeria', x, PATIO.f0, 0, 0, { escala: [wp / 3.8, 1, 1] }); } for (let i = 0; i < nl; i++) a.pon('div_galeria', PATIO.x1, PATIO.f0 + wl * (i + 0.5), 0, -90 * RAD, { escala: [wl / 3.8, 1, 1] });
  for (let i = 0; i < nf; i++) a.pon('div_casa', K.x0 + wf * (i + 0.5), L.f0 + 0.1, 0, Math.PI, { escala: [wf / 3.8, 1, 1] }); { const n = 3, w = (PATIO.f0 - L.f0) / n; for (let i = 0; i < n; i++) a.pon('div_casa', K.x0, L.f0 + w * (i + 0.5), 0, -90 * RAD, { escala: [w / 3.8, 1, 1] }); }
  a.pon('div_domo', ...FUENTE); a.pon('pul_fuente', ...FUENTE); for (const [x, f] of MATERAS) a.pon('tor_matera', x, f);
  // Cubiertas: aguas de teja sobre cada ala y placa en el colegio.
  const agua = (v: [number, number, number][]) => { const l = Math.hypot(v[1][0] - v[0][0], v[1][1] - v[0][1]), h = Math.hypot(v[3][0] - v[0][0], v[3][1] - v[0][1], v[3][2] - v[0][2]); obra.cara(v.map(([x, f, y]) => k.p(x, y, f)), 'teja', TEJA, { uv: [[0, 0], [l, 0], [l, h], [0, h]], ao: 1, canto: 0.1 }); }, y0 = 11.5, y1 = 13.4;
  agua([[K.x0, -0.4, y0], [K.x1, -0.4, y0], [K.x1, -5.5, y1], [K.x0, -5.5, y1]]); agua([[K.x1, -10.6, y0], [K.x0, -10.6, y0], [K.x0, -5.5, y1], [K.x1, -5.5, y1]]);
  { const fm = (L.f0 + PATIO.f0) / 2; agua([[K.x0, PATIO.f0 - 0.4, y0], [K.x1, PATIO.f0 - 0.4, y0], [K.x1, fm, y1], [K.x0, fm, y1]]); agua([[K.x1, L.f0 + 0.4, y0], [K.x0, L.f0 + 0.4, y0], [K.x0, fm, y1], [K.x1, fm, y1]]); const xm = (PATIO.x1 + K.x1) / 2; agua([[PATIO.x1 + 0.4, PATIO.f0 - 6, y0], [PATIO.x1 + 0.4, PATIO.f1 + 6, y0], [xm, PATIO.f1 + 6, y1 + 0.02], [xm, PATIO.f0 - 6, y1 + 0.02]].reverse() as [number, number, number][]); agua([[K.x1, PATIO.f1 + 6, y0], [K.x1, PATIO.f0 - 6, y0], [xm, PATIO.f0 - 6, y1 + 0.02], [xm, PATIO.f1 + 6, y1 + 0.02]].reverse() as [number, number, number][]); }
  // Hastiales y cajas del zaguán.
  for (const f of [-5.5, (L.f0 + PATIO.f0) / 2]) obra.caja(k, [K.x0 + 0.2, 12.2, f], [0.4, 1.9, 5], 'cocido', LADRILLO, { canto: 0.3 }); const [x0, x1] = K.zaguan; for (const [x, w] of [[x0 - 0.1, 0.2], [x1 + 0.1, 0.2]]) obra.caja(k, [x, 1.9, -K.hondo / 2], [w, 4.1, K.hondo - 0.9], 'estuco', CAL, { canto: 0.2 }); obra.caja(k, [(x0 + x1) / 2, 3.95, -K.hondo / 2], [x1 - x0 + 0.4, 0.16, K.hondo - 0.9], 'estuco', CAL); a.luz((x0 + x1) / 2, -3.4, 3.3, 0.4, true); a.luz((x0 + x1) / 2, -8.2, 3.3, 0.4, true);
  // Colegio: los dos frentes, sus puntas y la placa.
  const C = COLEGIO, wc = (C.f1 - C.f0) / C.n; for (let i = 0; i < C.n; i++) { const f = C.f0 + wc * (i + 0.5); if (f > -2) a.pon('div_colegio', C.x0, f, 0, -90 * RAD, { escala: [wc / 4.7, 1, 1] }); a.pon('div_colegio', C.x1 - 0.15, f, 0, 90 * RAD, { escala: [wc / 4.7, 1, 1] }); }
  for (const f of [C.f0 + 0.2, C.f1 - 0.2]) for (const [v, h] of [[3.1, 7.2], [9.6, 6.6]]) obra.caja(k, [(C.x0 + C.x1) / 2, v - 0.4, f], [C.x1 - C.x0 - 0.3, h, 0.36], 'cocido', LADRILLO, { canto: 0.3 }); obra.caja(k, [C.x0 + 0.3, 12.4, (L.f0 - 2) / 2], [0.4, 1.6, -L.f0 - 2], 'cocido', LADRILLO, { canto: 0.3 }); obra.caja(k, [(C.x0 + C.x1) / 2, 12.85, (C.f0 + C.f1) / 2], [C.x1 - C.x0 - 0.2, 0.14, C.f1 - C.f0], 'concreto', CONCRETO);

  for (const f of [-38, -6, 24]) { obra.caja(k, [C.x0 + 4.4, 14.2, f], [3.4, 2.7, 4.2], 'cocido', LADRILLO, { canto: 0.3 }); obra.caja(k, [C.x0 + 4.4, 15.6, f], [3.9, 0.16, 4.7], 'concreto', CONCRETO, { canto: 0.4 }); } for (let f = -46; f < C.f1 - 3; f += 6.2) for (const x of [C.x0 + 8.4, C.x0 + 10.8]) { obra.caja(k, [x, 13.1, f], [1.5, 0.4, 3.4], 'concreto', CONCRETO, { canto: 0.3 }); obra.caja(k, [x, 13.36, f], [1.3, 0.14, 3.2], 'vidrio', [0.5, 0.58, 0.62]); } for (const s of [-1, 1]) obra.caja(k, [(C.x0 + C.x1) / 2 + s * ((C.x1 - C.x0) / 2 - 0.3), 13.3, (C.f0 + C.f1) / 2], [0.3, 0.8, C.f1 - C.f0], 'cocido', LADRILLO, { canto: 0.3 });
  // Vidrio de lado a lado: el ruedo y los gajos del camarín, y el acrílico del domo del patio.
  { const g = new Masa(), N = 16, V = (x: number, f: number, z: number): P3 => k.p(x, z, f), R = CAMARIN.r + 0.2, en = (r: number, i: number, z: number) => V(r * Math.cos((Math.PI * i) / N), CAMARIN.f - r * Math.sin((Math.PI * i) / N), z), cara = (q: P3[]) => g.cara(q, 'liso', CAL, { uv: [[0, 0], [1.4, 0], [1.4, 2.9], [0, 2.9]] });
    for (let i = 0; i < N; i++) { cara([en(R, i, 1.27), en(R, i + 1, 1.27), en(R, i + 1, 4.2), en(R, i, 4.2)]); for (let j = 0; j < 6; j++) { const u = (Math.PI * j) / 12, v = (Math.PI * (j + 1)) / 12; cara([en(R * Math.cos(u), i, 4.75 + 4.1 * Math.sin(u)), en(R * Math.cos(u), i + 1, 4.75 + 4.1 * Math.sin(u)), en(R * Math.cos(v) + 1e-3, i + 1, 4.75 + 4.1 * Math.sin(v)), en(R * Math.cos(v) + 1e-3, i, 4.75 + 4.1 * Math.sin(v))]); } }
    const D = (r: number, i: number) => V(FUENTE[0] + r * Math.cos((Math.PI * i) / 14), FUENTE[1] + r * Math.sin((Math.PI * i) / 14), 11.72 + 3.4 * (1 - (r / DOMO) ** 2)); for (let i = 0; i < 28; i++) for (let j = 0; j < 5; j++) cara([D((DOMO * (j + 1)) / 5, i + 1), D((DOMO * (j + 1)) / 5, i), D((DOMO * j) / 5 + 1e-3, i), D((DOMO * j) / 5 + 1e-3, i + 1)]);
    const m = new THREE.Mesh(g.geometria(), cristal()); m.name = 'vidrios del santuario'; m.renderOrder = 3; a.grupo.add(m); }

  // Pisos: terrazo claro adentro, barro en el patio, andén de ladrillo con sus tres gradas y placas de concreto afuera.
  a.baldosas(-DENTRO, DENTRO, CABECERA + 0.72, -0.7, 0, 0.8, 'liso', TERRAZO); a.baldosas(-1.1, 1.1, -0.72, 2.5, 0, 0.55, 'liso', TERRAZO); for (const s of [-1, 1]) a.baldosas(Math.min(s * PRESBITERIO.medio, s * DENTRO), Math.max(s * PRESBITERIO.medio, s * DENTRO), TRAS, CABECERA + 0.72, 0, 0.8, 'liso', TERRAZO);
  for (let i = 0; i < 19; i++) for (let j = 0; j < 10; j++) { const w = 0.82, x = (i - 9) * w, f = CAMARIN.f + 0.4 - (j + 0.5) * w; if (Math.hypot(Math.max(0, Math.abs(x) - w / 2), Math.min(0, f + w / 2 - CAMARIN.f)) > CAMARIN.r + 0.02) continue; a.baldosas(x - w / 2, x + w / 2, f - w / 2, f + w / 2, 0.002, w, 'liso', [TERRAZO[(i + j) % 2 ? 0 : 1]]); }
  for (const i of PUERTAS) a.baldosas(DENTRO, K.x0 + 0.1, tramo(i) - 1.12, tramo(i) + 1.12, 0, 0.6, 'liso', TERRAZO);
  a.baldosas(PATIO.x0, PATIO.x1, PATIO.f0, PATIO.f1, 0, 0.9, 'tablon', BARRO); a.baldosas(x0, x1, -K.hondo, 0, 0, 0.65, 'tablon', BARRO);
  const A = ANDEN, Q = PORTAL; a.baldosas(A.x0, C.x0, 0, A.f, 0, 0.85, 'cocido', GRADA); a.baldosas(Q.x, C.x0, A.f, Q.f, 0, 0.9, 'cocido', GRADA); a.baldosas(A.x0, -MURO, -0.9, 0, 0, 0.9, 'cocido', GRADA);
  const escalon = (xa: number, xb: number, fa: number, fb: number, h: number, i: number) => { const largo = Math.max(xb - xa, fb - fa), n = Math.max(1, Math.round(largo / 1.5)), enX = xb - xa > fb - fa; for (let j = 0; j < n; j++) { const u = (v: number) => (v * largo) / n, x = enX ? xa + u(j + 0.5) : (xa + xb) / 2, f = enX ? (fa + fb) / 2 : fa + u(j + 0.5); obra.caja(k, [x, h - 0.3, f], [enX ? largo / n - 0.008 : xb - xa, 0.6, enX ? fb - fa : largo / n - 0.008], 'cocido', GRADA[(i + j) % 3], { canto: 0.55, suerte: suerte(i, j) }); } };
  // Cada huella es un marco más afuera y más abajo que la anterior; la de arriba es el borde del andén.
  for (let i = 0; i < 3; i++) { const d = i * HUELLA, e = HUELLA, h = -i * ALZA - (i ? 0 : 0.004), q = i ? 0 : e; escalon(A.x0 - d + q - (i ? 0 : e), Q.x - d, A.f + d - e, A.f + d, h, i); escalon(Q.x - d, Q.x - d + e, A.f + d - e, Q.f + d, h, i + 1); escalon(Q.x - d + e, C.x0, Q.f + d - e, Q.f + d, h, i + 2); escalon(A.x0 - d, A.x0 - d + e, -0.9 - d, A.f + d - e, h, i + 1); escalon(A.x0 - d + e, -MURO, -0.9 - d, -0.9 - d + e, h, i + 2); }
  // Plazoleta de placas grandes con franjas rojas gastadas.
  const lado = 1.5, n = Math.round((L.x1 - L.x0) / lado), m = Math.round((L.f1 - L.f0) / lado); for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) {
    const xa = L.x0 + ((L.x1 - L.x0) * i) / n, xb = L.x0 + ((L.x1 - L.x0) * (i + 1)) / n, fa = L.f0 + ((L.f1 - L.f0) * j) / m, fb = L.f0 + ((L.f1 - L.f0) * (j + 1)) / m; if (xa > K.x0 && fb < 0) continue; if (xb < MURO && xa > -MURO && fb < 0 && fa > TRAS) continue; if (xa > C.x0 && fb < C.f1) continue;
    const plano = (x: number, f: number) => { const v = z(Math.min(L.x1, Math.max(L.x0, x)), Math.min(L.f1, Math.max(L.f0, f))); return v > PLAZA + 0.06 && f < 30 ? PLAZA : v; }, roja = f2(j) || i % 12 === 5, c = (roja ? ROJA : LOSA)[(i * 3 + j * 5) % 3], t = 0.94 + suerte(i, j) * 0.1, v: [number, number][] = [[xa, fb], [xb, fb], [xb, fa], [xa, fa]];
    pisos.cara(v.map(([x, f]) => k.p(x, plano(x, f) - 0.004, f)), 'concreto', [c[0] * t, c[1] * t, c[2] * t], { uv: v, ao: 0.96, canto: 0.05, suerte: suerte(j, i) }); }
  function f2(j: number) { const f = L.f0 + lado * (j + 0.5); return [8, 23, 38].some((q) => Math.abs(f - q) < 0.8); }
  // Cancha pintada que ya casi no se ve, como la de la plazoleta.
  const linea = (xa: number, xb: number, fa: number, fb: number) => { const v: [number, number][] = [[xa, fb], [xb, fb], [xb, fa], [xa, fa]]; pisos.cara(v.map(([x, f]) => k.p(x, PLAZA + 0.006, f)), 'pintada', RAYA, { uv: v, ao: 0.9, canto: 0.8, suerte: 0.3 }); }; for (const f of [14, 27.6]) linea(15, 27, f - 0.05, f + 0.05); for (const x of [15, 21, 27]) linea(x - 0.05, x + 0.05, 14, 27.6);
  // Muro de contención contra la loma, a la altura que pida cada trozo.
  const muro = (xa: number, xb: number, fa: number, fb: number) => { const enX = xb - xa > fb - fa, largo = enX ? xb - xa : fb - fa, n = Math.round(largo / 1.75); for (let i = 0; i < n; i++) { const w = largo / n, x = enX ? xa + (i + 0.5) * w : (xa + xb) / 2, f = enX ? (fa + fb) / 2 : fa + (i + 0.5) * w, h = Math.max(PLAZA + 1, Math.max(crudo(x - (enX ? w / 2 : 0.6), f + (enX ? 0.6 : 0)), crudo(x + (enX ? w / 2 : 0), f + (enX ? 0.6 : w / 2))) + 0.24 + 0.95), y = PLAZA - 0.5; obra.caja(k, [x, (h + y) / 2, f], [enX ? w : xb - xa, h - y, enX ? fb - fa : w], 'cocido', GRADA[i % 3], { canto: 0.25, suerte: suerte(i, 2) }); obra.caja(k, [x, h + 0.06, f], [enX ? w + 0.01 : xb - xa + 0.14, 0.14, enX ? fb - fa + 0.14 : w + 0.01], 'concreto', CONCRETO, { canto: 0.4 }); } };
  muro(L.x0, MURALLA.norte, L.f1 - 0.45, L.f1); muro(L.x0, L.x0 + 0.45, MURALLA.lado, L.f1 - 0.45);

  // Plazoleta: puestos, carritos, postes, carpa y bancas.
  for (const [p, x, f, g] of PUESTOS) a.pon(p, x, f, PLAZA, g * RAD); for (const [p, x, f, g] of CARRITOS) a.pon(p, x, f, z(x, f), g * RAD); for (const [x, f] of POSTES) { a.pon('div_poste', x, f, z(x, f), a.azar() * 0.4); for (const s of [-1, 1]) a.luz(x + s * 1.5, f, z(x, f) + 7.6, 0.75); }
  a.pon('div_carpa', CARPA.x, CARPA.f, CARPA.x < PORTAL.x ? PLAZA + 0.2 : 0); for (const [x, f, g] of BANCOS) a.pon('lou_banco', x, f, z(x, f), g * RAD, { luz: 0 });

  // Luces de la fachada, la nave, el camarín y el patio.
  for (let i = 0; i < TRAMOS; i += 2) a.luz(0, tramo(i), 7.4, 0.55, true); a.luz(0, CABECERA - 2.4, 5.2, 0.7, true); a.luz(0, -2.6, 3, 0.35, true); a.luz(0, NINO[1] + 1.6, 3.6, 0.8, true); for (const [x, f] of VELEROS) a.luz(x * 0.94, f + 0.2, 1.4, 0.45, true);
  for (const s of [-1, 1]) { a.luz(s * 2.6, 3.3, 2.8, 0.5); a.luz(s * 8.8, 1.6, 3, 0.4); } for (const [x, f] of [[14, -14.4], [26.6, -14.4], [14, -38.6], [26.6, -38.6]]) a.luz(x, f, 3.2, 0.45); for (const x of [14, 26, 34]) a.luz(x, 1.8, 3.1, 0.4); for (const [, x, f] of PUESTOS) if (Math.round(f * 10) % 4 === 0) a.luz(x * 0.84, f, 1.4, 0.35);

  // Domingo: quien atiende, quien compra, quien reza y quien viene con el niño alzado.
  const gentes: Quien[] = ['senora', 'abuelo', 'madre', 'abuela', 'campesino', 'universitaria', 'oficinista', 'colegiala', 'ejecutiva', 'obrero', 'hincha'], uno = () => gentes[Math.floor(a.azar() * gentes.length)], pie = (x: number, f: number, X: number, F: number, q: Quien, hace: Hacer, dentro = false) => a.quieto(x, f, X, F, q, DE_PIE, z(x, f), dentro, hace);
  PUESTOS.forEach(([, x, f], i) => { const s = Math.sign(-x); pie(x - s * 1.05, f + 0.3, 0, f, i % 3 ? 'vendedora' : 'campesino', i % 2 ? 'vende' : 'atiende'); if (i % 3 !== 1) pie(x + s * 1.25, f - 0.4 + (i % 2) * 0.7, x, f, uno(), 'contempla'); });
  for (const [, x, f, g] of CARRITOS) { const u = Math.sin(g * RAD), v = Math.cos(g * RAD); pie(x - u * 1.15, f - v * 1.15, x, f, 'vendedora', 'vende'); }
  const ocupado = new Set<string>(); for (let i = 0; i < 34; i++) { const s = a.azar() < 0.5 ? -1 : 1, fila = Math.floor(Math.sqrt(a.azar()) * BANCAS.filas.length), silla = Math.floor(a.azar() * 5), c = `${s}${fila}${silla}`; if (ocupado.has(c)) continue; ocupado.add(c); a.quieto(s * BANCAS.x + (silla - 2) * 0.64, BANCAS.filas[fila] - 0.02, 0, -90, uno(), SENTADO, EN_BANCA, true, 'reza'); }
  pie(-1.3, NINO[1] + 2.3, ...NINO, 'abuela', 'reza', true); pie(0.3, NINO[1] + 2.6, ...NINO, 'madre', 'reza', true); pie(1.5, NINO[1] + 2.2, ...NINO, 'campesino', 'contempla', true); pie(2.2, NINO[1] + 3.1, ...NINO, 'viajera', 'foto', true); for (const [x, f] of VELEROS) pie(x * 0.78, f + 0.9, x, f, x > 0 ? 'senora' : 'abuelo', 'reza', true);
  pie(-2.4, 6.4, 0, 2, 'viajera', 'foto'); pie(3, 7.2, 3.8, 7.5, 'senora', 'charla'); pie(3.9, 7.6, 3, 7.2, 'oficinista', 'charla'); pie(-7.9, 2.4, 0, 12, 'celador', 'vigila'); pie(19, 18.4, ...MAIZ_JULIO, 'colegiala', 'palomas'); pie(21.8, 18.2, ...MAIZ_JULIO, 'madre', 'contempla'); pie(24.4, 21.6, 20, 24, 'colegial', 'saluda'); pie(17.2, 3, 20, 12, 'estudiante', 'espera'); pie(30.4, 8, 24, 9, 'obrero', 'barre');
  BANCOS.forEach(([x, f, g], i) => { const u = Math.sin(g * RAD), v = Math.cos(g * RAD); for (const s of i % 2 ? [0.4] : [-1, 1]) a.quieto(x + v * s * 0.5, f - u * s * 0.5, x + u * 9, f + v * 9, uno(), SENTADO, z(x, f) + EN_BANCA, false, i % 3 === 2 ? 'lee' : 'charla'); });
  a.techo(-DENTRO, DENTRO, TRAS, -0.6, 11.9); a.techo(-CAMARIN.r, CAMARIN.r, CAMARIN.f - CAMARIN.r, TRAS, 8.6); a.techo(x0, x1, -K.hondo, 0, 3.8);
  return a.cerrar(pinta, reparto);
}
