import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { CICLO, vuelo } from '../src/calle/vuelos.ts';
import { ABIERTA, ALTO, altos, AVION, BANDA, BANDAS, CABINA, CARROS, CORRE, desde, DORADO as H, ESCALERAS, FILAS, FILTRO, FILTROS, MUELLES, NARIZ, PILARES, piso, PUENTE, PUERTAS, TORRE, type Puerta } from '../src/mundo/dorado.ts';
import { inside } from '../src/mundo/plano.ts';
import { andador } from './andar.ts';

const lista = JSON.parse(readFileSync(new URL('../datos/lugares.json', import.meta.url), 'utf8')), places = lista.lugares ?? lista, a = andador(H, places, () => 0, 0.24, 0.262), cerca = (v: number, w: number) => assert.ok(Math.abs(v - w) < 0.02, `${v} no es ${w}`);
test('se entra por las cinco puertas desde la bahía de taxis', () => { for (const x of [-48, -24, 0, 24, 48]) a.ida([[x, 65], [x, 52.4], [x, 48], [x, 38]]); });
test('del salón se sube a las salas por las dos escaleras', () => { for (const e of ESCALERAS) cerca(a.ida([[e, 28], [e, 12], [e, 2], [0, 1]]), ALTO); });
test('por el filtro se pasa, y por el tabique no', () => { for (const c of FILTROS) cerca(a.ida([[c, 2], [c, -5], [c, FILTRO], [c, -14]], ALTO), ALTO); a.frena([-30, 2], [-30, -12]); });
const en = (p: Puerta, ...r: [number, number][]) => r.map(([u, v]) => desde(p, u, v));
test('del filtro se llega a las dos puntas de los muelles y al extremo que da a la ciudad', () => { for (const [x, f] of [[94, -194], [110, 136], [-94, -174], [-94, 14]]) cerca(a.ida([[0, -18], [0, -26], [Math.sign(x) * 78, -26], [x, -26], [x + (x > 0 ? 3 : -3) * (Math.abs(x) < 100 ? 1 : -1), f > 0 ? 0 : -46], [x + (x > 0 ? 3 : -3) * (Math.abs(x) < 100 ? 1 : -1), f]], ALTO), ALTO); });
test('por cada puente se llega hasta la puerta del avión', () => { for (const p of PUERTAS) cerca(a.ida(en(p, [PUENTE, 13], [PUENTE, 1], [PUENTE, -6], [PUENTE, -13.9], [PUENTE - 4.6, -13.9]), ALTO), CABINA); });
test('al de la puerta uno se sube hasta la última fila', () => { const e = NARIZ - 6.45; cerca(a.ida(en(ABIERTA, [PUENTE, -2], [PUENTE, e], [AVION + 1, e], [AVION, e], [AVION, NARIZ + FILAS[19] - 0.1]), ALTO), CABINA); });
test('a los otros aviones no se entra, y por debajo de todos se camina', () => { for (const p of PUERTAS) { assert.equal(altos(...desde(p, AVION, NARIZ - 12)).length, p.abierto ? 1 : 0); assert.ok(!H.topes().some((t) => inside(desde(p, AVION, NARIZ - 9), t.ring) && (t.base ?? 0) < 1.9)); } });
test('ningún avión se monta en otro ni en el edificio', () => {
  const c = PUERTAS.filter((p) => p.hay).map((p) => { const q = [[-17.4, -24.6], [17.4, -24.6], [-2, 0], [2, 0], [-6.2, -37.4], [6.2, -37.4]].map(([u, v]) => desde(p, AVION + u, NARIZ + v)); return { n: p.n, x0: Math.min(...q.map((k) => k[0])), x1: Math.max(...q.map((k) => k[0])), f0: Math.min(...q.map((k) => k[1])), f1: Math.max(...q.map((k) => k[1])) }; }), montan: string[] = [];
  for (const p of c) { for (const q of c) if (p.n < q.n && p.x0 < q.x1 && q.x0 < p.x1 && p.f0 < q.f1 && q.f0 < p.f1) montan.push(`${p.n} con ${q.n}`); for (const m of MUELLES) if (p.x0 < m.x1 && m.x0 < p.x1 && p.f0 < m.f1 && m.f0 < p.f1) montan.push(`${p.n} con un muelle`); } assert.deepEqual(montan, []);
});
test('se recogen las maletas y se sale al salón', () => { for (const s of [-18, 18]) a.ida([[s, 9], [s, 1], [s, -3], [s, -14], [s, -26]]); for (const x of BANDAS) a.vuelta([[x - 9, BANDA - 4], [x + 9, BANDA - 4], [x + 9, BANDA + 4], [x - 9, BANDA + 4]]); });
test('por los costados se llega a pie hasta la plataforma', () => { a.ida([[-100, 49], [-123, 49], [-123, 14], [-123, 2]]); a.ida([[131, 157.6], [131, 148], [190, 120], [190, 14], [190, 2]]); });
test('los muros frenan', () => { a.frena([-36, 50], [-36, 40]); a.frena([70, 30], [90, 30]); a.frena([80, 100], [90, 100]); a.frena([0, -50], [0, -36]); assert.ok(a.camina([[0, 2], [0, 8]], ALTO), 'la baranda del balcón no frena'); assert.equal(piso(230, 40), undefined); });
test('quien pasea no tropieza', () => { for (const r of H.rondas) a.vuelta(r, 0); });
test('los carros quedan en la bahía o en el parqueadero', () => { for (const c of CARROS) { assert.ok(piso(c.x, c.f)! < 0, `${c.modelo} en ${c.x}, ${c.f}`); for (const d of CARROS) if (c !== d) assert.ok(Math.hypot(c.x - d.x, c.f - d.f) > 2.4); } });
test('sala, puente y avión empatan sin huecos', () => { for (const p of PUERTAS) for (let v = 1; v > -14; v -= 0.1) assert.ok(altos(...desde(p, PUENTE, v)).length, `hueco en la puerta ${p.n}`); });
test('ningún pilar queda en medio de una silla o un local', () => { const fijos = H.topes().filter((t) => (t.base ?? 0) > 3 && t.top < 8); for (const q of PILARES) assert.ok(!fijos.some((t) => inside(q, t.ring)), `pilar en ${q}`); });
test('los aviones vuelan y ruedan sin saltos, y no se meten bajo tierra', () => {
  for (const l of [1, -1] as const) { let q = vuelo(0, l)!; for (let t = 0.1; t < CICLO - 12.2; t += 0.1) { const v = vuelo(t, l)!, d = Math.hypot(v.x - q.x, v.f - q.f); assert.ok(d < 11, `salta ${d} en ${t}`); assert.ok(v.h >= 0 && Math.abs(v.h - q.h) < 2.2, `altura en ${t}: ${v.h}`); const g = Math.abs(Math.atan2(Math.sin(v.rumbo - q.rumbo), Math.cos(v.rumbo - q.rumbo))); assert.ok(g < 0.12, `gira ${g} en ${t}`); assert.ok(v.h > 0 || Math.abs(Math.abs(v.x) - 274) < 57, `fuera de pista en ${v.x}`); q = v; } }
});
test('la torre tiene su lote', () => { assert.ok(places.some((p: { id: string }) => p.id === TORRE.id)); });
test('quien rueda por la calle del sur no roza las colas de los parqueados', () => { const ala = -221 - CORRE + 17.4; for (const p of PUERTAS.filter((q) => q.hay)) assert.ok(desde(p, AVION, NARIZ - 37.6)[0] > ala, `puerta ${p.n}`); });
