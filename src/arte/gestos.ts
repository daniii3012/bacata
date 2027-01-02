// Gestos: qué hace cada quien con el cuerpo. Se escriben diciendo a dónde va la mano; las articulaciones se resuelven solas.
// Medidas en el marco de la persona de pie: x hacia afuera de su propio lado, y arriba, f hacia el frente, en metros.

/** Diez grupos de cuatro números por persona: es lo que lee la tarjeta gráfica. */
export const CANALES = 40;
export const BRAZO_D = 0, BRAZO_I = 4, PIERNA_D = 8, PIERNA_I = 12, TRONCO = 16, CABEZA = 20, MANO_D = 24, MANO_I = 26, TOBILLO_D = 28, TOBILLO_I = 29, ENCOGE = 30, CUELLO = 31, RECUESTA = 32, SUBE = 33, CORRE = 34, CIERRA_D = 36, CIERRA_I = 37, RESPIRA = 38;
export type Postura = Float32Array;
type V3 = [number, number, number];

// El esqueleto --------------------------------------------------------------------
/** Puntos del cuerpo en reposo, del lado derecho y con el frente en −z. La tarjeta gráfica usa los mismos. */
export const HOMBRO: V3 = [0.163, 1.405, 0], CODO: V3 = [0.234, 1.14, 0], MUNECA: V3 = [0.258, 0.915, -0.022], NUDILLO: V3 = [0.264, 0.822, -0.036], PUNO: V3 = [0.246, 0.806, -0.044], CADERA: V3 = [0.095, 0.92, 0], RODILLA = 0.5, TOBILLO: V3 = [0.1, 0.075, 0];
const unir = (a: V3, b: V3): V3 => { const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(d[0], d[1], d[2]); return [d[0] / l, d[1] / l, d[2] / l]; };
export const HUMERO = unir(HOMBRO, CODO), CUBITO = unir(CODO, MUNECA);
const rx = (v: V3, y: number, a: number) => { const c = Math.cos(a), s = Math.sin(a), q = v[1] - y; [v[1], v[2]] = [q * c - v[2] * s + y, q * s + v[2] * c]; };
const rz = (v: V3, x: number, y: number, a: number) => { const c = Math.cos(a), s = Math.sin(a), p = v[0] - x, q = v[1] - y; [v[0], v[1]] = [p * c - q * s + x, p * s + q * c + y]; };
const torcer = (v: V3, o: V3, d: V3, a: number) => {
  const c = Math.cos(a), s = Math.sin(a), p: V3 = [v[0] - o[0], v[1] - o[1], v[2] - o[2]], k = (p[0] * d[0] + p[1] * d[1] + p[2] * d[2]) * (1 - c), q: V3 = [d[1] * p[2] - d[2] * p[1], d[2] * p[0] - d[0] * p[2], d[0] * p[1] - d[1] * p[0]];
  for (let i = 0; i < 3; i++) v[i] = p[i] * c + q[i] * s + d[i] * k + o[i];
};
/** Lleva un punto de la mano a donde lo ponen los seis ángulos: hombro, abre, giro, codo, antebrazo y muñeca. */
export function mano(p: V3, a: ArrayLike<number>): V3 { const v: V3 = [...p]; rz(v, MUNECA[0], MUNECA[1], -a[5]); torcer(v, CODO, CUBITO, a[4]); rx(v, CODO[1], a[3]); torcer(v, HOMBRO, HUMERO, a[2]); rx(v, HOMBRO[1], a[0]); rz(v, HOMBRO[0], HOMBRO[1], a[1]); return v; }
/** Lo mismo con un punto del pie: cadera, abre, giro, rodilla y tobillo. */
export function pie(p: V3, a: ArrayLike<number>, tobillo = 0): V3 { const v: V3 = [...p]; rx(v, TOBILLO[1], tobillo); rx(v, RODILLA, -a[3]); torcer(v, CADERA, [0, -1, 0], a[2]); rx(v, CADERA[1], a[0]); rz(v, CADERA[0], CADERA[1], a[1]); return v; }

// Resolver ------------------------------------------------------------------------
/** Mínimos cuadrados con amortiguación: mueve los ángulos hasta que los residuos no bajan más. */
function resolver(residuos: (a: number[]) => number[], desde: number[]): { a: number[]; error: number } {
  let a = [...desde], r = residuos(a), e = r.reduce((s, v) => s + v * v, 0), l = 0.02; const n = a.length;
  for (let k = 0; k < 40; k++) {
    const J = a.map((_, i) => { const b = [...a]; b[i] += 1e-4; return residuos(b).map((v, j) => (v - r[j]) / 1e-4); }), M = J.map((x, i) => [...J.map((y, j) => x.reduce((s, v, q) => s + v * y[q], 0) + (i === j ? l : 0)), -x.reduce((s, v, q) => s + v * r[q], 0)]);
    for (let i = 0; i < n; i++) { let m = i; for (let j = i + 1; j < n; j++) if (Math.abs(M[j][i]) > Math.abs(M[m][i])) m = j; [M[i], M[m]] = [M[m], M[i]]; for (let j = 0; j < n; j++) if (j !== i) { const f = M[j][i] / M[i][i]; for (let q = i; q <= n; q++) M[j][q] -= f * M[i][q]; } }
    const b = a.map((v, i) => v + M[i][n] / M[i][i]), s = residuos(b), g = s.reduce((t, v) => t + v * v, 0); if (g < e) { const gana = e - g; a = b; r = s; e = g; l *= 0.4; if (gana < 1e-9) break; } else if ((l *= 5) > 1e5) break;
  }
  return { a, error: e };
}
const fuera = (v: number, a: number, b: number) => (v < a ? (v - a) * 4 : v > b ? (v - b) * 4 : 0);
/** Dónde va una mano: el puño en `en`, los dedos hacia `dedos` y la palma mirando a `palma`. `abre` es cuánto se separa el codo del cuerpo. */
export type Mano = { en: V3; dedos?: V3; palma?: V3; abre?: number; cierra?: number } | { ang: number[]; cierra?: number };
const TOPES: [number, number][] = [[-1.1, 3], [-0.32, 1.8], [-1.3, 1.75], [0.04, 2.5], [-1.6, 1.6], [-0.9, 1.1]];
export function resolverMano(m: Mano): number[] {
  if ('ang' in m) return m.ang; const T: V3 = [m.en[0], m.en[1], -m.en[2]], n = (v?: V3) => { if (!v) return; const l = Math.hypot(...v); return [v[0] / l, v[1] / l, -v[2] / l]; }, D = n(m.dedos), P = n(m.palma), abre = m.abre ?? 0.12, comodo = [0.3, abre, abre > 0.4 ? 0.7 : 0.1, 0.9, 0, 0];
  const f = (a: number[]) => { const q = mano(PUNO, a), r = [0, 1, 2].map((i) => (q[i] - T[i]) * 14), punta = D && mano([PUNO[0], PUNO[1] - 1, PUNO[2]], a), cara = P && mano([PUNO[0] - 1, PUNO[1], PUNO[2]], a); for (let i = 0; i < 3; i++) { if (D) r.push((punta![i] - q[i] - D[i]) * 0.5); if (P) r.push((cara![i] - q[i] - P[i]) * 0.5); } const e = mano(CODO, a), hondo = 1 - (e[0] / 0.215) ** 2 - (e[2] / 0.165) ** 2; r.push(e[0] < 0.1 || (hondo > 0 && e[1] < 1.4) ? Math.max(0, hondo) * 1.6 + Math.max(0, 0.1 - e[0]) * 8 : 0); a.forEach((v, i) => r.push((v - comodo[i]) * (i === 1 ? 0.16 : 0.05), fuera(v, ...TOPES[i]))); return r; };
  return [comodo, [1.2, abre, 0.6, 1.6, 0, 0], [-0.4, abre, 0.8, 1, 0, 0], [0.6, 0.5, 1.2, 2, 0.6, 0.2]].map((c) => resolver(f, c)).sort((a, b) => a.error - b.error)[0].a;
}
/** Pierna que deja el tobillo en (x, y, f) con la rodilla al frente. */
export function resolverPie([x, y, f]: V3, giro = 0.12): number[] { const g = (a: number[]) => { const q = pie(TOBILLO, a); return [(q[0] - x) * 14, (q[1] - y) * 14, (q[2] + f) * 14, a[0] * 0.02, (a[1] - 0.02) * 0.02, (a[2] - giro) * 0.12, a[3] * 0.02, fuera(a[3], 0.02, 2.5), fuera(a[1], -0.6, 0.9), fuera(a[2], -0.7, 0.9)]; }; return [[0.1, 0, giro, 0.2], [1.3, 0, giro, 1.3], [1.6, 0.2, giro, 2]].map((c) => resolver(g, c)).sort((a, b) => a.error - b.error)[0].a; }

// Cómo se escribe un gesto ----------------------------------------------------------
/** `corre`: cuánto se va la cadera a la derecha; `baja`: cuánto se agacha; cada pie, su sitio (x afuera, frente, alto). */
export type Piernas = { corre?: number; baja?: number; d: [x: number, f: number, y?: number]; i: [x: number, f: number, y?: number]; sentado?: boolean; giro?: number };
/** `cabeza`: baja, gira, ladea, adelante. `tronco`: inclina, ladea, tuerce. Lo que gira, gira hacia la derecha. */
export type Clave = { d?: Mano; i?: Mano; cabeza?: number[]; tronco?: number[]; encoge?: number; piernas?: Piernas; recuesta?: number };
/** Va de `a` a `b` y vuelve: `cada` cuántos segundos, qué parte del tiempo `dura` en `b` y cuánto tarda en pasar. */
export type Gesto = { a: Clave; b?: Clave; cada?: number; dura?: number; pasa?: number; vibra?: [canal: number, cuanto: number, veces: number][]; /** La vibración solo suena en `b`. */ enB?: boolean };

const CAIDO: Mano = { ang: [0.04, 0.03, 0.12, 0.26, 0.1, 0.05] }, SUELTO: Mano = { ang: [-0.05, 0.05, 0.16, 0.34, 0.15, 0.1], cierra: 0.3 };
const BOLSILLO: Mano = { en: [0.128, 0.915, 0.062], dedos: [-0.5, -0.8, 0.15], palma: [-0.7, 0, -0.7], cierra: 0.3 }, ATRAS: Mano = { en: [0.0, 0.98, -0.175], dedos: [-0.75, -0.6, 0], palma: [0, -0.2, -1], cierra: 0.5 }, JARRA: Mano = { en: [0.185, 1.03, 0.05], dedos: [-0.5, -0.55, 0.6], palma: [-1, -0.1, -0.2], abre: 0.85, cierra: 0.4 };
const SOPORTE: Mano = { en: [-0.06, 1.12, 0.2], dedos: [-1, 0.12, -0.05], palma: [0, 0.2, -1], cierra: 0.35 }, VASO: Mano = { en: [0.07, 1.2, 0.27], dedos: [-0.55, 0.1, 0.8], palma: [-0.8, 0.05, -0.55], cierra: 0.75 }, PANTALLA: Mano = { en: [0.055, 1.235, 0.27], dedos: [-0.62, 0.68, 0.3], palma: [-0.2, 0.45, -0.85], cierra: 0.55 }, OREJA: Mano = { en: [0.098, 1.6, 0.03], dedos: [-0.12, 0.85, -0.42], palma: [-1, -0.1, 0.05], abre: 0.3, cierra: 0.6 };
const TIRANTE: Mano = { en: [0.11, 1.27, 0.17], dedos: [-0.45, 0.8, 0], palma: [-0.2, 0, -1], cierra: 0.9 }, MUSLO: Mano = { en: [0.11, 1.03, 0.25], dedos: [-0.35, -0.25, 0.9], palma: [0, -1, -0.2], cierra: 0.1 };
/** Parados: con el peso en las dos piernas, en una, en la otra, y con un pie adelante. */
export const PARADOS: Piernas[] = [
  { corre: 0.035, baja: 0.006, d: [0.085, 0], i: [0.15, 0.09], giro: 0.2 }, { corre: -0.035, baja: 0.006, d: [0.15, 0.09], i: [0.085, 0], giro: 0.2 }, { d: [0.115, 0.015], i: [0.115, -0.015], giro: 0.16 }, { corre: 0.03, baja: 0.008, d: [0.08, 0], i: [0.1, 0.17], giro: 0.24 }, { corre: -0.045, baja: 0.01, d: [0.2, 0.03], i: [0.08, 0], giro: 0.3 },
];
const SILLA = 0.535, silla = (d: [number, number, number?], i: [number, number, number?], giro = 0.08): Piernas => ({ d: [d[0], d[1], d[2] ?? SILLA], i: [i[0], i[1], i[2] ?? SILLA], sentado: true, giro });
/** Sentados: pies juntos, uno adelante, estirados, pierna cruzada y tobillos cruzados. */
export const SENTADOS: Piernas[] = [silla([0.11, 0.42], [0.11, 0.44]), silla([0.14, 0.34], [0.13, 0.52]), silla([0.16, 0.44], [0.17, 0.4], 0.3), silla([-0.13, 0.5, 0.72], [0.1, 0.42], -0.1), silla([-0.02, 0.6], [0.0, 0.52], 0.2)];
export const GESTOS = {
  // De pie, esperando.
  descanso: { a: { d: CAIDO, i: CAIDO, cabeza: [0.02, 0.1] }, b: { cabeza: [-0.04, -0.45] }, cada: 11, dura: 0.35, pasa: 0.9 },
  bolsillos: { a: { d: BOLSILLO, i: BOLSILLO, encoge: 0.014, cabeza: [0.06, 0.15], tronco: [0.03] }, b: { cabeza: [-0.02, -0.55], encoge: 0.03 }, cada: 9, dura: 0.3 },
  cruzado: { a: { d: { en: [-0.1, 1.175, 0.205], dedos: [-1, 0.15, -0.1], palma: [0, 0, -1], cierra: 0.3 }, i: { en: [-0.075, 1.12, 0.245], dedos: [-1, 0.05, -0.25], palma: [0, 0, -1], cierra: 0.5 }, tronco: [-0.03], cabeza: [0.03, 0.2, 0.05] }, b: { cabeza: [0.0, -0.4, -0.04], tronco: [-0.02, 0.02, -0.06] }, cada: 10, dura: 0.4, pasa: 1.1 },
  jarra: { a: { d: JARRA, i: JARRA, cabeza: [0, 0.2] }, b: { cabeza: [-0.05, -0.4] }, cada: 9, dura: 0.4 },
  media_jarra: { a: { d: CAIDO, i: JARRA, tronco: [0, -0.03], cabeza: [0, -0.25, -0.05] }, b: { cabeza: [0.05, 0.35, 0.04] }, cada: 8, dura: 0.4 },
  manos_atras: { a: { d: ATRAS, i: { ...ATRAS, en: [0.02, 0.955, -0.19] }, tronco: [-0.04], cabeza: [0.04, 0.1] }, b: { cabeza: [-0.06, -0.5], tronco: [-0.02, 0, -0.08] }, cada: 10, dura: 0.45, pasa: 1.2 },
  frio: { a: { d: { en: [0.025, 1.27, 0.22], dedos: [-0.5, 0.75, 0.3], palma: [-1, 0, -0.1] }, i: { en: [0.025, 1.255, 0.225], dedos: [-0.5, 0.75, 0.3], palma: [-1, 0, -0.1] }, encoge: 0.035, tronco: [0.08], cabeza: [0.14] }, b: { d: { en: [0.03, 1.46, 0.15], dedos: [-0.3, 0.9, 0.1], palma: [-0.7, 0, -0.6], cierra: 0.4 }, i: { en: [0.03, 1.45, 0.155], dedos: [-0.3, 0.9, 0.1], palma: [-0.7, 0, -0.6], cierra: 0.4 }, encoge: 0.045, cabeza: [0.2] }, cada: 6, dura: 0.38, vibra: [[BRAZO_D + 3, 0.05, 3.1], [BRAZO_I + 3, -0.05, 3.1]] },
  reloj: { a: { d: BOLSILLO, i: CAIDO, cabeza: [0, 0.3] }, b: { i: { en: [0.0, 1.24, 0.25], dedos: [-1, 0.05, 0.1], palma: [0, -0.7, -0.7], cierra: 0.8 }, cabeza: [0.38, -0.18], tronco: [0.04] }, cada: 8.5, dura: 0.3, pasa: 0.55 },
  asoma: { a: { d: CAIDO, i: BOLSILLO, cabeza: [0, -0.5], tronco: [0, 0, -0.1] }, b: { cabeza: [0.02, -1.05, -0.1, 0.03], tronco: [0.1, -0.1, -0.35] }, cada: 7, dura: 0.42, pasa: 0.7 },
  para_bus: { a: { d: CAIDO, i: CAIDO, cabeza: [0, -0.8], tronco: [0, 0, -0.2] }, b: { i: { en: [0.52, 1.28, 0.32], dedos: [0.85, 0, 0.5], palma: [0, -1, 0.1] }, cabeza: [0, -0.95], tronco: [0.05, 0, -0.25] }, cada: 9, dura: 0.4, pasa: 0.5, vibra: [[BRAZO_I + 3, 0.09, 2]], enB: true },
  // Con algo en la mano.
  tinto: { a: { d: VASO, i: SOPORTE, cabeza: [0.08, 0.15] }, b: { d: { en: [0.062, 1.475, 0.155], dedos: [-0.72, 0.12, 0.35], palma: [-0.35, 0, -0.95], cierra: 0.75, abre: 0.35 }, cabeza: [-0.1, 0.02], tronco: [-0.03] }, cada: 9, dura: 0.24, pasa: 0.65 },
  tinto_bolsillo: { a: { d: { ...VASO, en: [0.12, 1.16, 0.27] }, i: BOLSILLO, cabeza: [0, -0.3] }, b: { d: { en: [0.062, 1.475, 0.155], dedos: [-0.72, 0.12, 0.35], palma: [-0.35, 0, -0.95], cierra: 0.75, abre: 0.35 }, cabeza: [-0.1, 0.05] }, cada: 11, dura: 0.2, pasa: 0.65 },
  celular: { a: { d: PANTALLA, i: BOLSILLO, cabeza: [0.42, 0.04, 0, 0.02], tronco: [0.05], encoge: 0.008 }, b: { cabeza: [0.02, -0.35], tronco: [0.02] }, cada: 13, dura: 0.16, pasa: 0.45 },
  celular_dos: { a: { d: { ...PANTALLA, en: [0.04, 1.2, 0.27] }, i: { en: [0.045, 1.19, 0.265], dedos: [-0.62, 0.68, 0.3], palma: [-0.2, 0.45, -0.85], cierra: 0.55 }, cabeza: [0.46, 0, 0.03, 0.03], tronco: [0.06] }, b: { cabeza: [0.38, -0.08, -0.05, 0.02] }, cada: 7, dura: 0.4, vibra: [[MANO_I, 0.05, 2.6]] },
  llamada: { a: { d: OREJA, i: BOLSILLO, cabeza: [0.04, 0.12, 0.1] }, b: { i: { en: [0.2, 1.14, 0.3], dedos: [0.1, 0.35, 0.9], palma: [-0.55, 0.8, 0], cierra: 0.1 }, cabeza: [-0.05, -0.25, 0.08], tronco: [0, 0, -0.1] }, cada: 6.5, dura: 0.45, vibra: [[BRAZO_I + 3, 0.16, 1.1]], enB: true },
  foto: { a: { d: { en: [0.07, 1.5, 0.33], dedos: [-0.35, 0.9, 0.1], palma: [-0.75, 0, -0.5], cierra: 0.55 }, i: { en: [0.09, 1.47, 0.33], dedos: [-0.35, 0.9, 0.1], palma: [-0.75, 0, -0.5], cierra: 0.5 }, cabeza: [0.03, 0, 0.04], tronco: [-0.04] }, b: { d: { en: [0.05, 1.24, 0.28], dedos: [-0.6, 0.68, 0.3], palma: [-0.2, 0.45, -0.85], cierra: 0.55 }, i: CAIDO, cabeza: [0.4], tronco: [0.05] }, cada: 9, dura: 0.38, pasa: 0.6 },
  lee: { a: { d: { en: [0.215, 1.17, 0.28], dedos: [-0.3, 0.8, 0.45], palma: [-1, 0, -0.2], cierra: 0.8 }, i: { en: [0.215, 1.17, 0.28], dedos: [-0.3, 0.8, 0.45], palma: [-1, 0, -0.2], cierra: 0.8 }, cabeza: [0.32, 0.16] }, b: { cabeza: [0.36, -0.18] }, cada: 6, dura: 0.5, pasa: 1.8 },
  come: { a: { d: { ...VASO, en: [0.08, 1.22, 0.26] }, i: { en: [0.0, 1.12, 0.24], dedos: [-0.9, 0.1, 0.4], palma: [0, 0.9, -0.3], cierra: 0.2 }, cabeza: [0.1, 0.1] }, b: { d: { en: [0.05, 1.5, 0.14], dedos: [-0.8, 0.3, -0.1], palma: [-0.2, 0, -1], cierra: 0.8, abre: 0.35 }, cabeza: [0.1] }, cada: 4.6, dura: 0.28, pasa: 0.5 },
  baston: { a: { d: { en: [0.2, 0.93, 0.2], dedos: [-0.35, -0.35, 0.85], palma: [-0.3, -1, 0], cierra: 0.9 }, i: { ang: [-0.1, 0.05, 0.2, 0.5, 0.1, 0.1] }, tronco: [0.1], cabeza: [0, 0.2] }, b: { cabeza: [-0.08, -0.35] }, cada: 9, dura: 0.4 },
  bolsa: { a: { d: { ang: [0.02, 0.08, 0.05, 0.1, 0, 0], cierra: 1 }, i: SUELTO, tronco: [0, 0.035], cabeza: [0, 0.2] }, b: { cabeza: [0, -0.45] }, cada: 9, dura: 0.4 },
  // Conversando.
  charla: { a: { d: { en: [0.15, 1.1, 0.27], dedos: [-0.35, 0.25, 0.9], palma: [-0.6, 0.75, 0], cierra: 0.15 }, i: BOLSILLO, cabeza: [0, 0.06, 0.05] }, b: { d: { en: [0.24, 1.24, 0.33], dedos: [0.1, 0.45, 0.85], palma: [-0.35, 0.9, 0], cierra: 0.05 }, cabeza: [-0.07, -0.08, -0.05], tronco: [0.05, 0, 0.06] }, cada: 3.7, dura: 0.42, pasa: 0.42, vibra: [[BRAZO_D + 3, 0.1, 1.3], [CABEZA, 0.04, 0.8]] },
  charla_dos: { a: { d: { en: [0.1, 1.13, 0.26], dedos: [-0.55, 0.3, 0.8], palma: [-0.8, 0.5, -0.2], cierra: 0.2 }, i: { en: [0.1, 1.12, 0.26], dedos: [-0.55, 0.3, 0.8], palma: [-0.8, 0.5, -0.2], cierra: 0.2 }, cabeza: [0.02, 0, -0.05] }, b: { d: { en: [0.3, 1.2, 0.26], dedos: [0.45, 0.4, 0.75], palma: [-0.2, 0.95, 0.1] }, i: { en: [0.3, 1.19, 0.26], dedos: [0.45, 0.4, 0.75], palma: [-0.2, 0.95, 0.1] }, encoge: 0.02, cabeza: [-0.08, 0, 0.1] }, cada: 4.9, dura: 0.36, pasa: 0.4, vibra: [[BRAZO_D + 3, 0.07, 1.1], [BRAZO_I + 3, 0.07, 1.25]] },
  escucha: { a: { d: { en: [0.03, 1.475, 0.135], dedos: [-0.35, 0.85, -0.25], palma: [-0.15, 0, -1], cierra: 0.7 }, i: { en: [-0.07, 1.14, 0.2], dedos: [-1, 0.15, 0], palma: [0, 0.4, -0.9], cierra: 0.3 }, cabeza: [0.08, -0.05, 0.07] }, b: { cabeza: [0.2, 0.05, 0.05] }, cada: 3.4, dura: 0.3, pasa: 0.4 },
  risa: { a: { d: { en: [0.02, 1.1, 0.17], dedos: [-1, 0.05, 0], palma: [0, 0, -1], cierra: 0.2 }, i: CAIDO, cabeza: [0.02, 0.1] }, b: { cabeza: [-0.26, 0, 0.06], tronco: [-0.1], encoge: 0.02 }, cada: 6, dura: 0.3, pasa: 0.35, vibra: [[ENCOGE, 0.008, 4.2], [TRONCO, 0.02, 4.2]], enB: true },
  senala: { a: { d: CAIDO, i: BOLSILLO, cabeza: [0, 0.2] }, b: { d: { en: [0.3, 1.45, 0.52], dedos: [0.1, 0.12, 1], palma: [-0.7, -0.7, 0] }, cabeza: [-0.08, 0.35], tronco: [0.03, 0, 0.12] }, cada: 7.5, dura: 0.45, pasa: 0.55 },
  pinta: { a: { d: { en: [0.24, 1.63, 0.4], dedos: [0.05, 0.62, 0.75], palma: [-0.9, 0, 0.2], cierra: 0.85 }, i: CAIDO, tronco: [-0.03, -0.1], cabeza: [-0.16, -0.1] }, b: { d: { en: [-0.04, 1.34, 0.44], dedos: [-0.2, 0.55, 0.8], palma: [-0.9, 0, 0.1], cierra: 0.85 }, tronco: [0.03, 0.12], cabeza: [0.06, 0.14] }, cada: 2.6, dura: 0.5, pasa: 1.1 },
  saluda: { a: { d: CAIDO, i: SUELTO, cabeza: [0, 0] }, b: { d: { en: [0.31, 1.66, 0.16], dedos: [0.05, 1, 0.05], palma: [0, 0, 1], abre: 0.6 }, cabeza: [-0.08, 0, 0.08] }, cada: 6, dura: 0.42, pasa: 0.4, vibra: [[BRAZO_D + 2, 0.24, 2.2]], enB: true },
  // Mirando: vitrinas, cuadros, altares, la ciudad.
  contempla: { a: { d: ATRAS, i: { ...ATRAS, en: [0.02, 0.955, -0.19] }, cabeza: [0.02, 0.08, 0.05] }, b: { cabeza: [0.16, -0.12, -0.04, 0.05], tronco: [0.2] }, cada: 9, dura: 0.42, pasa: 1.1 },
  piensa: { a: { d: { en: [0.02, 1.48, 0.13], dedos: [-0.45, 0.75, -0.3], palma: [-0.1, 0, -1], cierra: 0.9 }, i: { en: [-0.09, 1.15, 0.2], dedos: [-1, 0.15, 0], palma: [0, 0.4, -0.9], cierra: 0.3 }, cabeza: [0.05, 0.1, 0.08] }, b: { cabeza: [-0.1, -0.15, -0.04] }, cada: 8, dura: 0.4, pasa: 0.9 },
  reza: { a: { d: { en: [0.014, 1.2, 0.2], dedos: [-0.12, 0.95, 0.2], palma: [-1, 0, 0] }, i: { en: [0.014, 1.2, 0.2], dedos: [-0.12, 0.95, 0.2], palma: [-1, 0, 0] }, cabeza: [0.34] }, b: { cabeza: [0.12] }, cada: 13, dura: 0.3, pasa: 1.6 },
  baranda: { a: { d: { en: [0.05, 1.1, 0.36], dedos: [-0.75, 0, 0.6], palma: [0, -1, 0], cierra: 0.5, abre: 0.3 }, i: { en: [0.06, 1.09, 0.36], dedos: [-0.75, 0, 0.6], palma: [0, -1, 0], cierra: 0.5, abre: 0.3 }, tronco: [0.34], cabeza: [-0.26, 0.25] }, b: { cabeza: [-0.2, -0.5] }, cada: 11, dura: 0.45, pasa: 1.4 },
  // Oficios.
  atiende: { a: { d: { en: [0.16, 1.03, 0.33], dedos: [-0.3, -0.25, 0.9], palma: [-0.3, -0.9, 0], cierra: 0.5 }, i: { en: [0.12, 1.02, 0.3], dedos: [-0.4, -0.25, 0.85], palma: [-0.3, -0.9, 0], cierra: 0.5 }, tronco: [0.12], cabeza: [0.32, 0.15] }, b: { d: { en: [0.06, 1.06, 0.36], dedos: [-0.5, -0.2, 0.85], palma: [-0.5, -0.8, 0], cierra: 0.7 }, i: { en: [0.22, 1.03, 0.34], dedos: [0, -0.25, 0.9], palma: [-0.3, -0.9, 0], cierra: 0.4 }, cabeza: [0.24, -0.25] }, cada: 3.3, dura: 0.45, pasa: 0.55, vibra: [[BRAZO_D + 3, 0.08, 1.9], [BRAZO_I + 3, 0.06, 1.3]] },
  ofrece: { a: { d: { en: [0.17, 1.12, 0.32], dedos: [-0.1, 0.1, 1], palma: [-0.2, 1, 0] }, i: JARRA, cabeza: [0, 0.35] }, b: { d: { en: [0.21, 1.2, 0.46], dedos: [0.05, 0.1, 1], palma: [-0.1, 1, 0] }, cabeza: [-0.06, -0.35], tronco: [0.1] }, cada: 5, dura: 0.4 },
  pregona: { a: { d: { en: [0.17, 1.12, 0.32], dedos: [-0.1, 0.1, 1], palma: [-0.2, 1, 0] }, i: CAIDO, cabeza: [0, 0.5] }, b: { d: { en: [0.085, 1.53, 0.15], dedos: [-0.5, 0.75, 0.35], palma: [-0.7, 0, -0.4] }, cabeza: [-0.12, -0.5], tronco: [-0.05, 0, -0.12] }, cada: 6.5, dura: 0.38, pasa: 0.5 },
  cuenta: { a: { d: { en: [0.27, 1.2, 0.33], dedos: [0.25, 0.35, 0.9], palma: [-0.4, 0.9, 0] }, i: { en: [0.2, 1.1, 0.28], dedos: [-0.1, 0.2, 0.95], palma: [-0.7, 0.6, 0] }, cabeza: [-0.04, -0.4], tronco: [0.06, 0, -0.18] }, b: { d: { en: [0.42, 1.56, 0.26], dedos: [0.4, 0.85, 0.3], palma: [-0.5, 0, 0.8], abre: 0.6 }, i: { en: [0.34, 1.32, 0.3], dedos: [0.4, 0.5, 0.75], palma: [-0.2, 0.9, 0], abre: 0.4 }, cabeza: [-0.14, 0.45], tronco: [-0.06, 0.04, 0.22] }, cada: 4.3, dura: 0.46, pasa: 0.5, vibra: [[BRAZO_D + 3, 0.18, 1.2], [BRAZO_I + 3, 0.15, 0.9], [CABEZA, 0.06, 1.1]] },
  aplaude: { a: { d: { en: [0.075, 1.22, 0.3], dedos: [-0.35, 0.65, 0.65], palma: [-1, 0, 0] }, i: { en: [0.075, 1.21, 0.3], dedos: [-0.35, 0.65, 0.65], palma: [-1, 0, 0] }, cabeza: [-0.05] }, b: { d: { en: [0.012, 1.22, 0.31], dedos: [-0.35, 0.65, 0.65], palma: [-1, 0, 0] }, i: { en: [0.012, 1.21, 0.31], dedos: [-0.35, 0.65, 0.65], palma: [-1, 0, 0] } }, cada: 0.42, dura: 0.3, pasa: 0.09 },
  tiple: { a: { d: { en: [0.1, 1.09, 0.235], dedos: [-0.75, -0.5, 0.1], palma: [-0.2, 0, -1], cierra: 0.5, abre: 0.45 }, i: { en: [0.41, 1.245, 0.235], dedos: [-0.2, 0.9, -0.2], palma: [-0.3, 0.2, -0.9], cierra: 0.8 }, cabeza: [0.2, -0.3, -0.06] }, b: { i: { en: [0.35, 1.225, 0.235], dedos: [-0.2, 0.9, -0.2], palma: [-0.3, 0.2, -0.9], cierra: 1 }, cabeza: [0.02, 0.2, 0.05] }, cada: 2.7, dura: 0.45, pasa: 0.18, vibra: [[BRAZO_D + 3, 0.13, 3.3]] },
  barre: { a: { d: { en: [0.02, 1.2, 0.24], dedos: [-0.8, 0.1, 0.5], palma: [-0.4, 0, -0.9], cierra: 1 }, i: { en: [0.06, 0.93, 0.3], dedos: [-0.8, 0, 0.5], palma: [-0.4, 0, -0.9], cierra: 1 }, tronco: [0.2, 0, 0.28], cabeza: [0.3, -0.1] }, b: { tronco: [0.22, 0, -0.32], cabeza: [0.3, 0.12] }, cada: 1.9, dura: 0.42, pasa: 0.5 },
  palomas: { a: { d: { en: [0.12, 1.08, 0.24], dedos: [-0.5, 0.1, 0.8], palma: [-0.2, 1, 0], cierra: 0.7 }, i: { en: [0.02, 1.05, 0.22], dedos: [-0.9, 0.1, 0.4], palma: [0, 1, 0], cierra: 0.5 }, cabeza: [0.3, 0.1], tronco: [0.08] }, b: { d: { en: [0.36, 0.98, 0.42], dedos: [0.35, -0.3, 0.9], palma: [-0.2, -0.8, 0.4] }, cabeza: [0.38, 0.25], tronco: [0.16, 0, 0.16] }, cada: 4.4, dura: 0.24, pasa: 0.32 },
  agachado: { a: { d: { en: [0.17, 0.98, 0.34], dedos: [-0.2, -0.5, 0.85], palma: [-0.4, -0.7, 0], cierra: 0.2 }, i: { en: [0.02, 1.02, 0.34], dedos: [-0.9, 0, 0.3], palma: [0, -1, 0], cierra: 0.4 }, tronco: [0.32], cabeza: [0.1, 0.1], piernas: { baja: 0.5, d: [0.13, -0.04, 0.12], i: [0.16, 0.24], giro: 0.35 } }, b: { cabeza: [0.24, -0.2] }, cada: 5, dura: 0.45 },
  // Sentados.
  sentado: { a: { d: MUSLO, i: MUSLO, cabeza: [0.03, 0.15], tronco: [0.03], piernas: SENTADOS[0] }, b: { cabeza: [-0.03, -0.4] }, cada: 10, dura: 0.4, pasa: 1 },
  sentado_codos: { a: { d: { en: [0.02, 1.06, 0.31], dedos: [-0.7, -0.15, 0.6], palma: [-0.7, 0, -0.5], cierra: 0.6 }, i: { en: [0.02, 1.045, 0.31], dedos: [-0.7, -0.15, 0.6], palma: [-0.7, 0, -0.5], cierra: 0.6 }, tronco: [0.5], cabeza: [-0.3, 0.1], piernas: SENTADOS[2] }, b: { cabeza: [-0.1, -0.35] }, cada: 9, dura: 0.4 },
  sentado_cruza: { a: { d: { en: [0.02, 1.06, 0.27], dedos: [-0.8, -0.2, 0.4], palma: [0, -1, -0.1], cierra: 0.3 }, i: { en: [0.05, 1.05, 0.25], dedos: [-0.8, -0.2, 0.4], palma: [0, -1, -0.1], cierra: 0.3 }, tronco: [-0.06], cabeza: [0.02, 0.2], piernas: SENTADOS[3] }, b: { cabeza: [0, -0.35, -0.05] }, cada: 9, dura: 0.4 },
  sentado_estira: { a: { d: BOLSILLO, i: BOLSILLO, tronco: [-0.16], cabeza: [0.14, 0.1], piernas: SENTADOS[4] }, b: { cabeza: [0.05, -0.4] }, cada: 12, dura: 0.4, pasa: 1.2 },
  sentado_celular: { a: { d: { en: [0.05, 1.15, 0.28], dedos: [-0.62, 0.62, 0.4], palma: [-0.2, 0.6, -0.75], cierra: 0.55 }, i: { ...MUSLO, en: [0.05, 1.03, 0.24] }, tronco: [0.14], cabeza: [0.46, 0.02, 0, 0.03], piernas: SENTADOS[1] }, b: { cabeza: [0, -0.35] }, cada: 14, dura: 0.15, pasa: 0.45 },
  sentado_tinto: { a: { d: { ...VASO, en: [0.08, 1.14, 0.27] }, i: MUSLO, cabeza: [0.02, 0.25], piernas: SENTADOS[1] }, b: { d: { en: [0.062, 1.475, 0.155], dedos: [-0.72, 0.12, 0.35], palma: [-0.35, 0, -0.95], cierra: 0.75, abre: 0.35 }, cabeza: [-0.1, 0.02] }, cada: 10, dura: 0.2, pasa: 0.65 },
  sentado_charla: { a: { d: { en: [0.15, 1.1, 0.28], dedos: [-0.35, 0.2, 0.9], palma: [-0.6, 0.75, 0], cierra: 0.15 }, i: MUSLO, tronco: [0.08], cabeza: [0, 0.25, 0.05], piernas: SENTADOS[1] }, b: { d: { en: [0.25, 1.23, 0.33], dedos: [0.1, 0.45, 0.85], palma: [-0.35, 0.9, 0] }, cabeza: [-0.06, 0.1, -0.05], tronco: [0.02, 0, 0.08] }, cada: 4, dura: 0.42, pasa: 0.42, vibra: [[BRAZO_D + 3, 0.1, 1.3], [CABEZA, 0.04, 0.8]] },
  sentado_lee: { a: { d: { en: [0.2, 1.14, 0.29], dedos: [-0.3, 0.75, 0.5], palma: [-1, 0, -0.2], cierra: 0.8 }, i: { en: [0.2, 1.14, 0.29], dedos: [-0.3, 0.75, 0.5], palma: [-1, 0, -0.2], cierra: 0.8 }, cabeza: [0.34, 0.14], piernas: SENTADOS[3] }, b: { cabeza: [0.38, -0.16] }, cada: 6, dura: 0.5, pasa: 1.8 },
  sentado_libro: { a: { d: { en: [0.115, 1.06, 0.31], dedos: [-0.45, 0.35, 0.8], palma: [-0.5, 0.8, -0.2], cierra: 0.4 }, i: { en: [0.115, 1.06, 0.31], dedos: [-0.45, 0.35, 0.8], palma: [-0.5, 0.8, -0.2], cierra: 0.4 }, tronco: [0.08], cabeza: [0.5, 0.1], piernas: SENTADOS[3] }, b: { cabeza: [0.52, -0.12] }, cada: 5, dura: 0.5, pasa: 1.6 },
  // En una grada baja: codos en las rodillas y las manos sueltas adelante.
  sentado_rodillas: { a: { d: { en: [0.05, 1.16, 0.42], dedos: [-0.6, -0.5, 0.5], palma: [-0.6, -0.4, -0.3], cierra: 0.35 }, i: { en: [0.06, 1.145, 0.42], dedos: [-0.6, -0.5, 0.5], palma: [-0.6, -0.4, -0.3], cierra: 0.35 }, tronco: [0.3], cabeza: [-0.2, 0.18], piernas: SENTADOS[0] }, b: { cabeza: [-0.16, -0.42] }, cada: 9, dura: 0.4, pasa: 1.1 },
  sentado_reza: { a: { d: { en: [0.012, 1.14, 0.24], dedos: [-0.35, 0.75, 0.4], palma: [-1, 0, 0], cierra: 0.3 }, i: { en: [0.012, 1.14, 0.24], dedos: [-0.35, 0.75, 0.4], palma: [-1, 0, 0], cierra: 0.3 }, tronco: [0.16], cabeza: [0.36], piernas: SENTADOS[0] }, b: { cabeza: [0.06], tronco: [0.06] }, cada: 14, dura: 0.35, pasa: 1.5 },
  sentado_mesa: { a: { d: { ...VASO, en: [0.12, 1.255, 0.36] }, i: { en: [0.08, 1.24, 0.32], dedos: [-0.7, 0, 0.6], palma: [-0.2, -1, 0], cierra: 0.3 }, tronco: [0.14], cabeza: [0.04, 0.2], piernas: SENTADOS[0] }, b: { d: { en: [0.06, 1.49, 0.16], dedos: [-0.72, 0.2, 0.2], palma: [-0.35, 0, -0.95], cierra: 0.75, abre: 0.35 }, cabeza: [0.02, -0.15] }, cada: 9, dura: 0.22, pasa: 0.6 },
  sentado_aplaude: { a: { d: { en: [0.075, 1.2, 0.3], dedos: [-0.35, 0.65, 0.65], palma: [-1, 0, 0] }, i: { en: [0.075, 1.19, 0.3], dedos: [-0.35, 0.65, 0.65], palma: [-1, 0, 0] }, cabeza: [-0.05], piernas: SENTADOS[0] }, b: { d: { en: [0.012, 1.2, 0.31], dedos: [-0.35, 0.65, 0.65], palma: [-1, 0, 0] }, i: { en: [0.012, 1.19, 0.31], dedos: [-0.35, 0.65, 0.65], palma: [-1, 0, 0] } }, cada: 0.45, dura: 0.3, pasa: 0.1 },
  // Lo que se lleva al caminar: solo brazos y cabeza; las piernas las pone el paso.
  anda_bolsillos: { a: { d: BOLSILLO, i: BOLSILLO, encoge: 0.012, cabeza: [0.08, 0.05] } },
  anda_celular: { a: { d: PANTALLA, i: SUELTO, cabeza: [0.4, 0.03, 0, 0.02] }, b: { cabeza: [0.02, 0] }, cada: 8, dura: 0.3, pasa: 0.4 },
  anda_llamada: { a: { d: OREJA, i: SUELTO, cabeza: [0.04, 0.08, 0.1] }, b: { i: { en: [0.2, 1.12, 0.28], dedos: [0.1, 0.35, 0.9], palma: [-0.55, 0.8, 0] } }, cada: 7, dura: 0.4 },
  anda_tinto: { a: { d: { ...VASO, en: [0.13, 1.15, 0.26] }, i: SUELTO }, b: { d: { en: [0.062, 1.475, 0.155], dedos: [-0.72, 0.12, 0.35], palma: [-0.35, 0, -0.95], cierra: 0.75, abre: 0.35 }, cabeza: [-0.06] }, cada: 12, dura: 0.15, pasa: 0.6 },
  anda_tirante: { a: { d: TIRANTE, i: TIRANTE, cabeza: [0.03, 0.1] }, b: { cabeza: [0, -0.35] }, cada: 9, dura: 0.3 },
  anda_un_tirante: { a: { d: TIRANTE, i: SUELTO, cabeza: [0.02, -0.15] }, b: { cabeza: [0, 0.35] }, cada: 9, dura: 0.3 },
  anda_abrazado: { a: { d: { en: [-0.1, 1.175, 0.205], dedos: [-1, 0.15, -0.1], palma: [0, 0, -1], cierra: 0.3 }, i: { en: [-0.075, 1.12, 0.245], dedos: [-1, 0.05, -0.25], palma: [0, 0, -1], cierra: 0.5 }, encoge: 0.02, tronco: [0.05], cabeza: [0.12] } },
  anda_bolsa: { a: { d: { ang: [0.02, 0.08, 0.05, 0.1, 0, 0], cierra: 1 }, i: SUELTO, tronco: [0, 0.03] } },
  anda_baston: { a: { d: { en: [0.2, 0.93, 0.2], dedos: [-0.35, -0.35, 0.85], palma: [-0.3, -1, 0], cierra: 0.9 }, i: ATRAS, tronco: [0.12], cabeza: [-0.02, 0.05] } },
  anda_atras: { a: { d: ATRAS, i: { ...ATRAS, en: [0.02, 0.955, -0.19] }, tronco: [0.02], cabeza: [0, 0.2] }, b: { cabeza: [-0.04, -0.3] }, cada: 9, dura: 0.45, pasa: 1 },
} satisfies Record<string, Gesto>;
export type NombreGesto = keyof typeof GESTOS;
/** Cosas de mano que se modelan aparte y siguen a la mano o al pecho. */
export type Enser = 'celular' | 'tinto' | 'periodico' | 'libro' | 'paraguas' | 'baston' | 'bolsa' | 'maletin' | 'tiple' | 'escoba' | 'empanada';
export const TRAE: Partial<Record<NombreGesto, Enser>> = {
  tinto: 'tinto', tinto_bolsillo: 'tinto', celular: 'celular', celular_dos: 'celular', llamada: 'celular', foto: 'celular', lee: 'periodico', come: 'empanada', baston: 'baston', bolsa: 'bolsa', tiple: 'tiple', barre: 'escoba', pinta: 'tinto', sentado_celular: 'celular', sentado_tinto: 'tinto', sentado_lee: 'periodico', sentado_libro: 'libro', sentado_mesa: 'tinto',
  anda_celular: 'celular', anda_llamada: 'celular', anda_tinto: 'tinto', anda_bolsa: 'bolsa', anda_baston: 'baston',
};

// De la palabra a los ángulos ---------------------------------------------------------
const PIERNAS = new Map<Piernas, Float32Array>();
/** Ángulos de las dos piernas, con los tobillos que dejan el pie plano, la cadera y si está sentado. */
function piernas(p: Piernas): Float32Array {
  let o = PIERNAS.get(p); if (o) return o; o = new Float32Array(CANALES); const c = p.corre ?? 0, b = p.baja ?? 0;
  for (const [lado, en, sitio, t] of [[1, PIERNA_D, p.d, TOBILLO_D], [-1, PIERNA_I, p.i, TOBILLO_I]] as const) { const y = sitio[2] ?? TOBILLO[1], a = resolverPie([sitio[0] - lado * c, y + b, sitio[1]], p.giro); o.set(a, en); o[t] = a[3] - a[0] - (y > 0.09 && !p.sentado ? 0.5 : 0); }
  o[CORRE] = c; PIERNAS.set(p, o); return o;
}
const CLAVES = new Map<Mano, number[]>();
const angulos = (m: Mano) => { let a = CLAVES.get(m); if (!a) CLAVES.set(m, (a = resolverMano(m))); return a; };
type Listo = { a: Postura; b: Postura; piernas?: Piernas; g: Gesto };
const LISTOS = new Map<NombreGesto, Listo>();
function clave(c: Clave): Postura {
  const o = new Float32Array(CANALES); for (const [m, en, muneca, cierra] of [[c.d ?? CAIDO, BRAZO_D, MANO_D, CIERRA_D], [c.i ?? CAIDO, BRAZO_I, MANO_I, CIERRA_I]] as const) { const a = angulos(m); for (let i = 0; i < 4; i++) o[en + i] = a[i]; o[muneca] = a[5]; o[muneca + 1] = a[4]; o[cierra] = m.cierra ?? 0; }
  c.tronco?.forEach((v, i) => (o[TRONCO + i] = v)); if (c.cabeza) { o[CABEZA] = c.cabeza[0] ?? 0; o[CABEZA + 1] = c.cabeza[1] ?? 0; o[CABEZA + 2] = c.cabeza[2] ?? 0; o[CUELLO] = c.cabeza[3] ?? 0; } o[ENCOGE] = c.encoge ?? 0; o[RECUESTA] = c.recuesta ?? 0; return o;
}
/** Resuelve todos los gestos de una vez, mientras carga la ciudad: así nadie da un tirón la primera vez que alza la mano. */
export const preparar = () => { for (const n of Object.keys(GESTOS) as NombreGesto[]) listo(n); };
export function listo(n: NombreGesto): Listo { let l = LISTOS.get(n); if (!l) { const g: Gesto = GESTOS[n]; LISTOS.set(n, (l = { a: clave(g.a), b: clave({ ...g.a, ...g.b }), piernas: g.a.piernas, g })); } return l; }

// En movimiento ----------------------------------------------------------------------
const suave = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, azar = (n: number) => { const s = Math.sin(n * 127.1 + 11.3) * 43758.5453; return s - Math.floor(s); };
/** Cuánto está en la segunda clave a los `t` segundos. */
export function pulso(g: Gesto, t: number) { const T = g.cada ?? 8, d = (g.dura ?? 0.4) * T, p = Math.min(g.pasa ?? 0.7, d * 0.6), u = ((t % T) + T) % T; return suave(0, p, u) * (1 - suave(d, d + p, u)); }
/** Suma a `o` el gesto `n` con peso `k`; en `espejo`, con la otra mano. */
function sumar(o: Postura, n: NombreGesto, t: number, k: number, espejo: boolean) {
  const { a, b, g } = listo(n), p = g.b ? pulso(g, t) : 0, v = (i: number) => (a[i] + (b[i] - a[i]) * p) * k;
  if (!espejo) for (let i = 0; i < CANALES; i++) o[i] += v(i);
  else { for (let i = 0; i < 4; i++) { o[BRAZO_D + i] += v(BRAZO_I + i); o[BRAZO_I + i] += v(BRAZO_D + i); } for (let i = 0; i < 2; i++) { o[MANO_D + i] += v(MANO_I + i); o[MANO_I + i] += v(MANO_D + i); } o[CIERRA_D] += v(CIERRA_I); o[CIERRA_I] += v(CIERRA_D); o[TRONCO] += v(TRONCO); o[CABEZA] += v(CABEZA); for (const i of [TRONCO + 1, TRONCO + 2, CABEZA + 1, CABEZA + 2]) o[i] -= v(i); for (const i of [ENCOGE, CUELLO, RECUESTA]) o[i] += v(i); }
  if (g.vibra) for (const [c, amp, hz] of g.vibra) { const i = !espejo ? c : c < 4 ? c + 4 : c < 8 ? c - 4 : c; o[i] += amp * Math.sin(t * hz * 6.283) * (0.65 + 0.35 * Math.sin(t * 0.7)) * (g.enB ? p : 1) * k; }
}
function pisar(o: Postura, p: Piernas, k: number, espejo = false) { const a = piernas(p); for (let i = 0; i < 4; i++) { o[PIERNA_D + i] += a[(espejo ? PIERNA_I : PIERNA_D) + i] * k; o[PIERNA_I + i] += a[(espejo ? PIERNA_D : PIERNA_I) + i] * k; } o[TOBILLO_D] += a[espejo ? TOBILLO_I : TOBILLO_D] * k; o[TOBILLO_I] += a[espejo ? TOBILLO_D : TOBILLO_I] * k; o[CORRE] += a[CORRE] * (espejo ? -k : k); if (!p.sentado) o[TRONCO + 1] -= a[CORRE] * (espejo ? -k : k) * 1.1; }

/** El asiento es más bajo que una banca: la rodilla sube y la canilla sigue a plomo. */
function subirPies(o: Postura, alto: number) { for (const k of [PIERNA_D, PIERNA_I]) { const muslo = o[k], sube = Math.asin(Math.max(-1, Math.min(1, -Math.cos(muslo) + alto / 0.42))) + Math.PI / 2 - muslo; o[k] += sube; o[k + 3] += sube; } }

const joroba = (u: number, c: number, a: number) => { let d = Math.abs(u - c); if (d > 0.5) d = 1 - d; return Math.exp(-((d / a) ** 2)); };
/** Una pierna en su punto `u` del ciclo (0 = apoya el talón): cadera, rodilla y tobillo, en caminata y en carrera. */
function zancada(u: number, corre: number): [number, number, number] {
  const cos = Math.cos((u + 0.05) * 6.283), camina: [number, number, number] = [0.13 + 0.4 * cos, 0.07 + 0.2 * joroba(u, 0.13, 0.08) + 0.98 * joroba(u, 0.72, 0.13), 0.1 * joroba(u, 0.98, 0.07) + 0.13 * joroba(u, 0.42, 0.13) - 0.42 * joroba(u, 0.63, 0.08)]; if (corre <= 0) return camina;
  const trota: [number, number, number] = [0.3 + 0.62 * cos, 0.35 + 0.25 * joroba(u, 0.12, 0.1) + 1.35 * joroba(u, 0.66, 0.17), 0.12 * joroba(u, 0.15, 0.1) - 0.5 * joroba(u, 0.42, 0.1)]; return [0, 1, 2].map((i) => camina[i] + (trota[i] - camina[i]) * corre) as [number, number, number];
}
/** Baja o sube el cuerpo hasta que el pie más bajo toca el piso; al trotar hay un instante en el aire. */
function asentar(o: Postura, corre: number) { let y = 9; for (const [en, t] of [[PIERNA_D, TOBILLO_D], [PIERNA_I, TOBILLO_I]]) { const a = [o[en], o[en + 1], o[en + 2], o[en + 3]]; for (const z of [0.07, -0.15]) y = Math.min(y, pie([0.105, 0, z], a, o[t])[1]); } o[SUBE] = corre > 0 ? Math.max(-y, -0.05 - 0.1 * (1 - corre)) : -y; }

/** Quién es, qué hace y hacia dónde mira. `lista` son los gestos entre los que va cambiando; `anda` es el gesto de caminar. */
export type Accion = { lista: NombreGesto[]; anda?: NombreGesto; /** Zurdo: hace todo con la otra mano. */ zurdo?: boolean; /** Cada cuántos segundos cambia de gesto. */ cambia?: number; piernas?: Piernas; /** Sentado en algo bajo: cuánto sube el piso bajo sus pies, en metros. */ pies?: number };
const orden = (a: Accion, n: number, suerte: number) => a.lista[Math.floor(azar(n * 3.7 + suerte * 91) * a.lista.length) % a.lista.length];
/** Postura de un momento. `f` es la fuerza del paso (0 quieto, 1 camina, 1.5 trota), `fase` su ángulo, y `mira` el giro, la inclinación y el peso de la mirada. Devuelve el gesto que manda, por si trae algo en la mano. */
export function posar(o: Postura, a: Accion, t: number, suerte: number, fase = 0, f = 0, mira?: [giro: number, sube: number, peso: number]): NombreGesto {
  o.fill(0); const T = a.cambia ?? 21, u = t / T + suerte * 17, n = Math.floor(u), cruce = suave(1 - 1.1 / T, 1, u - n), ya = orden(a, n, suerte), otro = orden(a, n + 1, suerte), s = t + suerte * 53, anda = Math.min(1, f / 0.55), quieto = 1 - anda, corre = suave(1, 1.35, f), manda = cruce < 0.5 ? ya : otro, vaiven = Math.sin(fase);
  if (quieto > 0) {
    sumar(o, ya, s, (1 - cruce) * quieto, !!a.zurdo); if (cruce > 0) sumar(o, otro, s, cruce * quieto, !!a.zurdo);
    // Quien espera de pie cambia el peso de una pierna a la otra.
    const p = a.piernas ?? listo(ya).piernas; if (p) pisar(o, p, quieto, p.sentado ? suerte * 7 % 1 < 0.5 : !!a.zurdo), a.pies && p.sentado && subirPies(o, a.pies * quieto); else { const q = t / 13 + suerte * 29, m = Math.floor(q), c = suave(0.9, 1, q - m), en = (k: number) => PARADOS[Math.floor(azar(k * 1.9 + suerte * 57) * PARADOS.length) % PARADOS.length]; pisar(o, en(m), (1 - c) * quieto); if (c > 0) pisar(o, en(m + 1), c * quieto); }
  }
  if (anda > 0) {
    const lleva = a.anda, aire = lleva ? 0.16 : 1, amplio = Math.min(1.15, f) * anda * (0.82 + 0.36 * azar(suerte * 7.7)); if (lleva) sumar(o, lleva, s, anda, false);
    for (const [en, tob, d] of [[PIERNA_D, TOBILLO_D, 0], [PIERNA_I, TOBILLO_I, 0.5]] as const) { const c = (((fase / 6.2832 + d + 0.75) % 1) + 1) % 1, [h, r, e] = zancada(c, corre), g = Math.min(1, 0.45 + 0.6 * f) * anda; o[en] += h * g; o[en + 1] += 0.012 * anda; o[en + 2] += 0.07 * anda; o[en + 3] += r * g; o[tob] += e * g; }
    // Los brazos van al contrario de las piernas; al trotar, el codo se cierra.
    for (const [en, muneca, d, cierra] of [[BRAZO_D, MANO_D, -1, CIERRA_D], [BRAZO_I, MANO_I, 1, CIERRA_I]] as const) { const v = vaiven * d; o[en] += (v * (0.36 + 0.3 * corre) + (lleva ? 0 : 0.02)) * amplio * aire; if (lleva) continue; o[en + 1] += 0.04 * anda; o[en + 2] += (0.14 + 0.3 * corre) * anda; o[en + 3] += (0.24 + 0.16 * Math.max(0, v) * amplio + 1.25 * corre) * anda; o[muneca] += 0.08 * anda; o[cierra] += (0.3 + 0.5 * corre) * anda; }
    o[TRONCO] += (0.03 + 0.1 * corre) * anda; o[TRONCO + 1] -= 0.02 * Math.cos(fase) * amplio; o[TRONCO + 2] += vaiven * 0.09 * amplio; o[CABEZA + 1] -= vaiven * 0.06 * amplio; o[CABEZA] += (0.02 * Math.sin(fase * 2) - 0.04 * corre) * anda; o[CORRE] -= 0.014 * Math.cos(fase) * amplio;
    o[CABEZA + 1] += 0.16 * Math.sin(t * 0.31 + suerte * 40) * anda * (lleva ? 0.3 : 1);
  }
  o[RESPIRA] = 0.0035 * Math.sin(s * 1.55); o[CABEZA] += 0.012 * Math.sin(s * 0.9); o[CABEZA + 1] += 0.03 * Math.sin(s * 0.53); o[TRONCO + 1] += 0.006 * Math.sin(s * 0.41);
  if (mira && mira[2] > 0) { const g = Math.max(-1.25, Math.min(1.25, mira[0])), k = mira[2]; o[CABEZA + 1] += (g * 0.78 - o[CABEZA + 1] - o[TRONCO + 2]) * k; o[TRONCO + 2] += g * 0.18 * k; o[CABEZA] += (-mira[1] - o[CABEZA]) * k * 0.8; }
  if (!(quieto > 0.5 && (a.piernas ?? listo(ya).piernas)?.sentado)) asentar(o, corre * anda); return anda > 0.5 && a.anda ? a.anda : manda;
}
