// Lo que hay dentro de parques y humedales: senderos y espejos de agua. Son solo cuentas; lo usan el dibujo, el piso y la siembra.
import { lotesCalados } from './hitos.ts';
import { area, centroid, inside, pisaVia, type Plan, type Point, type Ring } from './plano.ts';

/** Espejos de agua de un humedal: uno grande y dos que se le desprenden, a la medida de cada uno. */
export function espejos(anillo: Ring): Ring[] {
  const c = centroid(anillo), talla = Math.sqrt(Math.abs(area(anillo))) / 330;
  return [[0.46, -0.2, 0.05], [0.34, 0.42, -0.12], [0.22, 0.05, 0.6]].map(([k, dx, dy]) => anillo.map((p): Point => [c[0] + (p[0] - c[0]) * k + dx * 170 * talla, c[1] + (p[1] - c[1]) * k + dy * 70 * talla]));
}
export type Sendero = { linea: Point[]; medio: number };
const hechos = new WeakMap<Plan, Sendero[]>();
/** Senderos que cruzan los parques grandes. Con lago, un camino le da la vuelta y los demás llegan hasta él; nunca dos casi pegados. */
export function senderos(plan: Plan): Sendero[] {
  const ya = hechos.get(plan); if (ya) return ya; const salida: Sendero[] = [], lotes = lotesCalados(plan); hechos.set(plan, salida);
  for (const g of plan.greens) if (g.tipo === 'parque') {
    const c = centroid(g.ring), aguas = plan.greens.filter((l) => l.tipo === 'lago' && inside(centroid(l.ring), g.ring)), orilla = (l: Ring, m: number): Ring => { const o = centroid(l); return l.map(([x, y]): Point => { const d = Math.hypot(x - o[0], y - o[1]) || 1; return [x + ((x - o[0]) / d) * m, y + ((y - o[1]) / d) * m]; }); };
    for (const l of aguas) { const v = orilla(l.ring, 7); salida.push({ linea: [...v, v[0]], medio: 1.5 }); }
    const seco = aguas.map((l) => orilla(l.ring, 6.5)), rumbos: number[] = [];
    for (const p of g.ring) {
      const rumbo = Math.atan2(p[1] - c[1], p[0] - c[0]); if (rumbos.some((r) => Math.abs(Math.atan2(Math.sin(r - rumbo), Math.cos(r - rumbo))) < 0.35)) continue; rumbos.push(rumbo);
      // El sendero se corta donde pasa una calzada y en la orilla.
      const n = Math.max(1, Math.ceil(Math.hypot(p[0] - c[0], p[1] - c[1]) / 3)), en = (i: number): Point => [p[0] + ((c[0] - p[0]) * i) / n, p[1] + ((c[1] - p[1]) * i) / n]; let de = -1;
      for (let i = 0; i <= n; i++) { const pisa = seco.some((l) => inside(en(i), l)) || lotes.some((l) => inside(en(i), l)) || plan.avenues.some((a) => !['sendero', 'peatonal'].includes(a.tipo) && pisaVia(a, ...en(i))); if (!pisa && de < 0) de = i; if (de >= 0 && (pisa || i === n)) { const a = pisa ? i - 1 : i; if (a > de) salida.push({ linea: [en(de), en(a)], medio: 1.4 }); de = -1; } }
    }
  }
  return salida;
}

/** Metros hasta el borde del sendero más cercano: negativo encima de él, infinito si no hay ninguno a la vista. */
export function alSendero(plan: Plan) {
  const L = 16, celdas = new Map<number, [Point, Point, number][]>(), llave = (i: number, j: number) => i * 8192 + j;
  // Entre los rieles del tren tampoco crece pasto alto.
  const vias = [...senderos(plan), ...plan.lines.filter((l) => l.modo === 'tren').map((l) => ({ linea: l.trazado!, medio: 1.35 }))];
  for (const v of vias) for (let k = 1; k < v.linea.length; k++) { const a = v.linea[k - 1], b = v.linea[k], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 8)), puestas = new Set<number>(); for (let q = 0; q <= n; q++) for (const dx of [-5, 5]) for (const dy of [-5, 5]) { const c = llave(Math.floor((a[0] + ((b[0] - a[0]) * q) / n + dx) / L), Math.floor((a[1] + ((b[1] - a[1]) * q) / n + dy) / L)); if (!puestas.has(c)) { puestas.add(c); (celdas.get(c) ?? celdas.set(c, []).get(c)!).push([a, b, v.medio]); } } }
  return (x: number, y: number) => { let m = Infinity; for (const [a, b, medio] of celdas.get(llave(Math.floor(x / L), Math.floor(y / L))) ?? []) { const dx = b[0] - a[0], dy = b[1] - a[1], k = Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy || 1))); m = Math.min(m, Math.hypot(x - a[0] - dx * k, y - a[1] - dy * k) - medio); } return m; };
}
