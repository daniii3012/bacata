// El Parque Santander se recorre entero: de la Séptima a la carrera sexta por la escalinata, alrededor de la fuente y entre los árboles.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import type { Point } from '../src/mundo/plano.ts';
import { AJEDREZ, ARBOLES, BANCOS, ESCALINATA, ESTATUA, FAROLAS, FUENTE, JARDIN, LETRAS, loma, LOTE, MATERAS, PEDESTAL, PUESTOS, SANTANDER, TERRAZA } from '../src/mundo/santander.ts';
import { andador } from './andar.ts';

const city = await buildCity(), crudo = (x: number, y: number) => sample(city.terrain, [x, y]), a = andador(SANTANDER, city.places, crudo), T = TERRAZA;

test('por el eje se sube de la calle a la terraza y se sale por arriba', () => { for (const x of [-4.8, 4.8]) a.ida([[x, 24.6], [x, 9], [x, -4], [x, -12], [x, -24.6]]); assert.ok(Math.abs(a.suelo([0, 7])) < 1e-6); });
test('por los costados se camina entre los árboles y se entra a la terraza desde arriba', () => { for (const s of [-1, 1]) { a.ida([[s * 18.7, 24.6], [s * 18.7, -23], [s * 5, -24]]); a.ida([[s * 26, 24.6], [s * 26, -24.6]]); a.ida([[s * 18.7, -11.2], [s * 13.4, -11.2], [s * 13.4, -8.6], [s * 7.6, -8.2]]); } });
test('fuente, estatua, pretiles, letras, mesas y árboles frenan', () => {
  a.frena([4.4, FUENTE[1]], [0, FUENTE[1]]); a.frena([0, 24], [0, 20]); a.frena([3, ESTATUA[1]], [0, ESTATUA[1]]); for (const s of [-1, 1]) { a.frena([s * 12, 2.2], [s * 17, 2.2]); a.frena([s * 18.6, 0], [s * 13, 0]); a.frena([s * 18.6, -9.4], [s * 13, -9.4]); a.frena([s * 11, 13], [s * 11, 9]); }
  for (const [x, f] of [...ARBOLES, ...FAROLAS, ...MATERAS, ...AJEDREZ] as (Point | [number, number, ...unknown[]])[]) { const cerca = MATERAS.some((m) => m[0] === x) ? 2 : 1.1; a.frena([x + (x > 0 ? -cerca : cerca), f], [x, f]); }
});
test('quien pasea no tropieza', () => { for (const r of SANTANDER.rondas) a.vuelta(r); });
test('la terraza va por encima de la loma y la escalinata la alcanza antes de acabarse', () => {
  for (let x = -T.x; x <= T.x; x += 1) for (let f = T.f0; f <= T.f1; f += 1) assert.ok(a.losa([x, f]) < 0.02, `en ${x},${f} asoma ${a.losa([x, f]).toFixed(2)}`);
  const fin = T.f1 + ESCALINATA.n * ESCALINATA.huella; for (const x of [-6, 0, 6]) assert.ok(a.losa([x, fin]) > -ESCALINATA.n * ESCALINATA.alza, `la grada ${x} queda en el aire`);
});
test('la caída con que se miden los estorbos es la del terreno', () => { for (const [x, f] of [...ARBOLES, ...FAROLAS] as [number, number][]) if (Math.abs(x) > T.x || f < T.f0) assert.ok(Math.abs(a.losa([x, f]) - loma(f)) < 0.45, `en ${x},${f}: ${a.losa([x, f]).toFixed(2)} y ${loma(f).toFixed(2)}`); });
test('nada se encima ni se sale del lote', () => {
  const cosas: [string, number, number, number][] = [...ARBOLES.map(([x, f]): [string, number, number, number] => ['árbol', x, f, 1.25]), ...FAROLAS.map(([x, f]): [string, number, number, number] => ['farola', x, f, 0.25]), ...BANCOS.map(([x, f]): [string, number, number, number] => ['banca', x, f, 1]), ...PUESTOS.map(([n, x, f]): [string, number, number, number] => [n, x, f, 0.7]), ...AJEDREZ.map(([x, f]): [string, number, number, number] => ['ajedrez', x, f, 1]), ...MATERAS.map(([x, f]): [string, number, number, number] => ['matera', x, f, 1.4]), ['estatua', ...ESTATUA, PEDESTAL.gradas[0][0]], ['fuente', ...FUENTE, 3], ['letras', LETRAS[0], LETRAS[1], 3.9]];
  cosas.forEach(([n, x, f, r], i) => { assert.ok(Math.abs(x) + Math.min(r, 1.3) < LOTE.x && Math.abs(f) + Math.min(r, 1.3) < LOTE.f, `${n} ${x},${f} se sale`); for (const [m, X, F, R] of cosas.slice(i + 1)) assert.ok(Math.hypot(X - x, F - f) > (r + R) * 0.92, `${n} ${x},${f} con ${m} ${X},${F}`); });
  for (const [x, f] of ARBOLES) assert.ok(Math.abs(x) - 1.2 > JARDIN.x1 || f - 1.2 > JARDIN.f1 || f < T.f0, `árbol en el jardín ${x},${f}`);
});
