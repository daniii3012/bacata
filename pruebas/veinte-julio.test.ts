// El santuario del 20 de Julio se recorre entero: de la plazoleta al altar, al camarín del Niño y al patio de la casa.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import type { Point } from '../src/mundo/plano.ts';
import { ALTAR, ANDEN, BANCAS, BANCOS, CABECERA, CAMARIN, CARRITOS, CASA, COLUMNAS, FUENTE, LOTE, MATERAS, MURALLA, NINO, PILARES, PLAZA, PORTAL, POSTES, PRESBITERIO, PUERTAS, PUESTOS, tramo, VEINTE_JULIO, VELEROS } from '../src/mundo/veinte-julio.ts';
import { andador } from './andar.ts';

const city = await buildCity(), crudo = (x: number, y: number) => sample(city.terrain, [x, y]), a = andador(VEINTE_JULIO, city.places, crudo), L = LOTE;

test('de la plazoleta se sube al andén, se entra por el porche y se llega al altar', () => { for (const x of [-0.7, 0, 0.7]) a.ida([[x, 10], [x, 1], [x, -5], [x, CABECERA + 1.5]]); a.ida([[0, CABECERA + 1.5], [0, CABECERA - 1.2]]); assert.ok(Math.abs(a.suelo([0, CABECERA - 1.2]) - PRESBITERIO.z) < 1e-9); });
test('al Niño se llega por los dos lados del altar', () => { for (const s of [-1, 1]) a.ida([[0, CABECERA + 1.45], [s * 6.35, CABECERA + 1.4], [s * 6.35, CAMARIN.f - 1.4], [s * 3, CAMARIN.f - 2], [0, NINO[1] + 2]]); a.frena([0, NINO[1] + 2.4], NINO); });
test('al andén se sube por cualquiera de sus gradas', () => { for (const x of [-9, -4, 8, 16, 26, 35]) a.ida([[x, 5.4], [x, 2.6]]); for (const f of [6, 12, 30]) a.ida([[35, f], [38.5, f]]); a.ida([[39, 38], [39, 34]]); a.ida([[-13, 2], [-11, 2]]); });
test('al patio se pasa por el zaguán y por las puertas del templo', () => { const m = (CASA.zaguan[0] + CASA.zaguan[1]) / 2; a.ida([[m, 8], [m, 2], [m, -12.6], [m - 6, -14.4]]); for (const i of PUERTAS) a.ida([[0, tramo(i)], [7.5, tramo(i)], [13, tramo(i)]]); });
test('a la plazoleta se entra desde la acera por donde no hay muro', () => { for (const x of [23, 30, 40, 50]) a.ida([[x, L.f1 + 1.2], [x, L.f1 - 1], [x, 37.5]]); for (const f of [6, 11, 15]) a.ida([[L.x0 - 1, f], [L.x0 + 0.6, f]]); });
test('el pasaje del lado del cerro va de punta a punta', () => { a.ida([[-13, 7], [-13, -52]]); });
test('quien pasea no tropieza', () => { for (const r of VEINTE_JULIO.rondas) a.vuelta(r); });
test('muros, columnas, bancas, puestos y fuente frenan', () => {
  for (const [p, q] of [[[5.5, 2], [5.5, -2]], [[9, 2], [9, -2]], [[2.5, 2.9], [2.5, 0]], [[-7, -14], [-12, -14]], [[7, -8.4], [12, -8.4]], [[14, 2], [14, -2]], [[28, -26], [33, -26]], [[40, 20], [44, 20]], [[0, CABECERA - 1.3], ALTAR], [[0, CAMARIN.f - 3], [0, CAMARIN.f - 9]], [[1, 39], [1, L.f1 + 1]], [[-13, 30], [-16, 30]]] as [Point, Point][]) a.frena(p, q);
  for (const [x, f] of COLUMNAS) a.frena([x + Math.sign(x) * 1.6, f], [x, f]); for (const s of [-1, 1]) for (const f of BANCAS.filas) a.frena([s * 0.5, f], [s * BANCAS.x, f]); for (const [, x, f] of PUESTOS) a.frena([x - Math.sign(x) * 2, f], [x, f]); for (const [x, f] of [...POSTES, ...PILARES, ...MATERAS, ...VELEROS.map(([x, f]): Point => [x, f])]) a.frena([x - Math.sign(x) * 1.5, f], [x, f]); a.frena([FUENTE[0] + 3.4, FUENTE[1]], FUENTE);
});
test('la loma no asoma ni en la plazoleta ni adentro', () => { for (let x = L.x0 + 0.5; x < L.x1; x += 2) for (let f = L.f0 + 0.5; f < L.f1 - 1; f += 2) { const v = a.suelo([x, f]); assert.ok(v >= PLAZA - 0.16 && v < 0.5, `${x},${f}: ${v.toFixed(2)}`); } assert.ok(MURALLA.norte < PORTAL.x && ANDEN.f < 4); });
test('quien empieza aquí arranca en la plazoleta, con la puerta al frente', () => { const [en, mira] = VEINTE_JULIO.llegada!; assert.ok(Math.abs(a.suelo(en) - PLAZA) < 0.2); a.ida([en, [0, 2]]); assert.ok(mira[1] < en[1]); });
test('nada de lo que adorna se encima', () => {
  const cosas: [string, number, number, number][] = [...PUESTOS.map(([n, x, f]): [string, number, number, number] => [n, x, f, 1.5]), ...CARRITOS.map(([n, x, f]): [string, number, number, number] => [n, x, f, 0.8]), ...POSTES.map(([x, f]): [string, number, number, number] => ['poste', x, f, 0.3]), ...MATERAS.map(([x, f]): [string, number, number, number] => ['matera', x, f, 0.6]), ...PILARES.map(([x, f]): [string, number, number, number] => ['pilar', x, f, 0.5]), ...BANCOS.map(([x, f]): [string, number, number, number] => ['banca', x, f, 1]), ['fuente', ...FUENTE, 2.4]];
  cosas.forEach(([n, x, f, r], i) => { for (const [m, X, F, R] of cosas.slice(i + 1)) assert.ok(Math.hypot(x - X, f - F) > r + R, `${n} ${x},${f} con ${m} ${X},${F}`); });
});
