// La estación de Monserrate se camina entera: de la calle a la terraza, a la taquilla, al andén del funicular, al café del balcón y al teleférico; y las dos vías salen de donde deben.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { ALCORQUES, ALTO, AVISO, BALCON, BANCOS, CABLE, CASONA, CONTROL, CRUZ, deCable, enCable, ENTRADAS, ESCALERA, ESTACION, FAROLAS, GRADAS, MACETAS, NAVE, orilla, ORILLA, PUERTAS, PUESTOS, RUEDA, SUBIDA, TERRAZA, TORNIQUETES, VIA } from '../src/mundo/estacion-baja.ts';
import { libreDeHitos } from '../src/mundo/hitos.ts';
import { funicular, teleferico } from '../src/mundo/monserrate.ts';
import { Path, type Plan, type Point } from '../src/mundo/plano.ts';
import { andador } from './andar.ts';

const city = await buildCity(), crudo = (x: number, y: number) => sample(city.terrain, [x, y]), a = andador(ESTACION, city.places, crudo), plan = { places: city.places, avenues: city.avenues, terrain: { crudo } } as unknown as Plan, cerca = (p: number, q: number, m = 0.02) => assert.ok(Math.abs(p - q) < m, `${p.toFixed(3)} y ${q.toFixed(3)}`);
const M = (SUBIDA.x0 + SUBIDA.x1) / 2, Q = (TORNIQUETES[1] + TORNIQUETES[2]) / 2;

test('de la calle se sube por la escalera y por la rampa', () => { for (const x of [SUBIDA.x0 + 0.5, M, SUBIDA.x1 - 0.5]) a.ida([[x, orilla(x) + 1.6], [x, 13]]); a.ida([[-33, 6], [-25, 6], [-18, 6]]); });
test('las gradas de ladrillo suben al corredor por el frente y por el costado', () => { for (const x of [-0.5, 5.5, 11.5, 17.5]) a.ida([[x, 6], [x, -2]]); a.ida([[-6, -4.85], [-0.6, -4.85]]); });
test('por cada puerta se entra a la sala, se pasa el control y se llega al andén', () => { for (const x of PUERTAS) a.ida([[x, -2], [x, -8]]); a.ida([[PUERTAS[0], -8], [Q, -12], [Q, CONTROL - 1.2], [ENTRADAS[0], -16], [ENTRADAS[0], -18.4]]); a.ida([[ENTRADAS[2], -16], [ENTRADAS[2], -18.6]]); a.ida([[17.5, -8], [16.9, -12], [16.9, -15.6], [ENTRADAS[2], -16]]); });
test('el andén sube al lado del vagón hasta la última puerta', () => { a.ida([[NAVE.x0 + 2.4, -18], [NAVE.x0 + 2.4, CASONA.fondo - 17]]); a.ida([[NAVE.x0 + 10, -18.6], [NAVE.x0 + 10, CASONA.fondo - 17]]); });
test('la escalera sube al café, al balcón y al teleférico', () => { const f = (ESCALERA.f0 + ESCALERA.f1) / 2; a.ida([[9, -11.6], [3.6, f], [1.4, f], [-10.8, f], [BALCON.puertas[1], -11.6], [BALCON.puertas[1], -8.3], [-18.4, -8.3]]); a.ida([[-10.8, f], [-15, -15], [-15, -19], deCable(2.2, 5), deCable(11.6, 5)]); a.ida([deCable(2.4, 5), deCable(2.4, 9.2), deCable(11.6, 9.2)]); });
test('muros, barandas, ventanillas y columnas frenan', () => {
  for (const [p, q] of [[[-15, 10], [-15, 18]], [[14, 18], [14, 26]], [[26, 10], [33, 10]], [[4, 18], [6, 18]], [[-2, 2], [-2, -2]], [[4, -2], [4, -6]], [[20.6, -2], [20.6, -6]], [[0, -4], [3, -4]], [[-6, -7], [-6, -11]], [[-24, -6], [-24, -10]], [[-15, -6], [-15, -10]], [[24, 2], [24, -3]], [[26, -2], [26, -6]], [[8.7, -16], [8.7, -18]], [[21, -11], [24, -11]], [[TORNIQUETES[1], -13], [TORNIQUETES[1], -16]], [[14, -13], [14, -15.4]], [[NAVE.x0 + 1, -18], [NAVE.x0 - 1, -18]], [[12, -18.4], [12, -20]], [[7.4, -34], [7.4, -37]], [[-12, -8.3], [-12, -7]], [[-15.4, -8.4], [-15.4, -10]], [[-19, -14], [-19, -20]], [deCable(2, 5), deCable(2, -1)], [deCable(3, 3), deCable(8, 3)], [deCable(11, 5), deCable(14, 5)]] as [Point, Point][]) a.frena(p, q);
});
test('quien pasea no tropieza', () => { for (const r of ESTACION.rondas) a.vuelta(r); });
test('la tierra no asoma por encima de ningún piso', () => { for (let x = -31; x < 31; x += 0.5) for (let f = -36; f < 29; f += 0.5) { const h = ESTACION.pisos[0].en(x, f, (u, v) => crudo(...a.s.punto(u, v)) - a.s.z); if (h === undefined) continue; const t = crudo(...a.s.punto(x, f)) - a.s.z; assert.ok(t < h + 0.02, `en ${x},${f} asoma ${(t - h).toFixed(2)} m`); } });
test('la terraza bordea el andén de la Circunvalar sin meterse en él', () => { const via = new Path(city.avenues.find((v) => v.id === 'circunvalar')!.line); for (const p of ORILLA) { const d = via.nearest(...a.s.punto(...p)).distance; assert.ok(d > 9 && d < 10, `${p}: ${d.toFixed(2)}`); } });
test('la vía sale de su foso, derecha y por el centro de la boca, y nunca se entierra', () => {
  const v = funicular(plan), p = (d: number) => { const s = v.path.sample(d); return a.s.local([s.x, s.y]); };
  p(0).forEach((c, i) => cerca(c, VIA.en[i])); assert.ok(Math.abs(p(16)[0] - VIA.en[0]) < 0.6, `se corre ${p(16)[0]}`); for (let d = 0.5; d < VIA.hasta - 2; d += 1) cerca(v.altura(d) - a.s.z, VIA.riel(d), 0.06); for (let d = 0; d < 120; d += 2) { const s = v.path.sample(d); assert.ok(v.altura(d) - crudo(s.x, s.y) > 0.25, `se entierra en ${d}`); }
});
test('el cable sale de la rueda y pasa por las dos bocas de la estación', () => {
  const t = teleferico(plan), en = (d: number) => { const s = t.path.sample(d); return enCable(...a.s.local([s.x, s.y])); }; const [x, f] = a.s.local([t.path.sample(0).x, t.path.sample(0).y]); cerca(x, RUEDA[0]); cerca(f, RUEDA[1]); cerca(t.altura(0) - a.s.z, ALTO + CABLE.alto); cerca(en(CABLE.largo - CABLE.rueda)[1], CABLE.ancho / 2, 0.06);
});
test('lo que adorna la terraza queda dentro y sin taparse', () => {
  const todo: Point[] = [...MACETAS, ...FAROLAS, ...ALCORQUES, CRUZ, [AVISO[0], AVISO[1]], ...BANCOS.map(([x, f]): Point => [x, f]), ...PUESTOS.map(([, x, f]): Point => [x, f])]; for (const p of todo) { assert.ok(p[1] < orilla(p[0]) - 0.9, `${p} se sale`); assert.ok(!(p[0] > SUBIDA.x0 - 1 && p[0] < SUBIDA.x1 + 1 && p[1] > SUBIDA.f - 1), `${p} tapa la escalera`); assert.ok(a.suelo(p) === TERRAZA, `${p} no está en la terraza`); }
  todo.forEach((p, i) => todo.slice(0, i).forEach((q) => assert.ok(Math.hypot(p[0] - q[0], p[1] - q[1]) > 1.3, `${p} y ${q}`)));
});
test('el monte no crece encima de la estación', () => { const libre = libreDeHitos(plan); for (const p of [[0, 8], [10, -10], [10, -30], [-15, -28], [7, 25]] as Point[]) assert.ok(!libre(...a.s.punto(...p)), `${p}`); assert.ok(libre(...a.s.punto(-60, -40))); assert.equal(GRADAS.n * GRADAS.alza, -TERRAZA); });
