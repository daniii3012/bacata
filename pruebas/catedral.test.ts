// La Catedral se camina: de la Plaza al atrio, por la puerta mayor hasta el altar y por las dos naves de los lados.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { ATRIO, BANCAS, catedral, CORO, EJES, MESA, NAVE, pisoEn, RONDAS, topes, VECINOS } from '../src/mundo/catedral.ts';
import { inside, type Plan, type Point } from '../src/mundo/plano.ts';

const city = await buildCity(), crudo = (x: number, y: number) => sample(city.terrain, [x, y]), plan = { places: city.places, terrain: { crudo } } as unknown as Plan, q = catedral(plan)!, muros = topes(q), LOSA = ATRIO.loma;
/** Fuera de lo construido manda la losa de la Plaza, y las gradas se entierran donde ella sube. */
const suelo = ([x, f]: Point) => { const t = crudo(...q.punto(x, f)) + LOSA - q.z, h = pisoEn(x, f); return h === undefined ? t : f > ATRIO.vuelo ? Math.max(h, t) : h; };
const choca = (p: Point, pies: number) => muros.some((m) => m.top >= q.z + pies + 0.6 && !(m.base !== undefined && q.z + pies < m.base) && inside(q.punto(...p), m.ring));
const camina = (ruta: Point[], sube = 0.26) => { let z = suelo(ruta[0]); for (let i = 1; i < ruta.length; i++) { const [a, b] = [ruta[i - 1], ruta[i]], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.05); for (let k = 1; k <= n; k++) { const p: Point = [a[0] + ((b[0] - a[0]) * k) / n, a[1] + ((b[1] - a[1]) * k) / n], s = suelo(p); if (choca(p, z) || Math.abs(s - z) > sube) return p; z = s; } } return undefined; };
const dice = (p: Point | undefined) => p && `se traba en ${p.map((v) => v.toFixed(1))}`, ida = (r: Point[]) => { assert.equal(dice(camina(r)), undefined); assert.equal(dice(camina([...r].reverse())), undefined); };

test('desde la Plaza se sube al atrio por todo el frente', () => { for (const x of [-20, -10, 0, 10, 20, 30, 39]) ida([[x, 26], [x, 2.4]]); });
test('por la puerta mayor se llega a la mesa del altar', () => { ida([[0, 20], [0, -40], [0, MESA.f + 1]]); assert.ok(Math.abs(pisoEn(0, -40)! - CORO.alto) < 1e-9); });
test('las naves de los lados se recorren de punta a punta y se cruzan por el crucero', () => { for (const s of [-1, 1]) ida([[0, 3], [0, -3.9], [s * 8, -4.2], [s * 8.9, -12], [s * 8.9, -34], [0, NAVE.crucero], [0, -40]]); });
test('las columnas, las bancas y los muros frenan', () => { for (const [a, b] of [[[0, EJES[1]], [8.9, EJES[1]]], [[0, BANCAS.f - 4 * BANCAS.paso], [6, BANCAS.f - 4 * BANCAS.paso]], [[8.9, -11.6], [16, -11.6]], [[10, 3], [10, -4]], [[VECINOS.sagrario, 3], [VECINOS.sagrario, -4]], [[VECINOS.cabildo, 3], [VECINOS.cabildo, -4]], [[39, 3], [43, 3]], [[0, -48.8], [0, -52]]] as [Point, Point][]) assert.ok(camina([a, b]), `se pasa de ${a} a ${b}`); });
test('quien pasea por las naves y el atrio no tropieza', () => { for (const r of RONDAS) assert.equal(dice(camina([...r, r[0]])), undefined); });
test('las gradas del atrio salen de la losa de la Plaza sin escalón perdido', () => { for (let x = ATRIO.x0 + 1; x < ATRIO.x1; x += 2) { const pie = ATRIO.vuelo + ATRIO.n * ATRIO.huella; assert.ok(suelo([x, pie + 0.1]) > -(ATRIO.n + 1) * ATRIO.alza - 0.02, `en ${x} la losa queda ${(suelo([x, pie + 0.1])).toFixed(2)}`); assert.ok(crudo(...q.punto(x, 1)) < q.z - 0.5); } });
