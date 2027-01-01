// Las glorietas: cada carril llega derecho, rodea la isla por la derecha y sale por donde iba.
import { Path, type Avenue, type Point } from '../mundo/plano.ts';

/** Camino propio de un carril y a qué metro de ese camino corresponde cada metro de la avenida. */
export type Rodeo = { path: Path; en: (d: number) => number; /** Entre qué metros del camino se va dando la vuelta. */ vueltas: [number, number][] };
/** Lo que se aparta la primera fila de la isla, y cuánto se abre cada metro de carril. */
const ORILLA = 3.4, ABRE = 0.85;
/** Radio de la curva de entrada y de salida: el que pide un articulado. */
const GIRO = 12;

/** `way` es el sentido y `lane` lo que se aparta el carril del eje, a su derecha. `base` es el carril más pegado al separador. */
export function rodeo(a: Avenue, way: 1 | -1, lane: number, base: number): Rodeo | undefined {
  if (!a.glorietas?.length) return undefined;
  const eje = new Path(a.line), L = eje.length, puntos: Point[] = [], vueltas: [number, number][] = [];
  const derecho = (u: number): Point => { const d = way > 0 ? u : L - u, p = eje.sample(d - 3), q = eje.sample(d + 3), c = eje.sample(d), dx = (q.x - p.x) * way, dy = (q.y - p.y) * way, l = Math.hypot(dx, dy) || 1; return [c.x + (dy / l) * lane, c.y - (dx / l) * lane]; };
  const rotos = a.glorietas.map((g) => {
    const r = g.isla + ORILLA + (lane - base) * ABRE, d = eje.nearest(g.x, g.y).where, u = way > 0 ? d : L - d, s = Math.sqrt(Math.max(1, r * r - lane * lane));
    /** Curva que une la calzada derecha con el anillo, por fuera de él. `h` es 1 al entrar y -1 al salir. */
    const empalme = (v: number, h: 1 | -1) => {
      const p = derecho(v), q = derecho(v - h * 6), l = Math.hypot(p[0] - q[0], p[1] - q[1]) || 1, D: Point = [(p[0] - q[0]) / l, (p[1] - q[1]) / l], R: Point = [D[1] * h, -D[0] * h], ox = p[0] + R[0] * GIRO - g.x, oy = p[1] + R[1] * GIRO - g.y;
      const b = ox * D[0] + oy * D[1], k = ox * ox + oy * oy - (r + GIRO) ** 2, t = -b - Math.sqrt(Math.max(0, b * b - k)), cx = ox + D[0] * t, cy = oy + D[1] * t, e = r / (r + GIRO), A = Math.atan2(-R[1], -R[0]); let giro = Math.atan2(-cy, -cx) - A; while (giro > Math.PI) giro -= 2 * Math.PI; while (giro < -Math.PI) giro += 2 * Math.PI;
      return { donde: v + h * t, toca: Math.atan2(cy * e, cx * e), curva: Array.from({ length: 9 }, (_, i): Point => { const w = A + (giro * i) / 8; return [g.x + cx + Math.cos(w) * GIRO, g.y + cy + Math.sin(w) * GIRO]; }) };
    };
    const en = empalme(u - s, 1), sal = empalme(u + s, -1); let hasta = sal.toca; while (hasta < en.toca + 0.2) hasta += 2 * Math.PI; const n = Math.ceil((hasta - en.toca) / 0.07);
    return { entra: en.donde, sale: sal.donde, arco: [...en.curva, ...Array.from({ length: n - 1 }, (_, i): Point => { const w = en.toca + ((hasta - en.toca) * (i + 1)) / n; return [g.x + Math.cos(w) * r, g.y + Math.sin(w) * r]; }), ...sal.curva.reverse()] };
  }).sort((x, y) => x.entra - y.entra);
  /** Cada punto recuerda a qué metro de la avenida corresponde, para que los semáforos y las estaciones queden donde iban. */
  const suyo: number[] = []; let u = 0;
  for (const g of rotos) { for (; u < g.entra; u += 2) { puntos.push(derecho(u)); suyo.push(u); } g.arco.forEach((p, i) => { puntos.push(p); suyo.push(g.entra + ((g.sale - g.entra) * i) / (g.arco.length - 1)); }); u = g.sale + 2; }
  for (; u < L; u += 2) { puntos.push(derecho(u)); suyo.push(u); } puntos.push(derecho(L)); suyo.push(L);
  // Se reparte parejo y se lima: nadie gira en seco al entrar.
  const crudo = new Path(puntos), n = Math.ceil(crudo.length / 2), liso = Array.from({ length: n + 1 }, (_, i) => crudo.sample((crudo.length * i) / n)).map((p): Point => [p.x, p.y]);
  let fino = liso; for (let v = 0; v < 3; v++) fino = fino.map((p, i) => { const k = Math.min(3, i, n - i); let x = 0, y = 0; for (let j = -k; j <= k; j++) { x += fino[i + j][0]; y += fino[i + j][1]; } return k ? [x / (2 * k + 1), y / (2 * k + 1)] : p; });
  const path = new Path(fino);
  // El metro de la avenida sube parejo a lo largo de los puntos crudos; el camino limado apenas se acorta en las curvas.
  const aCrudo = (v: number) => { let lo = 0, hi = suyo.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (suyo[m] <= v) lo = m; else hi = m; } const k = (v - suyo[lo]) / (suyo[hi] - suyo[lo] || 1); return crudo.at[lo] + (crudo.at[hi] - crudo.at[lo]) * Math.max(0, Math.min(1, k)); };
  const alLiso = (c: number) => { const i = (c / crudo.length) * n, k = Math.min(n - 1, Math.floor(i)); return path.at[k] + (path.at[k + 1] - path.at[k]) * (i - k); };
  const en = (v: number) => alLiso(aCrudo(Math.max(0, Math.min(L, v))));
  for (const g of rotos) vueltas.push([en(g.entra) - 6, en(g.sale) + 4]);
  return { path, en, vueltas };
}
