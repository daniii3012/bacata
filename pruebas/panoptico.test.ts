// El Museo Nacional se recorre entero: de la Séptima a la rotonda, por los cuatro brazos, por la escalera a los dos pisos de arriba y por los patios.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { ADENTRO, afuera, ARBOLES, BANCOS, bajoTecho, BRAZOS, CANTEROS, CELDAS, COSAS, CUADROS, en, EXPLANADA, FAROLAS, GRADAS, JARDINES, junta, llega, medio, OJOS, PANOPTICO, PATIO, PISOS, RECINTO, TIROS, TRAMOS, VACIO, type Brazo } from '../src/mundo/panoptico.ts';
import { inside, type Point } from '../src/mundo/plano.ts';
import { andador } from './andar.ts';

const city = await buildCity(), crudo = (x: number, y: number) => sample(city.terrain, [x, y]), a = andador(PANOPTICO, city.places, crudo), [, N1, N2] = PISOS, brazos = Object.keys(BRAZOS) as Brazo[], cerca = (v: number, w: number) => assert.ok(Math.abs(v - w) < 1e-6, `${v} y no ${w}`);
const B = (b: Brazo, ...r: [number, number][]) => r.map(([u, d]) => en(b, u, d));

test('desde la Séptima se sube a la explanada por todo el frente y se entra por el portal', () => { for (const x of [-19, -12, -4, 0, 4, 12, 19]) a.ida([[x, 62.5], [x, 57.4]]); for (const x of [-1.2, 0, 1.2]) cerca(a.ida([[x, 62], [x, 30]]), 0); });
test('la rotonda se rodea y da a los cuatro brazos', () => { a.vuelta([[0, 5.6], [4, 4], [5.6, 0], [4, -4], [0, -5.6], [-4, -4], [-5.6, 0], [-4, 4]]); for (const b of brazos) for (const u of [-1.9, 1.9]) a.ida(B(b, [u * 0.4, 5.4], [u, 10])); });
test('por cada brazo se camina por la nave y por los lados, y los portones dan al jardín', () => {
  for (const b of ['sur', 'norte'] as Brazo[]) { a.ida(B(b, [-1.8, 9], [-1.8, 30], [0, 34], [0, 38.6])); for (const s of [-1, 1]) a.ida(B(b, [s * 1.9, 12.6], [s * 4.9, 12.6], [s * 4.15, 16], [s * 4.15, 32], [s * 4.9, 33.4], [s * 1.9, 33.6])); }
  for (const s of [-1, 1]) a.ida(B('atras', [s * 2.3, 9.4], [s * 2.3, 24], [s * 1.9, 24.6], [s * 1.9, 36.5], [0, 38.6], [0, 42.6])); a.ida(B('frente', [1.9, 21], [4.4, 21], [4.4, 37.2], [2, 37.9])); a.ida(B('frente', [-1.9, 29.4], [-4.3, 29.4], [-4.3, 43], [-4.4, 36]));
});
test('la escalera sube del primer piso al segundo y del segundo al tercero', () => {
  const [t, u] = TIROS; for (const x of [-1.1, 0, 1.1]) { cerca(a.ida(B('atras', [x, 9], [x, llega(t) + 0.8])), N1); cerca(a.ida(B('atras', [x, 11.6], [x, llega(u) + 0.8]), N1), N2); } cerca(OJOS[0][1], llega(t)); cerca(OJOS[1][1], llega(u));
  // De la cima del primer tiro se vuelve por el costado hasta el arranque del segundo.
  for (const s of [-1, 1]) cerca(a.ida(B('atras', [0, 22.6], [s * 2.6, 22.3], [s * 4.4, 21.4], [s * 4.4, 12], [s * 2.2, 11.6], [0, 11.6], [0, 22.4]), N1), N2);
});
test('en los pisos altos se le da la vuelta al vacío y se llega al fondo de cada brazo', () => {
  const r = 8.9, ronda: Point[] = Array.from({ length: 16 }, (_, k): Point => [r * Math.sin((k * Math.PI) / 8), r * Math.cos((k * Math.PI) / 8)]); for (const z of [N1, N2]) a.vuelta(ronda, z);
  for (const b of ['frente', 'sur', 'norte'] as Brazo[]) { a.ida(B(b, [0.9, 9.4], [0.9, BRAZOS[b].fin - 0.8]), N1); a.ida(B(b, [-1.9, 9.4], [-1.9, BRAZOS[b].fin - 0.8]), N2); } a.ida(B('atras', [1, 24], [1, 39.2]), N1); a.ida(B('atras', [1.9, 24], [1.9, 39]), N2);
});
test('a todas las celdas se entra por su puerta', () => { assert.equal(CELDAS.length, 48); for (const c of CELDAS) { const r = medio(c.tramo); a.ida(B(c.brazo, [c.lado * 1, r], [c.lado * 3.5, r]), N1); } });
test('nadie cae por el vacío ni por los ojos de la escalera, ni atraviesa muros, rejas y vitrinas', () => {
  for (const z of [N1, N2]) for (let k = 0; k < 24; k++) { const g = (k * Math.PI) / 12; a.frena([8.9 * Math.sin(g), 8.9 * Math.cos(g)], [0, 0], z); } for (const s of [-1, 1]) { for (const r of [16.6, 18, 20.6]) a.frena(...(B('atras', [s * 4, r], [0, r]) as [Point, Point]), N2); } a.frena(...(B('atras', [0, 13], [0, 20]) as [Point, Point]), N2);
  for (const s of [-1, 1]) for (const r of [13.6, 16, 19]) { a.frena(...(B('atras', [s * 3, r], [0, r]) as [Point, Point])); a.frena(...(B('atras', [s * 3, r + 1.5], [0, r + 1.5]) as [Point, Point]), N1); } a.frena(...(B('atras', [0, 24], [0, 16]) as [Point, Point]));
  for (const b of brazos) for (const z of PISOS) for (const s of [-1, 1]) for (let r = 12.6; r < BRAZOS[b].fin; r += 4.2) a.frena(...(B(b, [s * 6.4, r], [s * 9.4, r]) as [Point, Point]), z); for (const b of ['sur', 'norte', 'atras'] as Brazo[]) for (const z of [N1, N2]) a.frena(...(B(b, [0, BRAZOS[b].fin - 1], [0, BRAZOS[b].fin + 2]) as [Point, Point]), z); a.frena([0, 42], [0, 49], N1);
  for (const c of COSAS) { const g = (c.giro * Math.PI) / 180, d = c.talla[1] + (c.talla[3] ?? 0) + 0.25; a.frena([c.x + Math.sin(g) * d, c.f + Math.cos(g) * d], [c.x, c.f], PISOS[c.piso]); } a.frena([0, 4], [0, 0]); a.frena([-8, 48.6], [-8, 44]);
});
test('los patios se recorren y el muro los encierra', () => { for (const [sx, sf] of JARDINES) { a.ida([[sx * 39.6, 0], [sx * 39.6, sf * 9.9], [sx * 39.6, sf * 43.3], [sx * 9.9, sf * 43.3], [sx * 9.9, sf * 9.9], [sx * 39.6, sf * 9.9]]); a.ida([[sx * PATIO.x, sf * 9.9], [sx * PATIO.x, sf * (PATIO.f - 4.6)]]); } for (let f = -46; f < 44; f += 6) for (const s of [-1, 1]) a.frena([s * 40, f], [s * 43, f]); for (let x = -40; x < 41; x += 6) a.frena([x, -48], [x, -51]); for (const s of [-1, 1]) for (let x = 13; x < 40; x += 4) a.frena([s * x, 45], [s * x, 48]); });
test('quien pasea no tropieza', () => { for (const r of PANOPTICO.rondas) a.vuelta(r); });
test('la tierra no asoma en el recinto ni la cerca queda en el aire', () => {
  for (let x = -EXPLANADA.x; x <= EXPLANADA.x; x += 1) for (let f = EXPLANADA.f0; f <= EXPLANADA.f1; f += 0.5) assert.ok(a.losa([x, f]) < 0.04, `en ${x},${f} asoma ${a.losa([x, f]).toFixed(2)}`); for (const [x, f] of TRAMOS) { const t = crudo(...a.s.punto(x * 1.02, f * 1.02)) - a.s.z, z = afuera(x, f); assert.ok(t > z - 1.6 && t < z + 1.4, `cerca en ${x.toFixed(0)},${f.toFixed(0)}: afuera ${t.toFixed(2)}, puesta a ${z.toFixed(2)}`); assert.ok(z - 7.2 < -0.3); }
  const pie = -GRADAS.n * GRADAS.alza; for (let x = -EXPLANADA.x; x <= EXPLANADA.x; x += 2) assert.ok(a.losa([x, GRADAS.f + GRADAS.n * GRADAS.huella]) > pie - 0.16, `la última grada queda en el aire en ${x}`);
});
test('cada cosa cabe donde está y ningún cuadro tapa ventanas ni se repite', () => {
  for (const c of COSAS) { const g = (c.giro * Math.PI) / 180, [w, d] = c.talla; for (const [u, v] of [[-w, -d], [w, -d], [w, d], [-w, d]]) { const x = c.x + Math.cos(g) * u + Math.sin(g) * v, f = c.f - Math.sin(g) * u + Math.cos(g) * v; assert.ok(bajoTecho(x, f), `${c.pieza} se sale en ${x.toFixed(1)},${f.toFixed(1)}`); } }
  assert.equal(new Set(CUADROS.map((c) => c.pieza)).size, CUADROS.length); for (const [i, c] of COSAS.entries()) for (const o of COSAS.slice(i + 1)) if (c.piso === o.piso) assert.ok(Math.hypot(c.x - o.x, c.f - o.f) > 0.9, `${c.pieza} y ${o.pieza}`);
  for (const [x, f] of [...ARBOLES.map(([x, f]): Point => [x, f]), ...FAROLAS, ...BANCOS.map(([x, f]): Point => [x, f])]) assert.ok(!bajoTecho(x, f) && Math.abs(x) < RECINTO.x); assert.equal(CANTEROS.length, 16); for (const c of CANTEROS) for (const p of c) assert.ok(!bajoTecho(...p)); assert.ok(VACIO < ADENTRO && junta(0) < medio(0)); for (const r of PANOPTICO.rondas.slice(3, 7)) for (const p of r) assert.ok(!CANTEROS.some((c) => inside(p, c)));
});
