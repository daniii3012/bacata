import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { ANDEN, CARA, corteEn, lado, laderas, LOMO } from '../src/mundo/laderas.ts';
import { inside, Path, type Point } from '../src/mundo/plano.ts';

const city = await buildCity(), t = { height: (x: number, y: number) => sample(city.terrain, [x, y]), crudo: (x: number, y: number) => sample(city.terrain, [x, y]) };
const mapa = { avenues: city.avenues, terrain: t, blocks: city.blocks.map((b) => ({ rings: [b.shape.outer], orilla: city.orillas.has(b) })), places: city.places, greens: city.greens.map((g) => ({ ...g, ring: g.poligono })) } as unknown as Parameters<typeof laderas>[0];
const loma = laderas(mapa), [v] = loma.vias;

test('la Circunvalar lleva muro, baranda y dos miradores', () => {
  const largo = (l: { d: number }[][]) => l.reduce((s, m) => s + m[m.length - 1].d - m[0].d, 0);
  assert.equal(loma.vias.length, 1); assert.ok(largo(v.muros) > 500, `muro de ${largo(v.muros)} m`); assert.ok(largo(v.brocales) > 600, `baranda de ${largo(v.brocales)} m`); assert.equal(v.miradores.length, 2);
});
test('el relleno nace en el remate, no deja escalones y se pierde en el cerro', () => {
  for (const m of v.muros) for (const c of m) {
    const en = (l: number) => { const p = lado(v.path, c.d, l); return loma.suelo(...p) ?? t.height(...p); }, fin = CARA + LOMO + c.fondo;
    assert.ok(Math.abs(en(CARA + LOMO + 0.02) - c.cima) < 0.35, `d=${c.d}: el relleno queda a ${(en(CARA + LOMO + 0.02) - c.cima).toFixed(2)} m del remate`);
    assert.ok(Math.abs(en(fin - 0.05) - en(fin + 0.05)) < 0.3, `d=${c.d}: escalón al fondo`); assert.ok(c.cima - c.pie < 4.3 && c.cima > c.pie);
  }
});
test('desde los miradores se puede caer la vista, pero no quien camina', () => {
  for (const m of v.miradores) {
    const centro = m.filo[18]; assert.ok(m.z - t.height(...centro) > 4, `${m.nombre}: solo ${(m.z - t.height(...centro)).toFixed(1)} m`);
    // Se entra a ras del andén.
    for (let s = -m.medio + 2; s < m.medio - 1; s++) { const p = lado(v.path, m.d + s, -(ANDEN + 0.1)), z = loma.suelo(...p)!; assert.ok(Math.abs(z - t.height(...p) - 0.19) < 0.12, `${m.nombre} arranca a ${(z - t.height(...p)).toFixed(2)} m del andén`); }
    const rejas = loma.choques().filter((c) => c.base !== undefined && c.ring.some((p) => Math.hypot(p[0] - centro[0], p[1] - centro[1]) < 24)); assert.equal(rejas.length, m.filo.length - 1);
  }
});
test('ni muros ni miradores pisan una manzana, un lugar u otra vía', () => {
  const puntos: Point[] = [...v.muros.flat().map((c) => lado(v.path, c.d, CARA + 0.3)), ...v.miradores.flatMap((m) => m.filo.slice(2, -2))], vias = city.avenues.filter((a) => a !== v.via).map((a) => ({ a, path: new Path(a.line) }));
  for (const p of puntos) { assert.ok(!city.blocks.some((b) => !city.orillas.has(b) && inside(p, b.shape.outer)), `manzana en ${p}`); for (const { a, path } of vias) assert.ok(path.nearest(...p).distance > a.ancho / 2, `${a.nombre} en ${p}`); }
});
test('nada crece dentro del muro ni sobre el mirador', () => {
  const c = v.muros[0][8], dentro = lado(v.path, c.d, CARA + 0.2), detras = lado(v.path, c.d, CARA + LOMO + 1.8), balcon = lado(v.path, v.miradores[0].d, -(ANDEN + 5));
  assert.equal(loma.siembra({ x: dentro[0], y: dentro[1], kind: 'mata' }), undefined); assert.equal(loma.siembra({ x: balcon[0], y: balcon[1], kind: 'mata' }), undefined);
  const s = loma.siembra<{ x: number; y: number; z?: number; kind: string }>({ x: detras[0], y: detras[1], kind: 'eucalipto' }); assert.ok(s?.z !== undefined && s.z > t.height(...detras)); assert.ok(corteEn(v, c.d));
});
test('ningún verde tapa la calzada que lo cruza', async () => {
  // La ladera se dibuja entera: su contorno tiene que seguir el andén, no cortar camino por la calzada.
  for (const g of city.greens) if (g.tipo === 'ladera') for (let d = 4; d < v.path.length; d += 4) for (const l of [-5, 0, 5]) assert.ok(!inside(lado(v.path, d, l), g.poligono), `${g.id} sobre la Circunvalar en ${d}`);
});
