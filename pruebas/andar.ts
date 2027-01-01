// Camina un hito sin dibujarlo: pisos, escalones y estorbos vistos por un peatón de treinta centímetros de paso.
import assert from 'node:assert/strict';
import { pisoDe, situar, topesEn, type Hito } from '../src/mundo/hito.ts';
import { inside, type Plan, type Point } from '../src/mundo/plano.ts';

export function andador(h: Hito, places: unknown[], crudo: (x: number, y: number) => number, loma = 0.24, sube = 0.26) {
  const plan = { places, terrain: { crudo } } as unknown as Plan, s = situar(plan, h)!, muros = topesEn(s, h);
  /** Altura de la losa de afuera sobre la cota cero. */
  const losa = ([x, f]: Point) => crudo(...s.punto(x, f)) + loma - s.z, suelo = (p: Point) => pisoDe(h, p[0], p[1], losa(p), (x, f) => crudo(...s.punto(x, f)) - s.z) ?? losa(p);
  /** El piso de quien ya va a `pies` de altura: en un edificio de varias plantas, la que viene pisando. */
  const pisa = (p: Point, pies: number) => Math.max(suelo(p), ...(h.altos?.(...p) ?? []).filter((v) => v < pies + 0.66));
  const choca = (p: Point, pies: number) => muros.some((m) => m.top >= s.z + pies + 0.6 && !(m.base !== undefined && s.z + pies < m.base) && inside(s.punto(...p), m.ring));
  /** Sigue la ruta y dice dónde se traba. `desde`: altura a la que empieza; `llega` guarda la altura final. */
  let llega = 0; const camina = (ruta: Point[], desde?: number) => { let z = desde === undefined ? suelo(ruta[0]) : pisa(ruta[0], desde); for (let i = 1; i < ruta.length; i++) { const [a, b] = [ruta[i - 1], ruta[i]], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.05); for (let k = 1; k <= n; k++) { const p: Point = [a[0] + ((b[0] - a[0]) * k) / n, a[1] + ((b[1] - a[1]) * k) / n], q = pisa(p, z); if (choca(p, z) || Math.abs(q - z) > sube) return p; z = q; } } llega = z; return undefined; };
  const libre = (r: Point[], desde?: number) => { const p = camina(r, desde); assert.equal(p && `se traba en ${p.map((v) => v.toFixed(1))}`, undefined); };
  return { s, losa, suelo, camina, /** Va y vuelve; devuelve la altura a la que llegó. */ ida: (r: Point[], desde?: number) => { libre(r, desde); const z = llega; libre([...r].reverse(), z); return z; }, vuelta: (r: Point[], desde?: number) => libre([...r, r[0]], desde), frena: (a: Point, b: Point, desde?: number) => assert.ok(camina([a, b], desde), `se pasa de ${a} a ${b}`) };
}
