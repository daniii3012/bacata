// El Palacio de Justicia se camina: a ras por el oriente, por las gradas del centro, bajo la portada y hasta la puerta del fondo.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { ALA, GRADAS, MAYOR, PALACIO, PATIO, TERRAZA } from '../src/mundo/palacio.ts';
import { andador } from './andar.ts';

const city = await buildCity(), a = andador(PALACIO, city.places, (x, y) => sample(city.terrain, [x, y]));

test('por el oriente se entra a la terraza sin escalón', () => { for (const f of [0, 3, 6]) a.ida([[TERRAZA.x1 + 6, f + 9], [TERRAZA.x1 + 1.2, f], [46, f], [16, 4]]); });
test('las gradas suben de la Plaza a la terraza y a la portada', () => { for (const x of [-4.8, -2, 2, 4.8]) a.ida([[x, 24], [x, -3]]); });
test('de la portada se llega a la vidriera del fondo y a los dos lados del patio', () => { a.ida([[2, 0], [2, MAYOR.vidriera + 0.6]]); for (const s of [-1, 1]) a.ida([[2, -3], [2, -23], [s * 20, -23], [s * 20, -4], [s * 24, -38]]); });
test('se puede entrar a la boca de las dos alas', () => { for (const s of [-1, 1]) a.ida([[s * 30, 4], [s * ALA.x, 4], [s * ALA.x, ALA.f - 1.8]]); });
test('muros, machones, rejas, columnas y barandas frenan', () => {
  for (const [p, q] of [[[-30, 14], [-30, 5]], [[-60, 6], [-50, 6]], [[-30, 4], [-30, 12]], [[20, 2], [20, -4]], [[12, 2], [12, -8]], [[30, 2], [30, -6]], [[ALA.x + ALA.columna, 1], [ALA.x + ALA.columna, -5]], [[-9, 4], [-3, 4]], [[MAYOR.columnas[0], -36], [MAYOR.columnas[0], -43]], [[0, -42], [0, -47]], [[PATIO - 2, -30], [PATIO + 3, -30]], [[-2, 6], [2, 6]]] as [[number, number], [number, number]][]) a.frena(p, q);
});
test('quien pasea por la terraza y el patio no tropieza', () => { for (const r of PALACIO.rondas) a.vuelta(r); });
test('las gradas se entierran en la loma sin dejar hueco', () => { for (let x = -GRADAS.x + 0.2; x < GRADAS.x; x += 1) assert.ok(a.losa([x, TERRAZA.borde + 0.1]) > -GRADAS.n * GRADAS.alza - 0.05, `en ${x}: ${a.losa([x, TERRAZA.borde + 0.1]).toFixed(2)}`); });
test('la terraza y el patio quedan por encima de la loma', () => { for (const r of PALACIO.andable) for (const [x, f] of r) assert.ok(a.losa([x, f]) < 0.02, `en ${x},${f}: ${a.losa([x, f]).toFixed(2)}`); });
