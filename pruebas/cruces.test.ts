import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { readFileSync } from 'node:fs';
import { sample } from '../herramientas/plano/terreno.ts';
import { libres, luz, PARE } from '../src/mundo/cruces.ts';
import { crucesDe } from '../src/mundo/desniveles.ts';
import { Path } from '../src/mundo/plano.ts';

const { avenues, terrain } = await buildCity(), red = crucesDe({ avenues, terrain: { height: (x, y) => sample(terrain, [x, y]) }, desniveles: JSON.parse(readFileSync(new URL('../datos/desniveles.json', import.meta.url), 'utf8')) });

test('en un cruce nunca pasan dos vías a la vez', () => {
  for (const c of red.lista) for (let t = 0; t < 260; t += 0.7) assert.ok(Array.from({ length: c.turnos }, (_, k) => luz(c, k, t)).filter((l) => l < 2).length <= 1);
});
test('a todos les toca el turno', () => {
  for (const c of red.lista) for (let k = 0; k < c.turnos; k++) assert.ok(Array.from({ length: 260 }, (_, t) => luz(c, k, t)).includes(0));
});
test('entre un cruce y el siguiente cabe la línea de pare', () => {
  for (const a of avenues) { const p = red.pasos.get(a.id) ?? []; for (let i = 1; i < p.length; i++) assert.ok(p[i].de - p[i - 1].a > 2 * PARE, `${a.nombre}: ${(p[i].de - p[i - 1].a).toFixed(1)} m`); }
});
test('al quitar los cruces, los tramos quedan en orden y dentro de la vía', () => {
  for (const a of avenues) { const path = new Path(a.line); let antes = 0; for (const [d, h] of libres(path, red.pasos.get(a.id))) { assert.ok(d >= antes && h > d && h <= path.length + 1e-6); antes = h; } }
});
