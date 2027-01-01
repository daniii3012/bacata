// San Victorino: la gran mariposa azul sobre su espejo de agua y, alrededor, el madrugón. Dónde queda cada cosa, qué se pisa y qué estorba.
import type { Species } from '../arte/arboles.ts';
import { caja, estorbos, type Crudo, type Hito } from './hito.ts';
import type { Point, Ring } from './plano.ts';

/** `f` corre hacia el sur, que es de donde se mira el frente de la mariposa. */
export const LOTE = { x: 39, f: 30 }, ALZA = 0.2;
/** La mariposa y cuánto crece sobre su modelo. */
export const MARIPOSA: Point = [0, 0], TALLA = 1.15;
/** Anillos alrededor: agua, jardinera y el muro donde se sienta todo el mundo. */
export const AGUA = { x: 9.3, f: 6.3, ocho: 3 }, JARDINERA = 1.55, MURO = { ancho: 0.46, alto: 0.45 };
/** Octágono alargado que crece parejo hacia afuera. Va con el afuera a la derecha de quien lo recorre. */
export function ocho(crece: number): Ring { const X = AGUA.x + crece, F = AGUA.f + crece, c = AGUA.ocho + crece * (2 - Math.SQRT2), [cx, cy] = MARIPOSA; return ([[-X + c, F], [X - c, F], [X, F - c], [X, -F + c], [X - c, -F], [-X + c, -F], [-X, -F + c], [-X, F - c]] as Point[]).map(([x, f]) => [cx + x, cy + f]); }
export const BORDE = JARDINERA + MURO.ancho;
/** Qué tan lejos queda un punto del agua: menos de cero es adentro. */
export const lejos = (x: number, f: number) => { const a = Math.abs(x - MARIPOSA[0]), b = Math.abs(f - MARIPOSA[1]); return Math.max(a - AGUA.x, b - AGUA.f, (a + b - (AGUA.x + AGUA.f - AGUA.ocho)) / Math.SQRT2); };

/** Cada puesto: pieza, x, f y hacia dónde da, en grados desde el sur. */
export type Puesto = [pieza: string, x: number, f: number, giro: number];
/** Medio frente, medio fondo y cuánto se corre hacia su espalda. */
export const MEDIDAS: Record<string, [w: number, d: number, atras?: number]> = {
  vic_toldo: [1.56, 1.3], vic_toldo_tenis: [1.56, 1.3], vic_toldo_hogar: [1.56, 1.3], vic_perchero: [0.86, 0.86], vic_ropa: [0.98, 0.6], vic_maniquies: [1.16, 0.34], vic_gorras: [0.68, 0.36, 0.2], vic_juguetes: [0.92, 0.5], vic_maletas: [1.2, 0.46, 0.27], vic_zorra: [0.38, 0.36, -0.22], vic_bafle: [0.23, 0.2],
  ofi_plastico: [0.9, 0.62], ofi_tintos: [0.53, 0.6], ofi_frutas: [0.8, 0.78], ofi_arepas: [0.68, 0.74], ofi_obleas: [0.53, 0.62], ofi_jugos: [0.7, 0.7], ofi_dulces: [0.5, 0.58], ofi_bultos: [0.7, 0.6],
};
/** El madrugón: dos hileras que se miran por el occidente y una por el norte. */
const OCCIDENTE = [-24, -20.7, -17.4, -14.1, -7.8, -4.5, -1.2, 2.1, 5.4], NORTE = [2, 5.3, 8.6, 11.9, 17, 20.3, 23.6, 26.9];
/** Qué vende cada toldo, hilera por hilera: ropa, tenis u hogar. Nunca dos vecinos iguales. */
const SURTIDO = { r: 'vic_toldo', t: 'vic_toldo_tenis', h: 'vic_toldo_hogar' }, ORDEN = [...'rtrhtrhrt' + 'hrtrhrtrh' + 'trhtrhrt'] as (keyof typeof SURTIDO)[];
export const TOLDOS: Puesto[] = ([...OCCIDENTE.map((f) => [-35, f, 90]), ...OCCIDENTE.map((f) => [-27.5, f, -90]), ...NORTE.map((x) => [x, -25.5, 0])] as [number, number, number][]).map(([x, f, g], i) => [SURTIDO[ORDEN[i]], x, f, g]);
export const PUESTOS: Puesto[] = [
  // De cara a la mariposa, por el occidente.
  ['vic_ropa', -20.6, -17.2, 90], ['vic_perchero', -20.4, -13.6, 90], ['vic_maniquies', -21, -10, 90], ['vic_ropa', -20.6, -6, 90], ['vic_gorras', -21, -2.6, 90], ['vic_perchero', -20.4, 0.6, 90], ['vic_maletas', -21, 4, 90], ['vic_perchero', -20.4, 8, 90],
  // Dos filas al sur, con su pasillo.
  ['vic_juguetes', -15.4, 14.6, 0], ['vic_perchero', -12, 14.6, 0], ['vic_ropa', -8.6, 14.6, 0], ['ofi_plastico', -5.2, 14.6, 0], ['ofi_plastico', 5.2, 14.6, 0], ['vic_maniquies', 8.8, 14.6, 0], ['vic_perchero', 12.2, 14.6, 0], ['vic_ropa', 15.6, 14.6, 0],
  ['ofi_plastico', -14.4, 21.8, 180], ['vic_gorras', -11, 21.8, 180], ['vic_ropa', -7.6, 21.8, 180], ['vic_perchero', -4.4, 21.8, 180], ['vic_maletas', 5, 21.8, 180], ['vic_juguetes', 8.6, 21.8, 180], ['vic_perchero', 12, 21.8, 180], ['ofi_plastico', 15.2, 21.8, 180],
  // Por el oriente, lo de comer y lo que se tiende en el piso.
  ['ofi_jugos', 21, -15.4, -90], ['ofi_frutas', 21, -10.6, -90], ['ofi_arepas', 21, -5.6, -90], ['ofi_obleas', 21, -1, -90], ['ofi_dulces', 21, 3.4, -90], ['ofi_tintos', 21, 8, -90],
  ['ofi_plastico', 26, -14, 90], ['vic_perchero', 26, -9.6, 90], ['vic_ropa', 26, -4.8, 90], ['vic_gorras', 26, -0.4, 90], ['vic_maniquies', 26, 3.8, 90], ['ofi_plastico', 26, 8.2, 90],
];
/** Lo que se carga: zorras y bultos arrimados. */
export const CARGA: Puesto[] = [['vic_zorra', -25.3, -11, 60], ['vic_zorra', -36.4, 9.4, 120], ['vic_zorra', 14.4, -26.4, 20], ['vic_zorra', 29.6, 13.4, -70], ['ofi_bultos', -27.6, 8.7, 90], ['ofi_bultos', -36.9, -10.9, 90], ['ofi_bultos', 0.4, -28.3, 0], ['ofi_bultos', 29.2, -25.9, 0]];
/** De aquí salen la oferta y la música. */
export const BAFLES: Puesto[] = [['vic_bafle', -26.4, 13.4, 110], ['vic_bafle', 18.4, 12.6, -30], ['vic_bafle', 14.4, -24.6, 0]];
export const POSTES: Point[] = [[-16.9, -11.6], [17.4, -12.8], [-17.6, 11.4], [18.4, 17.8]];
export const ARBOLES: [x: number, f: number, talla: number, especie: Species][] = [[35, -19, 1.35, 'urapan'], [35, -9, 1.5, 'caucho'], [35, 1, 1.3, 'urapan'], [-11.4, 27.1, 1.25, 'urapan'], [0, 27.3, 1.45, 'caucho'], [11.4, 27.1, 1.2, 'nogal'], [25.6, 26.6, 1.3, 'urapan']], ALCORQUE = 1.15;
/** Bancas: x, f y hacia dónde miran. */
export const BANCOS: [x: number, f: number, giro: number][] = [[34.6, -14, -90], [34.6, -4, -90], [34.6, 6, -90], [-5.7, 27.4, 180], [5.7, 27.4, 180]];
/** Donde se juntan las palomas. */
export const MAIZ_VICTORINO: Point = [-27.6, 20.4];

const RAD = Math.PI / 180;
/** Del marco de un puesto al de la plaza: `a` a lo largo de su frente, `b` hacia quien compra. */
export const ante = ([, x, f, g]: Puesto, a: number, b: number): Point => [x + a * Math.cos(g * RAD) + b * Math.sin(g * RAD), f - a * Math.sin(g * RAD) + b * Math.cos(g * RAD)];
/** Lo que ocupa un puesto en el piso. */
export function huella(p: Puesto): Ring { const [w, d, atras = 0] = MEDIDAS[p[0]]; return ([[-w, d - atras], [w, d - atras], [w, -d - atras], [-w, -d - atras]] as Point[]).map(([a, b]) => ante(p, a, b)); }
const ALTO: Record<string, number> = { vic_toldo: 2.3, vic_toldo_tenis: 2.3, vic_toldo_hogar: 2.3, ofi_plastico: 0.7, ofi_bultos: 0.9, vic_bafle: 0.95, vic_maletas: 1.5, vic_ropa: 1.15, vic_juguetes: 1.1 };

export const piso = (x: number, f: number, crudo: Crudo) => (Math.abs(x) > LOTE.x || Math.abs(f) > LOTE.f ? undefined : crudo(x, f) + ALZA);
export const tronco = (talla: number, especie: Species) => (especie === 'caucho' ? 0.42 : 0.26) * talla + 0.06;

function topes() {
  const { out, pon, redondo, anillo } = estorbos();
  // El muro, la jardinera y el agua son una sola isla.
  anillo(ocho(BORDE), 0.9); anillo(ocho(-1.1), 5);
  for (const p of [...TOLDOS, ...PUESTOS, ...CARGA, ...BAFLES]) if (p[0] === 'vic_perchero') redondo(p[1], p[2], 0.88, 1.75); else anillo(huella(p), ALTO[p[0]] ?? 1.5);
  for (const [x, f] of POSTES) redondo(x, f, 0.44, 9);
  for (const [x, f, talla, especie] of ARBOLES) redondo(x, f, tronco(talla, especie), 6);
  for (const [x, f, g] of BANCOS) { const largo = g % 180 === 0; pon(x - (largo ? 1 : 0.32), x + (largo ? 1 : 0.32), f - (largo ? 0.32 : 1), f + (largo ? 0.32 : 1), 0.95); }
  return out;
}

/** Vueltas de la gente: alrededor de la mariposa, por las calles de toldos y por el pasillo de la ropa. */
const RONDAS: Ring[] = [
  ocho(BORDE + 2.9), ocho(BORDE + 2).reverse(),
  [[-32, -27], [-32, 10.6], [-30.5, 10.6], [-30.5, -27]], [[-31.6, -25], [-31.6, -11], [-24.2, -11.9], [-24.2, 10.4], [-31.4, 11.4]].map(([x, f]): Point => [x, f]).reverse(),
  [[-0.6, -22], [29.6, -22], [29.6, -23.2], [-0.6, -23.2]],
  [[-24, -20.4], [-24, 11.4], [-19.8, 24.3], [19.8, 24.3], [30.6, 17.4], [30.6, -20.4]], [[30.9, -20], [30.9, 17.8], [20.2, 24.7], [-20.2, 24.7], [-25.6, 15.4], [-23.4, 11], [-23.4, -20]],
  [[-17.4, 17.5], [17.2, 17.5], [17.2, 19], [-17.4, 19]], [[1.8, 24.4], [1.8, 11.4], [-1.8, 11.4], [-1.8, 24.4]], [[23.4, -18.4], [23.4, 11], [24, 11], [24, -18.4]],
];
/** Matas de la jardinera, repartidas por el medio del anillo. */
const matas = (() => { const r = ocho(JARDINERA * 0.5), out: [number, number, number, Species, number][] = []; let n = 0; r.forEach((p, i) => { const q = r[(i + 1) % r.length], largo = Math.hypot(q[0] - p[0], q[1] - p[1]), k = Math.round(largo / 0.95); for (let j = 0; j < k; j++, n++) { const t = (j + 0.5) / k, s = ((n * 7) % 5) * 0.09 - 0.18; out.push([p[0] + (q[0] - p[0]) * t + s, p[1] + (q[1] - p[1]) * t - s, 0.62 + ((n * 3) % 4) * 0.1, n % 4 === 2 ? 'flores' : 'mata', ALZA + 0.36]); } }); return out; })();
const lona = ['#2f6fb0', '#c2452f', '#dba334', '#3d8a5a', '#e4dcc8', '#7a4488'];
export const VICTORINO: Hito = {
  id: 'san-victorino', mira: 'sur', corre: 0, frente: 0, centro: [0, 0], radio: 50, anden: 'calado',
  cota: (crudo) => crudo(0, 0) + ALZA,
  pisos: [{ en: piso }], topes, huecos: [caja(-LOTE.x + 0.1, LOTE.x - 0.1, -LOTE.f + 0.1, LOTE.f - 0.1)], andable: [], rondas: RONDAS,
  siembra: [...ARBOLES, ...matas],
  bultos: TOLDOS.map(([, x, f, g], i): Hito['bultos'][number] => { const [w, d] = g ? [1.3, 1.55] : [1.55, 1.3]; return [x - w, x + w, f - d, f + d, 0.7, lona[(i * 5) % 6], 2.1]; }),
  // La mariposa en el mapa: cuatro alas y el arco.
  prismas: [-1, 1].flatMap((s): NonNullable<Hito['prismas']> => [
    [[[s * 0.4, 0.2], [s * 4.4, -1.4], [s * 7.4, 0.6], [s * 6.8, 2.6], [s * 3.4, 3]], 2.4, '#2a68b8', 0.4], [[[s * 0.3, -0.2], [s * 2, -4.8], [s * 5, -4.6], [s * 6, -2.6], [s * 3.6, -0.6]], 2.6, '#1c58a8', 4.4], [caja(s * 2.1, s * 2.9, 1.8, 4.4), 6.6, '#2f74c4', 0],
  ]),
};
