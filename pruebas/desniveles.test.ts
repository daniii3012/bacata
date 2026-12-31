import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { crucesDe, desniveles, punto } from '../src/mundo/desniveles.ts';
import { Path } from '../src/mundo/plano.ts';

const city = await buildCity(), mapa = { avenues: city.avenues, terrain: { height: (x: number, y: number) => sample(city.terrain, [x, y]) }, desniveles: JSON.parse(readFileSync(new URL('../datos/desniveles.json', import.meta.url), 'utf8')) };
const todos = desniveles(mapa), red = crucesDe(mapa);

test('por debajo de cada puente cabe un bus', () => {
  for (const d of todos) for (const t of d.tableros) for (let k = t.de + 1; k < t.a - 1; k++) for (const m of [-t.medio, 0, t.medio]) {
    const p = punto(t.path, k), x = p.x + p.dy * m, y = p.y - p.dx * m, u = d.ubica(x, y); if (!u || Math.abs(u.lado) > u.tramo.borde || (u.tramo.borde > 10 && Math.abs(u.lado) < 2)) continue;
    const libre = mapa.terrain.height(x, y) - d.grueso(u) - d.rasante(u.s); assert.ok(libre > 4, `${d.fuente.nombre} bajo ${t.nombre}: ${libre.toFixed(2)} m`);
  }
});
test('las rampas se pueden subir y empatan con la calle', () => {
  for (const d of todos) { let peor = 0; for (let s = 2; s <= d.largo; s += 2) peor = Math.max(peor, Math.abs(d.rasante(s) - d.rasante(s - 2)) / 2); assert.ok(peor < 0.15, `${d.fuente.nombre}: ${(peor * 100).toFixed(1)} %`); for (const s of [0, d.largo]) { const p = d.en(s); assert.ok(Math.abs(d.rasante(s) - mapa.terrain.height(p.x, p.y)) < 0.05); } }
});
test('en las rampas no cruza nadie a nivel', () => {
  for (const d of todos) for (const t of d.tableros) for (let k = Math.max(0, t.de); k <= Math.min(t.path.length, t.a); k++) { const p = t.path.sample(k), u = d.ubica(p.x, p.y); if (u) assert.ok(u.h > 5, `${t.nombre} cruza ${d.fuente.nombre} con solo ${u.h.toFixed(1)} m`); }
});
test('ninguna estación ni semáforo queda en la zanja', () => {
  for (const s of city.stations.filter((o) => o.tipo === 'bus')) for (const k of [-34, 0, 34]) { const g = (s.giro * Math.PI) / 180, x = s.pos[0] + Math.sin(g) * k, y = s.pos[1] + Math.cos(g) * k; for (const d of todos) { const u = d.ubica(x, y); assert.ok(!u || u.h < 0.3 || d.tablero(x, y), `${s.nombre} en ${d.fuente.nombre}`); } }
  for (const a of city.avenues) { const path = new Path(a.line); for (const p of red.pasos.get(a.id) ?? []) for (const k of [p.de, p.a]) { const s = path.sample(k), h = todos.map((d) => [d, d.ubica(s.x, s.y)] as const).find(([d, u]) => u && u.h > 0.3 && d.tramos.some((r) => r.via.id === a.id)); assert.ok(!h, `${a.nombre} para dentro de ${h?.[0].fuente.nombre}`); } }
});
