// El Monumento a las Banderas: una isla redonda con veinte columnas en corona, un sol de flores y el asta mayor en el medio. Dónde queda cada cosa, qué se pisa y qué estorba.
import { estorbos, rueda, type Crudo, type Hito } from './hito.ts';
import type { Point } from './plano.ts';

export const RAD = Math.PI / 180;
/** Radios desde el centro: sardinel, corona de columnas, flores y disco del asta mayor. */
export const ISLA = 21, CORONA = 17.5, FLORES = { r0: 6.6, r1: 13.1, abre: 11.6, alza: 0.12 }, DISCO = 5.6, BORDE = 0.34, N = 20;
/** La base de una columna: hasta dónde se ve el concreto que ya no se sube de un paso. */
export const BASE = 1.1, ASTA = { corona: 23.5, centro: 28 };
/** Ángulo de la columna `i`, desde el frente y hacia la derecha. Las flores van en los mismos ángulos y los caminos entre ellas. */
export const angulo = (i: number) => (i * 360) / N;
export const polar = (r: number, g: number): Point => [r * Math.sin(g * RAD), r * Math.cos(g * RAD)];
/** En qué orden van las banderas de la corona; la de Colombia va en el asta mayor. */
export const PAISES = ['argentina', 'bolivia', 'brasil', 'chile', 'costa_rica', 'cuba', 'ecuador', 'salvador', 'estados_unidos', 'guatemala', 'haiti', 'honduras', 'mexico', 'nicaragua', 'panama', 'paraguay', 'peru', 'dominicana', 'uruguay', 'venezuela'];
/** Bancas del disco: ángulo; miran hacia afuera, al sol de flores. */
export const BANCOS = [45, 135, 225, 315], BANCO = 4.5;
/** Pasos pintados hasta la isla, entre las cuatro bocas. */
export const PASOS = [65, 155, 245, 335];
/** Reflectores del piso: uno por columna, del lado de adentro. */
export const FOCOS = Array.from({ length: N }, (_, i): Point => polar(CORONA - 2.1, angulo(i) + 9));

const entreFlores = (r: number, x: number, f: number) => { if (r < FLORES.r0 || r > FLORES.r1) return false; const g = Math.atan2(x, f) / RAD, paso = 360 / N; return Math.abs(g - Math.round(g / paso) * paso) < FLORES.abre / 2; };
/** Plana hasta la corona; de ahí al sardinel se arrima a la calzada para que siempre sea un solo paso. */
export function piso(x: number, f: number, crudo: Crudo) {
  const r = Math.hypot(x, f); if (r > ISLA) return undefined; if (entreFlores(r, x, f)) return FLORES.alza; if (r < CORONA + 1.7) return 0;
  const k = ISLA / r, t = (r - CORONA - 1.7) / (ISLA - CORONA - 1.7); return (crudo(x * k, f * k) + 0.2) * t;
}
function topes() {
  const { out, redondo, anillo } = estorbos(); redondo(0, 0, BASE, 5); for (let i = 0; i < N; i++) redondo(...polar(CORONA, angulo(i)), BASE, 5);
  for (const g of BANCOS) { const [x, f] = polar(BANCO, g), c = Math.cos(g * RAD), s = Math.sin(g * RAD); anillo([[-1, -0.32], [1, -0.32], [1, 0.32], [-1, 0.32]].map(([u, v]): Point => [x + c * u + s * v, f - s * u + c * v]), 0.95); }
  return out;
}
const PIEDRA = '#d8bda0', FLOR = ['#e0b93c', '#c9473c', '#df8a3a', '#d98aa0'];
export const BANDERAS: Hito = {
  id: 'banderas', mira: 'sur', corre: 0, frente: 0, centro: [0, 0], radio: ISLA,
  cota: (crudo) => Math.max(crudo(0, 0), ...[7, 14, CORONA + 1.7].flatMap((r) => Array.from({ length: 16 }, (_, i) => crudo(...polar(r, i * 22.5))))) + 0.2,
  pisos: [{ en: piso }], topes, huecos: [], andable: [rueda(0, 0, ISLA - 0.2, 40)],
  rondas: [rueda(0, 0, 14.5, 30), [...rueda(0, 0, 20.1, 40)].reverse(), rueda(0, 0, 3.1, 14)],
  bultos: [],
  prismas: [[rueda(0, 0, ISLA, 40), 0.16, '#d9c79f', -0.4], ...Array.from({ length: N }, (_, i): [Point[], number, string, number] => { const g = angulo(i), h = FLORES.abre / 2; return [[polar(FLORES.r0, g - h), polar(FLORES.r0, g + h), polar(FLORES.r1, g + h), polar(FLORES.r1, g - h)], 0.5, FLOR[i % 4], 0]; }), ...[[0, 0] as Point, ...Array.from({ length: N }, (_, i) => polar(CORONA, angulo(i)))].flatMap(([x, f], i): [Point[], number, string, number][] => [[rueda(x, f, 0.8, 8), 4.4, PIEDRA, 0], [rueda(x, f, 0.16, 5), i ? ASTA.corona : ASTA.centro, '#f2f1ec', 4.4]])],
};
