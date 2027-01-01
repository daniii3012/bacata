// San Victorino se recorre entero: las calles de toldos, el pasillo de la ropa y la vuelta a la mariposa.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import type { Point } from '../src/mundo/plano.ts';
import { AGUA, ante, ARBOLES, BAFLES, BANCOS, BORDE, CARGA, huella, JARDINERA, lejos, LOTE, MEDIDAS, ocho, POSTES, PUESTOS, TOLDOS, VICTORINO } from '../src/mundo/victorino.ts';
import { andador } from './andar.ts';

const city = await buildCity(), crudo = (x: number, y: number) => sample(city.terrain, [x, y]), a = andador(VICTORINO, city.places, crudo), TODO = [...TOLDOS, ...PUESTOS, ...CARGA, ...BAFLES];

test('se entra por las cuatro esquinas y por el eje se llega a la mariposa', () => { a.ida([[0, 24.4], [0, BORDE + AGUA.f + 0.6]]); a.ida([[-38, 16.5], [-22.8, 16.5], [-19, 18.2], [17.2, 18.2], [20.2, 14.6], [38, 14.6]]); a.ida([[-20, 29.4], [-20, 12]]); a.ida([[20.4, 29.4], [20.4, 21], [30.8, 18], [30.8, -22]]); });
test('por las calles de toldos se camina de punta a punta', () => { a.ida([[-31.2, -29], [-31.2, 12]]); a.ida([[-31.2, -11], [-24.2, -11.9]]); a.ida([[-1, -22.4], [30, -22.4]]); a.ida([[-14.4, 18.2], [14.4, 18.2]]); });
test('el muro, los puestos, los postes y los árboles frenan', () => {
  a.frena([0, 14], [0, 4]); a.frena([-16, 0], [-8, 0]); for (const t of TODO) a.frena(ante(t, 0, MEDIDAS[t[0]][1] + 1), [t[1], t[2]]);
  for (const [x, f] of [...POSTES, ...ARBOLES] as (Point | [number, number, ...unknown[]])[]) a.frena([x + 1.6, f], [x, f]);
});
test('quien pasea no tropieza', () => { for (const r of VICTORINO.rondas) a.vuelta(r); });
test('nada se encima: ni puestos entre sí, ni con la isla, ni con bancas y árboles', () => {
  const cuerpos: [string, Point[]][] = [...TODO.map((t): [string, Point[]] => [`${t[0]} ${t[1]},${t[2]}`, huella(t)]), ...ARBOLES.map(([x, f]): [string, Point[]] => [`árbol ${x}`, [[x - 1.2, f - 1.2], [x + 1.2, f - 1.2], [x + 1.2, f + 1.2], [x - 1.2, f + 1.2]]]), ...BANCOS.map(([x, f, g]): [string, Point[]] => { const [w, d] = g % 180 ? [0.35, 1] : [1, 0.35]; return [`banca ${x},${f}`, [[x - w, f - d], [x + w, f - d], [x + w, f + d], [x - w, f + d]]]; }), ...POSTES.map(([x, f]): [string, Point[]] => [`poste ${x}`, [[x - 0.4, f - 0.4], [x + 0.4, f - 0.4], [x + 0.4, f + 0.4], [x - 0.4, f + 0.4]]])];
  // Ejes separadores: dos cuerpos convexos no se tocan si algún lado de uno deja al otro del todo afuera.
  const aparte = (p: Point[], q: Point[]) => [p, q].some((r) => r.some((u, i) => { const v = r[(i + 1) % r.length], n: Point = [v[1] - u[1], u[0] - v[0]], va = (s: Point[]) => s.map((w) => w[0] * n[0] + w[1] * n[1]), [A, B] = [va(p), va(q)]; return Math.max(...A) <= Math.min(...B) + 1e-6 || Math.max(...B) <= Math.min(...A) + 1e-6; }));
  cuerpos.forEach(([n, r], i) => { for (const [x, f] of r) { assert.ok(Math.abs(x) < LOTE.x && Math.abs(f) < LOTE.f, `${n} se sale`); assert.ok(lejos(x, f) > BORDE + 0.5, `${n} pisa la isla`); } for (const [m, q] of cuerpos.slice(i + 1)) assert.ok(aparte(r, q), `${n} con ${m}`); });
});
test('la isla crece pareja y la mariposa cabe en el agua', () => { for (const c of [0, JARDINERA, BORDE]) for (const [x, f] of ocho(c)) assert.ok(Math.abs(lejos(x, f) - c) < 1e-6); for (const [x, f] of [[7.9, 1.5], [3.9, -4.5], [2.6, 4.5]]) assert.ok(lejos(x, f) < -0.2, `${x},${f} se sale del agua`); });
test('cada puesto trae su medida', () => { for (const t of TODO) assert.ok(MEDIDAS[t[0]], t[0]); });
