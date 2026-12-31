// Trazado real de las líneas férreas y sitio exacto de cada estación, para que todo el que las use lea lo mismo.
import { distanceToLine, inside, intersection, rectangle, type Point, type Ring } from './geometria.ts';

export type Line = { id: string; nombre: string; color: string; modo?: string; estado?: string; ejes?: string[]; trazado?: Ring; sinConstruir?: number; paradas: string[] };
export type Stop = { linea: string; nombre: string; pos: Point; giro: number; tipo: 'bus' | 'metro'; acceso?: { pos: Point; giro: number } };
type Road = { id: string; tipo: string; ancho: number; line: Ring };

const length = (a: Point, b: Point) => Math.hypot(b[0] - a[0], b[1] - a[1]);
function resample(line: Ring, step: number): Ring {
  const out: Ring = [line[0]]; let left = step;
  for (let i = 1; i < line.length; i++) {
    let a = line[i - 1]; const b = line[i]; let size = length(a, b);
    while (size >= left) { const t = left / size; a = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; out.push(a); size -= left; left = step; }
    left -= size;
  }
  out.push(line[line.length - 1]); return out;
}
/** Suaviza las esquinas sin mover los extremos: un tren no dobla a noventa grados. */
function ease(line: Ring, half: number): Ring {
  let now = line;
  for (let pass = 0; pass < 3; pass++) now = now.map((_, i): Point => { const k = Math.min(half, i, now.length - 1 - i); let x = 0, y = 0; for (let j = -k; j <= k; j++) { x += now[i + j][0]; y += now[i + j][1]; } return [x / (2 * k + 1), y / (2 * k + 1)]; });
  return now;
}
const where = (line: Ring, p: Point) => { let best = 0, d = Infinity; line.forEach((q, i) => { const e = length(p, q); if (e < d) { d = e; best = i; } }); return { index: best, distance: d }; };

/** Calca las curvas de la avenida entre nodo y nodo. */
export function follow(points: Ring, roads: Road[], radius: number): Ring {
  const out: Ring = [points[0]];
  for (let i = 1; i < points.length; i++) {
    const [a, b] = [points[i - 1], points[i]];
    const road = roads.filter((r) => r.tipo !== 'sendero').map((r) => ({ r, m: where(r.line, a), n: where(r.line, b) })).filter((o) => o.m.distance < 9 && o.n.distance < 9 && o.m.index !== o.n.index).sort((p, q) => Math.abs(p.m.index - p.n.index) - Math.abs(q.m.index - q.n.index))[0];
    if (!road) { out.push(b); continue; }
    const step = Math.sign(road.n.index - road.m.index);
    for (let k = road.m.index + step; k !== road.n.index + step; k += step) out.push(road.r.line[k]);
  }
  return ease(resample(out.filter((p, i) => !i || length(p, out[i - 1]) > 0.5), 4), Math.round(radius / 4));
}

/** Avenidas que cortan un tramo del eje. La propia avenida corre paralela y no cuenta. */
export function crossings(track: Ring, middle: number, half: number, roads: Road[]) {
  const from = track[middle - half], to = track[middle + half], ventana = track.slice(middle - half, middle + half + 1), xs = ventana.map((p) => p[0]), ys = ventana.map((p) => p[1]);
  const [x0, y0, x1, y1] = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
  return roads.filter((r) => {
    if (['sendero', 'peatonal'].includes(r.tipo)) return false;
    // Solo cuentan los tramos que pasan cerca: medir contra la vía entera costaba la mitad del plano.
    const cerca = r.ancho / 2 + 3, tramos: Ring[] = [];
    for (let i = 1; i < r.line.length; i++) { const a = r.line[i - 1], b = r.line[i]; if (Math.max(a[0], b[0]) > x0 - cerca && Math.min(a[0], b[0]) < x1 + cerca && Math.max(a[1], b[1]) > y0 - cerca && Math.min(a[1], b[1]) < y1 + cerca) tramos.push([a, b]); }
    if (!tramos.length) return false; const lejos = (p: Point) => Math.min(...tramos.map((t) => distanceToLine(p, t)));
    return !(lejos(from) < 2.5 && lejos(to) < 2.5) && ventana.some((p) => lejos(p) < cerca);
  });
}

export function stops(lines: Line[], tracks: Map<string, Ring>, roads: Road[], solid: Ring[], asphalt: Ring[]): Stop[] {
  const out: Stop[] = [];
  for (const line of lines) {
    if (line.modo && line.modo !== 'viaducto') continue;
    for (const text of line.paradas) {
      const [nombre, at, kind] = text.split('|'); const p = at.split(',').map(Number) as Point;
      if (!line.modo && kind === 'portal') continue;
      const track = line.modo ? tracks.get(line.id)! : roads.filter((r) => line.ejes!.includes(r.id)).map((r) => resample(r.line, 4)).sort((a, b) => where(a, p).distance - where(b, p).distance)[0];
      const own = roads.filter((r) => distanceToLine(p, r.line) < 6), half = line.modo ? 13 : 8, from = where(track, p).index;
      // Se corre a lo largo del eje hasta quedar entre esquinas, como las de verdad.
      let best = from, cost = Infinity;
      for (let shift = -26; shift <= 26; shift++) {
        const i = from + shift; if (i < half || i > track.length - 1 - half) continue;
        const angle = (k: number) => Math.atan2(track[k + 1][1] - track[k - 1][1], track[k + 1][0] - track[k - 1][0]), bend = Math.abs(Math.sin(angle(i + half - 1) - angle(i - half + 1)));
        const crossed = crossings(track, i, half, roads).length;
        const taken = out.some((s) => s.tipo === (line.modo ? 'metro' : 'bus') && length(s.pos, track[i]) < half * 8 + 6) ? 6 : 0;
        const c = crossed * 3 + bend * 8 + taken + Math.abs(shift) * 0.05; if (c < cost) { cost = c; best = i; }
      }
      const q = track[best], a = track[Math.max(0, best - 1)], b = track[Math.min(track.length - 1, best + 1)], u: Point = [(b[0] - a[0]) / length(a, b), (b[1] - a[1]) / length(a, b)], giro = (Math.atan2(u[0], u[1]) * 180) / Math.PI;
      const stop: Stop = { linea: line.id, nombre, pos: q, giro, tipo: line.modo ? 'metro' : 'bus' };
      if (line.modo) {
        const wide = Math.max(24, ...own.map((r) => r.ancho)) / 2;
        // El acceso va en un edificio lateral unido por pasarela.
        search: for (const along of [0, 22, -22, 36, -36]) for (const side of [1, -1]) for (const gap of [10, 15]) {
          const o = (wide + gap) * side, pos: Point = [q[0] + u[0] * along + u[1] * o, q[1] + u[1] * along - u[0] * o], ring = rectangle(pos, [15, 25], giro);
          if (intersection([ring], asphalt).length || solid.some((s) => length(s[0], pos) < 160 && (intersection([ring], [s]).length || inside(pos, s)))) continue;
          stop.acceso = { pos, giro }; break search;
        }
      }
      out.push(stop);
    }
  }
  return out;
}

/** Punto donde se cruzan dos segmentos. */
function choque(a: Point, b: Point, c: Point, d: Point): Point | undefined { const e = (b[0] - a[0]) * (d[1] - c[1]) - (b[1] - a[1]) * (d[0] - c[0]); if (Math.abs(e) < 1e-9) return undefined; const t = ((c[0] - a[0]) * (d[1] - c[1]) - (c[1] - a[1]) * (d[0] - c[0])) / e, u = ((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / e; return t < 0 || t > 1 || u < 0 || u > 1 ? undefined : [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; }
/** Lado de cada avenida por el que va la carrilera, mirando hacia donde avanza el tren: 1 a la derecha, -1 a la izquierda. */
const COSTADO: Record<string, 1 | -1> = { 'calle-13': -1, nqs: 1, autonorte: 1, cien: -1, novena: -1 };
/** La vía del tren va por la franja verde de sus avenidas, no por el separador: ahí están las estaciones de TransMilenio. */
export function carrilera(l: Line, roads: (Road & { jardin?: number })[], tramo = 4): Ring {
  const [inicio, fin] = [l.trazado![0], l.trazado!.at(-1)!], vias = l.ejes!.map((id) => roads.find((r) => r.id === id)!);
  const cerca = (line: Ring, p: Point) => { let best = { d: Infinity, s: 0, p }, s = 0; for (let i = 1; i < line.length; i++) { const a = line[i - 1], b = line[i], L = length(a, b) || 1e-9, t = Math.max(0, Math.min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L / L)), q: Point = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], d = length(p, q); if (d < best.d) best = { d, s: s + L * t, p: q }; s += L; } return best; };
  // Dónde se encuentra cada avenida con la siguiente.
  const nudos: Point[] = [inicio]; for (let i = 1; i < vias.length; i++) { const [a, b] = [vias[i - 1], vias[i]], juntos = resample(a.line, 3).map((p) => ({ p, d: cerca(b.line, p).d })).reduce((m, o) => (o.d < m.d ? o : m)); nudos.push(cerca(b.line, juntos.p).p); } nudos.push(fin);
  const tiras = vias.map((r, i) => {
    let line = r.line, de = cerca(line, nudos[i]).s, a = cerca(line, nudos[i + 1]).s; const total = line.reduce((n, p, k) => n + (k ? length(line[k - 1], p) : 0), 0); if (a < de) { line = [...line].reverse(); de = total - de; a = total - a; }
    const lado = COSTADO[r.id], suyo = a > de && line === r.line ? lado : -lado, J = r.jardin ?? 0, centro = suyo > 0 && J >= 6 ? Math.max(5.5, (4.4 + J - 0.2) / 2) : (1.3 + J) / 2, fuera = (r.ancho / 2 + Math.min(centro, J - 1.5)) * lado, out: Ring = [];
    const en = (s: number): Point => { let k = 1, left = Math.max(0, Math.min(total, s)); while (k < line.length - 1 && left > length(line[k - 1], line[k])) left -= length(line[k - 1], line[k++]); const p = line[k - 1], q = line[k], L = length(p, q) || 1, extra = s < 0 ? s : s > total ? s - total : 0, t = (left + extra) / L, dx = (q[0] - p[0]) / L, dy = (q[1] - p[1]) / L; return [p[0] + dx * t * L + dy * fuera, p[1] + dy * t * L - dx * fuera]; };
    for (let s = de - (i ? 48 : 0); s <= a + (i < vias.length - 1 ? 48 : 0); s += tramo) out.push(en(s)); return out;
  });
  let via = tiras[0]; for (let i = 1; i < tiras.length; i++) {
    const otra = tiras[i]; let corte: { j: number; k: number; p: Point } | undefined; for (let j = Math.max(1, via.length - 28); j < via.length && !corte; j++) for (let k = 1; k < Math.min(28, otra.length); k++) { const p = choque(via[j - 1], via[j], otra[k - 1], otra[k]); if (p) { corte = { j, k, p }; break; } }
    if (!corte) { via = [...via.slice(0, -17), ...otra.slice(17)]; continue; }
    // Si la curva se metería a la manzana de la esquina, pasa por dentro del cruce.
    const giro = (via[corte.j][0] - via[corte.j - 1][0]) * (otra[corte.k][1] - otra[corte.k - 1][1]) - (via[corte.j][1] - via[corte.j - 1][1]) * (otra[corte.k][0] - otra[corte.k - 1][0]), lado = giro > 0 ? -1 : 1, adentro = COSTADO[vias[i - 1].id] === lado && COSTADO[vias[i].id] === lado, n = nudos[i], q: Point = adentro ? [corte.p[0] + (n[0] - corte.p[0]) * 0.62, corte.p[1] + (n[1] - corte.p[1]) * 0.62] : corte.p, quita = adentro ? 4 : 0;
    via = [...via.slice(0, corte.j - quita), q, ...otra.slice(corte.k + quita)];
  }
  return ease(resample(via, tramo), 3);
}
