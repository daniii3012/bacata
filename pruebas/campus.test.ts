// La Ciudad Universitaria con forma de búho: simétrica, dentro de su reja, sin vías encima y con todo a la mano de quien camina.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { ACCESOS, adentro, aLinea, alCampus, alMundo, ANILLO, CALZADA, contorno, libre, OBRAS, OJOS, PASEOS, PICO, PLAZAS } from '../src/mundo/campus.ts';
import { area, inside, pisaVia, type Point, type Ring } from '../src/mundo/plano.ts';

const city = await buildCity(), recinto = city.greens.find((g) => g.tipo === 'campus')!.poligono as Ring, calles = city.avenues.filter((a) => !['sendero', 'peatonal'].includes(a.tipo));
const cruza = (a: Point, b: Point, c: Point, d: Point) => { const s = (p: Point, q: Point, r: Point) => Math.sign((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])); return s(a, b, c) !== s(a, b, d) && s(c, d, a) !== s(c, d, b); };
const tocan = (a: Ring, b: Ring) => a.some((p) => adentro(p, b)) || b.some((p) => adentro(p, a)) || a.some((p, i) => b.some((q, j) => cruza(p, a[(i + 1) % a.length], q, b[(j + 1) % b.length])));

test('las medidas propias del campus van y vuelven', () => { for (const p of [[0, 0], [37, 88], [-120, 40]] as Point[]) { const q = alCampus(alMundo(p)); assert.ok(Math.hypot(q[0] - p[0], q[1] - p[1]) < 1e-9); } });
test('el búho es parejo a lado y lado', () => {
  for (const [u, v] of ANILLO) assert.ok(aLinea([-u, v], ANILLO, true) < 0.6, `la silueta se tuerce en ${u.toFixed(0)}, ${v.toFixed(0)}`);
  assert.equal(OJOS[0].centro[0], -OJOS[1].centro[0]); assert.ok(PICO.every(([, v]) => v < OJOS[0].centro[1])); const punta = Math.max(...ANILLO.map((p) => p[1])), oreja = ANILLO.find((p) => p[1] === punta)!, frente = Math.max(...ANILLO.filter((p) => Math.abs(p[0]) < 6).map((p) => p[1]));
  assert.ok(punta - frente > 15 && Math.abs(oreja[0]) > 35, 'no se le notan las orejas');
});
test('todo cabe en el recinto y el recinto no pisa avenidas', () => {
  assert.ok(Math.abs(area(recinto)) > 70000); for (const p of ANILLO) assert.ok(inside(alMundo(p), recinto), `el anillo se sale en ${p}`); for (const o of OBRAS) for (const p of contorno(o, 1)) assert.ok(inside(p, recinto), `${o.nombre} se sale`);
  for (const [i, a] of recinto.entries()) { const b = recinto[(i + 1) % recinto.length], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 4); for (let k = 0; k <= n; k++) { const p: Point = [a[0] + ((b[0] - a[0]) * k) / n, a[1] + ((b[1] - a[1]) * k) / n]; for (const v of calles) assert.ok(!pisaVia(v as never, ...p), `la reja pisa ${v.nombre ?? v.id}`); } }
});
test('los edificios no se tocan ni pisan vías, canchas o plazas', () => {
  const rings = OBRAS.map((o) => contorno(o)); rings.forEach((a, i) => rings.slice(i + 1).forEach((b, j) => assert.ok(!tocan(a, b), `${OBRAS[i].nombre} toca ${OBRAS[i + 1 + j].nombre}`)));
  for (const o of OBRAS) { const r = contorno(o).map(alCampus); for (const p of ANILLO) assert.ok(aLinea(p, r, true) > CALZADA / 2 + 1 && !adentro(p, r), `${o.nombre} pisa el anillo`); for (const e of [...OJOS.map((q) => q.borde), ...PLAZAS]) assert.ok(!tocan(r, e), `${o.nombre} pisa una cancha o una plaza`); for (const a of ACCESOS) for (const p of a.linea) assert.ok(!adentro(p, r) && aLinea(p, r, true) > a.ancho / 2 + 0.5, `${o.nombre} tapa ${a.nombre}`); }
});
test('no quedó manzana ni casa de otro barrio adentro', () => {
  for (const b of city.buildings) if (!(b.autor && b.autor[0] < 0)) assert.ok(!tocan(b.ring, recinto), 'hay un edificio ajeno en el campus'); assert.equal(city.buildings.filter((b) => b.autor && b.autor[0] < 0).length, OBRAS.length);
});
test('las alamedas llegan de las canchas a la cola y nadie siembra en ellas', () => {
  for (const p of PASEOS) if (p.alameda) { const [a, b] = [p.linea[0], p.linea.at(-1)!]; assert.ok(Math.abs(a[1] - b[1]) > 150); for (const q of p.linea) { assert.ok(!libre(q, 0)); assert.ok(!OBRAS.some((o) => adentro(alMundo(q), contorno(o, p.ancho / 2))), 'una alameda choca con un edificio'); } }
});
