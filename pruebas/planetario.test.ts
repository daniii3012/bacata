import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { estrellas, direccion } from '../src/arte/cielo-real.ts';
import { BUTACAS, C, CASCO, DESCANSO, LOTE, PANTALLA, PIEZAS, PLANETARIO as H, polar, PRADOS, R, radio, SALA, TERRAZA } from '../src/mundo/planetario.ts';
import { inside } from '../src/mundo/plano.ts';
import { andador } from './andar.ts';

const lista = JSON.parse(readFileSync(new URL('../datos/lugares.json', import.meta.url), 'utf8')), places = lista.lugares ?? lista, a = andador(H, places, () => 0, 0.16, 0.262), cerca = (v: number, w: number, t = 0.02) => assert.ok(Math.abs(v - w) < t, `${v} no es ${w}`);
const arco = (r: number, p: number, q: number) => { const n = Math.ceil(Math.abs(q - p) / 5); return Array.from({ length: n + 1 }, (_, i) => polar(r, p + ((q - p) * i) / n)); };
test('por la escalinata y las tres puertas se entra al vestíbulo', () => { for (const x of [-3.6, 0, 3.6]) cerca(a.ida([[x, 30], [x, 22], [x, 15], [x, 11.8]]), SALA); });
test('al teatro se entra por el frente y por el museo, y se le da la vuelta al proyector', () => { cerca(a.ida([[0, 12], polar(11.4, 0), polar(3.2, 0), ...arco(3.2, 0, 180), polar(11.4, 180), polar(15, 180)]), SALA); a.frena(polar(15, 45), polar(11.5, 45)); });
test('el museo se recorre hasta la biblioteca', () => { cerca(a.ida([[3, 12], ...arco(17.6, 22, 238)]), SALA); });
test('a la terraza se sube por las gradas y se rodea la cúpula', () => { cerca(a.ida([[-27.6, C[1]], [DESCANSO + 1, C[1]], [-15, C[1] + 5], ...arco(15.2, -60, 245), [-15, C[1] - 2]]), TERRAZA); });
test('muros, pretil y antepechos frenan', () => { a.frena(polar(24, 120), polar(28, 120)); a.frena(polar(24, 120), polar(28, 120), TERRAZA); a.frena(polar(14, 120), polar(11, 120), TERRAZA); a.frena([-22, C[1]], [-22, C[1] + 5]); a.frena(polar(15, 246), [-14.5, C[1]]); a.frena(polar(15, -66), [-14.5, C[1]]); a.frena([0, 17], [0, 12.2].map((v, i) => (i ? v : 1.8)) as [number, number]); });
test('quien pasea no tropieza', () => { for (const r of H.rondas) a.vuelta(r); });
test('la pantalla cabe dentro del casco y mide veintitrés metros', () => { for (let e = 0; e <= 90; e += 5) { const t = (e * Math.PI) / 180, p = [PANTALLA.r * Math.cos(t), PANTALLA.z + PANTALLA.r * Math.sin(t)]; assert.ok(Math.hypot(p[0], p[1] - CASCO.z) < CASCO.r - 0.15, `se asoma a ${e}`); } cerca(2 * PANTALLA.r, 23, 0.2); });
test('hay butacas para más de trescientas personas y ninguna tapa un pasillo', () => { assert.ok(BUTACAS.length > 300, `${BUTACAS.length}`); for (const [x, f] of BUTACAS) assert.ok(radio(x, f) < R.teatro - 1 && Math.abs(x) > 0.8 || Math.abs(f - C[1]) < 11); });
test('nada se sale del lote ni el pasto se mete al edificio', () => { for (const [, r, g, m] of PIEZAS) assert.ok(r + m < R.dentro); for (const p of PRADOS) for (const [x, f] of p) assert.ok(Math.abs(x) <= LOTE.x && Math.abs(f) <= LOTE.f); for (let g = 0; g < 360; g += 5) assert.ok(!PRADOS.some((p) => inside(polar(R.fuera + 0.4, g), p)), `pasto en ${g}`); });
test('el cielo de la cúpula es el de Bogotá', () => {
  const e = estrellas(), de = (n: string) => e.find((s) => s.nombre === n)!; assert.ok(e.length > 60);
  // Una estrella en el cenit cuando su ascensión coincide con la hora sidérea y su declinación con la latitud.
  cerca(direccion(de('Betelgeuse').ar, de('Betelgeuse').de, de('Betelgeuse').ar)[2], Math.cos(((7.41 - 4.6) * Math.PI) / 180), 0.001);
  // Sale por el oriente y se pone por el occidente.
  assert.ok(direccion(88.8, 7.4, 88.8 - 80)[0] > 0.9); assert.ok(direccion(88.8, 7.4, 88.8 + 80)[0] < -0.9); assert.ok(direccion(186.6, -63.1, 186.6)[1] < 0);
});
