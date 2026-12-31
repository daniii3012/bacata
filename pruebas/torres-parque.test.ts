// Las Torres del Parque se caminan: escalinata, plaza, patio hundido, teatrino, los tres pasajes por debajo y las salidas al jardín.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { inside, type Point } from '../src/mundo/plano.ts';
import { ALTA, angulo, ANTEPLAZA, ARBOLES, BANCAS, DISCO, enSalida, FAROLAS, FUENTES, GAJO, JARDINES, LOTE, MATERAS, MATEROS, MESAS, NORTE, OBRA, PASOS, PATIO, PLAZA, polar, PUESTOS, RI, RO, ROTONDA, SALIDAS, SUBIDA, SUELO, SUR, TEATRO, TORRES, TORRES_PARQUE } from '../src/mundo/torres-parque.ts';
import { andador } from './andar.ts';

const city = await buildCity(), a = andador(TORRES_PARQUE, city.places, (x, y) => sample(city.terrain, [x, y])), [A, B, C] = TORRES;

test('la escalinata de occidente sube de la calle a la plaza', () => { for (const f of [3, 8, 12.8]) a.ida([[-62, f], [-52, f], [-41, f]]); });
test('las entradas del norte y del sur llegan a la plaza', () => { a.ida([[11, -52], [11, -28], [9, -18]]); a.ida([[19.5, 52], [19.5, 30], [16, 22]]); });
test('al patio hundido se baja por gradas en redondo', () => { for (const g of [10, 60, 100, 125]) a.ida([polar(A.c, DISCO.r + 0.8, g), polar(A.c, 6, g)]); assert.ok(Math.abs(a.suelo(polar(A.c, 8, 40)) - PATIO) < 1e-9); });
test('el teatrino sube desde la fuente hasta el pie de la torre', () => { for (const g of [-45, -5, 40, 66]) a.ida([polar(B.c, 4.6, g), polar(B.c, 13.8, g)]); assert.ok(Math.abs(a.suelo(polar(B.c, 13.4, 0)) - ALTA) < 1e-9); });
test('los tres pasajes cruzan las torres y salen al jardín', () => { for (const [i, s] of SALIDAS.entries()) { const m = PASOS[i].a; a.ida([polar(s.t.c, s.t.id === 'B' ? 13.4 : 11, m), polar(s.t.c, RI + 2, m), polar(s.t.c, RO, m), enSalida(s, RO + 1.7 + s.largo - 0.4, 0)]); } });
test('muros, fuentes, jardineras y torres frenan', () => {
  for (const [p, q] of [[polar(A.c, 12, -100), polar(A.c, 20, -100)], [polar(A.c, 9, 60), polar(A.c, 0, 60)], [polar(B.c, 4.5, 170), polar(B.c, 0, 170)], [polar(C.c, 8, 90), polar(C.c, 0, 90)], [polar(C.c, 12, 95), polar(C.c, 20, 95)], [[-40, 24], [-48, 24]], [[-25, 5.5], [-40, 5.5]], [polar(A.c, 12, 170), polar(A.c, 20, 170)], [[5.5, 10], [5.5, 5]], [[-6.5, -2], [-6.5, -12]]] as [Point, Point][]) a.frena(p, q);
  for (const t of TORRES) for (let i = 0; i < t.pisos.length; i++) if (t.bajos[i] !== 'paso') a.frena(polar(t.c, 13.2, angulo(t, i)), polar(t.c, 19, angulo(t, i)));
});
test('quien pasea no tropieza', () => { TORRES_PARQUE.rondas.forEach((r, i) => { const p = a.camina([...r, r[0]]); assert.equal(p && `ronda ${i}: ${p.map((v) => v.toFixed(1))}`, undefined); }); });
test('nada flota: el jardín empata con la obra y las torres se entierran', () => {
  for (const r of JARDINES) for (const [x, f] of r) assert.ok(Math.abs(x) <= LOTE.x && Math.abs(f) <= LOTE.f, `${x},${f}`);
  for (const [x, f] of [[-62, 8], [11, -52.2], [19.5, 52.2]] as Point[]) assert.ok(Math.abs(a.suelo([x, f]) - a.losa([x, f])) < 0.12, `${x},${f}: ${a.suelo([x, f]).toFixed(2)} y ${a.losa([x, f]).toFixed(2)}`);
  for (const t of TORRES) for (let i = 0; i < t.pisos.length; i++) for (const r of [RO + 1.7]) for (const d of [-7, 0, 7]) { const p = polar(t.c, r, angulo(t, i) + d); assert.ok(a.losa(p) - t.z > -2.6 && a.losa(p) - t.z < 2.2, `${t.id}${i}: ${(a.losa(p) - t.z).toFixed(2)}`); }
});
test('las torres no se tocan entre sí y sus pisos bajan sin saltos', () => {
  for (const t of TORRES) { assert.equal(t.pisos.length, t.bajos.length); t.pisos.slice(1).forEach((n, i) => assert.ok(n <= t.pisos[i] && t.pisos[i] - n < 9)); assert.ok(t.pisos.length * GAJO <= 150); }
  const borde = TORRES.map((t) => t.pisos.flatMap((_, i) => [-7.4, 0, 7.4].flatMap((d) => [RI, 21, RO + 1.7].map((r) => polar(t.c, r, angulo(t, i) + d))))); borde.forEach((p, i) => borde.slice(0, i).forEach((q) => { const d = Math.min(...p.flatMap((u) => q.map((v) => Math.hypot(u[0] - v[0], u[1] - v[1])))); assert.ok(d > 3, `${i}: ${d.toFixed(1)}`); }));
});
test('lo que adorna la plaza queda dentro, a nivel y sin taparse', () => {
  const todo: Point[] = [...FAROLAS, ...MATERAS, ...MESAS, ...PUESTOS.map(([, x, f]): Point => [x, f]), ...BANCAS.map(([x, f]): Point => [x, f])]; for (const p of todo) assert.ok(inside(p, OBRA), `${p}`);
  todo.forEach((p, i) => todo.slice(0, i).forEach((q) => assert.ok(Math.hypot(p[0] - q[0], p[1] - q[1]) > 1, `${p} y ${q}`)));
  for (const [x, f] of MESAS) assert.ok([A, C].some((t) => Math.hypot(x - t.c[0], f - t.c[1]) < RI));
});
