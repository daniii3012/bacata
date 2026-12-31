// Camina un hito sin dibujarlo: pisos, escalones y estorbos vistos por un peatón de treinta centímetros de paso.
import assert from 'node:assert/strict';
import { pisoDe, situar, topesEn, type Hito } from '../src/mundo/hito.ts';
import { inside, type Plan, type Point } from '../src/mundo/plano.ts';

export function andador(h: Hito, places: unknown[], crudo: (x: number, y: number) => number, loma = 0.24, sube = 0.26) {
  const plan = { places, terrain: { crudo } } as unknown as Plan, s = situar(plan, h)!, muros = topesEn(s, h);
  /** Altura de la losa de afuera sobre la cota cero. */
  const losa = ([x, f]: Point) => crudo(...s.punto(x, f)) + loma - s.z, suelo = (p: Point) => pisoDe(h, p[0], p[1], losa(p), (x, f) => crudo(...s.punto(x, f)) - s.z) ?? losa(p);
  const choca = (p: Point, pies: number) => muros.some((m) => m.top >= s.z + pies + 0.6 && !(m.base !== undefined && s.z + pies < m.base) && inside(s.punto(...p), m.ring));
  const camina = (ruta: Point[]) => { let z = suelo(ruta[0]); for (let i = 1; i < ruta.length; i++) { const [a, b] = [ruta[i - 1], ruta[i]], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.05); for (let k = 1; k <= n; k++) { const p: Point = [a[0] + ((b[0] - a[0]) * k) / n, a[1] + ((b[1] - a[1]) * k) / n], q = suelo(p); if (choca(p, z) || Math.abs(q - z) > sube) return p; z = q; } } return undefined; };
  const libre = (r: Point[]) => { const p = camina(r); assert.equal(p && `se traba en ${p.map((v) => v.toFixed(1))}`, undefined); };
  return { s, losa, suelo, camina, ida: (r: Point[]) => { libre(r); libre([...r].reverse()); }, vuelta: (r: Point[]) => libre([...r, r[0]]), frena: (a: Point, b: Point) => assert.ok(camina([a, b]), `se pasa de ${a} a ${b}`) };
}
