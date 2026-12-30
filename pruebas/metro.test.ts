import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { distanceToLine, intersection, rectangle, ribbonsNear } from '../herramientas/plano/geometria.ts';

const city = await buildCity();
const track = city.tracks.get('M')!, metro = city.stations.filter((s) => s.tipo === 'metro');

test('el viaducto no atraviesa edificios ni lugares', () => {
  const line = [{ line: track, width: 9 }];
  const hit = (ring: [number, number][]) => { const near = ribbonsNear(line, ring[0], 60); return near.length > 0 && intersection(near, [ring]).length > 0; };
  assert.equal(city.buildings.filter((b) => hit(b.ring)).length, 0);
  assert.deepEqual(city.places.filter((p) => p.planta && p.id !== 'patio-metro' && hit(rectangle(p.pos, p.planta, p.giro))).map((p) => p.id), []);
});
test('el metro va por el eje de una avenida salvo en las curvas', () => {
  const off = track.filter((p) => Math.min(...city.avenues.filter((a) => a.ancho >= 20).map((a) => distanceToLine(p, a.line))) > 5).length;
  assert.ok(off / track.length < 0.12, `${Math.round((off / track.length) * 100)} % fuera del eje`);
});
test('cada estación del metro tiene edificio de acceso y espacio propio', () => {
  for (const s of metro) assert.ok(s.acceso, s.nombre);
  for (const a of metro) for (const b of metro) if (a !== b) assert.ok(Math.hypot(a.pos[0] - b.pos[0], a.pos[1] - b.pos[1]) > 110, `${a.nombre} y ${b.nombre}`);
});
test('ninguna estación tapa una avenida que cruza', () => {
  // Un vagón de TransMilenio mide 62 m con sus dos módulos; el andén del metro va elevado y no estorba.
  const cut: string[] = [];
  for (const s of city.stations.filter((o) => o.tipo === 'bus')) for (const r of city.avenues) {
    if (['sendero', 'peatonal'].includes(r.tipo)) continue;
    const g = (s.giro * Math.PI) / 180, at = (d: number): [number, number] => [s.pos[0] + Math.sin(g) * d, s.pos[1] + Math.cos(g) * d];
    if (distanceToLine(at(-31), r.line) < 5 && distanceToLine(at(31), r.line) < 5) continue;
    for (let d = -30; d <= 30; d += 5) if (distanceToLine(at(d), r.line) < r.ancho / 2 - 1) { cut.push(`${s.nombre} sobre ${r.nombre}`); break; }
  }
  assert.deepEqual(cut, []);
});
