import assert from 'node:assert/strict';
import test from 'node:test';
import * as THREE from 'three';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { casasDeBarrio, contornoPatio, en, esDeBarrio, vecindario, type Casa } from '../src/mundo/barrio.ts';
import { ambulantes } from '../src/mundo/ambulantes.ts';
import { negocios } from '../src/mundo/comercio.ts';
import { quintas, SALE } from '../src/mundo/inglesa.ts';
import { ladrillos } from '../src/mundo/ladrillo.ts';
import { alBorde } from '../src/mundo/lote.ts';
import { Casco, Solid } from '../src/mundo/malla.ts';
import { inside, type Building, type Plan, type Point } from '../src/mundo/plano.ts';

const city = await buildCity(), numero = (d: unknown) => (typeof d === 'number' ? d : (city.districts as unknown[]).indexOf(d));
const plan = { districts: city.districts, terrain: { height: (x: number, y: number) => sample(city.terrain, [x, y]) }, blocks: city.blocks.map((b: any) => ({ district: numero(b.district), rings: [b.shape.outer], autor: b.autor })), buildings: city.buildings.map((b: any) => ({ ...b, district: numero(b.district), tint: b.tint / 255 })) } as unknown as Plan;
const suelo = (x: number, y: number) => plan.terrain.height(x, y) + 0.15, v = vecindario(plan), casas: [Casa, Building][] = [];
for (const m of v.manzanas) if (esDeBarrio(m.tipologia)) { const de = m.edificios.map((i) => plan.buildings[i]); [...casasDeBarrio(m, plan.buildings, suelo)].forEach((c, i) => casas.push([c, de[i]])); }

test('todas las casas de barrio tienen ficha y casi todas puerta a la calle', () => {
  assert.equal(casas.length, v.manzanas.filter((m) => esDeBarrio(m.tipologia)).reduce((n, m) => n + m.edificios.length, 0)); assert.ok(casas.length > 25000, `${casas.length} casas`);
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
  let patios = 0; for (const m of v.manzanas) if (esDeBarrio(m.tipologia)) { const de = m.edificios.map((i) => plan.buildings[i]); for (const b of de) { const r = contornoPatio(b); if (!r) continue; patios++; const c: Point = [(r[0][0] + r[2][0]) / 2, (r[0][1] + r[2][1]) / 2]; assert.ok(inside(c, m.ring), 'patio fuera de la manzana'); assert.ok(!de.some((o) => o !== b && inside(c, o.ring)), 'patio dentro de otra casa'); } }
  assert.ok(patios > 2000, `${patios} patios`);
});
test('el casco lejano se apaga por casa y vuelve igual', () => {
  const s = new Solid(), c = new Casco(), g = new THREE.BufferGeometry(); g.setIndex([0, 1, 2, 3, 4, 5, 6, 7, 8]); Object.defineProperty(s, 'indices', { value: 6 }); c.anotar(7, s, 3); c.enlazar(s, g);
  const i = () => [...g.getIndex()!.array]; c.ver([7], false); assert.deepEqual(i(), [0, 1, 2, 3, 3, 3, 6, 7, 8]); c.ver([7], false); c.ver([7], true); assert.deepEqual(i(), [0, 1, 2, 3, 4, 5, 6, 7, 8]);
});
test('las casas inglesas tienen puerta, sus vanos caben y ningún hastial queda dentro del techo', () => {
  let n = 0; for (const m of v.manzanas) if (m.tipologia === 'inglesa') for (const q of quintas(m, plan.buildings, suelo)) {
    n++; const F = q.plantas[0].lados[q.principal]; assert.ok(F.vanos.some((o) => o.pieza === 'ing_puerta'), `${q.id} sin puerta`);
    for (const p of [...q.plantas, ...q.alas.flatMap((a) => a.plantas)]) for (const l of p.lados) { const o = [...l.vanos].sort((a, b) => a.x - b.x); o.forEach((h, i) => { assert.ok(h.x - h.ancho / 2 > -0.01 && h.x + h.ancho / 2 < l.largo + 0.01 && h.z + h.alto < p.z1, `${q.id}: ${h.pieza} se sale`); if (i) assert.ok(h.x - h.ancho / 2 > o[i - 1].x + o[i - 1].ancho / 2, `${q.id}: ${h.pieza} pisa`); }); }
    for (const a of q.alas) assert.ok(q.techo.faldon(q.principal, en(F.a, F.b, a.x, SALE - 0.1)) < 0.9, `${q.id}: el techo tapa el hastial`);
    for (const c of q.cosas) assert.ok([c.x, c.z, c.f, ...(c.escala ?? [])].every(Number.isFinite), `${q.id}: ${c.pieza}`);
  }
  assert.ok(n > 1800, `${n} casas`);
});
test('los edificios de ladrillo tienen portería a nivel, vanos que caben y último piso dentro del lote', () => {
  let n = 0, lejos = 0; for (const m of v.manzanas) if (m.tipologia.startsWith('ladrillo')) for (const q of ladrillos(m, plan.buildings, suelo)) {
    n++; assert.ok(q.porteria, `${q.id} sin portería`); if (Math.abs(q.porteria!.z) > 0.3) lejos++;
    for (const p of [...q.plantas, ...(q.atico ? [{ z1: q.alto, lados: q.atico.lados }] : [])]) for (const l of p.lados) { const o = [...l.vanos].sort((a, b) => a.x - b.x); o.forEach((h, i) => { assert.ok(h.x - h.ancho / 2 > -0.01 && h.x + h.ancho / 2 < l.largo + 0.01 && h.z + h.alto < p.z1 + 0.01, `${q.id}: ${h.pieza} se sale`); if (i) assert.ok(h.x - h.ancho / 2 > o[i - 1].x + o[i - 1].ancho / 2 - 0.01, `${q.id}: ${h.pieza} pisa`); }); }
    for (const c of q.cosas) assert.ok([c.x, c.z, c.f, ...(c.escala ?? [])].every(Number.isFinite), `${q.id}: ${c.pieza}`);
    if (q.atico) for (const p of q.atico.anillo) assert.ok(inside(p, q.plantas[0].anillo) || alBorde(p, q.plantas[0].anillo).d < 0.06, `${q.id}: el último piso se sale`);
  }
  assert.ok(n > 1200, `${n} edificios`); assert.ok(lejos < 6, `${lejos} porterías lejos del andén`);
});
test('el comercio llena de locales el primer piso y sus vanos caben', () => {
  let n = 0, locales = 0, vacios = 0; for (const m of v.manzanas) if (m.tipologia === 'comercio') for (const q of negocios(m, plan.buildings, suelo)) {
    n++; locales += q.locales.length; if (!q.locales.length) vacios++;
    for (const p of q.plantas) for (const l of p.lados) { const o = [...l.vanos].sort((a, b) => a.x - b.x); o.forEach((h, i) => { assert.ok(h.x - h.ancho / 2 > -0.01 && h.x + h.ancho / 2 < l.largo + 0.01 && h.z + h.alto < p.z1 + 0.01, `${q.id}: ${h.pieza} se sale`); if (i) assert.ok(h.x - h.ancho / 2 > o[i - 1].x + o[i - 1].ancho / 2 - 0.01, `${q.id}: ${h.pieza} pisa`); }); }
    for (const c of q.cosas) assert.ok([c.x, c.z, c.f, ...(c.escala ?? [])].every(Number.isFinite), `${q.id}: ${c.pieza}`);
  }
  assert.ok(n > 2300, `${n} edificios`); assert.ok(locales > n * 4, `${locales} locales`); assert.ok(vacios < 12, `${vacios} sin locales`);
});
test('los vendedores no se enciman y dejan libre la calzada cuando no se puede parar', () => {
  let n = 0; plan.blocks.forEach((b, i) => { const l = ambulantes(plan, i, () => false); n += l.length; for (const [k, s] of l.entries()) { assert.ok(!s.calzada && inside(s.p, b.rings[0]), `${s.pieza} fuera del andén en ${i}`); for (const o of l.slice(k + 1)) if (o.lado === s.lado) assert.ok(Math.abs(o.d - s.d) > (o.ancho + s.ancho) * 0.9, `${s.pieza} y ${o.pieza} encimados en ${i}`); } });
  assert.ok(n > 3000, `${n} puestos`);
});
