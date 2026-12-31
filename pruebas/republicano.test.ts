// El Centro republicano: que cada edificio del plano dé una fachada que se pueda construir con las piezas.
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { agrupar } from '../src/mundo/colonial.ts';
import { ALTURA, edificiosDe, esRepublicano, HUECOS, MODULO, PRIMERO } from '../src/mundo/republicano.ts';

const city = await buildCity(), D = city.districts, suelo = (x: number, y: number) => sample(city.terrain, [x, y]) + 0.15;
const planos = city.buildings.map((b) => ({ ...b, barrio: D[b.district].id }));
const manzanas = agrupar(city.blocks.map((b) => ({ ring: b.shape.outer, barrio: D[b.district].id, tipologia: D[b.district].tipologia, autor: b.autor !== undefined })), planos, esRepublicano).map((m) => ({ m, obras: edificiosDe(m, planos, suelo) }));
const todos = manzanas.flatMap(({ obras }) => obras), calles = todos.flatMap((e) => e.lados.filter((l) => l.clase === 'calle').map((l) => ({ e, l })));

test('todos los edificios del Centro tienen fachada', () => {
  const total = planos.filter((e) => !e.autor && esRepublicano(D[e.district].tipologia)).length; assert.ok(total > 1000, `solo hay ${total}`); assert.ok(todos.length / total > 0.99, `${todos.length} de ${total}`);
});
test('los vanos caben en su muro y no se pisan', () => {
  for (const e of todos) for (const l of e.lados) for (const [i, v] of l.vanos.entries()) {
    const techo = v.piso ? PRIMERO + ALTURA * v.piso : PRIMERO; assert.ok(v.x - v.ancho / 2 > 0 && v.x + v.ancho / 2 < l.largo && v.z >= 0 && v.z + v.alto < techo, `${e.id}: ${v.pieza} se sale`);
    for (const w of l.vanos.slice(i + 1)) if (w.piso === v.piso) assert.ok(Math.abs(v.x - w.x) >= (v.ancho + w.ancho) / 2 + 0.1, `${e.id}: ${v.pieza} pisa ${w.pieza}`);
  }
});
test('los módulos aguantan el ancho de las piezas', () => { for (const { e, l } of calles) if (l.ejes.length > 1) assert.ok(l.paso > MODULO[0] - 0.65 && l.paso <= MODULO[1], `${e.id}: módulo de ${l.paso.toFixed(2)} m`); });
test('todo edificio con calle tiene una entrada y una sola portada', () => {
  const con = todos.filter((e) => e.lados.some((l) => l.clase === 'calle' && l.ejes.length)); assert.ok(con.length / todos.length > 0.9);
  assert.deepEqual(con.filter((e) => e.lados.flatMap((l) => l.vanos).filter((v) => v.pieza === 'rep_portada').length !== 1).map((e) => e.id), []);
});
test('el balcón corrido tiene puerta en cada módulo y cabe en su muro', () => { let n = 0; for (const { e, l } of calles) for (const c of l.corridos) { n++; assert.ok(c.x > -0.01 && c.x + c.n * l.paso < l.largo + 0.01, `${e.id}: balcón corrido por fuera`); assert.equal(l.vanos.filter((v) => v.piso === 1 && v.pieza === 'rep_puerta_balcon' && v.x > c.x && v.x < c.x + c.n * l.paso).length, c.n, `${e.id}: puerta sin balcón`); } assert.ok(n > 80, `solo hay ${n}`); });
test('ningún frontón queda debajo de un balcón', () => { for (const { e, l } of calles) for (const [x, z] of l.balcones) assert.ok(!l.vanos.some((v) => v.pieza === 'rep_ventana_fronton' && Math.abs(v.x - x) < 1 && v.z < z && v.z + HUECOS[v.pieza][1] > z - 1.6), `${e.id}: frontón contra balcón`); });
test('el piso de cada edificio acompaña su calle', () => { let mal = 0; for (const e of todos) { const l = e.lados[e.principal]; if (l.clase !== 'calle') continue; const c = suelo((l.a[0] + l.b[0]) / 2, (l.a[1] + l.b[1]) / 2); if (Math.abs(c - e.piso) > 2.6) mal++; } assert.ok(mal / todos.length < 0.03, `${mal} edificios enterrados o en el aire`); });
test('las mansardas van entre medianeras y los cupulines en esquinas rectas', () => {
  let m = 0, c = 0; for (const e of todos) {
    if (e.corona === 'mansarda') { m++; assert.equal(e.lados.filter((l) => l.clase === 'calle').length, 1, `${e.id}: mansarda en esquina`); assert.ok(e.lados[e.principal].largo > 8); }
    if (e.cupulin !== undefined) { c++; const a = e.lados[e.cupulin], b = e.lados[(e.cupulin + 1) % e.lados.length]; assert.ok(a.clase === 'calle' && b.clase === 'calle' && a.largo > 7 && b.largo > 7, `${e.id}: cupulín sin esquina`); }
  }
  assert.ok(m > 40 && c > 60, `${m} mansardas y ${c} cupulines`);
});
