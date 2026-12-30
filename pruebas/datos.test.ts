import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const load = (name: string) => JSON.parse(readFileSync(new URL(`../datos/${name}.json`, import.meta.url), 'utf8'));
const [nodes, avenues, districts, zones, types, places, merged, lines] = ['nodos', 'avenidas', 'barrios', 'distritos', 'tipologias', 'lugares', 'fusionados', 'transmilenio'].map(load);
const ids = (rows: { id: string }[]) => new Set(rows.map((row) => row.id));

test('no hay identificadores repetidos', () => {
  for (const rows of [avenues, districts, zones, types, places, merged]) assert.equal(ids(rows).size, rows.length);
});
test('las avenidas usan nodos que existen', () => {
  for (const a of avenues) for (const n of a.nodos) if (typeof n === 'string') assert.ok(nodes[n], `${a.id}: falta ${n}`);
});
test('barrios, distritos y tipologías se corresponden', () => {
  for (const d of districts) {
    assert.ok(ids(zones).has(d.distrito), d.id);
    assert.ok(ids(types).has(d.tipologia), d.id);
    assert.ok(d.fusiona.length > 0, d.id);
  }
  for (const z of zones) assert.ok(districts.some((d: any) => d.distrito === z.id), z.id);
});
test('cada lugar tiene nivel, puntaje y esencia', () => {
  for (const p of places) {
    assert.match(p.nivel, /^[ABC]$/);
    assert.equal(p.puntajes.length, 5);
    assert.ok(p.esencia.length > 10, p.id);
    // En un parque el alto es el de su pieza principal (torre, templete), no el de todo el predio.
    if (p.alto && p.categoria !== 'parque') assert.ok(p.planta, `${p.id} tiene alto sin planta`);
  }
});
test('las estaciones caen sobre su avenida', () => {
  const near = ([x, y]: number[], line: number[][]) => Math.min(...line.map(([a, b]) => Math.hypot(a - x, b - y)));
  for (const l of lines) for (const stop of l.paradas) {
    const [name, at] = stop.split('|');
    const point = at.split(',').map(Number);
    const track = l.trazado ?? l.ejes.flatMap((id: string) => {
      const points = avenues.find((a: any) => a.id === id).nodos.map((n: any) => (typeof n === 'string' ? nodes[n] : n));
      return points.flatMap((p: number[], i: number) => (i ? Array.from({ length: 20 }, (_, k) => [points[i - 1][0] + ((p[0] - points[i - 1][0]) * (k + 1)) / 20, points[i - 1][1] + ((p[1] - points[i - 1][1]) * (k + 1)) / 20]) : [p]));
    });
    assert.ok(near(point, track) < 26, `${l.nombre}: ${name} queda a ${Math.round(near(point, track))} m`);
  }
});
