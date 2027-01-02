// El Campín se recorre entero: de la calle a la cancha, por las escaleras a la galería, a las dos gradas y otra vez abajo. Y el partido no se sale de la cancha.
import assert from 'node:assert/strict';
import test from 'node:test';
import { buildCity } from '../herramientas/plano/generar.ts';
import { sample } from '../herramientas/plano/terreno.ts';
import { Juego } from '../src/calle/juego.ts';
import { ALTA, alPasillo, ancho, aro, BAJA, CAMPIN as H, CANCHA, CARRITOS, COSTADOS, donde, en, esBoca, esEscalera, esGradita, esVomitorio, ESCALERA as E, filaT, filaZ, GALERIA, GAJOS, gajo, GRADITA, LOTE, MURO, PALMAS, PASILLO, PASO, PUESTOS, TAQUILLAS, TODOS, TORRES, TUNEL, VALLAS, VOMITORIO, type Gajo } from '../src/mundo/campin.ts';
import type { Point } from '../src/mundo/plano.ts';
import { andador } from './andar.ts';

const city = await buildCity(), crudo = (x: number, y: number) => sample(city.terrain, [x, y]), a = andador(H, city.places, crudo), b = andador(H, city.places, crudo, undefined, 0.45), cerca = (v: number, w: number) => assert.ok(Math.abs(v - w) < 0.03, `quedó en ${v.toFixed(2)} y debía llegar a ${w}`);
const lado = (q: Gajo) => (q.g % 2 === 0 ? -1 : 1), pasillo = (q: Gajo, t: number): Point => en(q, lado(q) * (ancho(q, t) / 2 - PASO / 2), t), BOCAS = TODOS.filter(esBoca), SUBEN = TODOS.filter(esEscalera), VOM = TODOS.filter(esVomitorio);

test('cada punto sabe en qué gajo cae', () => { for (let i = 0; i < 6000; i++) { const q = gajo(i % GAJOS), t = -4 + ((i * 7.13) % 36), v = (((i * 0.617) % 1) - 0.5) * (ancho(q, t) - 0.04), d = donde(...en(q, v, t)); assert.ok(d.q.g === q.g && Math.abs(d.t - t) < 1e-6 && Math.abs(d.v - v) < 1e-6, `gajo ${q.g}`); } assert.equal(BOCAS.length, COSTADOS.length); });
test('de la calle a la cancha se entra por las cuatro bocas', () => { for (const q of BOCAS) for (const v of [-1.2, 0, 1.2]) cerca(a.ida([en(q, v, 34), en(q, v, 25), en(q, v, 9), en(q, v, -3)]), 0); });
test('de la cancha se sube a las gradas de abajo por la escalinata', () => { for (const q of TODOS.filter(esGradita)) for (const v of [-0.4, 0, 0.4]) cerca(a.ida([en(q, v, -3), en(q, v, GRADITA.t), en(q, v, 0.75)], 0), BAJA.z0); });
test('por cada pasillo se sube la grada de abajo hasta el corredor', () => { for (const q of TODOS) { const i = esBoca(q) ? 6 : 0; cerca(a.ida([pasillo(q, filaT(BAJA, i) + 0.2), pasillo(q, 17.5)], filaZ(BAJA, i)), PASILLO.z); } });
test('entre las sillas se camina fila por fila', () => { for (const q of TODOS) for (const i of [1, 9, 18]) { if (esBoca(q) && i < TUNEL.filas) continue; const t = filaT(BAJA, i) + 0.22, w = ancho(q, t) / 2 - 0.3; a.ida([en(q, -w, t), en(q, w, t)], filaZ(BAJA, i)); } });
test('cada escalera sube de la plaza a la galería', () => { assert.ok(SUBEN.length >= 8); for (const q of SUBEN) { const m = E.medio, ta = (E.a[0] + E.a[1]) / 2, tb = (E.b[0] + E.b[1]) / 2; cerca(a.ida([en(q, m + 1.4, ta + 1.4), en(q, m + 0.5, ta), en(q, -m - 0.6, ta), en(q, -m - 0.6, tb), en(q, m + 0.6, tb), en(q, m + 0.6, GALERIA.t1 - 0.8)], 0), GALERIA.z); } });
test('por la galería se le da la vuelta al estadio y los vomitorios salen al corredor', () => { a.vuelta(aro(25.4, 1), GALERIA.z); a.vuelta(aro(17.6, 1), PASILLO.z); for (const q of VOM) for (const v of [-0.6, 0.6]) cerca(a.ida([en(q, v, 25), en(q, v, 17.6)], GALERIA.z), PASILLO.z); });
test('del corredor se sube a la grada alta', () => { for (const q of TODOS) cerca(a.ida([pasillo(q, 17.6), pasillo(q, filaT(ALTA, ALTA.n - 1) + 0.25)], PASILLO.z), filaZ(ALTA, ALTA.n - 1)); });
test('nadie se cae de las barandas ni atraviesa los muros', () => {
  for (const q of TODOS) for (const v of [-2.4, 2.4]) { a.frena(en(q, v, 0.75), en(q, v, -0.6), BAJA.z0); if (alPasillo(q, v, ancho(q, PASILLO.t1)) > PASO + 0.3) a.frena(en(q, v, 17.8), en(q, v, 19.4), PASILLO.z); b.frena(en(q, v, 29.9), en(q, v, 31.4), filaZ(ALTA, 13)); a.frena(en(q, v, 18), en(q, v, MURO - 0.4), 0); if (!esEscalera(q)) a.frena(en(q, v, 27), en(q, v, 28.6), GALERIA.z); a.frena(en(q, v, 24.4), en(q, v, VOMITORIO.t - 0.5), GALERIA.z); }
  for (const q of BOCAS) for (const s of [-1, 1]) a.frena(en(q, 0, 10), en(q, s * 2.3, 10), 0); for (const q of TODOS) if (!esBoca(q) && !esEscalera(q)) a.frena(en(q, 0.5, 29), en(q, 0.5, 26.6), 0);
});
test('puestos, taquillas, torres, vallas y arcos frenan, y las palmas no estorban', () => { for (const [, x, f] of PUESTOS) a.frena([x, f + 2.4], [x, f], 0); for (const [x, f] of [...CARRITOS, ...TAQUILLAS]) a.frena([x + 4, f], [x, f]); for (const { p } of TORRES) a.frena([p[0] + 3, p[1]], p); for (const [x, f] of VALLAS) a.frena(Math.abs(x) > 45 ? [x - Math.sign(x) * 1.5, f] : [x, f + 1.5], [x, f], 0); for (const s of [-1, 1]) a.frena([s * CANCHA.x - s, 3.66], [s * CANCHA.x, 3.66], 0); for (const [x, f] of PALMAS) assert.ok(Math.abs(x) < LOTE.x && Math.abs(f) < LOTE.f && donde(x, f).t > 33); });
test('quien pasea no tropieza', () => { a.vuelta(H.rondas[0]); a.vuelta(H.rondas[1], 0); });
test('el partido se juega dentro de la cancha y los goles cuentan', () => {
  let goles = 0; for (let k = 0; k < 6; k++) { let s = 91 + k * 7919; const j = new Juego(() => (s = (s * 16807) % 2147483647) / 2147483647), tuvo = [0, 0]; for (let i = 0; i < 30 * 420; i++) { j.avanzar(1 / 30); for (const q of j.quienes) assert.ok(Math.abs(q.x) < CANCHA.x + 3 && Math.abs(q.f) < CANCHA.f + 2 && Math.hypot(q.vx, q.vf) < 7.5); assert.ok(j.bola.z >= 0 && j.bola.z < 14 && Math.abs(j.bola.x) < CANCHA.x + 3); if (j.tiene >= 0) tuvo[j.quienes[j.tiene].eq]++; } assert.ok(Math.min(...tuvo) > 800, `posesión ${tuvo}`); goles += j.goles[0] + j.goles[1]; } assert.ok(goles > 0 && goles < 40, `${goles} goles`);
});
