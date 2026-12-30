import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { GRADE } from '../herramientas/plano/generar.ts';
import { smooth, type Point, type Ring } from '../herramientas/plano/geometria.ts';
import { buildTerrain, sample, type Relief } from '../herramientas/plano/terreno.ts';

const load = async <T>(name: string): Promise<T> => JSON.parse(await readFile(new URL(`../datos/${name}.json`, import.meta.url), 'utf8'));
const [nodes, avenues, relief, waters] = await Promise.all([load<Record<string, Point>>('nodos'), load<{ nombre: string; tipo: string; ancho: number; nodos: (string | Point)[] }[]>('avenidas'), load<Relief>('relieve'), load<{ eje: Ring; ancho: number }[]>('aguas')]);
const roads = avenues.map((a) => ({ ...a, line: smooth(a.nodos.map((n) => (typeof n === 'string' ? nodes[n] : n))) }));
const terrain = buildTerrain(relief, roads.map((r) => ({ line: r.line, width: r.ancho, grade: GRADE[r.tipo] })), waters.map((w) => ({ ...w, eje: smooth(w.eje) })));

/** Pendiente más dura de una vía, medida cada 8 m sobre su eje. */
function steepest(line: Ring) {
  let worst = 0;
  for (let i = 1; i < line.length; i++) {
    const [a, b] = [line[i - 1], line[i]], size = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(size / 8));
    if (size / n < 3) continue;
    const at = (k: number): Point => [a[0] + ((b[0] - a[0]) * k) / n, a[1] + ((b[1] - a[1]) * k) / n];
    for (let k = 1; k <= n; k++) worst = Math.max(worst, Math.abs(sample(terrain, at(k)) - sample(terrain, at(k - 1))) / (size / n));
  }
  return worst;
}

test('por toda vía de carros se puede subir', () => {
  // La buseta admite 0,32 y el articulado 0,26; las troncales son para él.
  for (const r of roads) if (r.tipo !== 'sendero') { const s = steepest(r.line), top = r.tipo === 'troncal' ? 0.14 : 0.33; assert.ok(s <= top, `${r.nombre}: ${(s * 100).toFixed(0)} %`); }
});
test('los senderos se caminan', () => { for (const r of roads) if (r.tipo === 'sendero') assert.ok(steepest(r.line) < 0.95, r.nombre); });
