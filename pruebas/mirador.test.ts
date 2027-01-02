import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { vuelo, CICLO } from '../src/calle/vuelos.ts';
import { CORRE, RETIRO, DORADO } from '../src/mundo/dorado.ts';
import { situar } from '../src/mundo/hito.ts';
import { AVIONETA, CARROS, CATALEJOS, COMETAS, FILAS, LOTE, loma, LOMA, MANTAS, MIRADOR as H, PARQUEO, PISTA, SUBIDA, TARIMA } from '../src/mundo/mirador.ts';
import { inside, type Plan } from '../src/mundo/plano.ts';
import { andador } from './andar.ts';

const lista = JSON.parse(readFileSync(new URL('../datos/lugares.json', import.meta.url), 'utf8')), places = lista.lugares ?? lista, a = andador(H, places, () => 0, 0.16, 0.262), cerca = (v: number, w: number, t = 0.02) => assert.ok(Math.abs(v - w) < t, `${v} no es ${w}`);
test('de la calle se sube a la loma y se baja por las gradas hasta el prado', () => { for (const x of [-22, -11.6, 2, 12]) { cerca(a.ida([[x, 9], [x, 6], [x, -3.4]]), LOMA.alto); cerca(a.ida([[x, -3.4], [x, -8], [x, -12.6], [x, -20.8]].map(([u, f]): [number, number] => [u === -11.6 && f < -12 ? -14.6 : u === 12 && f < -13 ? 9.6 : u, f]), LOMA.alto), 0); } });
test('por las puntas de la loma también se camina', () => { a.ida([[-34, 1], [-24, 0]]); a.ida([[22.5, -2.5], [14, -2.6]]); });
test('a la tarima se sube por la escalera y se recorre', () => { const S = SUBIDA, T = TARIMA; cerca(a.ida([[S.x, 2], [S.x, -5.4], [S.x, -10], [25, -10], [25, -13]]), T.z); cerca(a.ida([[S.x, 2], [S.x, -6], [37, -7], [37, -13.4]]), T.z); });
test('debajo de la tarima hay sombra donde meterse', () => { a.ida([[22, -7.5], [26, -7.5], [36.6, -12]]); });
test('la baranda y la reja frenan', () => { a.frena([25, -10], [22, -10], TARIMA.z); a.frena([31, -12], [32.8, -17], TARIMA.z); a.frena([0, -20], [0, -24]); a.frena([-40, 0], [-43, 0]); });
test('quien pasea no tropieza', () => { for (const r of H.rondas) a.vuelta(r); });
test('los carros, las mantas y la avioneta caben donde van', () => {
  for (const c of CARROS) assert.ok(c.x - 1.2 > PARQUEO.x0 && c.x + 1.2 < PARQUEO.x1 && c.f - 2.5 > PARQUEO.f0 && c.f + 2.5 < PARQUEO.f1, c.modelo); for (const [, x, f] of MANTAS) { assert.equal(loma(x, f), 0); assert.ok(f - 1.2 > -LOTE.f && !H.topes().some((t) => inside([x, f], t.ring)), `manta en ${x}`); } assert.equal(loma(...AVIONETA), 0);
});
test('cada tablón deja los pies en la grada de abajo', () => { for (const q of FILAS) { cerca(loma(0, q.f - 0.3), q.pies); assert.ok(q.z - q.pies <= 0.26); } });
test('desde los catalejos se ven aterrizar los aviones de frente', () => {
  const plan = { places, terrain: { crudo: () => 0 } } as unknown as Plan, s = situar(plan, H)!, p = situar(plan, DORADO)!; let mejor = Infinity, alto = 0;
  for (let t = 0; t < CICLO; t += 0.5) { const v = vuelo(t, -1); if (!v) continue; const q = s.local(p.punto(v.x - CORRE, v.f - RETIRO)); if (Math.abs(q[0]) < 200) { const d = Math.hypot(...q); mejor = Math.min(mejor, d); if (q[0] > 150) alto = Math.max(alto, v.h); } }
  cerca(mejor, -PISTA, 4); assert.ok(alto > 6, `llegan ya en el piso: ${alto}`); assert.ok(CATALEJOS.length >= 4);
});
test('ninguna cometa se mete en la pista', () => { for (const c of COMETAS) { const g = (c.rumbo * Math.PI) / 180, e = (c.sube * Math.PI) / 180; assert.ok(c.f - Math.cos(g) * Math.cos(e) * c.cuerda > PISTA + 60); assert.ok(Math.sin(e) * c.cuerda < 36); } });
