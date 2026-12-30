// Los barrios de teja: que cada manzana del plano dé casas que se puedan construir y habitar.
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { agrupar, casasDe, enConvexos, esDeTeja } from '../src/mundo/colonial.ts';
import { alBorde, type Casa, type Point, type Ring } from '../src/mundo/lote.ts';

const city = await buildCity(), D = city.districts, suelo = (x: number, y: number) => sample(city.terrain, [x, y]) + 0.15;
const edificios = city.buildings.map((b) => ({ ...b, barrio: D[b.district].id }));
const manzanas = agrupar(city.blocks.map((b) => ({ ring: b.shape.outer, barrio: D[b.district].id, tipologia: D[b.district].tipologia, autor: b.autor !== undefined })), edificios).map((m) => ({ m, casas: casasDe(m, edificios, suelo) }));
const todas = manzanas.flatMap(({ m, casas }) => casas.map((c) => ({ m, c })));
const area = (r: Ring) => r.reduce((s, p, i) => { const q = r[(i + 1) % r.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) / 2;
const convexo = (r: Ring) => r.every((b, i) => { const a = r[(i + r.length - 1) % r.length], c = r[(i + 1) % r.length]; return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) > -0.5; });
const quien = (c: Casa) => c.lote.id;

test('casi todos los edificios de teja se vuelven casa', () => {
  const total = edificios.filter((e) => !e.autor && esDeTeja(D[e.district].tipologia)).length, puestos = manzanas.reduce((n, { m }) => n + m.edificios.length, 0);
  assert.ok(total > 900, `solo hay ${total}`); assert.ok(puestos / total > 0.99, `${puestos} de ${total}`);
});
test('partir un contorno en convexos no gana ni pierde lote', () => {
  const ele: Ring = [[0, 0], [12, 0], [12, 5], [5, 5], [5, 14], [0, 14]], partes = enConvexos(ele);
  assert.equal(partes.length, 2); assert.ok(partes.every(convexo)); assert.ok(Math.abs(partes.reduce((s, r) => s + area(r), 0) - area(ele)) < 1e-6);
});
test('toda casa tiene contorno convexo y tejado posible', () => assert.deepEqual(todas.filter(({ c }) => !convexo(c.anillo) || area(c.anillo) < 9).map(({ c }) => quien(c)), []));
test('toda casa con frente a la calle tiene puerta', () => {
  const sin = todas.filter(({ c }) => c.lados.some((l) => l.clase === 'calle' && l.largo > 2.5) && !c.lados.some((l) => l.vanos.some((v) => v.clase === 'puerta')));
  assert.deepEqual(sin.map(({ c }) => quien(c)), []);
});
test('los vanos caben en su muro y no se pisan', () => {
  for (const { c } of todas) for (const l of c.lados) for (const [i, v] of l.vanos.entries()) {
    assert.ok(v.x - v.ancho / 2 > 0 && v.x + v.ancho / 2 < l.largo && v.z + v.alto < c.alto, `${quien(c)}: ${v.pieza} se sale`);
    for (const w of l.vanos.slice(i + 1)) assert.ok(Math.abs(v.x - w.x) >= (v.ancho + w.ancho) / 2 - 1e-6 || v.z + v.alto <= w.z + 1e-6 || w.z + w.alto <= v.z + 1e-6, `${quien(c)}: ${v.pieza} pisa ${w.pieza}`);
  }
});
test('dos casas pegadas casi nunca comparten color', () => {
  let pares = 0, iguales = 0; const pegadas = (a: Ring, b: Ring) => a.some((p) => alBorde(p, b).d < 1.2) || b.some((p: Point) => alBorde(p, a).d < 1.2);
  for (const { casas } of manzanas) casas.forEach((a, i) => casas.slice(i + 1).forEach((b) => { if (!pegadas(a.anillo, b.anillo)) return; pares++; if (a.lote.muro === b.lote.muro) iguales++; }));
  assert.ok(pares > 500); assert.ok(iguales / pares < 0.02, `${iguales} de ${pares}`);
});
