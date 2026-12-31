// El Santuario del Carmen se camina: de la plazoleta por las gradas, por las tres puertas, a lo largo de las naves y hasta el altar.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { ALTAR, BALCON, BANCAS, CARMEN, CRUCE, EJES, GRADAS, NAVE, PUERTAS, RELLANO, TRAMOS } from '../src/mundo/carmen.ts';
import { andador } from './andar.ts';

const city = await buildCity(), a = andador(CARMEN, city.places, (x, y) => sample(city.terrain, [x, y]));

test('las gradas suben de la plazoleta al rellano por los dos lados', () => { for (const x of [-12.6, -9, -5.2, 5.2, 9, 12.6]) a.ida([[x, 16], [x, 1.2]]); });
test('por las tres puertas se entra y se llega al crucero', () => { a.ida([[8, 12], [8, 1.2], [0, 1.2], [0, CRUCE]]); for (const s of [-1, 1]) a.ida([[s * 9.62, 1.2], [s * 9.62, -3], [s * 8, -5], [s * 8, CRUCE], [0, CRUCE]]); for (const [x, m] of PUERTAS) a.ida([[x + m - 0.4, 1], [x + m - 0.4, -4]]); });
test('las gradas del altar se suben y se llega frente al retablo', () => { a.ida([[2.6, CRUCE], [2.6, -41], [0, -41]]); a.ida([[2, -41], [2.1, -45.8], [0, -45.8]]); });
test('el balcón sobre la cripta se recorre hasta la baranda', () => { a.ida([[0, 1], [0, BALCON.f - 0.6], [BALCON.x - 0.6, BALCON.f - 0.6]]); });
test('a las capillas y a los altares del crucero se puede arrimar', () => { for (const s of [-1, 1]) { for (const c of TRAMOS.slice(1)) a.ida([[s * 8, c], [s * 11.6, c]]); a.ida([[s * 6, CRUCE], [s * 10.7, CRUCE]]); } });
test('muros, pilares, barandas, bancas y altares frenan', () => {
  for (const [p, q] of [[[7, 1], [7, -4]], [[0, BALCON.f - 0.8], [0, BALCON.f + 2]], [[0, 12], [0, 5]], [[NAVE.pilar, -4], [NAVE.pilar, -11]], [[NAVE.pilar, EJES[3] + 3], [NAVE.pilar, EJES[3] - 2]], [[8, -8.6], [14, -8.6]], [[8, -12.1], [14, -12.1]], [[0, BANCAS.f], [3, BANCAS.f]], [[9, CRUCE], [14, CRUCE]], [[8.9, -36], [8.9, -41]], [[0, -41], [0, -46]], [[0, -45.6], [0, -52]], [[4, -42], [6, -42]], [[4, -47], [6, -48.5]], [[0.4, -19], [3.45, -22.6]], [[18, -12], [12, -12]], [[-18, -8.6], [-11, -8.6]], [[20, -34], [12, -34]], [[0, -58], [0, -50]], [[12.4, 4], [14.4, 4]]] as [[number, number], [number, number]][]) a.frena(p, q);
});
test('quien pasea por la plazoleta y las naves no tropieza', () => { for (const r of CARMEN.rondas) a.vuelta(r); });
test('las gradas se entierran en la loma y el piso queda por encima de ella', () => { for (let x = -RELLANO.x + 0.3; x < RELLANO.x; x += 1) assert.ok(a.losa([x, RELLANO.f + GRADAS.n * GRADAS.huella]) > -GRADAS.n * GRADAS.alza - 0.05, `en ${x}`); for (const r of CARMEN.andable) for (const [x, f] of r) assert.ok(a.losa([x, f]) < 0, `en ${x},${f}: ${a.losa([x, f]).toFixed(2)}`); });
test('el presbiterio está a tres gradas de la nave', () => { assert.equal(ALTAR.gradas.length * 0.16, ALTAR.z); });
