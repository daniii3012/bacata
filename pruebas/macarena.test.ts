// La sede de la Macarena: un solo techo que baja con la ladera, sin tierra que se asome y con todas sus escaleras a la medida del pie.
import assert from 'node:assert/strict';
import test from 'node:test';
import { sample } from '../herramientas/plano/terreno.ts';
import { buildCity } from '../herramientas/plano/generar.ts';
import { aMundo, ANCHO, aSede, AUDITORIO, bajada, camino, CENTRO, ESCALINATA, escalinata, esquinas, hayPatio, HONDO, libreEnSede, NIVELES, patioEn, PLAZA, PLAZA_Z, pisos, PORTERIA, PORTICO_Z, techo, techoAuditorio, VANOS, volumenes } from '../src/mundo/macarena.ts';
import { inside, pisaVia, type Point, type Ring } from '../src/mundo/plano.ts';

const city = await buildCity(), alto = (x: number, d: number) => sample(city.terrain, aMundo([x, d])), calles = city.avenues.filter((a) => !['sendero', 'peatonal'].includes(a.tipo));
const recorre = (x0: number, x1: number, d0: number, d1: number, ver: (x: number, d: number) => void) => { const a = Math.max(1, Math.ceil((x1 - x0) / 1.5)), b = Math.max(1, Math.ceil((d1 - d0) / 1.5)); for (let i = 0; i <= a; i++) for (let j = 0; j <= b; j++) ver(x0 + ((x1 - x0) * i) / a, d0 + ((d1 - d0) * j) / b); };

test('las medidas propias de la sede van y vuelven', () => { for (const p of [[0, 0], [43, 21], [86, 50]] as Point[]) { const q = aSede(aMundo(p)); assert.ok(Math.hypot(q[0] - p[0], q[1] - p[1]) < 1e-9); } });
test('el cerro no se mete por los pisos, los patios ni el techo', () => {
  for (const { t: [x0, x1, d0, d1], z } of pisos()) recorre(x0, x1, d0, d1, (x, d) => assert.ok(alto(x, d) < z + 0.02, `la tierra tapa el piso en ${x.toFixed(1)}, ${d.toFixed(1)}`));
  for (const v of VANOS) {
    for (let n = 0; n < NIVELES; n++) if (hayPatio(v.i, n)) { const { t: [x0, x1, d0, d1], z } = patioEn(v, n); recorre(x0, x1, d0, d1, (x, d) => assert.ok(alto(x, d) < z + 0.02, `la tierra tapa un patio del vano ${v.i}`)); }
    recorre(v.x0, v.x1, v.clase === 'ala' ? v.frente : AUDITORIO.t[3], v.frente + HONDO, (x, d) => assert.ok(alto(x, d) < techo(v, d) - 0.1, `el cerro rompe el techo del vano ${v.i} en ${d.toFixed(1)}`));
  }
  recorre(...AUDITORIO.t, (x, d) => assert.ok(alto(x, d) < techoAuditorio(d) - 0.1, 'el cerro rompe el techo del auditorio'));
});
test('el techo sube con la ladera y cada vano se corre un escalón', () => { VANOS.slice(1).forEach((v, i) => { assert.ok(v.x0 === VANOS[i].x1 && v.frente >= VANOS[i].frente && v.z >= VANOS[i].z); }); for (const v of VANOS) assert.ok(techo(v, v.frente + HONDO) - techo(v, v.frente) > 12); assert.ok(VANOS.some((v) => hayPatio(v.i, 1)) && VANOS.some((v) => !hayPatio(v.i, 1)), 'los patios van en damero'); });
test('las escaleras son de peldaño cómodo y llegan a nivel', () => {
  const sube = (pasos: { z: number }[], desde: number, hasta: number) => { let z = desde; for (const p of pasos) { assert.ok(Math.abs(p.z - z) < 0.2, `peldaño de ${Math.abs(p.z - z).toFixed(2)} m`); z = p.z; } assert.ok(Math.abs(z - hasta) < 0.01); };
  sube(camino(), PORTERIA.z, PLAZA_Z); sube(escalinata(), PLAZA_Z, PORTICO_Z); assert.equal(escalinata().length, ESCALINATA.pasos); const b = bajada(); assert.ok(b.every((p, i) => p.z < (b[i - 1]?.z ?? PLAZA_Z)));
  assert.ok(camino().at(-1)!.t[1] >= PLAZA[0][0] - 0.01, 'el camino no alcanza la plaza'); recorre(9, PORTERIA.t[1], 0, 0, (x, d) => assert.ok(PORTERIA.z - alto(x, d) - 0.14 < 0.22, 'la entrada queda alta sobre el andén'));
});
test('la sede tiene su sitio: ni vías ni casas ni matas encima', () => {
  const huella = esquinas([-1, ANCHO + 1, 0.3, 82]); for (const v of VANOS) for (const p of esquinas([v.x0, v.x1, v.frente - 4, v.frente + HONDO])) for (const a of calles) assert.ok(!pisaVia(a as never, ...p), `la sede pisa ${a.nombre ?? a.id}`);
  assert.equal(city.buildings.filter((b) => b.autor?.[0] === -2).length, volumenes().length); for (const b of city.buildings) if (b.autor?.[0] !== -2) assert.ok(!b.ring.some((p) => inside(p, huella as Ring)), 'hay un edificio ajeno en la sede');
  for (const v of VANOS) assert.ok(!libreEnSede(...aMundo([(v.x0 + v.x1) / 2, v.frente + 10]), 0.5)); assert.ok(!libreEnSede(...aMundo([CENTRO[0] + 3, 18]), 0.5)); assert.ok(libreEnSede(...aMundo([ANCHO + 20, 30]), 1));
});
