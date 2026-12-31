// Jardín: caminos a la puerta y al garaje, muretes de vecino y lo que frena a quien camina por el antejardín.
import { cajaEn } from '../calle/bultos.ts';
import type { Camino, Cerca, Suelta } from '../mundo/antejardin.ts';
import { en } from '../mundo/barrio.ts';
import type { Taller } from './cuadra.ts';
import { color, Marco } from './kit.ts';
import { CEMENTO, type P3 } from './muros.ts';

const LADRILLO = color('#f3dccb'), PIEDRA = color('#eadcc0'), LAJA = color('#d9ccb6');
/** Huella de lo que cierra un antejardín: a lo largo, hacia el frente y alto. */
const HUELLAS: Record<string, [number, number, number, number, number]> = { lad_muro_bajo: [-1.5, 1.5, -0.72, 0.17, 1.1], lad_reja: [-1.5, 1.5, -0.06, 0.06, 2.2], lad_reja_portal: [-1.79, 1.79, -0.08, 0.08, 2.2], lad_caseta: [-1.36, 1.36, -2.57, 0.42, 2.66], ing_portillo: [-0.56, 0.56, -0.06, 0.06, 1.45], ing_verja: [-1.5, 1.5, -0.16, 0.16, 1.38], ing_seto: [-0.8, 0.8, -0.3, 0.3, 0.95] };
export function cerrarJardin(o: Taller, j: { piso: number; semilla: number; cerca: Cerca; caminos: Camino[]; cosas: Suelta[] }, hondo: number) {
  const { masa: m } = o;
  for (const c of j.caminos) { const k = new Marco(c.l.a, c.l.b, j.piso), f0 = hondo + 0.72, n = 4, P = (x: number, f: number): P3 => { const p = k.planta(x, f); return [p[0], o.suelo(...p) + 0.045, -p[1]]; }; for (let i = 0; i < n; i++) { const s = (f0 * i) / n, t = (f0 * (i + 1)) / n; m.cara([P(c.x - c.w / 2, t), P(c.x + c.w / 2, t), P(c.x + c.w / 2, s), P(c.x - c.w / 2, s)], c.mat, c.mat === 'laja' ? LAJA : CEMENTO, { ao: 0.92, suerte: j.semilla }); } }
  for (const t of j.cerca.muretes) { const k = new Marco(t.l.a, t.l.b, j.piso), w = t.x1 - t.x0, x = (t.x0 + t.x1) / 2, z = Math.min(...[t.x0, x, t.x1].map((v) => o.suelo(...en(t.l.a, t.l.b, v, 0)))) - j.piso; if (w < 0.3) continue; m.caja(k, [x, z + 0.42, -0.08], [w, 1.04, 0.16], 'ladrillo', LADRILLO, { ao: 0.9, canto: 0.05, suerte: 0.5 }).caja(k, [x, z + 0.97, -0.08], [w + 0.04, 0.07, 0.24], 'canteria', PIEDRA, { canto: 0.5 }); }
  // Cada verja, seto y portón frena con su propia forma, no con una fila de bolas.
  const cajas = (o.cajas ??= []); for (const t of j.cerca.muretes) { const k = new Marco(t.l.a, t.l.b), w = t.x1 - t.x0; if (w >= 0.3) cajas.push(cajaEn(k.planta((t.x0 + t.x1) / 2, 0), Math.atan2(k.uy, k.ux), [-w / 2, w / 2, -0.2, 0.04], o.suelo(...k.planta((t.x0 + t.x1) / 2, 0)) - 0.3, 1.3)); }
  for (const c of j.cosas) { const h = HUELLAS[c.pieza]; if (!h) continue; const k = new Marco(c.l.a, c.l.b), [ex, ey, ez] = c.escala ?? [1, 1, 1]; cajas.push(cajaEn(k.planta(c.x, c.f), Math.atan2(k.uy, k.ux) + (c.giro ?? 0), [h[0] * ex, h[1] * ex, h[2] * ez, h[3] * ez], j.piso + c.z, h[4] * ey)); }
}
