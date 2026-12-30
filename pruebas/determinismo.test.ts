import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { test } from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';

test('el mismo plano produce siempre la misma ciudad', async () => {
  const [a, b] = [await buildCity(), await buildCity()].map((city) => createHash('sha1').update(JSON.stringify(city.buildings)).digest('hex'));
  assert.equal(a, b);
});
