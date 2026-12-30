// Carga el plano generado y ofrece altura del terreno y geometría básica al resto del visor.
export type Point = [number, number];
export type Ring = Point[];
export type Level = 'A' | 'B' | 'C';
export type Place = { id: string; nombre: string; nivel: Level; categoria: string; pos: Point; giro: number; planta?: Point; despeje?: number; alto?: number; puntaje: number; interior: boolean; esencia: string };
export type District = { id: string; nombre: string; distrito: string; semillas: Point[]; tipologia: string; fusiona: string[]; lema: string };
export type Zone = { id: string; nombre: string; color: string; promesa: string; contraste: string };
export type Avenue = { id: string; nombre: string; tipo: string; ancho: number; line: Ring };
export type Line = { id: string; nombre: string; color: string; modo?: string; estado?: string; sinConstruir?: number; ejes?: string[]; trazado?: Ring; paradas: { nombre: string; pos: Point; tipo?: string }[] };
export type Station = { linea: string; nombre: string; pos: Point; giro: number; tipo: 'bus' | 'metro'; acceso?: { pos: Point; giro: number } };
export type Building = { district: number; height: number; roof: string; tint: number; base: number; ring: Ring };
export type View = { id: string; nombre: string; desde: Point; hacia: string; sobre?: string };

export type Plan = {
  limits: [number, number, number, number];
  perimeters: Ring[];
  avenues: Avenue[];
  districts: District[];
  zones: Zone[];
  blocks: { district: number; rings: Ring[] }[];
  buildings: Building[];
  places: Place[];
  greens: { id: string; nombre: string; tipo: string; ring: Ring }[];
  rivers: { id: string; nombre: string; ancho: number; line: Ring }[];
  views: View[];
  lines: Line[];
  stations: Station[];
  terrain: Terrain;
};

const pairs = (flat: number[], from = 0): Ring => {
  const out: Ring = [];
  for (let i = from; i < flat.length; i += 2) out.push([flat[i] / 10, flat[i + 1] / 10]);
  return out;
};

export class Terrain {
  constructor(readonly x0: number, readonly y0: number, readonly step: number, readonly columns: number, readonly rows: number, readonly data: Int16Array) {}
  at(column: number, row: number) {
    const c = Math.max(0, Math.min(this.columns - 1, column)), r = Math.max(0, Math.min(this.rows - 1, row));
    return this.data[r * this.columns + c] / 50;
  }
  /** Interpola sobre los mismos dos triángulos por celda que dibuja la malla: nada flota ni se hunde. */
  height(x: number, y: number) {
    const fx = (x - this.x0) / this.step, fy = (y - this.y0) / this.step;
    const c = Math.floor(fx), r = Math.floor(fy), u = fx - c, v = fy - r;
    const a = this.at(c, r), b = this.at(c + 1, r), d = this.at(c, r + 1), e = this.at(c + 1, r + 1);
    return u + v <= 1 ? a + (b - a) * u + (d - a) * v : e + (d - e) * (1 - u) + (b - e) * (1 - v);
  }
  slope(x: number, y: number, reach = 4) {
    return Math.hypot(this.height(x + reach, y) - this.height(x - reach, y), this.height(x, y + reach) - this.height(x, y - reach)) / (2 * reach);
  }
}

export async function loadPlan(base = import.meta.env.BASE_URL): Promise<Plan> {
  const [raw, heights] = await Promise.all([
    fetch(`${base}mundo/plano.json`).then((r) => { if (!r.ok) throw new Error('Falta el plano: ejecuta npm run plano'); return r.json(); }),
    fetch(`${base}mundo/terreno.bin`).then((r) => r.arrayBuffer()),
  ]);
  const t = raw.terreno;
  return {
    limits: raw.limites,
    perimeters: [raw.perimetro, ...raw.pueblos].map((p: number[]) => pairs(p)),
    avenues: raw.avenidas.map((a: any) => ({ ...a, line: pairs(a.eje) })),
    districts: raw.barrios,
    zones: raw.distritos,
    blocks: raw.manzanas.map((m: any) => ({ district: m.b, rings: [m.p, ...m.h].map((p: number[]) => pairs(p)) })),
    buildings: raw.edificios.map((e: number[]) => ({ district: e[0], height: e[1] / 10, roof: raw.cubiertas[e[2]], tint: e[3] / 255, base: e[4] / 10, ring: pairs(e, 5) })),
    places: raw.lugares,
    greens: raw.verdes.map((g: any) => ({ id: g.id, nombre: g.nombre, tipo: g.tipo, ring: pairs(g.poligono) })),
    rivers: raw.aguas.map((a: any) => ({ id: a.id, nombre: a.nombre, ancho: a.ancho, line: pairs(a.eje) })),
    views: raw.vistas,
    stations: raw.estaciones,
    lines: raw.transmilenio.map((l: any) => ({ ...l, paradas: l.paradas.map((s: string) => { const [nombre, at, tipo] = s.split('|'); return { nombre, tipo, pos: at.split(',').map(Number) as Point }; }) })),
    terrain: new Terrain(t.x0, t.y0, t.paso, t.columnas, t.filas, new Int16Array(heights)),
  };
}

export const inside = ([x, y]: Point, ring: Ring) => {
  let hit = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i], [xj, yj] = ring[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) hit = !hit;
  }
  return hit;
};
export const centroid = (ring: Ring): Point => {
  let x = 0, y = 0;
  for (const p of ring) { x += p[0]; y += p[1]; }
  return [x / ring.length, y / ring.length];
};
export const area = (ring: Ring) => {
  let sum = 0;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) sum += ring[j][0] * ring[i][1] - ring[i][0] * ring[j][1];
  return sum / 2;
};
export const seeded = (seed: number) => () => {
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
/** Camino por metros recorridos: posición y rumbo en cualquier punto de una línea. */
export class Path {
  readonly at: number[] = [0];
  constructor(readonly line: Ring) {
    for (let i = 1; i < line.length; i++) this.at.push(this.at[i - 1] + Math.hypot(line[i][0] - line[i - 1][0], line[i][1] - line[i - 1][1]));
  }
  get length() { return this.at[this.at.length - 1]; }
  sample(distance: number): { x: number; y: number; dx: number; dy: number } {
    const d = Math.max(0, Math.min(this.length, distance));
    let lo = 0, hi = this.at.length - 1;
    while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (this.at[mid] <= d) lo = mid; else hi = mid; }
    const a = this.line[lo], b = this.line[hi], size = this.at[hi] - this.at[lo] || 1, k = (d - this.at[lo]) / size;
    return { x: a[0] + (b[0] - a[0]) * k, y: a[1] + (b[1] - a[1]) * k, dx: (b[0] - a[0]) / size, dy: (b[1] - a[1]) / size };
  }
  /** Distancia del camino más cercana a un punto. */
  nearest(x: number, y: number) {
    let best = Infinity, where = 0;
    for (let i = 1; i < this.line.length; i++) {
      const a = this.line[i - 1], b = this.line[i], dx = b[0] - a[0], dy = b[1] - a[1], size = dx * dx + dy * dy || 1;
      const t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / size));
      const d = Math.hypot(x - a[0] - dx * t, y - a[1] - dy * t);
      if (d < best) { best = d; where = this.at[i - 1] + Math.sqrt(size) * t; }
    }
    return { distance: best, where };
  }
}
