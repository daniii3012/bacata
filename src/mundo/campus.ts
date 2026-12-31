// Ciudad Universitaria: el campus con forma de búho. El anillo vial dibuja la silueta, las canchas son los ojos y las alamedas, las alas.
// Todo se traza en metros propios (u hacia la derecha del búho, v hacia la cabeza) y se lleva al mundo; aquí no se dibuja nada.
import type { Point, Ring } from './plano.ts';

/** Dónde queda el centro del búho y cuánto se ladea hacia el noroccidente, como el campus de verdad. */
export const SITIO = { centro: [-682, 1345] as Point, ladeo: 30 };
const A = (SITIO.ladeo * Math.PI) / 180, C = Math.cos(A), S = Math.sin(A);
/** De metros del campus al mundo y de vuelta. */
export const alMundo = ([u, v]: Point): Point => [SITIO.centro[0] + u * C - v * S, SITIO.centro[1] + u * S + v * C];
export const alCampus = ([x, y]: Point): Point => { const p = x - SITIO.centro[0], q = y - SITIO.centro[1]; return [p * C + q * S, -p * S + q * C]; };

/** Curva que pasa por todos los puntos, con un punto cada `paso` metros. */
export function curva(p: Ring, paso = 3, cerrada = false): Ring {
  const n = p.length, out: Ring = [], en = (i: number): Point => (cerrada ? p[(i + n) % n] : i < 0 ? [2 * p[0][0] - p[1][0], 2 * p[0][1] - p[1][1]] : i >= n ? [2 * p[n - 1][0] - p[n - 2][0], 2 * p[n - 1][1] - p[n - 2][1]] : p[i]);
  for (let i = 0; i < (cerrada ? n : n - 1); i++) {
    const [a, b, c, d] = [en(i - 1), en(i), en(i + 1), en(i + 2)], k = Math.max(1, Math.round(Math.hypot(c[0] - b[0], c[1] - b[1]) / paso));
    for (let s = 0; s < k; s++) { const t = s / k, f = (e: 0 | 1) => 0.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t * t * t); out.push([f(0), f(1)]); }
  }
  if (!cerrada) out.push(p[n - 1]); return out;
}
const espejo = (r: Ring): Ring => r.map(([u, v]) => [-u, v]), giro = (n: number, r: number, [cu, cv]: Point, q = r): Ring => Array.from({ length: n }, (_, i) => { const a = (i / n) * Math.PI * 2; return [cu + Math.cos(a) * r, cv + Math.sin(a) * q]; });

/** Medio búho: de la frente a la oreja y de la oreja, por el costado, hasta la cola. */
const FRENTE: Ring = [[0, 121], [17, 122], [36, 129], [60, 149]], COSTADO: Ring = [[60, 149], [72, 126], [79, 100], [78, 75], [71, 53], [77, 28], [87, -2], [91, -34], [87, -66], [73, -98], [49, -126], [23, -142], [0, -147]];
/** Eje del anillo vial, cerrado y en orden antihorario. Las orejas quedan en punta: ahí se parte la curva. */
export const ANILLO: Ring = [...curva([...espejo(COSTADO), ...[...COSTADO].reverse().slice(1)]).slice(0, -1), ...curva([...[...FRENTE].reverse(), ...espejo(FRENTE).slice(1)]).slice(0, -1)];
export const CALZADA = 7;

export type Paseo = { linea: Ring; ancho: number; /** Alameda con árboles a lado y lado. */ alameda?: boolean };
/** Las alas: dos alamedas que bajan de los hombros a la cola. */
const ALA: Ring = [[66, 50], [57, 33], [52, 12], [44, -8], [37, -28], [33.5, -56], [30, -80], [27, -100], [19, -124], [8, -141]];
export const PASEOS: Paseo[] = [
  { linea: curva(ALA), ancho: 4.2, alameda: true }, { linea: curva(espejo(ALA)), ancho: 4.2, alameda: true },
  { linea: [[0, 45], [0, 11]], ancho: 5 }, { linea: [[0, -3], [0, -14]], ancho: 7 }, { linea: [[0, -54], [0, -66]], ancho: 9 }, { linea: [[0, -82], [0, -105]], ancho: 4 }, { linea: [[0, -119], [0, -143]], ancho: 5 },
  ...[-1, 1].flatMap((s): Paseo[] => [{ linea: [[s * 45, -10], [s * 23, -22.7]], ancho: 3.4 }, { linea: [[s * 35, -46], [s * 26, -46]], ancho: 5 }, { linea: curva([[0, 22], [s * 20, 19], [s * 53, 17]]), ancho: 2.8 }, { linea: curva([[s * 3, 45], [s * 12, 51], [s * 40, 53], [s * 66, 50]]), ancho: 3 }, { linea: [[s * 52, 13], [s * 58, 13]], ancho: 2.6 }, { linea: [[s * 30, -103], [s * 64, -103]], ancho: 2.6 }]),
  // Las patas: salen de la cola hacia la Calle 26.
  ...[-1, 1].map((s): Paseo => ({ linea: curva([[s * 16, -146], [s * 20, -157], [s * 27, -170], [s * 30, -186]]), ancho: 4.4 })),
];
/** Vías que salen del anillo hasta la reja: la 45, la oreja occidental y la 26. */
export const ACCESOS: { linea: Ring; ancho: number; nombre: string }[] = [
  { nombre: 'Portería de la 45', linea: curva([[79, 22], [104, 4], [136, -20], [166, -44], [188, -64]]), ancho: 8 },
  { nombre: 'Portería occidental', linea: curva([[-60, 149], [-78, 155], [-104, 151], [-135, 139]]), ancho: 7 },
  { nombre: 'Portería del parque', linea: curva([[60, 149], [66, 157], [70, 170]]), ancho: 6 },
];

/** Los ojos: pista atlética a un lado y campo de softbol al otro, del mismo tamaño para que la mirada quede pareja. */
export const OJOS = ([[-37, 88], [37, 88]] as Point[]).map((c) => ({ centro: c, borde: giro(72, 32, c, 31), pista: giro(72, 30.4, c, 29.4), prado: giro(72, 24, c, 23), pupila: giro(40, 9.4, c) }));
/** El pico: plazoleta triangular de ladrillo entre las dos canchas. */
export const PICO: Ring = [[-11, 70], [0, 45], [11, 70], [0, 74]];
export const PLAZA = { centro: [0, -34] as Point, ancho: 52, fondo: 40 };
const rect = ([u, v]: Point, a: number, b: number): Ring => [[u - a / 2, v - b / 2], [u + a / 2, v - b / 2], [u + a / 2, v + b / 2], [u - a / 2, v + b / 2]];
export const PLAZAS: Ring[] = [rect(PLAZA.centro, PLAZA.ancho, PLAZA.fondo), PICO];

export type Obra = { id: string; nombre: string; clase: 'aulas' | 'biblioteca' | 'auditorio' | 'torre' | 'patio' | 'museo'; centro: Point; ancho: number; fondo: number; pisos: number; piso: number; /** Hacia dónde da la fachada principal, en el campus. */ mira: 'norte' | 'sur' | 'oriente' | 'occidente' };
const obra = (id: string, nombre: string, clase: Obra['clase'], u: number, v: number, ancho: number, fondo: number, pisos: number, mira: Obra['mira'], piso = 3.5): Obra => ({ id, nombre, clase, centro: [u, v], ancho, fondo, pisos, piso, mira });
export const OBRAS: Obra[] = [
  obra('derecho', 'Derecho', 'aulas', -31, 33, 38, 12, 3, 'sur'), obra('sociologia', 'Sociología', 'aulas', 31, 33, 38, 12, 3, 'sur'), obra('humanas', 'Ciencias Humanas', 'aulas', 0, 4, 44, 13, 4, 'sur'),
  obra('artes', 'Artes', 'aulas', -64, -4, 12, 38, 3, 'oriente'), obra('filosofia', 'Filosofía', 'aulas', 64, -4, 12, 38, 3, 'occidente'),
  obra('auditorio', 'Auditorio', 'auditorio', -58, -49, 32, 32, 3, 'oriente', 4.6), obra('posgrados', 'Posgrados', 'patio', 60, -47, 34, 34, 2, 'occidente', 4),
  obra('biblioteca', 'Biblioteca Central', 'biblioteca', 0, -74, 52, 16, 5, 'norte'), obra('ingenieria', 'Ingeniería', 'aulas', -48, -92, 30, 12, 4, 'norte'), obra('torre', 'Torre de Enfermería', 'torre', 50, -90, 22, 13, 9, 'norte', 3.3),
  obra('museo', 'Museo de Arquitectura', 'museo', 0, -112, 30, 13, 2, 'sur', 4), obra('gimnasio', 'Concha acústica', 'museo', 0, 102, 11, 11, 1, 'sur', 5),
  // Fuera del anillo, entre los árboles.
  obra('agronomia', 'Agronomía', 'aulas', 122, 26, 40, 12, 3, 'sur'), obra('veterinaria', 'Veterinaria', 'aulas', 128, -62, 12, 40, 3, 'occidente'), obra('quimica', 'Química', 'aulas', 100, -108, 34, 12, 3, 'norte'), obra('fisica', 'Física', 'aulas', 158, 2, 34, 12, 2, 'sur'), obra('cine', 'Cine y Televisión', 'aulas', -106, 70, 12, 34, 2, 'oriente'),
];
/** Contorno de un edificio en el mundo, en orden antihorario. */
export const contorno = (o: Obra, extra = 0): Ring => rect(o.centro, o.ancho + extra * 2, o.fondo + extra * 2).map(alMundo);

/** Distancia de un punto del campus a una línea quebrada. */
export function aLinea([u, v]: Point, l: Ring, cerrada = false) {
  let d = 1e9; for (let i = cerrada ? 0 : 1; i < l.length; i++) { const a = l[(i || l.length) - 1], b = l[i], x = b[0] - a[0], y = b[1] - a[1], k = Math.max(0, Math.min(1, ((u - a[0]) * x + (v - a[1]) * y) / (x * x + y * y || 1))); d = Math.min(d, Math.hypot(u - a[0] - x * k, v - a[1] - y * k)); } return d;
}
export const adentro = ([x, y]: Point, r: Ring) => { let si = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > y !== r[j][1] > y && x < ((r[j][0] - r[i][0]) * (y - r[i][1])) / (r[j][1] - r[i][1]) + r[i][0]) si = !si; return si; };
/** Qué tan despejado tiene que quedar un punto del campus para sembrar: `true` si no estorba a nada trazado. */
export function libre(p: Point, m = 1.6) {
  if (aLinea(p, ANILLO, true) < CALZADA / 2 + 1.6 + m || ACCESOS.some((a) => aLinea(p, a.linea) < a.ancho / 2 + 1 + m) || PASEOS.some((a) => aLinea(p, a.linea) < a.ancho / 2 + m)) return false;
  if (OJOS.some((o) => Math.hypot(p[0] - o.centro[0], p[1] - o.centro[1]) < 32 + m) || PLAZAS.some((r) => adentro(p, r) || aLinea(p, r, true) < m)) return false;
  return !OBRAS.some((o) => Math.abs(p[0] - o.centro[0]) < o.ancho / 2 + 2 + m && Math.abs(p[1] - o.centro[1]) < o.fondo / 2 + 2 + m);
}
/** Límite del recinto en el mundo, si el plano lo trae. */
export const recintoDe = (greens: { tipo: string; ring: Ring }[]) => greens.find((g) => g.tipo === 'campus')?.ring;
