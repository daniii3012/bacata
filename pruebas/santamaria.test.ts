// La Santamaría se recorre: de la calle a la arena, por la escalera a las gradas, y sin poder saltar la barrera ni las barandas.
import assert from 'node:assert/strict';
import test from 'node:test';
import { sample } from '../herramientas/plano/terreno.ts';
import { buildCity } from '../herramientas/plano/generar.ts';
import { ANDEN, APOTEMA, CIELO, ESCALERA, GRADA, huella, PASO, peldano, pisoEn, plaza, RUEDO, topes } from '../src/mundo/santamaria.ts';
import { inside, pisaVia, type Plan, type Point } from '../src/mundo/plano.ts';

const city = await buildCity(), q = plaza({ places: city.places, terrain: { crudo: (x: number, y: number) => sample(city.terrain, [x, y]) } } as unknown as Plan)!, muros = topes(q);
const suelo = (p: Point) => pisoEn(...p) ?? 0, choca = (p: Point, pies: number) => muros.some((m) => m.top >= q.z + pies + 0.6 && !(m.base !== undefined && q.z + pies < m.base) && inside(q.punto(...p), m.ring));
/** Camina por los puntos dados; devuelve dónde se detiene, o nada si llega. */
const camina = (ruta: Point[], sube = 0.47) => { let z = suelo(ruta[0]); for (let i = 1; i < ruta.length; i++) { const [a, b] = [ruta[i - 1], ruta[i]], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.05); for (let k = 1; k <= n; k++) { const p: Point = [a[0] + ((b[0] - a[0]) * k) / n, a[1] + ((b[1] - a[1]) * k) / n], s = suelo(p); if (choca(p, z) || s - z > sube) return p; z = s; } } return undefined; };

test('las medidas propias de la plaza van y vuelven', () => { for (const p of [[0, 0], [3, 40], [-20, -11]] as Point[]) { const r = q.local(q.punto(...p)); assert.ok(Math.hypot(r[0] - p[0], r[1] - p[1]) < 1e-9); } });
test('el suelo está parejo bajo toda la plaza', () => { for (let a = 0; a < 360; a += 6) for (let r = 0; r <= ANDEN; r += 3) { const [x, y] = q.punto(r * Math.sin((a * Math.PI) / 180), r * Math.cos((a * Math.PI) / 180)), t = sample(city.terrain, [x, y]); assert.ok(q.z - t > 0.15 && q.z - t < 0.6, `a ${r} m y ${a} grados la tierra queda a ${(q.z - t).toFixed(2)}`); } });
test('de la calle se entra a la arena y de ahí se sale', () => { const ruta: Point[] = [[-0.8, 60], [-0.8, 20], [0, 0], [12, -12]]; assert.equal(camina(ruta), undefined); assert.equal(camina([...ruta].reverse()), undefined); });
test('por la escalera del túnel se sube a las gradas y hasta la última', () => {
  const alto = ESCALERA.z / ESCALERA.pasos; assert.ok(alto < 0.21, `peldaño de ${alto.toFixed(2)} m`); assert.equal(peldano(ESCALERA.abajo), 0); assert.ok(Math.abs(peldano(ESCALERA.arriba) - huella(25.2)) < 0.05, 'la escalera no llega a nivel de la grada');
  const x = (ESCALERA.x0 + PASO) / 2; assert.equal(camina([[x, 40], [x, 25.15], [6, 25.15], [18, 18], [29, 29]]), undefined);
});
test('nadie salta la barrera ni camina por encima del túnel', () => {
  assert.ok(camina([[10, 10], [22, 22]]), 'se sale de la arena por la barrera'); assert.ok(camina([[18, 18], [10, 10]]), 'se cae de la grada a la arena'); assert.ok(camina([[8, 36], [-8, 36]]), 'se pasa por encima del túnel'); assert.ok(camina([[29, 29], [36, 36]]), 'se sale por el muro de arriba');
  assert.ok(CIELO > 2.6 && huella(RUEDO + 6) > CIELO - 1); assert.ok(GRADA.alto < 0.47);
});
test('la plaza no pisa vías ni casas', () => {
  for (let a = 0; a < 360; a += 5) { const p = q.punto((APOTEMA + 1.3) * Math.sin((a * Math.PI) / 180), (APOTEMA + 1.3) * Math.cos((a * Math.PI) / 180)); for (const v of city.avenues) if (!['sendero', 'peatonal'].includes(v.tipo)) assert.ok(!pisaVia(v as never, ...p), `pisa ${v.nombre ?? v.id}`); for (const b of city.buildings) assert.ok(!inside(p, b.ring), 'hay una casa encima'); }
});
