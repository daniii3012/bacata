import assert from 'node:assert/strict';
import test from 'node:test';
import { andador } from './andar.ts';
import { BODEGAS, GRAFFITI as H, MURALES, piso, POSTES, PUERTAS, SILO, SILOS, SUELTAS, TALLER, TRASTOS } from '../src/mundo/graffiti.ts';
import { inside } from '../src/mundo/plano.ts';
import { readFileSync } from 'node:fs';

const places = JSON.parse(readFileSync(new URL('../datos/lugares.json', import.meta.url), 'utf8')).lugares ?? JSON.parse(readFileSync(new URL('../datos/lugares.json', import.meta.url), 'utf8'));
const a = andador(H, places, () => 0);
test('el pasaje atraviesa la manzana de la calle 13 a la calle de atrás', () => { a.ida([[0, 31], [0, 0], [0, -33]]); a.ida([[-5, 31], [-5, -33]]); });
test('al patio se entra desde el pasaje y del patio al taller', () => { a.ida([[0, 2], [-9, 0], [-10, 7.6], [-12, 10.4], [-12, 13.5], [-13, 18.4], [-9, 20.5], [0, 20.5]]); });
test('se le da la vuelta a cada silo', () => { for (const [x, f] of SILOS) assert.ok(H.topes().every((t) => !inside([x + SILO.r + 0.4, f], t.ring)), `silo en ${x}`); a.vuelta(H.rondas[2]); });
test('los muros frenan y el taller tiene piso', () => { a.frena([0, 27], [12, 27]); a.frena([-20, 0], [-34, 0]); a.frena([-12, 20], [-12, 34]); assert.equal(piso(-12, 20), 0.02); });
test('quien pasea no tropieza', () => { for (const r of H.rondas) a.vuelta(r); });
test('cada mural cabe en su muro y ninguno se monta en otro', () => {
  const muro = (x: number, f: number, g: number, u: number): [number, number] => { const r = (g * Math.PI) / 180; return [x + Math.cos(r) * u - Math.sin(r) * 0.15, f - Math.sin(r) * u - Math.cos(r) * 0.15]; }, todos: { n: string; x: number; f: number; g: number; w: number; z0: number; z1: number }[] = [...MURALES.map(([n, x, f, z, w, h, g]) => ({ n, x, f, g, w, z0: z, z1: z + h })), ...PUERTAS.map(([d, x, f, g]) => ({ n: `puerta ${d}`, x, f, g, w: 4.7, z0: 0, z1: 4.8 })), ...SUELTAS.map(([n, x, f, z, w, g]) => ({ n, x, f, g, w, z0: z - w * 0.25, z1: z + w * 0.25 }))];
  for (const m of todos) for (const e of [-0.5, 0.5]) { const p = muro(m.x, m.f, m.g, m.w * e), b = BODEGAS.find((q) => p[0] >= q.x0 - 0.01 && p[0] <= q.x1 + 0.01 && p[1] >= q.f0 - 0.01 && p[1] <= q.f1 + 0.01); assert.ok(b, `${m.n} en ${m.x}, ${m.f} se sale`); assert.ok(m.z1 <= b.alto + 0.01 && m.z0 >= 0, `${m.n} en ${m.x}, ${m.f} no cabe de alto`); }
  const montan: string[] = []; for (let i = 0; i < todos.length; i++) for (let j = 0; j < i; j++) { const p = todos[i], q = todos[j]; if (p.g !== q.g) continue; const r = (p.g * Math.PI) / 180, lejos = Math.abs((p.x - q.x) * Math.sin(r) + (p.f - q.f) * Math.cos(r)); if (lejos > 0.3) continue; const d = Math.abs((p.x - q.x) * Math.cos(r) - (p.f - q.f) * Math.sin(r)), cruza = d < (p.w + q.w) / 2 - 0.02 && p.z0 < q.z1 - 0.02 && q.z0 < p.z1 - 0.02; if (cruza) montan.push(`${p.n} y ${q.n} en ${p.x}, ${p.f}`); } assert.deepEqual(montan, []);
});
test('ningún trasto queda metido en un muro', () => { for (const [n, x, f] of TRASTOS) assert.ok(!BODEGAS.some((b) => b.id !== 'taller' && x > b.x0 && x < b.x1 && f > b.f0 && f < b.f1), `${n} en ${x}, ${f}`); for (const [x, f] of POSTES) assert.equal(piso(x, f), 0); assert.ok(TALLER.x0 < -25); });
