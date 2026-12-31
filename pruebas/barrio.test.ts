import assert from 'node:assert/strict';
import test from 'node:test';
import * as THREE from 'three';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { casasDeBarrio, contornoPatio, vecindario, type Casa } from '../src/mundo/barrio.ts';
import { Casco, Solid } from '../src/mundo/malla.ts';
import { inside, type Building, type Plan, type Point } from '../src/mundo/plano.ts';

const city = await buildCity(), numero = (d: unknown) => (typeof d === 'number' ? d : (city.districts as unknown[]).indexOf(d));
const plan = { districts: city.districts, terrain: { height: (x: number, y: number) => sample(city.terrain, [x, y]) }, blocks: city.blocks.map((b: any) => ({ district: numero(b.district), rings: [b.shape.outer], autor: b.autor })), buildings: city.buildings.map((b: any) => ({ ...b, district: numero(b.district), tint: b.tint / 255 })) } as unknown as Plan;
const suelo = (x: number, y: number) => plan.terrain.height(x, y) + 0.15, v = vecindario(plan), casas: [Casa, Building][] = [];
for (const m of v.manzanas) { const de = m.edificios.map((i) => plan.buildings[i]); [...casasDeBarrio(m, plan.buildings, suelo)].forEach((c, i) => casas.push([c, de[i]])); }

test('todas las casas de barrio tienen ficha y casi todas puerta a la calle', () => {
  assert.equal(casas.length, v.casas.size); assert.ok(casas.length > 25000, `${casas.length} casas`);
  const sin = casas.filter(([c]) => !c.plantas.find((p) => !p.nivel)!.lados[c.principal].vanos.some((q) => q.pieza.includes('puerta'))); assert.ok(sin.length < 10, `${sin.length} casas sin puerta`);
});
test('los vanos caben en su muro y no se pisan', () => {
  for (const [c] of casas) for (const p of c.plantas) for (const l of p.lados) {
    const o = [...l.vanos].sort((a, b) => a.x - b.x); o.forEach((q, i) => {
      assert.ok(q.x - q.ancho / 2 > -0.01 && q.x + q.ancho / 2 < l.largo + 0.01 && q.z + q.alto < p.z1 + 0.001, `${c.id}: ${q.pieza} se sale del muro`);
      if (i) assert.ok(q.x - q.ancho / 2 > o[i - 1].x + o[i - 1].ancho / 2 - 0.001, `${c.id}: ${q.pieza} pisa a ${o[i - 1].pieza}`);
    });
  }
});
test('la casa se asienta en su calle: ni hundida ni en zancos', () => {
  const saltos = casas.map(([c]) => { const l = c.plantas.find((p) => !p.nivel)!.lados[c.principal], u = [(l.b[0] - l.a[0]) / l.largo, (l.b[1] - l.a[1]) / l.largo], x = l.largo / 2; return Math.abs(c.piso - suelo(l.a[0] + u[0] * x + u[1] * 0.6, l.a[1] + u[1] * x - u[0] * 0.6)); }).sort((a, b) => a - b);
  assert.ok(saltos[Math.floor(saltos.length * 0.95)] < 1.1, `p95 ${saltos[Math.floor(saltos.length * 0.95)].toFixed(2)} m`);
});
test('los patios quedan dentro de la manzana y no se meten en otra casa', () => {
  let patios = 0; for (const m of v.manzanas) { const de = m.edificios.map((i) => plan.buildings[i]); for (const b of de) { const r = contornoPatio(b); if (!r) continue; patios++; const c: Point = [(r[0][0] + r[2][0]) / 2, (r[0][1] + r[2][1]) / 2]; assert.ok(inside(c, m.ring), 'patio fuera de la manzana'); assert.ok(!de.some((o) => o !== b && inside(c, o.ring)), 'patio dentro de otra casa'); } }
  assert.ok(patios > 2000, `${patios} patios`);
});
test('el casco lejano se apaga por casa y vuelve igual', () => {
  const s = new Solid(), c = new Casco(), g = new THREE.BufferGeometry(); g.setIndex([0, 1, 2, 3, 4, 5, 6, 7, 8]); Object.defineProperty(s, 'indices', { value: 6 }); c.anotar(7, s, 3); c.enlazar(s, g);
  const i = () => [...g.getIndex()!.array]; c.ver([7], false); assert.deepEqual(i(), [0, 1, 2, 3, 3, 3, 6, 7, 8]); c.ver([7], false); c.ver([7], true); assert.deepEqual(i(), [0, 1, 2, 3, 4, 5, 6, 7, 8]);
});
