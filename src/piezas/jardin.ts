// Jardín: caminos a la puerta y al garaje, muretes de vecino y lo que frena a quien camina por el antejardín.
import type { Camino, Cerca } from '../mundo/antejardin.ts';
import { en } from '../mundo/barrio.ts';
import type { Taller } from './cuadra.ts';
import { color, Marco } from './kit.ts';
import { CEMENTO, type P3 } from './muros.ts';

const LADRILLO = color('#f3dccb'), PIEDRA = color('#eadcc0'), LAJA = color('#d9ccb6');
export function cerrarJardin(o: Taller, j: { piso: number; semilla: number; cerca: Cerca; caminos: Camino[] }, hondo: number) {
  const { masa: m } = o;
  for (const c of j.caminos) { const k = new Marco(c.l.a, c.l.b, j.piso), f0 = hondo + 0.72, n = 4, P = (x: number, f: number): P3 => { const p = k.planta(x, f); return [p[0], o.suelo(...p) + 0.045, -p[1]]; }; for (let i = 0; i < n; i++) { const s = (f0 * i) / n, t = (f0 * (i + 1)) / n; m.cara([P(c.x - c.w / 2, t), P(c.x + c.w / 2, t), P(c.x + c.w / 2, s), P(c.x - c.w / 2, s)], c.mat, c.mat === 'laja' ? LAJA : CEMENTO, { ao: 0.92, suerte: j.semilla }); } }
  for (const t of j.cerca.muretes) { const k = new Marco(t.l.a, t.l.b, j.piso), w = t.x1 - t.x0, x = (t.x0 + t.x1) / 2, z = Math.min(...[t.x0, x, t.x1].map((v) => o.suelo(...en(t.l.a, t.l.b, v, 0)))) - j.piso; if (w < 0.3) continue; m.caja(k, [x, z + 0.42, -0.08], [w, 1.04, 0.16], 'ladrillo', LADRILLO, { ao: 0.9, canto: 0.05, suerte: 0.5 }).caja(k, [x, z + 0.97, -0.08], [w + 0.04, 0.07, 0.24], 'canteria', PIEDRA, { canto: 0.5 }); }
  for (const t of [...j.cerca.tramos, ...j.cerca.muretes]) { const n = Math.max(1, Math.round((t.x1 - t.x0) / 0.8)); for (let i = 0; i < n; i++) o.fijos.push([...en(t.l.a, t.l.b, t.x0 + ((i + 0.5) * (t.x1 - t.x0)) / n, 0), 0.3]); }
}
