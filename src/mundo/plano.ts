// Carga el plano generado y ofrece altura del terreno y geometría básica al resto del visor.
import type { FuenteDesnivel } from './desniveles.ts';
import { dentro, local, mundo, type Cuadra } from './lote.ts';
export type Point = [number, number];
export type Ring = Point[];
export type Level = 'A' | 'B' | 'C';
export type Place = { id: string; nombre: string; nivel: Level; categoria: string; pos: Point; giro: number; planta?: Point; despeje?: number; alto?: number; /** Cuánto se agranda su modelo propio; `planta` y `alto` ya son las medidas finales. */ escala?: number; puntaje: number; interior: boolean; /** Hacia dónde da la entrada, en grados desde el giro. */ frente?: number; esencia: string };
export type District = { id: string; nombre: string; distrito: string; semillas: Point[]; tipologia: string; giro: number; /** Ancho de sus calles y cuánto se tuercen. */ calle?: number; curva?: number; fusiona: string[]; lema: string };
/** Pedazo de un barrio con su propia cuadrícula: dónde cae cada calle, en metros sobre el este y el norte del barrio. */
export type Trama = { b: number; u: number[]; v: number[]; contornos: Ring[] };
export type Zone = { id: string; nombre: string; color: string; promesa: string; contraste: string };
/** Tramo de vía que bordea el cerro: monte a la derecha y ciudad a la izquierda, con el ancho que se despeja a cada lado. */
export type Ladera = { de: number; a: number; cerro: number; ciudad: number };
export type Avenue = { id: string; nombre: string; tipo: string; ancho: number; jardin?: number; line: Ring; laderas?: Ladera[]; /** Redondeles que atraviesa: su calzada rodea la isla en vez de pasarle por encima. */ glorietas?: { x: number; y: number; isla: number; radio: number }[] };
export type Line = { id: string; nombre: string; color: string; modo?: string; estado?: string; sinConstruir?: number; ejes?: string[]; trazado?: Ring; paradas: { nombre: string; pos: Point; tipo?: string }[] };
export type Station = { linea: string; nombre: string; pos: Point; giro: number; tipo: 'bus' | 'metro'; acceso?: { pos: Point; giro: number } };
export type Building = { district: number; height: number; roof: string; tint: number; base: number; ring: Ring; autor?: [number, number]; /** Qué tan parados van los extremos del techo inglés: 0 a cuatro aguas, 1 a dos. */ culata?: number; /** Contorno del último piso cuando se retira de la calle. */ atico?: Ring; /** Lo más hondo del terreno bajo la casa, cuando su piso va más arriba. */ pie?: number; /** Patio con muro de las casas de barrio: a qué lado da y cuánto se mete. */ patio?: { lado: number; hondo: number }; /** Dice si un lado va en obra gris, sin pintar. */ culatas?: (desde: Point) => boolean };
export type View = { id: string; nombre: string; desde: Point; hacia: string; sobre?: string };

export type Plan = {
  desniveles: FuenteDesnivel[];
  limits: [number, number, number, number];
  perimeters: Ring[];
  avenues: Avenue[];
  districts: District[];
  tramas: Trama[];
  zones: Zone[];
  /** `orilla`: andén suelto de una vía de ladera, sin casas. */
  blocks: { district: number; rings: Ring[]; autor?: boolean; orilla?: boolean }[];
  buildings: Building[];
  /** Calles de piedra de los barrios de teja. */
  floors: { district: number; rings: Ring[] }[];
  /** Borde de la ciudad: caminos de tierra y lotes entre la última cuadra y el campo. */
  orla: { caminos: { ancho: number; line: Ring }[]; lotes: { tipo: string; ring: Ring }[] };
  places: Place[];
  /** `partes`: contornos con huecos que quedan al quitarle las calzadas que lo cruzan. */
  greens: { id: string; nombre: string; tipo: string; ring: Ring; partes?: Ring[][] }[];
  rivers: { id: string; nombre: string; ancho: number; line: Ring }[];
  views: View[];
  lines: Line[];
  stations: Station[];
  terrain: Terrain;
  cuadras: CuadraViva[];
};
/** Cuadra de autor con su suelo fino. `suelo` recibe coordenadas de la cuadra. */
export type CuadraViva = Cuadra & { parche: Parche; contorno: Ring; suelo: (u: number, v: number) => number };

const pairs = (flat: number[], from = 0): Ring => {
  const out: Ring = [];
  for (let i = from; i < flat.length; i += 2) out.push([flat[i] / 10, flat[i + 1] / 10]);
  return out;
};

/** Suelo fino en coordenadas de la cuadra. */
export class Parche {
  private caja: [number, number, number];
  readonly q: Cuadra; readonly u0: number; readonly v0: number; readonly paso: number; readonly columnas: number; readonly filas: number; readonly datos: Int16Array;
  constructor(q: Cuadra, u0: number, v0: number, paso: number, columnas: number, filas: number, datos: Int16Array) {
    this.q = q; this.u0 = u0; this.v0 = v0; this.paso = paso; this.columnas = columnas; this.filas = filas; this.datos = datos;
    const c = mundo(q, [u0 + ((columnas - 1) * paso) / 2, v0 + ((filas - 1) * paso) / 2]); this.caja = [c[0], c[1], Math.hypot(columnas, filas) * paso * 0.5];
  }
  altura(u: number, v: number) {
    const { columnas: n, datos } = this, fu = Math.max(0, Math.min(n - 1.001, (u - this.u0) / this.paso)), fv = Math.max(0, Math.min(this.filas - 1.001, (v - this.v0) / this.paso)), c = Math.floor(fu), k = Math.floor(fv) * n + c, a = fu - c, b = fv - Math.floor(fv);
    return ((datos[k] * (1 - a) + datos[k + 1] * a) * (1 - b) + (datos[k + n] * (1 - a) + datos[k + n + 1] * a) * b) / 200;
  }
  /** Altura si el punto cae dentro de la cuadra. */
  en(x: number, y: number) { if (Math.abs(x - this.caja[0]) > this.caja[2] || Math.abs(y - this.caja[1]) > this.caja[2]) return undefined; const p = local(this.q, [x, y]); return dentro(p, this.q.region) ? this.altura(...p) : undefined; }
}

export class Terrain {
  /** Pisos hechos a mano que mandan sobre la rejilla: cuadras de autor y atrios. */
  parches: { en(x: number, y: number): number | undefined; /** Cuánto sube el piso sobre esa altura. */ alza?: number; /** Piso en alto de un edificio: la calle de al lado no se arrima a él. */ obra?: boolean }[] = [];
  /** Pisos de arriba de un edificio: todas las alturas que se pueden pisar en un punto, además de la planta baja. */
  altos: ((x: number, y: number) => number[])[] = [];
  readonly x0: number; readonly y0: number; readonly step: number; readonly columns: number; readonly rows: number; readonly data: Int16Array;
  constructor(x0: number, y0: number, step: number, columns: number, rows: number, data: Int16Array) { this.x0 = x0; this.y0 = y0; this.step = step; this.columns = columns; this.rows = rows; this.data = data; }
  at(column: number, row: number) {
    const c = Math.max(0, Math.min(this.columns - 1, column)), r = Math.max(0, Math.min(this.rows - 1, row));
    return this.data[r * this.columns + c] / 50;
  }
  /** Interpola sobre los mismos dos triángulos por celda que dibuja la malla: nada flota ni se hunde. */
  height(x: number, y: number) {
    for (const p of this.parches) { const h = p.en(x, y); if (h !== undefined) return h; }
    return this.crudo(x, y);
  }
  /** La calle: igual que `height`, pero sin subirse a los atrios. */
  calle(x: number, y: number) { for (const p of this.parches) { if (p.obra) continue; const h = p.en(x, y); if (h !== undefined) return h; } return this.crudo(x, y); }
  /** El terreno sin parches. */
  crudo(x: number, y: number) {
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
  const [raw, heights, finas] = await Promise.all([
    fetch(`${base}mundo/plano.json`).then((r) => { if (!r.ok) throw new Error('Falta el plano: ejecuta npm run plano'); return r.json(); }),
    fetch(`${base}mundo/terreno.bin`).then((r) => r.arrayBuffer()),
    fetch(`${base}mundo/cuadras.bin`).then((r) => r.arrayBuffer()),
  ]);
  const t = raw.terreno, fino = new Int16Array(finas), terrain = new Terrain(t.x0, t.y0, t.paso, t.columnas, t.filas, new Int16Array(heights)); let desde = 0;
  const cuadras: CuadraViva[] = raw.cuadras.map((q: any) => {
    const { u0, v0, paso, columnas, filas } = q.rejilla, parche = new Parche(q, u0, v0, paso, columnas, filas, fino.subarray(desde, (desde += columnas * filas))); terrain.parches.push(parche);
    return { ...q, parche, contorno: q.region.map((p: Point) => mundo(q, p)), suelo: (u: number, v: number) => parche.altura(u, v) };
  });
  const primeraManzana = raw.manzanas.length - raw.deAutor.manzanas, primerEdificio = raw.edificios.length - raw.deAutor.edificios.length;
  return {
    limits: raw.limites,
    perimeters: [raw.perimetro, ...raw.pueblos].map((p: number[]) => pairs(p)),
    avenues: raw.avenidas.map((a: any) => ({ ...a, line: pairs(a.eje) })),
    districts: raw.barrios,
    tramas: raw.tramas.map((t: any) => ({ b: t.b, u: t.u, v: t.v, contornos: t.p.map((p: number[]) => pairs(p)) })),
    zones: raw.distritos,
    orla: { caminos: raw.orla.caminos.map((c: any) => ({ ancho: c.w, line: pairs(c.p) })), lotes: raw.orla.lotes.map((l: any) => ({ tipo: l.t, ring: pairs(l.p) })) },
    blocks: raw.manzanas.map((m: any, i: number) => ({ district: m.b, rings: [m.p, ...m.h].map((p: number[]) => pairs(p)), autor: i >= primeraManzana || undefined, orilla: !!m.o || undefined })),
    buildings: raw.edificios.map((e: number[], i: number) => ({ district: e[0], height: e[1] / 10, roof: raw.cubiertas[e[2]], tint: e[3] / 255, base: e[4] / 10, ring: pairs(e, 5), autor: raw.deAutor.edificios[i - primerEdificio] })),
    floors: raw.pisos.map((m: any) => ({ district: m.b, rings: [m.p, ...m.h].map((p: number[]) => pairs(p)) })),
    places: raw.lugares,
    greens: raw.verdes.map((g: any) => ({ id: g.id, nombre: g.nombre, tipo: g.tipo, ring: pairs(g.poligono), partes: g.partes?.map((s: number[][]) => s.map((r) => pairs(r))) })),
    rivers: raw.aguas.map((a: any) => ({ id: a.id, nombre: a.nombre, ancho: a.ancho, line: pairs(a.eje) })),
    views: raw.vistas,
    desniveles: raw.desniveles ?? [],
    stations: raw.estaciones,
    lines: raw.transmilenio.map((l: any) => ({ ...l, paradas: l.paradas.map((s: string) => { const [nombre, at, tipo] = s.split('|'); return { nombre, tipo, pos: at.split(',').map(Number) as Point }; }) })),
    terrain, cuadras,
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
  readonly line: Ring;
  constructor(line: Ring) {
    this.line = line;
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

const boxes = new WeakMap<object, number[]>();
/** Si un punto cae en una calzada, con dos metros de margen. */
export function pisaVia(a: Avenue, x: number, y: number) {
  let b = boxes.get(a);
  if (!b) { const xs = a.line.map((p) => p[0]), ys = a.line.map((p) => p[1]); boxes.set(a, (b = [Math.min(...xs) - a.ancho, Math.min(...ys) - a.ancho, Math.max(...xs) + a.ancho, Math.max(...ys) + a.ancho])); }
  if (x < b[0] || y < b[1] || x > b[2] || y > b[3]) return false;
  const reach = a.ancho / 2 + 2;
  for (let i = 1; i < a.line.length; i++) {
    const p = a.line[i - 1], q = a.line[i];
    if (Math.min(p[0], q[0]) - reach > x || Math.max(p[0], q[0]) + reach < x || Math.min(p[1], q[1]) - reach > y || Math.max(p[1], q[1]) + reach < y) continue;
    const dx = q[0] - p[0], dy = q[1] - p[1], k = Math.max(0, Math.min(1, ((x - p[0]) * dx + (y - p[1]) * dy) / (dx * dx + dy * dy || 1)));
    if (Math.hypot(x - p[0] - dx * k, y - p[1] - dy * k) < reach) return true;
  }
  return false;
}
