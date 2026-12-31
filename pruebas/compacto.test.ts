// Las piezas compactas se abren completas: sus dos niveles, índices en orden y normales de largo uno.
import assert from 'node:assert/strict';
import { createReadStream, readdirSync } from 'node:fs';
import { Readable } from 'node:stream';
import test from 'node:test';
import { abrir } from '../src/piezas/compacto.ts';

const ARTE = new URL('../public/arte/piezas/', import.meta.url), archivos = readdirSync(ARTE).filter((f) => f.endsWith('.pza')), nombres = new Map<string, string>();

for (const f of archivos) test(`${f} se abre completo`, async () => {
  const mallas = await abrir(Readable.toWeb(createReadStream(new URL(f, ARTE))) as ReadableStream<Uint8Array<ArrayBuffer>>); assert.ok(mallas.length > 0);
  for (const m of mallas) {
    const n = m.pos.length / 3; let mayor = 0; for (const i of m.ind) if (i > mayor) mayor = i; assert.equal(mayor, n - 1, m.nombre); assert.equal(m.ind.length % 3, 0);
    for (let i = 0; i < n; i += 97) { const l = Math.hypot(m.nor[i * 4], m.nor[i * 4 + 1], m.nor[i * 4 + 2]) / 127; assert.ok(l === 0 || Math.abs(l - 1) < 0.03, `${m.nombre}: normal de ${l}`); assert.ok(m.dato[i * 4 + 3] <= 32, `${m.nombre}: material ${m.dato[i * 4 + 3]}`); }
    for (const v of m.pos) assert.ok(Math.abs(v) < 400, m.nombre);
  }
  const de = new Set(mallas.map((m) => m.nombre)); for (const m of mallas) { assert.ok(de.has(m.nombre.slice(0, -1) + 'a'), m.nombre); assert.ok(!nombres.has(m.nombre), `${m.nombre} está en ${f} y en ${nombres.get(m.nombre)}`); nombres.set(m.nombre, f); }
});
