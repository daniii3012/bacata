// Sede de la Macarena de la Universidad Distrital: un solo techo rojo que baja con la ladera, perforado por patios.
// Se traza en metros propios: `x` corre por el frente de norte a sur y `d` sube desde el andén de la Circunvalar hacia el cerro.
// Aquí no se dibuja nada: lo usan el generador, quien camina, la siembra, el mapa, el modelo y las pruebas.
import type { Point, Ring } from './plano.ts';

/** Esquina norte del predio, sobre el borde del andén. */
const ORIGEN: Point = [689.9, 609.7], LARGO = Math.hypot(0.12, 0.9928), SUR: Point = [-0.12 / LARGO, -0.9928 / LARGO], CERRO: Point = [0.9928 / LARGO, -0.12 / LARGO];
export const aMundo = ([x, d]: Point): Point => [ORIGEN[0] + x * SUR[0] + d * CERRO[0], ORIGEN[1] + x * SUR[1] + d * CERRO[1]];
export const aSede = ([px, py]: Point): Point => { const a = px - ORIGEN[0], b = py - ORIGEN[1]; return [a * SUR[0] + b * SUR[1], a * CERRO[0] + b * CERRO[1]]; };

/** Rectángulo en metros de la sede: de x0 a x1 por el frente y de d0 a d1 cuesta arriba. */
export type Trozo = [x0: number, x1: number, d0: number, d1: number];
export type Piso = { t: Trozo; z: number };
export const esquinas = ([x0, x1, d0, d1]: Trozo): Ring => ([[x0, d1], [x1, d1], [x1, d0], [x0, d0]] as Point[]).map(aMundo);

/** Alto de piso a piso, corrida de cada nivel cuesta arriba, ancho de crujía y altura del techo sobre el ventanal. */
export const NIVEL = 3.6, TRAMO = 9.5, VANO = 7.2, LUZ = 2.95, CAIDA = NIVEL / TRAMO, NIVELES = 4;
/** Lo que sale la matera por delante del ventanal, y lo que se abre cada patio hacia abajo. */
export const VUELO = 4.8, PATIO = 4.2;
export type Vano = { i: number; x0: number; x1: number; /** Dónde arranca su piso de abajo. */ frente: number; z: number; /** Lo que el techo del centro sobresale. */ sube: number; clase: 'ala' | 'centro' | 'auditorio' };
/** Doce vanos: al ir hacia el sur cada crujía se corre hacia el cerro y sube un escalón. Los dos del centro van parejos. */
export const VANOS: Vano[] = Array.from({ length: 12 }, (_, i): Vano => { const j = i < 6 ? i : i - 1, centro = i === 5 || i === 6; return { i, x0: i * VANO, x1: (i + 1) * VANO, frente: 12 + 2.4 * j, z: +(81.6 + 1.3 * j).toFixed(2), sube: centro ? 1.3 : 0, clase: centro ? 'centro' : i > 6 && i < 10 ? 'auditorio' : 'ala' }; });
export const ANCHO = VANOS.length * VANO, HONDO = NIVELES * TRAMO + 0.6;
/** Altura del techo inclinado de un vano. */
export const techo = (v: Vano, d: number) => v.z + LUZ + v.sube + CAIDA * (d - v.frente - 0.9);
/** Patios en damero: cuáles vanos se abren en cada fila. La fila cero es el frente, siempre abierto. */
export const hayPatio = (i: number, n: number) => n > 0 && ((i + n) % 2 === 0 || (n === 2 && (i === 1 || i === 9)));
/** Un patio va de su matera al ventanal del piso siguiente. */
export const patioEn = (v: Vano, n: number): Piso => ({ t: [v.x0, v.x1, v.frente + n * TRAMO - PATIO, v.frente + n * TRAMO + 0.9], z: v.z + n * NIVEL });

/** Plaza de La Aburrida, al pie de la escalinata. */
export const PLAZA_Z = 84.4;
export const CENTRO: Trozo = [5 * VANO, 7 * VANO, 14.5, 28.2], PORTICO_Z = VANOS[5].z, PORTICO_D = 24.6;
const [CX0, CX1] = CENTRO;
/** Escalera de calle: baja de la plaza al andén. */
export const BAJADA = { x0: 45.4, x1: 49.6, d: 4.2, huella: 0.34, contra: 0.175 };
export const PLAZA: Trozo[] = [[26, BAJADA.x0, 3, 14.5], [BAJADA.x0, CX1, BAJADA.d, 14.5], [26, 4 * VANO, 14.5, VANOS[3].frente - 3.9], [4 * VANO, CX0 - 0.7, 14.5, VANOS[4].frente - 3.9], [CX0 - 0.7, CX0, 14.4, 14.5]];
export const ESCALINATA = { x0: CX0, x1: CX1, d: 14.5, pasos: 20, huella: 0.36, contra: (PORTICO_Z - PLAZA_Z) / 20 };
/** Auditorio: el techo del ala sur sigue bajando hasta casi tocar la plaza. */
export const AUDITORIO = { t: [CX1, 10 * VANO, 9.5, 27] as Trozo, bajo: 87.6, alto: 92.24 };
export const techoAuditorio = (d: number) => AUDITORIO.bajo + ((AUDITORIO.alto - AUDITORIO.bajo) * (d - AUDITORIO.t[2])) / (AUDITORIO.t[3] - AUDITORIO.t[2]);
/** Camino de descansos: de la portería, al norte, a la plaza. Tres tramos de ocho peldaños. */
export const PORTERIA: Piso = { t: [6.6, 12.2, 0, 6.2], z: 80.15 };
export const CAMINO = { d0: 3, d1: 6.2, x: 12.2, tramos: 3, pasos: 8, huella: 0.36, contra: (PLAZA_Z - PORTERIA.z) / 24, descanso: 2.58 };

/** Peldaños y descansos del camino, de abajo hacia arriba. */
export function camino(): (Piso & { descanso: boolean })[] {
  const out: (Piso & { descanso: boolean })[] = []; let x = CAMINO.x, z = PORTERIA.z;
  for (let t = 0; t < CAMINO.tramos; t++) { for (let p = 0; p < CAMINO.pasos; p++) { z += CAMINO.contra; out.push({ t: [x, x + CAMINO.huella, CAMINO.d0, CAMINO.d1], z, descanso: false }); x += CAMINO.huella; } if (t < CAMINO.tramos - 1) { out.push({ t: [x, x + CAMINO.descanso, CAMINO.d0, CAMINO.d1], z, descanso: true }); x += CAMINO.descanso; } }
  return out;
}
export const escalinata = (): Piso[] => Array.from({ length: ESCALINATA.pasos }, (_, k): Piso => ({ t: [ESCALINATA.x0, ESCALINATA.x1, ESCALINATA.d + k * ESCALINATA.huella, ESCALINATA.d + (k + 1) * ESCALINATA.huella], z: PLAZA_Z + (k + 1) * ESCALINATA.contra }));
export const bajada = (n = 14): Piso[] => Array.from({ length: n }, (_, k): Piso => ({ t: [BAJADA.x0, BAJADA.x1, BAJADA.d - (k + 1) * BAJADA.huella, BAJADA.d - k * BAJADA.huella], z: PLAZA_Z - (k + 1) * BAJADA.contra }));
/** Todo lo que se camina con piso propio. */
export const pisos = (): Piso[] => [PORTERIA, ...camino(), ...PLAZA.map((t): Piso => ({ t, z: PLAZA_Z })), ...escalinata(), { t: [CX0, CX1, ESCALINATA.d + ESCALINATA.pasos * ESCALINATA.huella, CENTRO[3]], z: PORTICO_Z }];

const lejos = ([x0, x1, d0, d1]: Trozo, x: number, d: number) => Math.hypot(Math.max(x0 - x, 0, x - x1), Math.max(d0 - d, 0, d - d1));
/** Lo construido, para que nada crezca encima. */
const OBRA: Trozo[] = [...VANOS.map((v): Trozo => [v.x0, v.x1, v.frente - 4, v.frente + HONDO]), AUDITORIO.t, ...PLAZA, [BAJADA.x0, BAJADA.x1, 0, BAJADA.d], [CX0, CX1, 14, 29], [CAMINO.x, 26, CAMINO.d0, CAMINO.d1], PORTERIA.t];
export const libreEnSede = (x: number, y: number, m = 1.5) => { const [a, d] = aSede([x, y]); return a < -40 || a > ANCHO + 40 || d < -10 || d > 110 || !OBRA.some((t) => lejos(t, a, d) < m); };
/** Tramo de la Circunvalar al que la sede le da la cara: ahí no va muro de contención. */
export const PREDIO: Trozo = [-4, ANCHO + 4, -2, 82];
export const enPredio = (x: number, y: number) => lejos(PREDIO, ...aSede([x, y])) === 0;

/** Interpola una medida entre los centros de los vanos. */
const entre = (x: number, mide: (v: Vano) => number) => { const u = Math.max(0, Math.min(VANOS.length - 1.001, x / VANO - 0.5)), i = Math.floor(u); return mide(VANOS[i]) + (mide(VANOS[i + 1]) - mide(VANOS[i])) * (u - i); };
/** Pisos que el terreno no puede tapar. */
const BAJO: Piso[] = [...pisos(), ...VANOS.flatMap((v): Piso[] => [...(v.clase === 'ala' ? [{ t: [v.x0, v.x1, v.frente - 3.9, v.frente + 0.9] as Trozo, z: v.z }] : []), ...Array.from({ length: NIVELES }, (_, n) => n).filter((n) => hayPatio(v.i, n)).map((n) => patioEn(v, n))]), ...[0, 1, 2, 3].map((k): Piso => ({ t: [AUDITORIO.t[0], AUDITORIO.t[1], 9.5 + k * 4.4, 9.5 + (k + 1) * 4.4], z: techoAuditorio(9.5 + k * 4.4) - 0.4 }))], CAMINABLE = new Set(pisos().map((p) => p.t.join()));
/** Ladera tallada: sale de la vía, llega a ras del frente, sube con el edificio y se empata con el cerro. */
export function ladera([px, py]: Point, natural: (p: Point) => number): number {
  const p: Point = [px, py], h = natural(p), [x, d] = aSede(p); if (x < -60 || x > ANCHO + 60 || d < 0 || d > 170) return h;
  const c = Math.max(-2, Math.min(ANCHO + 2, x)), frente = entre(c, (v) => v.frente), z = entre(c, (v) => v.z), via = natural(aMundo([c, -2])), afuera = Math.max(-2 - x, 0, x - ANCHO - 2), atras = Math.max(0, d - frente - HONDO);
  const e = Math.min(d, frente + HONDO), cae = e < frente - 4 ? via + ((z - 0.5 - via) * e) / (frente - 4) : e < frente + TRAMO ? z - 0.5 : z - 0.5 + CAIDA * (e - frente - TRAMO), k = 1.05 * atras + 0.85 * afuera;
  let g = Math.max(cae - k, Math.min(cae + k, h)); for (const b of BAJO) if (lejos(b.t, x, d) < (CAMINABLE.has(b.t.join()) ? 10.5 : 7.4)) g = Math.min(g, b.z - 0.3); return g;
}
/** Volúmenes para el mapa: cada vano, piso por piso, y el auditorio. */
export const volumenes = (): { ring: Ring; base: number; alto: number }[] => [
  ...VANOS.flatMap((v) => Array.from({ length: NIVELES }, (_, n) => { const d0 = v.frente + n * TRAMO + 0.9, base = v.z + n * NIVEL; return { ring: esquinas([v.x0, v.x1, n || v.clase !== 'centro' ? d0 : PORTICO_D, d0 + TRAMO]), base: v.z - 1, alto: base + LUZ + v.sube + (TRAMO * CAIDA) / 2 - v.z + 1 }; })),
  ...[0, 1, 2].map((k) => { const d = 9.5 + (k * 17.5) / 3; return { ring: esquinas([AUDITORIO.t[0], AUDITORIO.t[1], d, d + 17.5 / 3]), base: PLAZA_Z, alto: techoAuditorio(d + 3) - PLAZA_Z }; }),
];
