// Cables de la ciudad: por dónde cuelgan, a qué altura van y dónde quedan sus estaciones. Lo leen el plano, el paisaje, las cabinas y quien se monta.
import { inside, Path, type Plan, type Point, type Ring } from './plano.ts';

/** Altura del cable sobre el andén de una estación, alto del rodillo en la pilona, medio vano entre los dos cables y huella de la estación. */
export const COLGADO = 4.45, PILONA = 19.5, VANO = 2.44, HUELLA: Point = [36, 29];
/** Rumbo de cada estación de una línea: en las puntas la boca mira a la línea y en las de paso sigue el promedio de los dos tramos. */
export function rumbos(line: Ring): { pos: Point; dir: Point; punta: boolean }[] {
  const u = (a: Point, b: Point): Point => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; };
  return line.map((pos, i) => { const n = line.length - 1; if (!i) return { pos, dir: u(pos, line[1]), punta: true }; if (i === n) return { pos, dir: u(pos, line[n - 1]), punta: true }; const a = u(line[i - 1], pos), b = u(pos, line[i + 1]); return { pos, dir: u([0, 0], [a[0] + b[0], a[1] + b[1]]), punta: false }; });
}
/** Terreno que hay que emparejar y apartar para cada estación. */
export const predios = (line: Ring) => rumbos(line).map(({ pos, dir }) => ({ pos, giro: (Math.atan2(dir[0], dir[1]) * 180) / Math.PI }));

export type Aereo = { path: Path; /** Altura del cable a `d` metros del comienzo. */ altura: (d: number) => number; pilonas: number[]; estaciones: { d: number; pos: Point; dir: Point; punta: boolean; piso: number; nombre: string }[]; vano: number };
const hechos = new WeakMap<Plan, Aereo>();
export function transmicable(plan: Plan): Aereo {
  const ya = hechos.get(plan); if (ya) return ya; const l = plan.lines.find((o) => o.modo === 'cable')!, line = l.trazado!, path = new Path(line), t = plan.terrain;
  const estaciones = rumbos(line).map((s, i) => { let piso = -Infinity; for (const a of [-1, -0.5, 0, 0.5, 1]) for (const b of [-1, 0, 1]) piso = Math.max(piso, t.crudo(s.pos[0] - s.dir[1] * a * 17 + s.dir[0] * b * 14, s.pos[1] + s.dir[0] * a * 17 + s.dir[1] * b * 14)); return { ...s, d: path.at[i], piso: piso + 0.14, nombre: l.paradas[i].nombre }; });
  const nudos: { d: number; z: number }[] = [], pilonas: number[] = [], suelo = (d: number) => { const p = path.sample(d); return t.crudo(p.x, p.y); };
  // La pilona se corre por la línea hasta un sitio sin casa: calle, patio o potrero.
  const cerca = plan.buildings.filter((b) => path.nearest(...b.ring[0]).distance < 30).map((b) => b.ring), choca = (d: number) => { const p = path.sample(d); let m = 0; for (const r of cerca) { if (inside([p.x, p.y], r)) return 9; for (let i = 0; i < r.length; i++) { const a = r[i], b = r[(i + 1) % r.length], dx = b[0] - a[0], dy = b[1] - a[1], u = Math.max(0, Math.min(1, ((p.x - a[0]) * dx + (p.y - a[1]) * dy) / (dx * dx + dy * dy || 1))); m = Math.max(m, 1.5 - Math.hypot(p.x - a[0] - dx * u, p.y - a[1] - dy * u)); } } return m; };
  const libre = (d: number, tope: number) => { let mejor = d, costo = choca(d); for (let c = 1; c <= tope && costo > 0; c++) for (const q of [d + c, d - c]) { const e = choca(q); if (e < costo) { costo = e; mejor = q; } } return mejor; };
  estaciones.forEach((s, i) => {
    if (i) nudos.push({ d: s.d - 14.5, z: s.piso + COLGADO }); else nudos.push({ d: -1, z: s.piso + COLGADO }); if (i === estaciones.length - 1) { nudos.push({ d: s.d + 1, z: s.piso + COLGADO }); return; } nudos.push({ d: s.d + 14.5, z: s.piso + COLGADO });
    const de = s.d + 44, a = estaciones[i + 1].d - 44, n = Math.max(1, Math.round((a - de) / 96)); for (let k = 0; k <= n; k++) { const d = libre(de + ((a - de) * k) / n, k && k < n ? 26 : 9); pilonas.push(d); nudos.push({ d, z: suelo(d) + PILONA }); }
  });
  const altura = (d: number) => { let k = 1; while (k < nudos.length - 1 && nudos[k].d < d) k++; const a = nudos[k - 1], b = nudos[k], u = Math.max(0, Math.min(1, (d - a.d) / (b.d - a.d || 1))); return a.z + (b.z - a.z) * u - Math.max(0, b.d - a.d - 30) * 0.02 * 4 * u * (1 - u); };
  const listo = { path, altura, pilonas, estaciones, vano: VANO }; hechos.set(plan, listo); return listo;
}
