import assert from 'node:assert/strict';
import { test } from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { report } from '../herramientas/plano/revisar.ts';

const city = await buildCity();
const r = await report(city);

test('ningún lugar pisa una avenida ni a otro lugar', () => assert.deepEqual(r.solapes, []));
test('se llega a pie a todos los lugares de la ciudad', () => {
  assert.deepEqual(r.aislados, []);
  assert.ok(r.alcanzable > 0.94, `solo se alcanza el ${(r.alcanzable * 100).toFixed(1)} %`);
});
test('siempre hay un hito cerca de una avenida', () => {
  assert.ok(r.ritmo.median < 180, `mediana de ${Math.round(r.ritmo.median)} m`);
  assert.ok(r.ritmo.p95 < 460, `p95 de ${Math.round(r.ritmo.p95)} m`);
});
test('las vistas diseñadas siguen abiertas', () => {
  for (const v of r.vistas) assert.ok(v.share >= 0.3, `${v.nombre}: tapa ${v.blocker}`);
});
test('un bogotano reconoce la orientación', () => {
  for (const rule of r.reglas) assert.ok(rule.cumple, rule.regla);
});
test('la ciudad nunca termina de golpe', () => assert.ok((r.cortes[0]?.largo ?? 0) < 130, `${Math.round(r.cortes[0]?.largo)} m sin nada desde ${r.cortes[0]?.de.map(Math.round)}`));
test('cada barrio tiene edificios', () => assert.deepEqual(r.vacios, []));
