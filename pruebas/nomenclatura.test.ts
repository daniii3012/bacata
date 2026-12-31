import assert from 'node:assert/strict';
import { test } from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { Nomenclatura, rotular } from '../src/mundo/nomenclatura.ts';
import type { Avenue, District, Point } from '../src/mundo/plano.ts';

const ciudad = await buildCity(), calles = new Nomenclatura(ciudad.avenues as Avenue[], ciudad.districts as unknown as District[], (ciudad.relief.pueblos ?? []).map((p) => p.contorno as Point[]), ciudad.tramas);
const orden = (nombre: string) => { const [, n, letra, lado] = /(\d+)([A-Z]?)( Sur| Este)?$/.exec(nombre)!; return (lado ? 1 - +n : +n) + (letra ? (letra.charCodeAt(0) - 64) / 30 : 0); };

test('las calles crecen hacia el norte y las carreras hacia el occidente, sin repetirse en una misma trama', () => {
  ciudad.tramas.forEach((trama) => {
    const d = ciudad.districts[trama.b], t = calles.cuadricula(trama), este = Math.abs(t.este[0]) >= Math.SQRT1_2;
    for (const [fila, eje] of [[t.aLoLargo, t.norte], [t.aTraves, t.este]] as const) {
      const esCalle = (fila === t.aLoLargo) === este, sentido = esCalle ? Math.sign(eje[1]) : -Math.sign(eje[0]), numeros = (sentido > 0 ? fila : [...fila].reverse()).map((f) => orden(f.nombre));
      assert.equal(new Set(fila.map((f) => f.nombre)).size, fila.length, `${d.id} repite un nombre`);
      numeros.forEach((n, k) => assert.ok(k === 0 || n > numeros[k - 1], `${d.id}: ${fila.map((f) => f.nombre).join(', ')}`));
      for (const f of fila) assert.match(f.nombre, esCalle ? /^(Calle|Diagonal) \d/ : /^(Carrera|Transversal) \d/);
    }
  });
});

test('los números cuadran con las avenidas que los llevan', () => {
  assert.ok(Math.abs(calles.calle([0, 0]) - 10.5) < 0.6, 'la Plaza de Bolívar queda entre la 10 y la 11');
  assert.ok(calles.calle([500, 1460]) > 45 && calles.calle([500, 1460]) < 53, 'entre la 45 y la 53'); assert.ok(calles.carrera([0, 0]) > 7 && calles.carrera([0, 0]) < 10, 'la plaza queda entre la Séptima y la Décima');
});

test('la calle que repite número lleva letra y al sur de la primera sigue Sur', () => {
  assert.deepEqual(rotular([10.8, 11.2, 11.4, 13], new Set([13]), 'Sur'), ['11', '11A', '11B', '13A']); assert.deepEqual(rotular([1, 0, -1.2], new Set(), 'Sur'), ['1', '1 Sur', '2 Sur']);
});

test('casi todo andén que da a una vía sabe cómo se llama', () => {
  let con = 0, total = 0;
  for (const m of ciudad.blocks) { const r = m.shape.outer as Point[]; let s = 0; r.forEach((a, k) => { const b = r[(k + 1) % r.length]; s += a[0] * b[1] - b[0] * a[1]; }); r.forEach((a, k) => { const b = r[(k + 1) % r.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < 30) return; const dx = (b[0] - a[0]) / l, dy = (b[1] - a[1]) / l, w = Math.sign(s); total++; if (calles.de(m.district, (a[0] + b[0]) / 2 + dy * 4 * w, (a[1] + b[1]) / 2 - dx * 4 * w, [dx, dy])) con++; }); }
  assert.ok(con / total > 0.8, `${con} de ${total}`);
});
