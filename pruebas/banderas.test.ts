// El Monumento a las Banderas: la isla se recorre entera, los carros le dan la vuelta y nadie le pasa por encima.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { rodeo } from '../src/calle/glorieta.ts';
import { angulo, BANCO, BANCOS, BANDERAS, BASE, CORONA, FLORES, FOCOS, ISLA, N, PAISES, PASOS, piso, polar } from '../src/mundo/banderas.ts';
import { cruces, PARE } from '../src/mundo/cruces.ts';
import { Path, type Avenue, type Point } from '../src/mundo/plano.ts';
import { andador } from './andar.ts';

const city = await buildCity(), crudo = (x: number, y: number) => sample(city.terrain, [x, y]), a = andador(BANDERAS, city.places, crudo), vias = (city.avenues as unknown as Avenue[]).filter((v) => v.glorietas), g = vias[0].glorietas![0];
const aCrudo = (x: number, f: number) => crudo(...a.s.punto(x, f)) - a.s.z;

test('la corona lleva veinte columnas y veinte países distintos', () => { assert.equal(PAISES.length, N); assert.equal(new Set(PAISES).size, N); assert.ok(!PAISES.includes('colombia')); });
test('se sube a la isla de un paso por cualquier lado', () => { for (let t = 0; t < 360; t += 3) { const p = polar(ISLA - 0.02, t), alza = piso(...p, aCrudo)! - aCrudo(...polar(ISLA, t)); assert.ok(alza > 0.1 && alza < 0.26, `a ${t} grados el sardinel mide ${alza.toFixed(2)}`); } });
test('el terreno nunca asoma por encima del piso', () => { for (let t = 0; t < 360; t += 5) for (let r = 0; r < ISLA; r += 0.7) { const p = polar(r, t); assert.ok(piso(...p, aCrudo)! > aCrudo(...p) + 0.04, `${r.toFixed(1)} m a ${t} grados`); } });
test('entre columna y columna se entra hasta el asta mayor por el camino de las flores', () => { for (let i = 0; i < N; i++) { const t = angulo(i) + 180 / N; a.ida([polar(20.6, t), polar(14, t), polar(5.9, t)]); } for (const t of PASOS) a.ida([polar(20.8, t), polar(19.9, t)]); });
test('se le da la vuelta por dentro y por fuera de la corona, y quien pasea no tropieza', () => { for (const r of BANDERAS.rondas) a.vuelta(r); });
test('las columnas y las bancas frenan; las flores apenas son un escalón', () => {
  for (let i = 0; i < N; i++) { const t = angulo(i); a.frena(polar(CORONA - 2.4, t), polar(CORONA, t)); a.frena(polar(20.6, t), polar(CORONA, t)); a.ida([polar(FLORES.r1 + 0.6, t), polar(FLORES.r0 - 0.4, t)]); } a.frena(polar(3, 0), [0, 0]); for (const t of BANCOS) a.frena(polar(BANCO + 1, t), polar(BANCO, t));
  for (const [x, f] of FOCOS) { const r = Math.hypot(x, f); assert.ok(r > FLORES.r1 + 0.2 && r < CORONA - BASE); }
});
test('cada carril rodea la isla por la derecha, sin salirse de la calzada ni quebrarse', () => {
  assert.equal(vias.length, 2); for (const v of vias) for (const way of [1, -1] as const) for (const lane of v.tipo === 'troncal' ? [4.3, 9.3, 10.95, 12.6] : [2.9, 4.55, 6.2]) {
    const r = rodeo(v, way, lane, v.tipo === 'troncal' ? 4.3 : 2.9)!, L = r.path.length; let barrido = 0, antes: number | undefined;
    for (let d = 0; d < L; d += 1) { const p = r.path.sample(d), q = r.path.sample(Math.min(L, d + 2)), h = Math.hypot(p.x - g.x, p.y - g.y); assert.ok(h > g.isla + 1.9, `${v.id} pisa la isla a ${h.toFixed(1)} m`); if (h > g.radio + 8) continue;
      const u = new Path(v.line).nearest(p.x, p.y); assert.ok(h < g.radio - 1 || u.distance < v.ancho / 2, `${v.id} se sale de la calzada a ${h.toFixed(1)} m`); let w = Math.atan2(q.dy, q.dx) - Math.atan2(p.dy, p.dx); while (w > Math.PI) w -= 2 * Math.PI; while (w < -Math.PI) w += 2 * Math.PI; assert.ok(d + 2 >= L || Math.abs(w) / 2 < 1 / 9, `${v.id} gira en ${(2 / Math.abs(w)).toFixed(1)} m`);
      const t = Math.atan2(p.y - g.y, p.x - g.x); if (antes !== undefined) { let e = t - antes; while (e > Math.PI) e -= 2 * Math.PI; while (e < -Math.PI) e += 2 * Math.PI; barrido += e; } antes = t; }
    assert.ok(barrido > 2 && barrido < 4.3, `${v.id} barre ${barrido.toFixed(2)}`); let b = -1; for (let d = 0; d <= L; d += 25) { const e = r.en(d); assert.ok(e > b); b = e; }
  }
});
test('los semáforos paran antes del anillo y ninguna manzana se mete en él', () => {
  const pasos = cruces(city.avenues as unknown as Avenue[], []).pasos; for (const v of vias) { const d = new Path(v.line).nearest(g.x, g.y).where, q = pasos.get(v.id)!.find((c) => c.de < d && c.a > d)!; assert.ok(q, `${v.id} no tiene cruce en la glorieta`); assert.ok(d - q.de + PARE > g.radio && q.a - d + PARE > g.radio, `${v.id} para a ${(d - q.de).toFixed(1)}`);
    // El ceda el paso se engancha a este semáforo: su raya cae cerca de donde empieza la curva, en todos los carriles.
    for (const way of [1, -1] as const) for (const lane of v.tipo === 'troncal' ? [4.3, 9.3, 10.95, 12.6] : [2.9, 4.55, 6.2]) { const r = rodeo(v, way, lane, v.tipo === 'troncal' ? 4.3 : 2.9)!, L = new Path(v.line).length, [de] = r.vueltas[0]; assert.ok(r.en((way > 0 ? q.de : L - q.a) - PARE) < de + 12 && r.en(way > 0 ? q.a : L - q.de) > de + 12); } }
  for (const v of city.greens) for (const p of v.poligono) assert.ok(Math.hypot(p[0] - g.x, p[1] - g.y) > g.radio - 0.5, `${v.id} se mete al anillo`);
  for (const b of city.buildings) for (const p of b.ring as Point[]) if (Math.abs(p[0] - g.x) < 60 && Math.abs(p[1] - g.y) < 60) assert.ok(Math.hypot(p[0] - g.x, p[1] - g.y) > g.radio + 1, `edificio a ${Math.hypot(p[0] - g.x, p[1] - g.y).toFixed(1)} m`);
});
