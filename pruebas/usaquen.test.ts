// La plaza de Usaquén se recorre entera: de la Séptima al mercado, a la fuente, por la escalinata al atrio y por la nave hasta el altar.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { situar } from '../src/mundo/hito.ts';
import { inside, type Plan, type Point } from '../src/mundo/plano.ts';
import { ALTAR, BANCAS, CABECERA, CASAS, NAVE, PRESBITERIO, SANTA_BARBARA, TORRE, UMBRAL } from '../src/mundo/santa-barbara.ts';
import { ALZA, ARBOLES, ATRIO, BANCOS, CARPAS, CARRITOS, DEL_ATRIO, ESCALERAS, FAROLAS, JARDINES, LETRAS, LOTE, MERCADO, MUROS, POSTES, SUBIDA, subida, USAQUEN } from '../src/mundo/usaquen.ts';
import { andador } from './andar.ts';

const city = await buildCity(), crudo = (x: number, y: number) => sample(city.terrain, [x, y]), a = andador(USAQUEN, city.places, crudo), b = andador(SANTA_BARBARA, city.places, crudo);

test('de la Séptima al atrio se sube por el eje: mercado, fuente y escalinata', () => { a.ida([[-27.6, 8], [-20, 8], [-17.4, 1.6], [-9, 1.8], [-4, 3.2], [0, 3.6], [4.4, 3], [7, 2.2], [20, 2.2], [28.4, 2.2]]); });
test('a cada terraza se llega por todas sus escaleras', () => { for (const s of [-1, 1]) { a.ida([[-27.6, s * 8], [-22.5, s * 8]]); a.ida([[-19, s * 27], [-20, s * 20]]); a.ida([[25.4, s * 27], [25.4, s * 18]]); } for (const e of ESCALERAS) for (const t of [0.15, 0.5, 0.85]) { const v = e.a + (e.b - e.a) * t, p = (d: number): Point => (e.eje === 'x' ? [e.en + e.hacia * d, v] : [v, e.en + e.hacia * d]); a.ida([p(-0.3), p(3.38)]); } });
test('el eje corto cruza la plaza por la fuente, y el borde le da la vuelta', () => { a.ida([[0.3, -27.6], [0.3, -8], [3, -4.4], [4.2, 0], [3, 4.4], [0.3, 8], [0.3, 27.6]]); a.ida([[13.4, -27], [13.4, -9], [11.4, -7], [11.4, 7], [13.4, 9], [13.4, 27]]); });
test('por el pasillo del mercado se camina a los dos lados de los postes', () => { for (const x of [-20.1, -17.7]) a.ida([[x, -21], [x, 21]]); });
test('muros, fuente, jardines, carpas y árboles frenan', () => {
  for (const [p, q] of [[[0, 4], [0, 0]], [[-27, 0], [-22, 0]], [[-12.9, 12], [-15, 12]], [[14, 12], [17, 12]], [[6, 3], [6, 6]], [[14.2, 8], [8, 8]], [[0, 12], [6, 12]], [[10, 3], [10, 6]], [[19, 18], [19, 22]]] as [Point, Point][]) a.frena(p, q);
  for (const [, x, f] of CARPAS) { const s = x < -19 ? 1 : -1; a.frena([x + s * 2, f], [x, f]); } for (const [x, f] of [...POSTES, ...FAROLAS, ...DEL_ATRIO.map(([x, f]): Point => [x, f])]) a.frena([x, f + (Math.abs(x) < 3 ? Math.sign(f) * 1.4 : 1.6)], [x, f]);
});
test('los setos frenan por todo el borde, también donde el terreno sube', () => {
  for (const r of JARDINES) { const c = [0, 1].map((e) => r.reduce((v, p) => v + p[e], 0) / r.length) as Point; r.forEach((p, i) => { const q = r[(i + 1) % r.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.max(1, Math.round(l)); for (let j = 0; j < n; j++) { const t = (j + 0.5) / n, m: Point = [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t], s = Math.sign((c[0] - m[0]) * (q[1] - p[1]) - (c[1] - m[1]) * (q[0] - p[0])), u: Point = [((q[1] - p[1]) / l) * s, (-(q[0] - p[0]) / l) * s]; a.frena([m[0] - u[0] * 0.75, m[1] - u[1] * 0.75], [m[0] + u[0] * 0.6, m[1] + u[1] * 0.6]); } }); }
});
test('quien pasea no tropieza', () => { for (const r of USAQUEN.rondas) a.vuelta(r); for (const r of SANTA_BARBARA.rondas) b.vuelta(r); });
test('la escalinata llega justo al atrio y el atrio queda a ras de la iglesia', () => {
  assert.ok(Math.abs(subida(ATRIO.x0 - 0.01) - ATRIO.z) < 1e-9); assert.ok(Math.abs(2 * SUBIDA.n * ALZA - ATRIO.z) < 1e-9);
  const plan = { places: city.places, terrain: { crudo } } as unknown as Plan, p = situar(plan, USAQUEN)!, i = situar(plan, SANTA_BARBARA)!, alto = i.z - UMBRAL.n * UMBRAL.alza, cruce = p.local(i.punto(0, 0));
  assert.ok(Math.abs(p.z + ATRIO.z - alto) < 0.06, `atrio a ${(p.z + ATRIO.z).toFixed(2)} y pie de la iglesia a ${alto.toFixed(2)}`); assert.ok(Math.abs(cruce[0] - ATRIO.x1) < 0.15 && Math.abs(cruce[1]) < 0.3, `el frente cae en ${cruce.map((v) => v.toFixed(2))}`);
});
test('ni el atrio ni la nave se hunden en la loma', () => { for (let x = ATRIO.x0 + 0.2; x < ATRIO.x1; x += 1) for (let f = -ATRIO.f + 0.2; f < ATRIO.f; f += 1.5) assert.ok(a.losa([x, f]) < ATRIO.z + 0.02, `${x},${f}: ${a.losa([x, f]).toFixed(2)}`); for (let f = CABECERA - 5; f < 0; f += 1.5) for (const x of [-6, 0, 6]) assert.ok(b.losa([x, f]) < 0, `nave ${x},${f}: ${b.losa([x, f]).toFixed(2)}`); });
test('por la puerta de la torre se entra y se llega a las gradas del altar', () => { b.ida([[0, 2.5], [0, 1], [0, -5.6], [0, -9], [0, CABECERA + 1.6], [0, CABECERA - 1]]); b.ida([[0.7, 1], [0.7, -4.6]]); assert.ok(Math.abs(b.suelo([0, CABECERA - 1]) - PRESBITERIO.z) < 1e-9); });
test('las naves de los lados se recorren entre la banca y el muro', () => { for (const s of [-1, 1]) b.ida([[s * 4.5, -5.8], [s * 4.5, -8], [s * 5.9, -8.4], [s * 5.9, CABECERA + 1.6], [0, CABECERA + 1.6]]); });
test('torre, muros, bancas, altar y casas frenan', () => { for (const [p, q] of [[[2, 1.2], [2, -1]], [[5, 1.2], [5, -1.5]], [[6, -12], [8, -12]], [[0.9, BANCAS.f], [3, BANCAS.f]], [[0, CABECERA - 0.8], ALTAR], [[4, CABECERA - 1.5], [4, CABECERA - 6]], [[0.5, -3], [3, -3]], [[3, -8], [3, -5.5]]] as [Point, Point][]) b.frena(p, q); assert.ok(TORRE.puerta * 2 > 2 && CASAS.ancho + NAVE.fuera < 20); });
test('nada de lo que adorna se encima', () => {
  const cosas: [string, number, number, number][] = [...CARPAS.map(([n, x, f]): [string, number, number, number] => [n, x, f, 1.62]), ...CARRITOS.map(([n, x, f]): [string, number, number, number] => [n, x, f, 0.75]), ...FAROLAS.map(([x, f]): [string, number, number, number] => ['farola', x, f, 0.25]), ...POSTES.map(([x, f]): [string, number, number, number] => ['poste', x, f, 0.35]), ...BANCOS.map(([x, f]): [string, number, number, number] => ['banca', x, f, 0.95]), ...DEL_ATRIO.map(([x, f]): [string, number, number, number] => ['palma', x, f, 1.2])];
  cosas.forEach(([n, x, f, r], i) => { assert.ok(Math.abs(x) < LOTE - 0.2 && Math.abs(f) < LOTE - 0.2, `${n} se sale`); for (const [m, X, F, R] of cosas.slice(i + 1)) assert.ok(Math.hypot(x - X, f - F) > r + R - 0.01, `${n} ${x},${f} con ${m} ${X},${F}`); for (const j of JARDINES) assert.ok(!inside([x, f], j), `${n} ${x},${f} en un jardín`); for (const [x0, x1, f0, f1] of MUROS) assert.ok(!(x > x0 - 0.2 && x < x1 + 0.2 && f > f0 - 0.2 && f < f1 + 0.2), `${n} ${x},${f} en un muro`); });
  for (const [x, f] of ARBOLES) assert.ok(JARDINES.some((j) => inside([x, f], j)), `árbol ${x},${f} fuera de su jardín`); assert.ok(LETRAS[0] > MERCADO.x0);
});
