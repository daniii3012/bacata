// La Virgilio Barco se recorre entera: de la plazoleta al vestíbulo, por la rampa a la cubierta, abajo a la sala y por el agua hasta el parque.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { pisoDe } from '../src/mundo/hito.ts';
import { inside, type Point } from '../src/mundo/plano.ts';
import { ARBOLES, BAJAN, BANCOS, CAFE, CUBIERTA, dePunta, enGajo, ESPEJO, FAROLAS, gajo, GAJOS, JARDINERAS, junta, LLEGA, LUCERNARIOS, MATERAS, MEDIA, MEZANINE, MUEBLES, polar, PUERTAS, R, radio, rampa, SALA, SALE, SUBE, SUBIDA, suelo, TEATRO, TERRAZA, VIRGILIO_BARCO as H } from '../src/mundo/virgilio-barco.ts';
import { andador } from './andar.ts';

const city = await buildCity(), crudo = (x: number, y: number) => sample(city.terrain, [x, y]), a = andador(H, city.places, crudo), cerca = (v: number, w: number) => assert.ok(Math.abs(v - w) < 0.02, `quedó en ${v.toFixed(2)} y debía llegar a ${w}`);
const vuelta = (r: number, g0: number, g1: number): Point[] => Array.from({ length: 61 }, (_, i) => polar(r, g0 + ((g1 - g0) * i) / 60)), raya = (u: number, g: number, r0: number, r1: number): Point[] => [enGajo(g, u, r0), enGajo(g, u, r1)];
const ENTRA: Point[] = [[0, -50.6], [0, -37], [0, -12], [0, -9.6]], RAMPA = [...vuelta(9.6, -150, 125)];

test('de la calle al vestíbulo se entra a nivel por la pasarela', () => { for (const x of [-1.4, 0, 1.4]) a.ida([[x, -50.6], [x, -37], [x, -9]]); a.vuelta([[0, -9], [4, -4], [4.4, 3], [0, 5.4], [-4.4, 3], [-4, -4]]); });
test('la rampa da la vuelta y sale a la cubierta', () => { cerca(a.ida([...ENTRA, ...RAMPA, polar(13, 125.5)]), CUBIERTA); });
test('del vestíbulo se baja a la sala por debajo de la rampa', () => { for (const x of [-1, 0, 1]) cerca(a.ida([[x, 5], [x, 10], [x, 18.9]], 0), SALA); });
test('la sala y el mezanine se recorren de punta a punta', () => {
  a.ida(vuelta(19.5, -122, 122), SALA); a.ida(vuelta(26.3, -126, 126), SALA); a.ida(vuelta(31.9, -126, 126), SALA); a.ida(vuelta(28.2, -126, 126), MEZANINE);
  for (const s of [-1, 1]) { const u = (SUBE.u0 + SUBE.u1) / 2; cerca(a.ida([dePunta(s, u, 17), dePunta(s, u, 25.8)], SALA), MEZANINE); }
});
test('por la cubierta se camina entera y se baja a la terraza', () => { a.ida(vuelta(23.6, -127, 127), CUBIERTA); a.ida(vuelta(13, -127, 127), CUBIERTA); a.ida(vuelta(31, -128, 128), TERRAZA); for (const i of BAJAN) cerca(a.ida([polar(23.6, gajo(i)), polar(30.5, gajo(i))], CUBIERTA), TERRAZA); });
test('tres puertas salen al agua y cruzan hasta el parque', () => { for (const i of PUERTAS) for (const u of [-0.7, 0.7]) a.ida([...raya(u, gajo(i), 31.9, R.lote - 0.1), enGajo(gajo(i), u, R.lote + 1.2)], SALA); a.ida(vuelta(34.7, -134, 134), SALA); });
test('el patio se recorre por los dos lados, con el teatro y la escalera', () => {
  for (const s of [-1, 1]) a.ida([dePunta(s, 1.4, 30.4), dePunta(s, -1, 30.4), dePunta(s, -2.6, 31.2)], SALA); a.ida([[20.9, -24.6], [21, -35], [SUBIDA.x0 + 5.6, -35.1], [SUBIDA.fin - 0.7, -35.1], [SUBIDA.fin - 0.7, -38.4]], SALA);
  for (const g of TEATRO.pasillos) { const s = Math.sin((g * Math.PI) / 180), c = Math.cos((g * Math.PI) / 180), p = (r: number): Point => [TEATRO.x + r * s, TEATRO.f - r * c]; cerca(a.ida([p(1), p(9.8)], SALA), 0); } a.ida([[TEATRO.x, TEATRO.f - 9.8], [TEATRO.x, -38]], 0);
});
test('por el talud se sube desde el parque', () => { for (const g of [-110, -40, 35, 95]) a.ida([polar(R.lote + 0.9, g), polar(43, g)]); });
test('muros, antepechos, agua y muebles frenan', () => {
  for (let g = -130; g <= 130; g += 2.5) {
    const d = (r: number) => polar(r, g), paso = PUERTAS.some((i) => Math.abs(g - gajo(i)) < 3.4); if (!BAJAN.some((i) => Math.abs(g - gajo(i)) < 3.2)) a.frena(d(23.9), d(25.6), CUBIERTA); a.frena(d(31), d(34), TERRAZA); a.frena(d(9.6), d(6.5), rampa(g)); if (g < SALE[0] || g > SALE[1]) a.frena(d(9.6), d(12.4), rampa(g)); if (!paso) { a.frena(d(32), d(34.6), SALA); a.frena(d(34.6), d(38), SALA); a.frena(d(43.4), d(40)); } if (Math.abs(g) > 11) a.frena(d(12.6), d(10), SALA);
  }
  for (const s of [-1, 1]) for (let r = 13; r < 33; r += 0.5) { if (r < 28.9 || r > 31.9) a.frena(dePunta(s, 3, r), dePunta(s, -0.3, r), SALA); a.frena(dePunta(s, 1.4, r), dePunta(s, -0.3, r), r > R.mezanine ? TERRAZA : CUBIERTA); } for (let r = 27; r < 32; r++) a.frena(polar(r, 0), polar(24, 0), MEZANINE);
  for (const s of [-1, 1]) { for (let f = -35; f < -12; f += 1) a.frena([s, f], [s * 3.4, f], 0); a.frena([s * 30, -37], [s * 30, -34.9], 0); } for (const m of MUEBLES) { const g = Math.atan2(m.x, m.f), d = radio(m.x, m.f), lado = m.pieza === 'vba_estante' ? 1.4 : 0; if (lado) a.frena([m.x + Math.cos(g) * lado, m.f - Math.sin(g) * lado], [m.x, m.f], m.z); else a.frena([Math.sin(g) * (d + (d > 26 && d < 27 ? 1.6 : -1.6)), Math.cos(g) * (d + (d > 26 && d < 27 ? 1.6 : -1.6))], [m.x, m.f], m.z); }
  for (const i of LUCERNARIOS) a.frena(polar(18, gajo(i) + 7), polar(18, gajo(i)), CUBIERTA); for (const [i, r] of MATERAS) a.frena(polar(r + 1.5, gajo(i)), polar(r, gajo(i)), CUBIERTA); const e = ESPEJO; a.frena([(e.x0 + e.x1) / 2, e.f1 + 1], [(e.x0 + e.x1) / 2, e.f1 - 1], SALA); for (const [x, f] of CAFE) a.frena([x + 1.5, f], [x, f], SALA); for (const [x, f] of [...FAROLAS, ...BANCOS, ...ARBOLES]) a.frena([x, f - 1.5], [x, f]);
});
test('nada queda en el aire ni metido en un muro', () => {
  const s = a.s; for (const m of MUEBLES) { const d = radio(m.x, m.f); assert.ok(d > R.sala + 1 && d < R.fachada - 0.4); for (let i = 1; i < GAJOS; i++) for (const r of [R.columna, R.mezanine + 0.35]) { const [x, f] = polar(r, junta(i)); assert.ok(Math.hypot(x - m.x, f - m.f) > 0.7, `${m.pieza} pisa una columna`); } }
  for (const r of JARDINERAS) for (const p of r) cerca(suelo(...p, () => 0) ?? NaN, SALA); for (const [x, f] of ARBOLES) { const z = pisoDe(H, x, f, -Infinity, (u, v) => crudo(...s.punto(u, v)) - s.z); assert.ok(z !== undefined && z > -1.2 && z < 1.8); } assert.ok(LLEGA < SALE[0] && SALE[1] < MEDIA); for (const r of H.huecos) for (let g = -130; g < 131; g += 10) assert.ok(inside(polar(R.lote - 0.6, g), r));
});
test('quien pasea no tropieza', () => { for (const r of H.rondas) a.vuelta(r, r === H.rondas[0] || r === H.rondas[3] ? undefined : SALA); });
