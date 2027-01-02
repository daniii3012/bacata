// Quien escoge un hito en el mapa arranca afuera, con campo para caminar y la fachada al frente.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import type { Point } from '../src/mundo/plano.ts';
import { HITOS } from '../src/mundo/hitos.ts';
import { andador } from './andar.ts';

const city = await buildCity(), crudo = (x: number, y: number) => sample(city.terrain, [x, y]);

for (const h of HITOS.filter((h) => h.llegada)) test(`${h.id}: se arranca afuera y mirando al frente`, () => {
  const a = andador(h, city.places, crudo), [[x, f], mira] = h.llegada!, paso = (dx: number, df: number): Point => [x + dx, f + df];
  assert.ok(!h.bultos.some(([x0, x1, f0, f1, alto]) => alto > 0.3 && x > x0 && x < x1 && f > f0 && f < f1), 'queda metido en el edificio'); assert.ok(mira[1] < f, 'mira para el otro lado');
  for (const q of [paso(1, 0), paso(-1, 0), paso(0, -2)]) a.ida([[x, f], q]);
});
