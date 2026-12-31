import assert from 'node:assert/strict';
import { test } from 'node:test';
import { Niebla, trasluce } from '../src/mapa/niebla.ts';
import type { Ring } from '../src/mundo/plano.ts';

const LIMITES: [number, number, number, number] = [-1600, -1600, 1600, 1600], ciudad: Ring = [[-1600, -1600], [0, -1600], [0, 1600], [-1600, 1600]];
const nueva = () => new Niebla(LIMITES, [ciudad]);

test('al empezar no se conoce nada', () => { const n = nueva(); assert.equal(n.sabe(0, 0), 0); assert.equal(n.parte(), 0); assert.ok(n.datos.every((d) => d === 0)); });

test('se despeja por donde se pasa y no más allá', () => {
  const n = nueva(); assert.ok(n.destapar(-400, 200, 100) > 0); assert.equal(n.sabe(-400, 200), 2); assert.equal(n.sabe(-400, 260), 2); assert.equal(n.sabe(-400, 420), 0);
  const version = n.version; assert.equal(n.destapar(-400, 200, 100), 0, 'volver a pasar no cuenta dos veces'); assert.equal(n.version, version);
});

test('fuera del plano no pasa nada', () => { const n = nueva(); assert.equal(n.destapar(90000, 90000, 100), 0); assert.equal(n.sabe(90000, 90000), 0); });

test('el avance cuenta la ciudad y no el campo', () => {
  const n = nueva(); n.destapar(1000, 0, 300); assert.equal(n.parte(), 0); n.destapar(-800, 0, 300); assert.ok(n.parte() > 0.03 && n.parte() < 0.08, String(n.parte())); n.destapar(-800, 0, 5000); assert.equal(n.parte(), 1);
});

test('desde un alto se ve lejos, pero no detrás de una loma', () => {
  // Una cuchilla de 120 m al oriente; quien mira está a 60 m sobre el plano.
  const n = nueva(), suelo = (x: number) => (x > 500 && x < 620 ? 120 : 0); assert.ok(n.otear(0, 0, 60, suelo, 1400) > 200);
  assert.equal(n.sabe(-1200, 0), 1); assert.equal(n.sabe(560, 0), 1, 'la cuchilla sí se ve'); assert.equal(n.sabe(1000, 0), 0, 'lo de atrás no'); assert.equal(n.parte(), 0, 'verlo no es recorrerlo');
});

test('lo explorado se guarda y se retoma', () => {
  const a = nueva(), b = nueva(); a.destapar(-400, 200, 180); a.otear(0, 0, 40, () => 0, 900); assert.ok(b.retomar(a.guardar())); assert.deepEqual(b.recorrido, a.recorrido); assert.deepEqual(b.visto, a.visto); assert.deepEqual(b.datos, a.datos);
});

test('una partida de otro plano o dañada empieza limpia', () => {
  const n = nueva(); assert.equal(n.retomar(null), false); assert.equal(n.retomar('hola'), false); assert.equal(n.retomar('10x10:AA==:AA=='), false); assert.equal(n.retomar(`${n.columnas}x${n.filas}:%%%:%%%`), false); assert.equal(n.parte(), 0);
});

test('la niebla se trasluce al acercar el mapa, sin contar como explorado', () => {
  assert.equal(trasluce(13000), 0); assert.equal(trasluce(Infinity), 0); assert.equal(trasluce(900), 1); let antes = -1; for (let d = 6000; d >= 90; d -= 100) { const v = trasluce(d); assert.ok(v >= antes); antes = v; }
  assert.equal(nueva().sabe(0, 0), 0);
});
