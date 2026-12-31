// Operaciones de polígonos en metros. Clipper trabaja con enteros: aquí 1 unidad = 1 cm.
import ClipperLib from 'clipper-lib';

export type Point = [number, number];
export type Ring = Point[];
export type Shape = { outer: Ring; holes: Ring[] };

const SCALE = 100;
const { Clipper, ClipperOffset, ClipType, PolyType, PolyFillType, JoinType, EndType, PolyTree } = ClipperLib;
const fill = PolyFillType.pftNonZero;

const up = (ring: Ring) => ring.map(([x, y]) => ({ X: Math.round(x * SCALE), Y: Math.round(y * SCALE) }));
const down = (path: { X: number; Y: number }[]): Ring => path.map((p) => [p.X / SCALE, p.Y / SCALE]);

export const area = (ring: Ring) => {
  let sum = 0;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) sum += ring[j][0] * ring[i][1] - ring[i][0] * ring[j][1];
  return sum / 2;
};
const oriented = (ring: Ring) => (area(ring) < 0 ? ring.slice().reverse() : ring);

function boolean(type: number, subject: Ring[], clip: Ring[]): Ring[] {
  const clipper = new Clipper();
  clipper.AddPaths(subject.map(up), PolyType.ptSubject, true);
  if (clip.length) clipper.AddPaths(clip.map(up), PolyType.ptClip, true);
  const solution: { X: number; Y: number }[][] = [];
  clipper.Execute(type, solution, fill, fill);
  return solution.map(down);
}
export const union = (rings: Ring[]) => boolean(ClipType.ctUnion, rings.map(oriented), []);
export const difference = (a: Ring[], b: Ring[]) => boolean(ClipType.ctDifference, a, b);
export const intersection = (a: Ring[], b: Ring[]) => boolean(ClipType.ctIntersection, a, b);

/** Agrupa anillos sueltos en figuras con huecos. */
export function shapes(rings: Ring[]): Shape[] {
  const clipper = new Clipper();
  clipper.AddPaths(rings.map(up), PolyType.ptSubject, true);
  const tree = new PolyTree();
  clipper.Execute(ClipType.ctUnion, tree, fill, fill);
  const found: Shape[] = [];
  const visit = (node: any) => {
    for (const child of node.Childs()) {
      found.push({ outer: down(child.Contour()), holes: child.Childs().map((hole: any) => down(hole.Contour())) });
      child.Childs().forEach(visit);
    }
  };
  visit(tree);
  return found;
}

export function offset(rings: Ring[], distance: number, round = false): Ring[] {
  const tool = new ClipperOffset(2, 20);
  tool.AddPaths(rings.map(up), round ? JoinType.jtRound : JoinType.jtMiter, EndType.etClosedPolygon);
  const solution: { X: number; Y: number }[][] = [];
  tool.Execute(solution, distance * SCALE);
  return solution.map(down);
}
export function ribbon(line: Ring, width: number, round = false): Ring[] {
  const tool = new ClipperOffset(2, 20);
  tool.AddPath(up(line), JoinType.jtRound, round ? EndType.etOpenRound : EndType.etOpenButt);
  const solution: { X: number; Y: number }[][] = [];
  tool.Execute(solution, (width / 2) * SCALE);
  return solution.map(down);
}

/** Franjas de vía cerca de un punto: evita operar con el asfalto de toda la ciudad. */
export function ribbonsNear(lines: { line: Ring; width: number }[], [x, y]: Point, radius: number): Ring[] {
  const pieces = lines.flatMap(({ line, width }) => {
    const reach = radius + width;
    const near = line.slice(1).flatMap((b, i) => {
      const a = line[i];
      return Math.min(a[0], b[0]) < x + reach && Math.max(a[0], b[0]) > x - reach && Math.min(a[1], b[1]) < y + reach && Math.max(a[1], b[1]) > y - reach ? [[a, b] as Ring] : [];
    });
    return near.flatMap((segment) => ribbon(segment, width, true));
  });
  return pieces.length ? union(pieces) : [];
}

export function rectangle([cx, cy]: Point, [w, d]: Point, degrees: number): Ring {
  const a = (degrees * Math.PI) / 180;
  const c = Math.cos(a);
  const s = Math.sin(a);
  return ([[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]] as Point[]).map(([x, y]) => [cx + x * c + y * s, cy - x * s + y * c]);
}

export const centroid = (ring: Ring): Point => {
  let x = 0, y = 0, total = 0;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const cross = ring[j][0] * ring[i][1] - ring[i][0] * ring[j][1];
    x += (ring[j][0] + ring[i][0]) * cross;
    y += (ring[j][1] + ring[i][1]) * cross;
    total += cross;
  }
  return Math.abs(total) < 1e-9 ? ring[0] : [x / (3 * total), y / (3 * total)];
};

export function inside([x, y]: Point, ring: Ring) {
  let hit = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i];
    const [xj, yj] = ring[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) hit = !hit;
  }
  return hit;
}

export function distanceToLine([x, y]: Point, line: Ring) {
  let best = Infinity;
  for (let i = 1; i < line.length; i++) {
    const [ax, ay] = line[i - 1];
    const [bx, by] = line[i];
    const dx = bx - ax, dy = by - ay;
    const t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1)));
    best = Math.min(best, Math.hypot(x - ax - t * dx, y - ay - t * dy));
  }
  return best;
}

/** Curva Catmull-Rom centrípeta: pasa por todos los puntos sin rizos. */
export function smooth(points: Ring, step = 14): Ring {
  if (points.length < 3) return points;
  const get = (i: number): Point => {
    if (i < 0) return [2 * points[0][0] - points[1][0], 2 * points[0][1] - points[1][1]];
    const n = points.length;
    if (i >= n) return [2 * points[n - 1][0] - points[n - 2][0], 2 * points[n - 1][1] - points[n - 2][1]];
    return points[i];
  };
  const out: Ring = [points[0]];
  for (let i = 0; i < points.length - 1; i++) {
    const [p0, p1, p2, p3] = [get(i - 1), get(i), get(i + 1), get(i + 2)];
    const gap = (a: Point, b: Point) => Math.max(1e-3, Math.sqrt(Math.hypot(b[0] - a[0], b[1] - a[1])));
    const t1 = gap(p0, p1), t2 = t1 + gap(p1, p2), t3 = t2 + gap(p2, p3);
    const n = Math.max(2, Math.ceil(Math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / step));
    for (let k = 1; k <= n; k++) {
      const t = t1 + ((t2 - t1) * k) / n;
      const mix = (a: Point, b: Point, ta: number, tb: number): Point => [0, 1].map((q) => (a[q] * (tb - t) + b[q] * (t - ta)) / (tb - ta)) as Point;
      const a1 = mix(p0, p1, 0, t1), a2 = mix(p1, p2, t1, t2), a3 = mix(p2, p3, t2, t3);
      out.push(mix(mix(a1, a2, 0, t2), mix(a2, a3, t1, t3), t1, t2));
    }
  }
  return out;
}

/** Conserva la parte del anillo donde n·p <= limite. */
export function halfPlane(ring: Ring, [nx, ny]: Point, limit: number): Ring {
  const out: Ring = [];
  for (let i = 0; i < ring.length; i++) {
    const a = ring[i], b = ring[(i + 1) % ring.length];
    const da = a[0] * nx + a[1] * ny - limit, db = b[0] * nx + b[1] * ny - limit;
    if (da <= 0) out.push(a);
    if (da < 0 !== db < 0 && da !== db) {
      const t = da / (da - db);
      out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]);
    }
  }
  return out;
}

/** Caja orientada de menor área. `long` es el eje largo. */
export function box(ring: Ring) {
  let best: { area: number; long: Point; short: Point; length: number; width: number; min: number; max: number } | undefined;
  for (let i = 0; i < ring.length; i++) {
    const a = ring[i], b = ring[(i + 1) % ring.length];
    const size = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (size < 0.5) continue;
    const u: Point = [(b[0] - a[0]) / size, (b[1] - a[1]) / size];
    const v: Point = [-u[1], u[0]];
    const range = (n: Point) => {
      let min = Infinity, max = -Infinity;
      for (const p of ring) { const d = p[0] * n[0] + p[1] * n[1]; if (d < min) min = d; if (d > max) max = d; }
      return [min, max];
    };
    const [u0, u1] = range(u), [v0, v1] = range(v);
    const total = (u1 - u0) * (v1 - v0);
    if (!best || total < best.area) {
      best = u1 - u0 >= v1 - v0
        ? { area: total, long: u, short: v, length: u1 - u0, width: v1 - v0, min: u0, max: u1 }
        : { area: total, long: v, short: u, length: v1 - v0, width: u1 - u0, min: v0, max: v1 };
    }
  }
  return best;
}

/** Quita vértices casi alineados o repetidos. */
export function clean(ring: Ring, tolerance = 0.12): Ring {
  const out: Ring = [];
  for (let i = 0; i < ring.length; i++) {
    const p = out.length ? out[out.length - 1] : ring[(i + ring.length - 1) % ring.length];
    const c = ring[i], n = ring[(i + 1) % ring.length];
    if (Math.hypot(c[0] - p[0], c[1] - p[1]) < 0.25) continue;
    const size = Math.hypot(n[0] - p[0], n[1] - p[1]) || 1;
    if (Math.abs((n[0] - p[0]) * (c[1] - p[1]) - (n[1] - p[1]) * (c[0] - p[0])) / size < tolerance) continue;
    out.push(c);
  }
  return out;
}

/** Lo mismo para contornos con vértices muy juntos: aquí ningún punto del borde original queda a más de `tolerance` del nuevo. */
export function adelgazar(ring: Ring, tolerance = 0.12): Ring {
  if (ring.length < 5) return ring;
  const sirve = new Set<number>(), lejos = ring.reduce((m, p, i) => (Math.hypot(p[0] - ring[0][0], p[1] - ring[0][1]) > Math.hypot(ring[m][0] - ring[0][0], ring[m][1] - ring[0][1]) ? i : m), 0), n = ring.length;
  const pila: [number, number][] = [[0, lejos], [lejos, n]]; sirve.add(0).add(lejos);
  while (pila.length) {
    const [i, j] = pila.pop()!, a = ring[i], b = ring[j % n]; let peor = tolerance, k = -1;
    for (let q = i + 1; q < j; q++) { const d = distanceToLine(ring[q], [a, b]); if (d > peor) { peor = d; k = q; } }
    if (k >= 0) { sirve.add(k); pila.push([i, k], [k, j]); }
  }
  return [...sirve].sort((a, b) => a - b).map((i) => ring[i]);
}

/** Generador determinista: el mismo plano siempre produce la misma ciudad. */
export function random(seed: string) {
  let h = 2166136261;
  for (let i = 0; i < seed.length; i++) h = Math.imul(h ^ seed.charCodeAt(i), 16777619);
  return () => {
    h = (h + 0x6d2b79f5) | 0;
    let t = Math.imul(h ^ (h >>> 15), 1 | h);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Ruido suave en [-1, 1]. */
export function noise(x: number, y: number, seed = 0) {
  const hash = (i: number, j: number) => {
    let h = Math.imul(i, 374761393) ^ Math.imul(j, 668265263) ^ Math.imul(seed + 11, 1274126177);
    h = Math.imul(h ^ (h >>> 13), 1274126177);
    return ((h ^ (h >>> 16)) >>> 0) / 2147483648 - 1;
  };
  const i = Math.floor(x), j = Math.floor(y);
  const f = x - i, g = y - j;
  const u = f * f * f * (f * (f * 6 - 15) + 10), v = g * g * g * (g * (g * 6 - 15) + 10);
  return (hash(i, j) * (1 - u) + hash(i + 1, j) * u) * (1 - v) + (hash(i, j + 1) * (1 - u) + hash(i + 1, j + 1) * u) * v;
}
