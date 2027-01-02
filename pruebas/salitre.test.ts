// El parque se recorre a pie, las atracciones cierran su vuelta y nadie se cae del avión.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { Parque, VAGONES } from '../src/calle/parque.ts';
import { ANDEN, ARBOLES, AVION, BANCAS, BARCO, CARPA, CARRUSEL, CASETAS, CERCO, CHOCONES, ESTACION, FAROLAS, FILAS, LOTE, MESAS, MONTANA, PARADA, PARALES, PASILLO, RAD, REJA, REJAS, RUEDA, SALITRE as H, TORNIQUETES, TREN, VOLADORAS } from '../src/mundo/salitre.ts';
import type { Point } from '../src/mundo/plano.ts';
import { andador } from './andar.ts';

const city = await buildCity(), crudo = (x: number, y: number) => sample(city.terrain, [x, y]), a = andador(H, city.places, crudo), cerca = (v: number, w: number) => assert.ok(Math.abs(v - w) < 0.03, `quedó en ${v.toFixed(2)} y debía llegar a ${w}`);
const azar = (s: number) => () => (s = (s * 16807) % 2147483647) / 2147483647;

test('de la 63 se entra por los torniquetes', () => { for (const x of [-3.3, -1.1, 1.1, 3.3]) cerca(a.ida([[x, 61], [x, 50], [x * 2, 30]]), 0); for (const x of TORNIQUETES) a.frena([x, 58], [x, 52]); for (const x of [-15, 15, -40, 40, 70]) a.frena([x, 60], [x, 52]); });
test('la reja encierra el parque', () => { for (const f of [-50, -20, 10, 44]) for (const s of [-1, 1]) a.frena([s * (REJA.x - 2), f], [s * (REJA.x + 1), f]); for (const x of [-70, -20, 30, 74]) a.frena([x, REJA.n + 2], [x, REJA.n - 1]); });
test('se sube a la rueda, a la montaña rusa, a los chocones y al andén del trencito', () => {
  cerca(a.ida([[-46, -15], [-46, -27]]), ANDEN.z); cerca(a.ida([[40, 1], [40, -5], [33, -5]]), ESTACION.z); cerca(a.ida([[42, 29], [42, 33.6]]), CHOCONES.z); cerca(a.ida([[-26, 44], [-26, 48.6], [-33, 48.6]]), PARADA.z);
  a.ida([[CARRUSEL.x, 20], [CARRUSEL.x, CARRUSEL.f + 6.3]]); a.ida([[VOLADORAS.x, 31], [VOLADORAS.x, VOLADORAS.f + 5]]); a.ida([[BARCO.x, 22], [BARCO.x, BARCO.f1 - 1.6]]);
});
test('las barandas frenan', () => { a.frena([-46, -27], [-46, -31], ANDEN.z); a.frena([40, -5], [40, -8], ESTACION.z); a.frena([33, -4], [33, 0], ESTACION.z); for (const x of [-57, -36]) a.frena([x, -16], [x, -20]); for (const f of [-20, -40]) a.frena([CERCO.x0 - 2, f], [CERCO.x0 + 2, f]); a.frena([42, 33.9], [42, 37], CHOCONES.z); a.frena([CARRUSEL.x + 9, CARRUSEL.f], [CARRUSEL.x, CARRUSEL.f]); a.frena([VOLADORAS.x - 11, VOLADORAS.f], [VOLADORAS.x, VOLADORAS.f]); });
test('al avión se sube por la escalerilla y se camina hasta la cola', () => {
  const u = AVION.x + (PASILLO[0] + PASILLO[1]) / 2; cerca(a.ida([[AVION.x1 + 1.5, AVION.puerta], [AVION.x + 0.9, AVION.puerta], [u, AVION.puerta], [u, AVION.f0 + 0.4]]), AVION.piso); a.frena([u, 20], [AVION.x + 2, 20], AVION.piso); a.frena([u, 20], [AVION.x - 2, 20], AVION.piso); a.frena([u, AVION.puerta], [AVION.x - 2, AVION.puerta], AVION.piso); a.frena([-47, AVION.puerta], [-47, AVION.puerta + 1.4], AVION.piso * 0.6); for (const f of FILAS) a.frena([u, f], [AVION.x + 1, f], AVION.piso);
  a.ida([[AVION.x - 4, 24], [AVION.x - 1.9, 24]]); a.frena([AVION.x - 3.6, 14], [AVION.x, 14]);
});
test('quien pasea no tropieza', () => { for (const r of H.rondas) a.vuelta(r); });
test('el trencito tiene el paso libre', () => { const q = TREN.puntos; for (let i = 0; i < q.length; i += 2) for (const e of [-0.6, 0, 0.6]) { const p: Point = [q[i].p[0] + q[i].t[1] * e, q[i].p[1] - q[i].t[0] * e]; assert.ok(Math.abs(p[0]) < REJA.x - 0.3 && p[1] > REJA.n + 0.3 && p[1] < 53.2, `riel en ${p}`); } a.vuelta(q.filter((_, i) => i % 4 === 0).map(({ p }): Point => [p[0], p[1]])); });
test('casetas, mesas, faroles, bancas y árboles quedan donde se puede pasar', () => { const cosas: [Point, number][] = [...CASETAS.map(([, x, f]): [Point, number] => [[x, f], 1.9]), ...MESAS.map((p): [Point, number] => [p, 1]), ...FAROLAS.map((p): [Point, number] => [p, 0.2]), ...BANCAS.map(([x, f]): [Point, number] => [[x, f], 0.9]), ...ARBOLES.map(([x, f]): [Point, number] => [[x, f], 0.35])]; cosas.forEach(([p, r], i) => { assert.ok(Math.abs(p[0]) < LOTE.x && Math.abs(p[1]) < LOTE.f); for (const [q, s] of cosas.slice(i + 1)) assert.ok(Math.hypot(p[0] - q[0], p[1] - q[1]) > r + s - 0.15, `${p} encima de ${q}`); for (const t of TREN.puntos) assert.ok(Math.hypot(p[0] - t.p[0], p[1] - t.p[1]) > r + 0.6, `${p} en la carrilera`); }); for (const [, x, f, g] of CASETAS) { const s = Math.sin(g * RAD), c = Math.cos(g * RAD); a.frena([x + s * 3, f + c * 3], [x, f]); } assert.ok(REJAS.length > 40); assert.ok(Math.hypot(CARPA.x - CARRUSEL.x, CARPA.f - CARRUSEL.f) > 20); });
test('la montaña rusa es una sola curva, sin roces, y nadie pesa de más', () => {
  const q = MONTANA.puntos, N = q.length, d = MONTANA.paso; let alto = 0, cabeza = 0;
  for (let i = 0; i < N; i++) { const p = q[i], r = q[(i + 1) % N]; assert.ok(Math.hypot(p.p[0] - r.p[0], p.p[1] - r.p[1], p.p[2] - r.p[2]) < d * 1.1); assert.ok(p.t[0] * r.t[0] + p.t[1] * r.t[1] + p.t[2] * r.t[2] > 0.97); assert.ok(p.n[0] * r.n[0] + p.n[1] * r.n[1] + p.n[2] * r.n[2] > 0.95, `el riel se tuerce en ${p.p}`); assert.ok(p.p[0] > CERCO.x0 + 1 && p.p[0] < CERCO.x1 - 1 && p.p[1] > CERCO.f0 + 1 && p.p[1] < CERCO.f1 - 3, `se sale en ${p.p}`); alto = Math.max(alto, p.p[2]); if (p.n[2] < -0.9) cabeza++; const e = q[(i + 4) % N], g = [0, 1, 2].reduce((s, k) => s + (((e.t[k] - p.t[k]) / (4 * d)) * p.v ** 2 + (k === 2 ? 9.8 : 0)) * p.n[k], 0) / 9.8; assert.ok(g > -1.6 && g < 4.2, `${g.toFixed(1)} g en ${p.p}`); }
  assert.ok(alto > 24 && cabeza > 8); for (let i = 0; i < N; i += 2) for (let j = i + 12; j < N - 12; j += 2) { const [u, v] = [q[i].p, q[j].p]; assert.ok(Math.hypot(u[0] - v[0], u[1] - v[1]) > 2 || Math.abs(u[2] - v[2]) > 2.6, `se roza en ${u}`); } for (const p of PARALES) for (const r of q) assert.ok(Math.hypot(p.x - r.p[0], p.f - r.p[1]) > 1 || r.p[2] > p.z - 0.4, `un paral atraviesa la vía en ${r.p}`);
});
test('el parque anda solo media hora y todo vuelve a su sitio', () => {
  const p = new Parque(azar(11)); let vueltas = 0, antes = p.cargando, paradas = 0, quieto = true; for (let i = 0; i < 60 * 900; i++) { p.avanzar(1 / 60); if (p.cargando && !antes) vueltas++; antes = p.cargando; if (p.vTren === 0 && !quieto) paradas++; quieto = p.vTren === 0; for (const c of p.carros) assert.ok(c.x > CHOCONES.x0 + CHOCONES.borde && c.x < CHOCONES.x1 - CHOCONES.borde && c.f > CHOCONES.f0 + CHOCONES.borde && c.f < CHOCONES.f1 - CHOCONES.borde); if (i % 20) continue; assert.ok(p.v < 16); const s = p.silla(0), pies = s.p[2] - 4.72 * s.n[2]; assert.ok(pies > 0 && Math.hypot(s.p[0] - 4.72 * s.n[0] - VOLADORAS.x, s.p[1] - 4.72 * s.n[1] - VOLADORAS.f) < VOLADORAS.reja - 1); for (let k = 0; k <= VAGONES; k++) assert.ok(Number.isFinite(p.vagon(k, () => 0).p[0])); }
  assert.ok(vueltas > 12 && paradas >= 4, `${vueltas} vueltas y ${paradas} paradas`); assert.ok(p.cabina(p.abajo).p[2] < RUEDA.z - RUEDA.r + 1);
});
test('en los chocones uno manda en su carro', () => { const p = new Parque(azar(5)); p.avanzar(1 / 60); const c = p.carros[0], x = c.x, f = c.f; for (let i = 0; i < 30; i++) p.avanzar(1 / 60); assert.ok(Math.hypot(c.x - x, c.f - f) < 1.5); p.mando = { acelera: 1, gira: 0 }; let corre = 0; for (let i = 0; i < 300; i++) { p.avanzar(1 / 60); corre = Math.max(corre, Math.hypot(c.vx, c.vf)); } assert.ok(corre > 1.5, `va a ${corre}`); });
