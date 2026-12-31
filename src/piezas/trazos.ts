// Trazos: las formas sueltas con que se arman a mano los edificios que no vienen de una pieza horneada.
import { Marco, type Color, type Masa } from './kit.ts';
import type { Point, Ring } from '../mundo/plano.ts';
import type { Material } from './pintura.ts';

export type P3 = [number, number, number];
type Op = Parameters<Masa['cara']>[3];
const BLANCO: Color = [1, 1, 1];

export const plano = (m: Masa, k: Marco, x0: number, x1: number, z0: number, z1: number, f: number, mat: Material, c: Color, op: Op = {}) => m.cara([k.p(x0, z0, f), k.p(x1, z0, f), k.p(x1, z1, f), k.p(x0, z1, f)], mat, c, { uv: [[x0, z0], [x1, z0], [x1, z1], [x0, z1]], ...op });
/** Ventanal: `suerte` cero deja ver el salón sin cortinas; la pieza decide después si está prendido. */
export const vidrio = (m: Masa, k: Marco, x0: number, x1: number, z0: number, z1: number, f: number, corre = 0) => plano(m, k, x0, x1, z0, z1, f, 'vidrio', BLANCO, { suerte: 0.03, uv: [[x0 + corre, z0], [x1 + corre, z0], [x1 + corre, z1], [x0 + corre, z1]] });
/** Cara horizontal en un marco: hacia arriba, o hacia abajo si es un cielo raso. */
export const losa = (m: Masa, k: Marco, x0: number, x1: number, f0: number, f1: number, z: number, mat: Material, c: Color, op: Op = {}, abajo = false) => { const p: P3[] = [k.p(x0, z, f1), k.p(x1, z, f1), k.p(x1, z, f0), k.p(x0, z, f0)], uv = [[x0, f1], [x1, f1], [x1, f0], [x0, f0]]; return m.cara(abajo ? p.reverse() : p, mat, c, { uv: abajo ? uv.reverse() : uv, ...op }); };
/** Lo que queda de un contorno dentro de una losa convexa, dada en orden antihorario (Sutherland–Hodgman). */
export function recortar(p: Ring, r: Ring): Ring {
  let s = p; for (let i = 0; i < r.length && s.length; i++) { const a = r[i], b = r[(i + 1) % r.length], D = (o: Point) => (b[0] - a[0]) * (o[1] - a[1]) - (b[1] - a[1]) * (o[0] - a[0]), o: Ring = []; s.forEach((c, j) => { const e = s[(j + s.length - 1) % s.length], dc = D(c), de = D(e); if (dc >= 0 !== de >= 0) { const u = de / (de - dc); o.push([e[0] + (c[0] - e[0]) * u, e[1] + (c[1] - e[1]) * u]); } if (dc >= 0) o.push(c); }); s = o; } return s;
}
/** Cilindro parado: columnas, postes y tubos. */
export function cilindro(m: Masa, k: Marco, [x, z, f]: P3, r: number, h: number, mat: Material, c: Color, lados = 10, { r1 = r, ao = [0.7, 1] as [number, number] } = {}) { for (let i = 0; i < lados; i++) { const a = (i / lados) * Math.PI * 2, b = ((i + 1) / lados) * Math.PI * 2, P = (g: number, y: number, q: number) => k.p(x + Math.cos(g) * q, z + y, f + Math.sin(g) * q); m.cara([P(b, 0, r), P(a, 0, r), P(a, h, r1), P(b, h, r1)], mat, c, { ao: [ao[0], ao[0], ao[1], ao[1]], canto: 0.1, uv: [[b * r, 0], [a * r, 0], [a * r, h], [b * r, h]] }); } }
/** Viga inclinada: corre cuesta arriba en `f` desde (z0, f0) hasta (z1, f1); la altura dada es la de su lomo. */
export function viga(m: Masa, k: Marco, x: number, [z0, f0]: [number, number], [z1, f1]: [number, number], ancho: number, alto: number, mat: Material, c: Color, op: Op = {}) {
  const a = x - ancho / 2, b = x + ancho / 2, s = Math.hypot(z1 - z0, f1 - f0), L = (w: number, zz: number, f: number) => k.p(w, zz, f);
  m.cara([L(a, z0, f0), L(b, z0, f0), L(b, z1, f1), L(a, z1, f1)], mat, c, { canto: 0.5, ...op, uv: [[a, 0], [b, 0], [b, s], [a, s]] });
  m.cara([L(b, z0 - alto, f0), L(b, z1 - alto, f1), L(b, z1, f1), L(b, z0, f0)], mat, c, { ao: [0.72, 0.72, 0.95, 0.95], canto: 0.4, ...op, uv: [[0, 0], [s, 0], [s, alto], [0, alto]] }).cara([L(a, z1 - alto, f1), L(a, z0 - alto, f0), L(a, z0, f0), L(a, z1, f1)], mat, c, { ao: [0.72, 0.72, 0.95, 0.95], canto: 0.4, ...op, uv: [[0, 0], [s, 0], [s, alto], [0, alto]] });
  m.cara([L(b, z0 - alto, f0), L(a, z0 - alto, f0), L(a, z1 - alto, f1), L(b, z1 - alto, f1)], mat, c, { ao: 0.5, ...op, uv: [[b, 0], [a, 0], [a, s], [b, s]] }).cara([L(a, z0 - alto, f0), L(b, z0 - alto, f0), L(b, z0, f0), L(a, z0, f0)], mat, c, { canto: 0.6, ...op });
}
