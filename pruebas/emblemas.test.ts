// El Liévano, el Capitolio y el Colón: que apoyen en la calle, que se puedan caminar y que nada estorbe donde se pasa.
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { pisoDe, replantear, type Emblema } from '../src/mundo/emblemas.ts';

const city = await buildCity(), suelo = (x: number, y: number) => sample(city.terrain, [x, y]);
const de = (id: string): Emblema => replantear(city.places.find((p) => p.id === id)! as never, suelo)!, lievano = de('palacio-lievano'), capitolio = de('capitolio'), colon = de('teatro-colon');
/** Si una persona de 30 cm de radio cabe parada en ese punto. */
const libre = (e: Emblema, x: number, f: number) => { const pies = e.piso(x, f) ?? 0; return !e.bultos.some(([x0, x1, f0, f1, tope, base]) => x > x0 - 0.3 && x < x1 + 0.3 && f > f0 - 0.3 && f < f1 + 0.3 && tope > pies + 0.6 && (base === undefined || pies >= base)); };

test('los tres están en el plano y miran a la calle', () => {
  for (const e of [lievano, capitolio, colon]) { assert.ok(e, 'falta un emblema'); const [x, f] = e.local(...e.punto(3, 7)); assert.ok(Math.abs(x - 3) < 1e-6 && Math.abs(f - 7) < 1e-6); }
  const lejos = (e: Emblema) => Math.hypot(...e.punto(0, 0)) - Math.hypot(...e.punto(0, 10)); assert.ok(lejos(lievano) > 8, 'el Liévano no mira a la plaza'); assert.ok(lejos(capitolio) > 8, 'el Capitolio no mira a la plaza');
});
test('la galería del Liévano se recorre de punta a punta', () => { for (let x = -62; x <= 62; x += 0.5) assert.ok(libre(lievano, x, -2.3), `estorba algo a ${x} m`); for (let i = -12; i <= 12; i++) assert.ok(libre(lievano, i * 5.36, -0.4), `el arco ${i} está tapado`); });
test('las gradas del Capitolio llevan al patio', () => {
  let antes = capitolio.piso(0, 3.59)!; assert.ok(antes < 0.2); for (let f = 3.5; f > -39; f -= 0.1) { const z = capitolio.piso(0, f)!; assert.ok(Math.abs(z - antes) < 0.25, `escalón de ${(z - antes).toFixed(2)} m en ${f.toFixed(1)}`); assert.ok(libre(capitolio, 0, f), `estorba algo en ${f.toFixed(1)}`); antes = z; } assert.equal(antes, 1.44);
});
test('se llega a las tres puertas del Colón', () => { for (const x of [-6.4, 0, 6.4]) for (let f = 3.7; f > 0.6; f -= 0.1) assert.ok(libre(colon, x, f), `estorba algo en ${x}, ${f.toFixed(1)}`); });
test('el piso hecho a mano no entierra ni deja en el aire', () => {
  for (const e of [lievano, capitolio]) { const p = pisoDe(e, suelo); for (let x = -20; x <= 20; x += 5) { const [a, b] = e.punto(x, -1.5), z = p.en(a, b); assert.ok(z !== undefined, `${e.id}: no hay piso a ${x} m`); assert.ok(z > suelo(a, b) && z < suelo(a, b) + 2.2, `${e.id}: el piso queda a ${(z - suelo(a, b)).toFixed(2)} m del terreno`); } }
  assert.equal(pisoDe(capitolio, suelo).en(...capitolio.punto(0, 60)), undefined);
});
