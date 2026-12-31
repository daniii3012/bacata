// El Museo del Oro se recorre entero: de la plaza al vestíbulo, por la escalera a las salas, a la Ofrenda y a la salida de atrás.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { ALTO, angosta, ANEXO, BANCAS, CAFE, COLUMNAS, CRUCES, ESCALERA, HALL, JARDINERAS, LLEGA, MESITAS, MUSEO, OFRENDA, PASO, PUERTA, SALAS, SALIDA, TERRAZA, URNAS, VESTIBULO, VITRINA, VITRINAS } from '../src/mundo/museo-oro.ts';
import type { Point } from '../src/mundo/plano.ts';
import { andador } from './andar.ts';

const city = await buildCity(), crudo = (x: number, y: number) => sample(city.terrain, [x, y]), a = andador(MUSEO, city.places, crudo), O = OFRENDA, paso = (PASO[0] + PASO[1]) / 2, norte = (CRUCES.norte[0] + CRUCES.norte[1]) / 2, sur = (CRUCES.sur[0] + CRUCES.sur[1]) / 2, sale = (SALIDA.x0 + SALIDA.x1) / 2;

test('desde la calle se sube a la plaza por todo el frente', () => { for (const x of [-21, -12, -4, 5.6, 15.5, 26]) a.ida([[x, 8.6], [x, 3]]); });
test('por el costado de la calle 16 se pasa por debajo del mármol', () => { a.ida([[-19.5, 3], [-19.5, -15.6]]); a.ida([[-25, -30], [-25, -4.6], [-20, -4]]); });
test('la puerta da al vestíbulo, y de ahí a la tienda, la taquilla y el café', () => { a.ida([[PUERTA.x, 2], [PUERTA.x, -9], [-10, -9], [-11.6, -11.6], [-11.6, -14.6]]); a.ida([[PUERTA.x, -9], [2.4, -12], [16.4, -11.4], [16.4, -10.8], [19.4, -10.8], [22, -11.2]]); });
test('la escalera sube derecho a la sala blanca', () => { for (const x of [-6, -4, -2]) a.ida([[x, -14], [x, LLEGA - 1]]); assert.ok(Math.abs(a.suelo([-4, LLEGA - 1]) - ALTO) < 1e-6); assert.ok(angosta(LLEGA) < angosta(ESCALERA.f)); });
test('el circuito de las salas pasa por la Ofrenda y vuelve', () => { a.ida([[-4, -28], [-7, paso], [-12, paso], [-16.6, -28.6], [norte, -29], [norte, -32.4], [-14.6, -32.6], [-14.4, -38], [-10, O.f], [-7, O.f], [-4, O.f + 2.4], [-1, O.f], [2, O.f], [4.6, O.f], [10.4, -37], [sur, -32], [sur, -29], [6, -29], [1, paso], [-4, -28]]); });
test('por la sala del fondo se sale a la calle de arriba', () => { a.ida([[4.6, O.f], [5.4, -39], [sale + 1.6, -38.6], [sale, -41.8], [sale, SALIDA.f - 0.6], [sale, SALIDA.f - 4.4]]); });
test('vidrios, muros, vitrinas y columnas frenan', () => {
  for (const [p, q] of [[[-12, -2], [-12, -8]], [[6, -2], [6, -8]], [[-20, -10], [-15, -10]], [[22, 0], [22, -6]], [[-13, -7], [-13, -12]], [[-12, -13], [-12, -18]], [[4, -14], [4, -18]], [[-4, -20], [-9, -20]], [[-4, -20], [1, -20]], [[-4, -29], [-4, -33]], [[-15, -29], [-15, -32]], [[7, -29], [7, -32]], [[-4, O.f + 2.4], [-4, O.f - 2.4]], [[-4, O.f + 3], [-4, -31]], [[-7, O.f], [-7, -43]], [[-25, -30], [-19, -30]], [[0, -47], [0, -41]], [[29, -30], [22, -30]], [[9.6, -11], [9.6, -16]], [[16, -7], [20, -7]]] as [Point, Point][]) a.frena(p, q);
  for (const [, x, f, g] of VITRINAS) { const s = Math.sin((g * Math.PI) / 180), c = Math.cos((g * Math.PI) / 180), d = VITRINA.hondo + 0.5; a.frena([x + s * d, f + c * d], [x, f]); } for (const [, x, f, m] of URNAS) a.frena([x + m + 0.4, f], [x - m - 0.4, f]);
});
test('quien pasea no tropieza', () => { for (const r of MUSEO.rondas) a.vuelta(r); });
test('la tierra no asoma dentro del museo', () => { const { ring } = { ring: MUSEO.huecos[0] }; for (let x = -21; x < 26; x += 0.5) for (let f = -43.5; f < 4; f += 0.5) { const h = MUSEO.pisos[2].en(x, f, () => 0); if (h === undefined || (x > ring[0][0] && x < ring[1][0] && f > ring[0][1] && f < ring[2][1])) continue; const t = crudo(...a.s.punto(x, f)) - a.s.z; assert.ok(t < h + 0.02, `en ${x},${f} asoma ${(t - h).toFixed(2)} m`); } });
test('nada se encima: vitrinas en su sala, urnas y bancas con espacio alrededor', () => {
  for (const [n, x, f, g] of VITRINAS) { const s = Math.abs(Math.sin((g * Math.PI) / 180)) > 0.5, m = VITRINA.ancho / 2, [a0, a1] = x < -4 ? SALAS.norte : SALAS.sur, [f0, f1] = f > SALAS.medio[1] ? [SALAS.medio[1], SALAS.f1] : [SALAS.f0, SALAS.medio[0]]; if (s) assert.ok(f - m > f0 && f + m < f1, `${n} ${x},${f}`); else assert.ok(x - m > a0 && x + m < a1, `${n} ${x},${f}`); }
  for (const [x, f] of [...COLUMNAS, ...MESITAS]) assert.ok(f > VESTIBULO.f0 && f < ANEXO.f1 && x < CAFE.x1, `${x},${f}`); for (const [x, f, w, d] of JARDINERAS) assert.ok(x - w / 2 > TERRAZA.x0 && x + w / 2 < TERRAZA.x1 && f + d / 2 < TERRAZA.f1); assert.ok(HALL.f0 < PASO[0]); assert.ok(BANCAS.length > 3);
});
