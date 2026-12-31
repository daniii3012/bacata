// La basílica de Lourdes se camina: de la plaza por las gradas, por las tres puertas, a lo largo de las naves, por la girola y hasta la Virgen.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { ALTAR, ANTE, BANCAS, BANCOS, CAPILLA, EJES, FAROLAS, G0, GRADAS, LOURDES, NAVE, PLAZA, PUERTAS, PUESTOS, TRAMOS, VIRGEN } from '../src/mundo/lourdes.ts';
import { andador } from './andar.ts';

const city = await buildCity(), a = andador(LOURDES, city.places, (x, y) => sample(city.terrain, [x, y]));

test('las gradas suben de la plaza al atrio a todo lo ancho', () => { for (const x of [-13.8, -9, -4, 0, 4, 9, 13.8]) a.ida([[x, 9], [x, 1.8]]); });
test('por las tres puertas se entra y se llega a la baranda del altar', () => { a.ida([[0, 8], [0, 1.8], [0, -13], [0, -30.2]]); for (const s of [-1, 1]) a.ida([[s * 8.5, 8], [s * 8.5, -5.6], [s * 8, -9], [s * 7.8, G0]]); for (const [x, f, m] of PUERTAS) a.ida([[x + m - 0.45, 1], [x + m - 0.45, f - 0.8]]); });
test('entre banca y altar se pasa de una nave a la otra', () => { a.ida([[-8, -30.1], [8, -30.1]]); a.ida([[-8, -13.1], [8, -13.1]]); });
test('el paso de la baranda sube las cuatro gradas y llega al altar', () => { a.ida([[0, -30.2], [0, -35.7], [-2, -35.7], [-1.9, -38.4], [0, -39.6]]); });
test('la girola da la vuelta por detrás del altar y sube a la capilla de la Virgen', () => { a.ida([[7.8, G0], [6.4, -43], [4.6, -45], [0, -46.4], [-4.6, -45], [-6.4, -43], [-7.8, G0]]); a.ida([[0, -46.4], [0, -54.6]]); a.ida([[1.4, -51], [2.5, -54]]); });
test('las capillas de los lados se recorren hasta el fondo', () => { for (const s of [-1, 1]) a.ida([[s * 8, CAPILLA], [s * 14, CAPILLA]]); });
test('muros, pilares, barandas, bancas y altares frenan', () => {
  for (const [p, q] of [[[3.2, 3], [3.2, -3]], [[5.6, 2], [5.6, -4]], [[12.3, 2], [12.3, -4]], [[6.6, 1], [6.6, -6]], [[0, -8], [4, -8]], [[4, -13], [4, -10]], [[8, ANTE], [4.5, ANTE]], [[8, EJES[1]], [3.5, EJES[1]]], [[8, TRAMOS[0]], [12.5, TRAMOS[0]]], [[8, EJES[2]], [11.2, EJES[2]]], [[0, BANCAS.f], [3, BANCAS.f]], [[2.6, -29.8], [2.6, -33]], [[0, -35.2], [0, -38]], [[8, -37], [4, -37]], [[0, -43.6], [0, -41]], [[6, -43], [9, -45]], [[0, -54.6], [0, -57]], [[1.2, -51.5], [4, -51.5]], [[3, -49], [3, -51.5]], [[13, CAPILLA], [16, CAPILLA]], [[12.6, CAPILLA], [12.6, CAPILLA + 4]], [[20, -22], [11, -22]], [[-20, EJES[1]], [-12, EJES[1]]], [[20, CAPILLA], [14, CAPILLA]], [[0, -62], [0, -55]], [[8, -52], [2, -52]], [[17.5, 1.5], [17.5, -3]], [[16.5, 0.6], [13.6, 0.6]], [[18, 2.9], [13.6, 2.9]], [[15.8, -14], [18.6, -14]], [[-14, 21], [-20, 21]]] as [[number, number], [number, number]][]) a.frena(p, q);
});
test('quien pasea por la plaza y las naves no tropieza', () => { for (const r of LOURDES.rondas) a.vuelta(r); });
test('las gradas se entierran en la plaza y el piso queda por encima del terreno', () => { for (let x = -GRADAS.x + 0.3; x < GRADAS.x; x += 1) assert.ok(a.losa([x, GRADAS.f + (GRADAS.n + 0.6) * GRADAS.huella]) > -(GRADAS.n + 1) * GRADAS.alza - 0.12, `en ${x}: ${a.losa([x, GRADAS.f + 6 * GRADAS.huella]).toFixed(2)}`); for (const r of LOURDES.andable) for (const [x, f] of r) assert.ok(a.losa([x, f]) < 0, `en ${x},${f}: ${a.losa([x, f]).toFixed(2)}`); });
test('lo que adorna la plaza queda dentro de ella y sin taparse', () => {
  const todo = [...BANCOS.map(([x, f]) => [x, f]), ...FAROLAS, ...PUESTOS.map(([, x, f]) => [x, f])]; for (const [x, f] of todo) assert.ok(Math.abs(x) < PLAZA.x - 0.8 && f > PLAZA.f0 && f < PLAZA.f1 - 0.8, `${x},${f}`);
  todo.forEach((p, i) => todo.slice(0, i).forEach((q) => assert.ok(Math.hypot(p[0] - q[0], p[1] - q[1]) > 1.8, `${p} y ${q}`)));
});
test('el altar y la Virgen quedan a cuatro gradas', () => { assert.equal(ALTAR.radios.length * 0.15, ALTAR.z); assert.equal(VIRGEN.gradas.length * 0.15, VIRGEN.z); assert.ok(NAVE.muro < NAVE.fuera); });
