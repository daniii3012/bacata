// Lugares emblemáticos armados por piezas. La Plaza de Bolívar marca el nivel de acabado;
// los demás tienen la silueta correcta y esperan su modelo final (ver docs/produccion.md).
import * as THREE from 'three';
import { People } from '../arte/gente.ts';
import type { Collider } from './ciudad.ts';
import { emblemasDe, esEmblema, pisoDe } from './emblemas.ts';
import { ALTO_Z, BANO, CASA, COTA, enLote, ID as QUINTA, quinta, suelo as sueloDeLaQuinta, TAPIA, tapia, topes as topesDeLaQuinta } from './quinta-bolivar.ts';
import { cima, funicular, ID as SANTUARIO, pisoEn as pisoEnCima, teleferico, topes as topesDeLaCima } from './monserrate.ts';
import { Solid, tone, type Facade } from './malla.ts';
import { transmicable, type Aereo } from './cable.ts';
import { GAJOS, ID as TOROS, pisoEn, plaza, topes } from './santamaria.ts';
import { esPlaza } from './mercado.ts';
import { esConjunto, esTorre, volumenes } from './torres.ts';
import { inside, Path, type Place, type Plan, type Point, type Ring } from './plano.ts';

const C = { stone: '#dccfae', white: '#f3efe4', brick: '#b5573a', dark: '#5f5a55', teja: '#a9553a', concrete: '#b5b0a6', glass: '#6f8796', steel: '#8f979c', red: '#c5362c', yellow: '#e7b73a', green: '#5d8a55', copper: '#6f9c8c', wood: '#8a6241', bamboo: '#c79a55', paper: '#efeadb', asphalt: '#6a6b70' };

/** Muros con ventanas de los lugares: el detalle cercano les pone marcos y cornisas. */
export const placeWalls: { ring: Ring; base: number; from: number; height: number; kind: Facade; seed: number; color: string }[] = [];
class Kit {
  private c: number; private s: number; private e: number;
  private hondo: number;
  constructor(readonly solid: Solid, readonly place: Place, readonly z: number, private colliders: Collider[], hondo = 3) { this.hondo = hondo; const a = (place.giro * Math.PI) / 180; this.e = place.escala ?? 1; this.c = Math.cos(a) * this.e; this.s = Math.sin(a) * this.e; }
  /** Altura del modelo llevada a la del mundo. */
  private up(z: number) { return this.z + z * this.e; }
  at([x, y]: Point): Point { return [this.place.pos[0] + x * this.c + y * this.s, this.place.pos[1] - x * this.s + y * this.c]; }
  prism(ring: Ring, z0: number, h: number, color: string, facade: Facade = 0, roof?: string) {
    const world = ring.map((p) => this.at(p)), base = this.up(z0), top = this.up(z0 + h);
    this.solid.walls(world, z0 === 0 ? base - this.hondo : base, top, tone(color), facade, 0.31, this.z, top - this.z, color !== C.brick && color !== '#b0532f');
    if (h > 2.5) placeWalls.push({ ring: world, base: this.z, from: base - this.z, height: top - this.z, kind: facade, seed: 0.31, color });
    this.solid.cap(world, top, tone(roof ?? color, roof ? 1 : 0.9));
    if (z0 < 2 && h > 1) this.colliders.push({ ring: world, top });
    return this;
  }
  /** Cara suelta en medidas del modelo: x, y, altura. */
  cara(points: [number, number, number][], color: string, luz = 1) { this.solid.quad(points.map(([x, y, z]) => [...this.at([x, y]), this.up(z)]), tone(color, luz)); return this; }
  /** Estorba pero no se dibuja: lo pinta otro. */
  bulto(ring: Ring, h: number) { this.colliders.push({ ring: ring.map((p) => this.at(p)), top: this.up(h) }); return this; }
  box(x: number, y: number, w: number, d: number, h: number, color: string, z0 = 0, facade: Facade = 0, roof?: string) { return this.prism(rect(x, y, w, d), z0, h, color, facade, roof); }
  cylinder(x: number, y: number, r: number, h: number, color: string, z0 = 0, facade: Facade = 0, sides = 14, ry = r) { return this.prism(circle(x, y, r, sides, ry), z0, h, color, facade); }
  /** Cuerpo que se cierra hacia arriba: agujas, cúpulas, pirámides. */
  taper(ring: Ring, z0: number, steps: [number, number][], color: string) {
    const c: Point = [ring.reduce((s, p) => s + p[0], 0) / ring.length, ring.reduce((s, p) => s + p[1], 0) / ring.length];
    const layer = (k: number, h: number) => ring.map((p) => [...this.at([c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k]), this.up(z0 + h)]);
    let last = layer(1, 0);
    for (const [k, h] of steps) { const next = layer(k, h); for (let i = 0; i < ring.length; i++) { const j = (i + 1) % ring.length; this.solid.quad(k < 0.02 ? [last[i], last[j], next[i]] : [last[i], last[j], next[j], next[i]], tone(color)); } last = next; }
    return this;
  }
  dome(x: number, y: number, r: number, z0: number, color: string, flat = 1, sides = 14) { return this.taper(circle(x, y, r, sides), z0, [0.25, 0.5, 0.72, 0.88, 0.97, 1].map((k) => [Math.max(0.01, Math.sqrt(1 - k * k)), r * k * flat]), color); }
  cone(x: number, y: number, r: number, h: number, z0: number, color: string, sides = 8) { return this.taper(circle(x, y, r, sides), z0, [[0.01, h]], color); }
  gable(x: number, y: number, w: number, d: number, z0: number, pitch: number, color: string, gable = 0.95) { this.solid.hip(rect(x, y, w, d).map((p) => this.at(p)), this.up(z0), pitch, tone(color), gable); return this; }
  arch(x: number, y: number, w: number, d: number, h: number, color: string, alongX = true, z0 = 0) {
    // Bóveda de cañón.
    const n = 8;
    for (let i = 0; i < n; i++) {
      const [a, b] = [i, i + 1].map((k) => { const t = Math.PI * (1 - k / n); return [Math.cos(t) * (alongX ? w : d) / 2, Math.sin(t) * h]; });
      const p = (u: number, v: number, z: number) => [...this.at(alongX ? [x + u, y + v] : [x + v, y + u]), this.up(z0 + z)];
      const half = (alongX ? d : w) / 2;
      this.solid.quad([p(a[0], -half, a[1]), p(b[0], -half, b[1]), p(b[0], half, b[1]), p(a[0], half, a[1])], tone(color, 0.86 + 0.14 * Math.sin((Math.PI * i) / n)));
      for (const s of [-half, half]) this.solid.quad([p(a[0], s, 0), p(b[0], s, 0), p(b[0], s, b[1]), p(a[0], s, a[1])], tone(color, 0.8));
    }
    return this;
  }
  row(count: number, step: number, draw: (offset: number, i: number) => void) { for (let i = 0; i < count; i++) draw((i - (count - 1) / 2) * step, i); return this; }
  /** Vano con arco sobre una cara: `face` 0 sur, 1 oriente, 2 norte, 3 occidente; `u` corre a lo largo de la cara y `out` es su distancia al centro. */
  opening(face: 0 | 1 | 2 | 3, u: number, out: number, z0: number, w: number, h: number, frame: string, color = '#231f1d', round = true) {
    const turn = (p: number, d: number): Point => ([[p, -d], [d, p], [-p, d], [-d, -p]] as Point[])[face], at = (p: number, z: number, d: number) => [...this.at(turn(u + p, out + d)), this.up(z0 + z)], r = w / 2, spring = round ? h - r : h, n = 8;
    const outline = (k: number): [number, number][] => [[-r - k, 0], ...(round ? Array.from({ length: n + 1 }, (_, i): [number, number] => { const a = Math.PI * (1 - i / n); return [Math.cos(a) * (r + k), spring + Math.sin(a) * (r + k)]; }) : [[-r - k, spring + k], [r + k, spring + k]] as [number, number][]), [r + k, 0]];
    const inner = outline(0), outer = outline(Math.min(0.45, w * 0.16)), dark = tone(color), pale = tone(frame, 1.08);
    for (let i = 1; i + 1 < inner.length; i++) this.solid.quad([at(...inner[0], 0.05), at(...inner[i + 1], 0.05), at(...inner[i], 0.05)], dark);
    for (let i = 0; i + 1 < inner.length; i++) { this.solid.quad([at(...inner[i], 0.28), at(...inner[i + 1], 0.28), at(...outer[i + 1], 0.28), at(...outer[i], 0.28)], pale); this.solid.quad([at(...inner[i], 0.05), at(...inner[i + 1], 0.05), at(...inner[i + 1], 0.28), at(...inner[i], 0.28)], tone(frame, 0.7)); this.solid.quad([at(...outer[i], 0), at(...outer[i], 0.28), at(...outer[i + 1], 0.28), at(...outer[i + 1], 0)], tone(frame, 0.9)); }
    return this;
  }
  /** Columna con basa y capitel. */
  column(x: number, y: number, r: number, h: number, color: string, z0 = 0) { return this.box(x, y, r * 2.9, r * 2.9, r * 0.7, color, z0).cylinder(x, y, r, h - r * 1.6, color, z0 + r * 0.7, 0, 18).box(x, y, r * 2.8, r * 2.8, r * 0.9, color, z0 + h - r * 0.9); }
  beam(a: [number, number, number], b: [number, number, number], r: number, color: string) {
    const p = [...this.at([a[0], a[1]]), this.up(a[2])], q = [...this.at([b[0], b[1]]), this.up(b[2])];
    beam(this.solid, p, q, r * this.e, color);
    // Frena la parte que queda a la altura de quien camina.
    const [bajo, alto] = a[2] < b[2] ? [a, b] : [b, a], z = 2.1 / this.e; if (bajo[2] < z * 0.7) { const t = alto[2] > z ? (z - bajo[2]) / (alto[2] - bajo[2]) : 1, c = [bajo[0] + (alto[0] - bajo[0]) * t, bajo[1] + (alto[1] - bajo[1]) * t], l = Math.hypot(c[0] - bajo[0], c[1] - bajo[1]) || 1, u = [((c[0] - bajo[0]) / l) * r || 0, ((c[1] - bajo[1]) / l) * r || 0], d = l < r ? [r, 0] : u; this.colliders.push({ ring: ([[-1, -1, bajo], [-1, 1, bajo], [1, 1, c], [1, -1, c]] as [number, number, number[]][]).map(([i, j, p]) => this.at([p[0] + d[0] * i - d[1] * j, p[1] + d[1] * i + d[0] * j])), top: this.up(Math.min(z, alto[2] + r)) }); } return this;
  }
}
const rect = (x: number, y: number, w: number, d: number): Ring => [[x - w / 2, y - d / 2], [x + w / 2, y - d / 2], [x + w / 2, y + d / 2], [x - w / 2, y + d / 2]];
const circle = (x: number, y: number, r: number, sides: number, ry = r): Ring => Array.from({ length: sides }, (_, i) => { const a = ((i + 0.5) / sides) * Math.PI * 2; return [x + Math.cos(a) * r, y + Math.sin(a) * ry]; });
const wedge = (x: number, y: number, r0: number, r1: number, a0: number, a1: number, n = 5): Ring => [...Array.from({ length: n + 1 }, (_, i): Point => { const a = a0 + ((a1 - a0) * i) / n; return [x + Math.cos(a) * r1, y + Math.sin(a) * r1]; }), ...Array.from({ length: n + 1 }, (_, i): Point => { const a = a1 - ((a1 - a0) * i) / n; return [x + Math.cos(a) * r0, y + Math.sin(a) * r0]; })];

export function beam(solid: Solid, p: number[], q: number[], r: number, color: string) {
  const d = [q[0] - p[0], q[1] - p[1], q[2] - p[2]], size = Math.hypot(...d) || 1, u = d.map((v) => v / size);
  const side = Math.abs(u[2]) > 0.95 ? [1, 0, 0] : [u[1], -u[0], 0], n = Math.hypot(...side), a = side.map((v) => (v / n) * r), b = [u[1] * a[2] - u[2] * a[1], u[2] * a[0] - u[0] * a[2], u[0] * a[1] - u[1] * a[0]];
  const ring = [[1, 1], [-1, 1], [-1, -1], [1, -1]].map(([i, j]) => [a[0] * i + b[0] * j, a[1] * i + b[1] * j, a[2] * i + b[2] * j]);
  ring.forEach((e, i) => { const f = ring[(i + 1) % 4]; solid.quad([[p[0] + e[0], p[1] + e[1], p[2] + e[2]], [p[0] + f[0], p[1] + f[1], p[2] + f[2]], [q[0] + f[0], q[1] + f[1], q[2] + f[2]], [q[0] + e[0], q[1] + e[1], q[2] + e[2]]], tone(color)); });
}

/** Iglesia de una nave con la fachada hacia −y; una o dos torres. */
const church = (k: Kit, w: number, d: number, h: number, wall: string, roof: string, towers: 1 | 2, spire = 1.4) => {
  const nave = h * 0.42, t = w * 0.26;
  k.box(0, 2, w * 0.74, d - 6, nave, wall, 0, 0).gable(0, 2, w * 0.76, d - 5, nave, 0.9, roof);
  for (const x of towers === 2 ? [-w / 2 + t / 2, w / 2 - t / 2] : [0]) k.box(x, -d / 2 + t / 2 + 0.5, t, t, h * 0.68, wall).taper(rect(x, -d / 2 + t / 2 + 0.5, t * 1.08, t * 1.08), h * 0.68, [[0.7, h * 0.08 * spire], [0.01, h * 0.32]], roof);
  const front = d / 2 - 0.5; for (const x of towers === 2 ? [-w / 2 + t / 2, w / 2 - t / 2] : [0]) { const c = d / 2 - t / 2 - 0.5; k.opening(0, x, front, h * 0.48, t * 0.42, h * 0.15, wall).opening(0, x, front, h * 0.28, t * 0.3, h * 0.1, wall); for (const s of [1, 3] as const) { const y = -c; k.opening(s, s === 1 ? y : -y, (s === 1 ? x : -x) + t / 2, h * 0.48, t * 0.42, h * 0.15, wall); } }
  k.opening(0, 0, towers === 2 ? d / 2 - 5 : front, 0, Math.min(3.6, t * 0.6), Math.min(5.4, nave * 0.62), wall, '#4a2f1f'); const bays = Math.max(3, Math.round(d / 7)); for (const s of [1, 3] as const) for (let i = 0; i < bays; i++) k.opening(s, ((i + 0.5) / bays - 0.5) * (d - 10) + (s === 1 ? 3 : -3), w * 0.37, nave * 0.3, 1.5, nave * 0.5, wall, '#33424a');
};
const market = (k: Kit, w: number, d: number, h: number, color: string) => { k.box(0, 0, w, d, h * 0.55, color, 0, 5, C.concrete); const n = Math.max(2, Math.round(w / 14)); k.row(n, w / n, (x) => k.arch(x, 0, w / n - 0.6, d - 2, h * 0.42, C.paper, true, h * 0.55)); };
const portal = (k: Kit, w: number, d: number, h: number) => { const long = d >= w; k.row(3, (long ? w : d) / 3, (o) => { if (long) k.arch(o, 0, w / 3 - 3, d, h * 0.34, C.red, true, h * 0.58); else k.arch(0, o, w, d / 3 - 3, h * 0.34, C.red, false, h * 0.58); k.row(5, (long ? d : w) / 5.5, (p) => k.box(long ? o : p, long ? p : o, 0.8, 0.8, h * 0.6, C.steel)); if (long) k.box(o, 0, 3.6, d * 0.94, 1, C.concrete); else k.box(0, o, w * 0.94, 3.6, 1, C.concrete); }); };
const tower = (k: Kit, w: number, d: number, h: number, color: string, facade: Facade = 3) => { k.box(0, 0, w, d, 7, C.concrete, 0, 5).box(0, 0, w * 0.86, d * 0.86, h - 11, color, 7, facade).box(0, 0, w * 0.6, d * 0.6, 4, C.dark, h - 4); };
const deck = (k: Kit) => { k.cylinder(0, 0, 5, 0.6, C.wood, 0.4, 0, 12); for (let i = 0; i < 10; i++) { const a = (i / 10) * Math.PI * 2; k.box(Math.cos(a) * 4.7, Math.sin(a) * 4.7, 0.2, 0.2, 1.1, C.dark, 1); } };
const wheel = (k: Kit, x: number, y: number, r: number, color: string) => { const hub = r + 5; for (const s of [-2, 2]) { k.beam([x - r * 0.5, y + s, 0], [x, y + s, hub], 0.5, C.white).beam([x + r * 0.5, y + s, 0], [x, y + s, hub], 0.5, C.white); } const n = 18; for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2, b = ((i + 1) / n) * Math.PI * 2; const p: [number, number, number] = [x + Math.cos(a) * r, y, hub + Math.sin(a) * r]; k.beam(p, [x + Math.cos(b) * r, y, hub + Math.sin(b) * r], 0.45, color); if (i % 2 === 0) k.beam([x, y, hub], p, 0.16, C.white); k.box(p[0], y, 2.2, 2.4, 2.2, [C.red, C.yellow, C.green, '#4f86b8'][i % 4], p[2] - 2.6); } };

/** Atrio de la Catedral: explanada a la altura de las puertas y gradas que se pierden en la loma de la Plaza. Medidas en metros del mundo. */
const ATRIO = { vuelo: 6, huella: 0.36, alza: 0.155, gradas: 15 };
const atrio = (k: Kit, w: number, d: number) => {
  const e = k.place.escala ?? 1, { vuelo, huella, alza, gradas } = ATRIO, x0 = -w / 2 - vuelo / e, m = d / 2 + 1.5, t = huella / e, r = alza / e, hondo = -3 / e, tono = '#b7aa92';
  const x1 = -w / 2 + 2; k.box((x0 + x1) / 2, 0, x1 - x0, d + 3, 0.02, tono);
  for (let i = 0; i < gradas; i++) {
    const x = x0 - i * t, z = -i * r, luz = 0.97 + 0.05 * Math.sin(i * 2.3);
    k.cara([[x, m, z], [x, -m, z], [x, -m, z - r], [x, m, z - r]], tono, 0.8).cara([[x - t, -m, z - r], [x, -m, z - r], [x, m, z - r], [x - t, m, z - r]], tono, luz);
    k.cara([[x - t, -m, hondo], [x, -m, hondo], [x, -m, z - r], [x - t, -m, z - r]], tono, 0.86).cara([[x, m, hondo], [x - t, m, hondo], [x - t, m, z - r], [x, m, z - r]], tono, 0.86);
  }
};
/** El piso que se camina sobre ese atrio. */
const pisoDelAtrio = (place: Place, z: number, terreno: Plan['terrain']) => {
  const a = (place.giro * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a), [w, d] = place.planta!, m = d / 2 + 1.5 * (place.escala ?? 1), borde = -w / 2 - ATRIO.vuelo, pie = borde - ATRIO.gradas * ATRIO.huella;
  // La losa de la Plaza va 24 cm sobre el terreno: con la misma alza, la primera grada empalma sin escalón invisible.
  const alza = 0.24; return { alza, en(x: number, y: number) {
    const X = x - place.pos[0], Y = y - place.pos[1]; if (Math.abs(X) + Math.abs(Y) > w + d) return undefined;
    const u = X * c - Y * s, v = X * s + Y * c; if (u < pie || u > -w / 2 + 7 || Math.abs(v) > m) return undefined;
    const h = z + 0.03 - (Math.max(0, borde - u) / ATRIO.huella) * ATRIO.alza - alza; return h > terreno.crudo(x, y) ? h : undefined;
  } };
};

const HEROES: Record<string, (k: Kit, w: number, d: number, h: number) => void> = {
  'plaza-bolivar': (k) => { k.box(0, 0, 9, 9, 1.4, C.stone).box(0, 0, 3.4, 3.4, 3, C.stone, 1.4).box(0, 0, 4.2, 4.2, 0.4, C.stone, 4.4); },
  // Catedral: frente al occidente con tres portadas, dos torres de campanas y cúpula sobre el crucero.
  'catedral-primada': (k, w, d, h) => {
    const s = C.stone, X = w / 2, f = 1.5; k.box(3, 0, w - 12, d * 0.5, 17, s).gable(3, 0, w - 11, d * 0.52, 17, 0.5, C.teja).box(4, 0, w - 16, d - 2, 10, s, 0, 0, C.teja).box(-X + 4 + f, 0, 6, d - 18, 14.5, s).box(-X + 4 + f, 0, 5, d * 0.36, 5, s, 14.5);
    k.taper([[-X + 1 + f, -d * 0.19], [-X + 7 + f, -d * 0.19], [-X + 7 + f, d * 0.19], [-X + 1 + f, d * 0.19]], 19.5, [[0.5, 1.6], [0.01, 2.9]], s);
    for (const y of [-d / 2 + 5, d / 2 - 5]) {
      k.box(-X + 5.4, y, 10, 10, 15, s).box(-X + 5.4, y, 10.8, 10.8, 0.7, C.paper, 15).box(-X + 5.4, y, 8.6, 8.6, 9.5, s, 15.7).box(-X + 5.4, y, 9.4, 9.4, 0.6, C.paper, 25.2).cylinder(-X + 5.4, y, 3.7, 5.2, s, 25.8, 0, 8).dome(-X + 5.4, y, 3.9, 31, C.dark, 1.15, 12).cylinder(-X + 5.4, y, 0.8, 1.8, s, 35.2, 0, 8).cone(-X + 5.4, y, 0.9, 2.2, 37, C.dark).beam([-X + 5.4, y, 38.8], [-X + 5.4, y, h + 1], 0.09, C.yellow);
      for (const face of [0, 1, 2, 3] as const) { const u = [-X + 5.4, y, X - 5.4, -y][face], out = [-y, -X + 5.4, y, X - 5.4][face]; k.opening(face, u, out + 4.3, 17.4, 2.5, 6, C.paper); if (face === 3) k.opening(3, u, out + 5, 0.3, 2.5, 5, C.paper, '#4a2f1f').opening(3, u, out + 5, 8.6, 1.7, 3.6, C.paper, '#33424a'); }
    }
    for (const y of [-7, 0, 7]) k.opening(3, -y, X - 1 - f, 0.3, y ? 2.6 : 3.6, y ? 5.2 : 7, C.paper, '#4a2f1f'); for (const y of [-7, 7]) k.opening(3, -y, X - 1 - f, 8.4, 1.8, 3.6, C.paper, '#33424a'); k.opening(3, 0, X - 1 - f, 9, 2.4, 4, C.paper, '#33424a');
    for (const y of [-10.4, -3.7, 3.7, 10.4]) k.column(-X + f + 0.3, y, 0.55, 14, C.paper); atrio(k, w, d);
    k.cylinder(X * 0.36, 0, 6, 6, s, 20, 0, 16).dome(X * 0.36, 0, 6.3, 26, C.dark, 1, 18).cylinder(X * 0.36, 0, 1.2, 2.4, s, 32, 0, 8).cone(X * 0.36, 0, 1.4, 2, 34.4, C.dark);
    for (const face of [0, 2] as const) for (let i = 0; i < 6; i++) k.opening(face, (face ? -1 : 1) * (-X + 16 + i * ((w - 26) / 5)), d / 2 - 1, 2.6, 1.8, 4.6, C.paper, '#33424a');
  },
  'palacio-justicia': (k, w, d, h) => { k.box(0, 0, w, d, h * 0.7, '#d5bd8f', 0, 2).box(0, 2, w * 0.72, d * 0.7, h * 0.3, '#d5bd8f', h * 0.7, 2).box(0, -d / 2 - 1, w * 0.3, 3, h * 0.55, '#c9b083'); },
  'casa-narino': (k, w, d, h) => { k.box(0, 0, w, d * 0.7, h * 0.72, C.paper, 0, 1, C.teja).box(0, d * 0.38, w * 0.34, 8, h * 0.8, C.paper).row(6, 4, (x) => k.cylinder(x, d * 0.48, 0.8, h * 0.62, C.white, 0, 0, 8)); },
  observatorio: (k, w, _d, h) => { k.cylinder(0, 0, w * 0.46, h * 0.82, C.white, 0, 1, 8).cylinder(0, 0, w * 0.28, h * 0.2, C.white, h * 0.8, 0, 8).dome(0, 0, w * 0.27, h, C.copper, 0.8, 8); },
  'santuario-carmen': (k, w, d, h) => { const n = 9; for (let i = 0; i < n; i++) k.box(0, 2, w * 0.7, d - 6, 1.7, i % 2 ? C.white : '#b3302c', i * 1.7); k.gable(0, 2, w * 0.72, d - 5, n * 1.7, 1, '#8b3b34'); for (let i = 0; i < 13; i++) k.box(0, -d / 2 + 4.5, 8 - i * 0.12, 8 - i * 0.12, 1.7, i % 2 ? C.white : '#b3302c', i * 1.7); k.cone(0, -d / 2 + 4.5, 5, h - 22, 22, '#b3302c'); for (const x of [-7, 7]) for (let i = 0; i < 4; i++) k.box(x, d * (i / 4 - 0.35), 1.2, 1.2, 18, C.white).cone(x, d * (i / 4 - 0.35), 0.9, 3, 18, '#b3302c', 6); },
  'chorro-quevedo': (k) => { k.cylinder(0, 0, 4.2, 0.9, C.stone, 0, 0, 12).cylinder(0, 0, 0.7, 3, C.stone, 0.9, 0, 8).box(-10, 8, 6, 9, 5, C.white).gable(-10, 8, 6.8, 10, 5, 0.9, C.teja).box(-10, 3.2, 3, 1.4, 8, C.white); },
  // La casona la levanta `piezas/manzanas.ts`; aquí solo queda el bulto que no deja pasar.
  'museo-botero': (k, w, d, h) => { k.bulto(rect(0, 0, w, d), h); },
  // Luis Ángel Arango: cuerpos largos de piedra clara, uno corrido sobre otro, y el tambor de la sala de conciertos.
  'luis-angel-arango': (k, w, d) => {
    const s = '#d6c6a0', t = '#bdb5a4'; k.box(0, 0, w, d, 4.6, '#c9b88f', 0, 5, t).box(0, 0, w + 1, d + 1, 0.5, C.paper, 4.6).box(0, 0, w * 0.97, d * 0.97, 5.4, s, 5.1, 2, t).box(0, 0, w + 0.4, d + 0.4, 0.6, C.paper, 10.5).box(-w * 0.14, d * 0.12, w * 0.62, d * 0.62, 3.8, '#cbbb94', 11.1, 3, t).box(-w * 0.14, d * 0.12, w * 0.65, d * 0.65, 0.5, C.paper, 14.9).cylinder(w * 0.3, -d * 0.26, 7.4, 5, '#b98a62', 11.1, 0, 24).cylinder(w * 0.3, -d * 0.26, 7.8, 0.5, C.paper, 16.1, 0, 24);
    for (const x of [-0.42, -0.14, 0.14, 0.42]) for (const y of [-1, 1]) k.box(x * w, (y * d) / 2 + y * 0.3, 1.1, 0.9, 10.5, C.paper);
  },
  // García Márquez: Salmona abrió el ladrillo en círculos para enmarcar la Catedral y los cerros.
  'gabriel-garcia': (k, w, d, h) => {
    const b = '#b8623f', t = '#cf9a78'; k.prism(wedge(0, 0, w * 0.32, w * 0.49, 0.75, 5.5, 26), 0, h * 0.5, b, 2, t).prism(wedge(0, 0, w * 0.31, w * 0.5, 0.72, 5.53, 26), h * 0.5, 0.5, C.paper).prism(wedge(0, 0, w * 0.4, w * 0.49, 2.2, 5.2, 18), h * 0.5 + 0.5, h * 0.3, b, 2, t).cylinder(w * 0.27, -d * 0.24, w * 0.15, h * 0.92, b, 0, 0, 22).cylinder(w * 0.27, -d * 0.24, w * 0.16, 0.5, C.paper, h * 0.92, 0, 22).cylinder(0, 0, w * 0.16, 0.45, C.paper, 0, 0, 26).cylinder(0, 0, w * 0.15, 0.06, '#86a9ad', 0.42, 0, 26);
    for (let i = 0; i < 22; i++) { const a = 0.85 + (i / 21) * 4.5; k.box(Math.cos(a) * w * 0.29, Math.sin(a) * w * 0.29, 0.55, 0.55, h * 0.46, C.paper); }
  },
  'museo-oro': (k, w, d, h) => { k.box(0, 0, w * 0.8, d * 0.8, h * 0.4, C.dark, 0, 5).box(0, 0, w, d, h * 0.56, C.white, h * 0.4, 0).box(0, -d / 2 - 0.1, w * 0.5, 0.4, h * 0.2, C.yellow, h * 0.58); },
  'eje-ambiental': () => {},
  'torres-parque': (k, w, d, h) => { for (const [x, y, turn, top] of [[-w * 0.27, d * 0.2, 0.2, h * 0.72], [w * 0.05, -d * 0.04, 0.9, h], [w * 0.3, -d * 0.3, 1.7, h * 0.55]] as const) for (let i = 0; i < 7; i++) { const a = turn + i * 0.34; k.prism(wedge(x - Math.cos(turn + 1) * 12, y - Math.sin(turn + 1) * 12, 12, 23, a, a + 0.35, 2), 0, top * (0.38 + 0.62 * Math.sin(((i + 1) / 8) * Math.PI * 0.72)), '#b0532f', 2, '#8d4128'); } },
  planetario: (k, w, d, h) => { k.box(0, 0, w, d, h * 0.45, C.concrete, 0, 5).dome(0, 0, w * 0.38, h * 0.45, C.white, 0.72, 18); },
  'museo-nacional': (k, w, d, h) => { const s = '#b9a98a'; k.box(0, 0, w, d * 0.26, h * 0.7, s, 0, 1).gable(0, 0, w + 1, d * 0.27, h * 0.7, 0.6, C.teja).box(0, 0, w * 0.26, d, h * 0.7, s, 0, 1).gable(0, 0, w * 0.27, d + 1, h * 0.7, 0.6, C.teja).cylinder(0, 0, w * 0.17, h * 0.88, s, 0, 0, 8).dome(0, 0, w * 0.17, h * 0.88, C.teja, 0.7, 8); for (const x of [-1, 1]) for (const y of [-1, 1]) k.box(x * w * 0.42, y * d * 0.42, w * 0.13, d * 0.13, 5, s); },
  monserrate: (k, w, d, h) => { church(k, w * 0.62, d + 6, h, C.white, '#7a4a3a', 1, 1); k.box(-w * 0.42, 3, 8, 14, 5, C.white, 0, 1).gable(-w * 0.42, 3, 9, 15, 5, 0.6, C.teja).box(0, 0, w + 7, d + 13, 0.5, C.stone); for (const s of [-1, 1]) for (const o of [-1, 1]) k.box(o * (w + 14) / 4, s * (d + 12.4) / 2, w / 2, 0.6, 0.9, C.white, 0.5).box(s * (w + 6.4) / 2, s * 5, 0.6, d + 2, 0.9, C.white, 0.5); },
  guadalupe: (k, _w, _d, h) => { k.box(0, 0, 9, 9, 4, C.concrete).taper(circle(0, 0, 2.6, 8), 4, [[0.8, 5], [0.55, 9.5], [0.62, 11], [0.3, 12.4], [0.35, 13.6], [0.01, h - 3.4]], C.white).beam([-3.6, 0, 13.6], [3.6, 0, 13.6], 0.55, C.white).box(12, 4, 9, 14, 6, C.white).gable(12, 4, 10, 15, 6, 0.8, C.teja); },
  funicular: (k, w, d, h) => { k.box(0, 0, w, d, h * 0.62, C.stone, 0, 1).gable(0, 0, w + 2, d + 2, h * 0.62, 0.5, C.teja, 0.2).box(w * 0.3, d * 0.2, 7, 7, h * 1.2, C.stone).cone(w * 0.3, d * 0.2, 5.4, 4, h * 1.2, C.teja, 4); },
  'san-victorino': (k) => { for (let i = 0; i < 8; i++) { const a = i * 0.8; k.beam([Math.cos(a) * 2, Math.sin(a) * 2, 0], [Math.cos(a) * 6, Math.sin(a) * 6, 6 + (i % 3) * 2], 0.7, C.red); } },
  'estacion-sabana': (k, w, d, h) => { k.box(0, 0, w, d * 0.5, h * 0.7, C.stone, 0, 1).box(0, -d * 0.2, w * 0.26, d * 0.44, h * 0.82, C.stone, 0, 1).gable(0, -d * 0.2, w * 0.28, d * 0.46, h * 0.82, 0.4, C.dark).arch(0, d * 0.34, w * 0.94, d * 0.3, h * 0.45, C.steel, false, h * 0.3); },
  'voto-nacional': (k, w, d, h) => { church(k, w, d, h, '#cdbf9f', C.teja, 2, 1); k.cylinder(0, d * 0.22, w * 0.26, 6, '#cdbf9f', h * 0.45, 0, 12).dome(0, d * 0.22, w * 0.27, h * 0.45 + 6, C.copper, 1.1, 12); },
  lourdes: (k, w, d, h) => { church(k, w, d, h, '#cfae7d', '#6e6a68', 1, 2.2); for (let i = 0; i < 5; i++) for (const s of [-1, 1]) k.box(s * w * 0.42, d * (i / 5 - 0.3), 1.6, 1.2, h * 0.36, '#cfae7d').cone(s * w * 0.42, d * (i / 5 - 0.3), 1, 3, h * 0.36, '#cfae7d', 4); },
  'veinte-julio': (k, w, d, h) => { k.box(0, 0, w * 0.7, d * 0.9, h * 0.5, C.white, 0, 1).gable(0, 0, w * 0.74, d * 0.94, h * 0.5, 0.35, '#c7bfae').box(-w * 0.42, -d * 0.36, 5, 5, h, C.white).cone(-w * 0.42, -d * 0.36, 4, 4, h, C.teja, 4).box(0, -d * 0.46, w * 0.7, 1, h * 0.62, C.white); },
  'el-campin': (k, w, d, h) => { stadium(k, w, d, h, '#cdc6b8'); for (const x of [-1, 1]) for (const y of [-1, 1]) k.beam([x * w * 0.46, y * d * 0.46, 0], [x * w * 0.42, y * d * 0.42, h + 12], 0.7, C.steel).box(x * w * 0.42, y * d * 0.42, 6, 2, 3, C.white, h + 11); },
  'estadio-techo': (k, w, d, h) => { for (const s of [-1, 1]) k.box(0, s * d * 0.42, w * 0.8, 5, h * 0.6, C.concrete).box(0, s * d * 0.46, w * 0.82, 7, 0.8, C.red, h); k.box(0, 0, w * 0.8, d * 0.6, 0.3, '#6fa152'); },
  'movistar-arena': (k, w, d, h) => { k.cylinder(0, 0, w * 0.48, h * 0.5, '#6b7780', 0, 3, 20, d * 0.48).taper(circle(0, 0, w * 0.5, 20, d * 0.5), h * 0.5, [[0.8, h * 0.28], [0.45, h * 0.44], [0.01, h * 0.5]], '#c9ced0'); },
  'virgilio-barco': (k, w, _d, h) => { k.prism(wedge(0, 0, w * 0.32, w * 0.46, 0.4, 4.9, 16), 0, h * 0.62, C.brick, 2, '#c08a68').prism(wedge(4, 2, w * 0.14, w * 0.28, -1.5, 2.6, 12), 0, h * 0.86, C.brick, 2, '#c08a68').cylinder(2, 0, w * 0.12, h, C.brick, 0, 0, 16).prism(wedge(0, 0, w * 0.48, w * 0.5, 3.4, 6.6, 14), 0, 2.4, C.brick); },
  'jardin-botanico': (k, w, d, h) => { k.row(3, w / 3.2, (x, i) => { const r = [9, 12, 8][i]; k.cylinder(x, i === 1 ? 4 : -2, r, 2, C.white, 0, 0, 16).dome(x, i === 1 ? 4 : -2, r, 2, '#9fc7bd', (h - 2) / 12, 16); }); },
  maloka: (k, w, d, h) => { k.box(0, 0, w, d, 1, C.concrete).dome(-w * 0.16, 0, w * 0.3, 1, C.steel, 0.9, 16).taper(rect(w * 0.28, -d * 0.1, 13, 13), 1, [[0.01, 10]], C.glass); },
  'salitre-magico': (k, w, d, h) => { wheel(k, -w * 0.24, 0, h * 0.42, C.red); coaster(k, w * 0.2, 0, w * 0.27, d * 0.38, h * 0.5, C.yellow); k.cylinder(w * 0.02, -d * 0.36, 5, 4, C.white, 0, 0, 12).cone(w * 0.02, -d * 0.36, 6, 4, 4, C.red, 12); },
  'mundo-aventura': (k, w, d, h) => { wheel(k, -w * 0.26, 0, h * 0.4, '#4f86b8'); k.box(w * 0.05, 4, 3, 3, h, C.steel).box(w * 0.05, 4, 7, 7, 2.4, C.yellow, h * 0.6); coaster(k, w * 0.28, 0, w * 0.18, d * 0.36, h * 0.44, C.red); },
  corferias: (k, w, d, h) => { k.row(4, w / 4, (x, i) => k.box(x, 0, w / 4 - 2, d * 0.84, h * 0.6, C.concrete, 0, 4).arch(x, 0, w / 4 - 2, d * 0.84, h * 0.34, [C.white, C.paper][i % 2], true, h * 0.6)); k.row(9, w / 9.4, (x, i) => k.beam([x, -d * 0.48, 0], [x, -d * 0.48, h], 0.16, C.steel).box(x + 1.4, -d * 0.48, 2.6, 0.2, 1.8, [C.red, C.yellow, '#3d6ea8', C.green][i % 4], h - 2.2)); },
  'el-dorado': (k, w, d, h) => { k.box(w * 0.12, 0, w * 0.5, d, h * 0.62, '#9fb0b6', 0, 3).row(8, d / 8, (y) => k.arch(w * 0.1, y, w * 0.72, d / 8 - 0.4, h * 0.3, C.white, false, h * 0.62)); for (const y of [-d * 0.3, d * 0.3]) k.box(-w * 0.5, y, w * 0.9, 12, 8, '#a9b7bb', 0, 3, C.white); for (const [x, y] of [[-w * 0.6, -d * 0.12], [-w * 0.6, d * 0.12], [-w * 0.75, -d * 0.44], [-w * 0.75, d * 0.46]] as Point[]) plane(k, x, y, 1); },
  'torre-control': (k, w, _d, h) => { k.taper(circle(0, 0, 4.4, 10), 0, [[0.72, h * 0.72]], C.white).cylinder(0, 0, w * 0.5, 3, C.concrete, h * 0.72, 0, 10).taper(circle(0, 0, w * 0.4, 10), h * 0.72 + 3, [[1.22, 6]], '#4f6470').cylinder(0, 0, w * 0.5, 1.6, C.white, h * 0.72 + 9, 0, 10).beam([0, 0, h - 5], [0, 0, h + 6], 0.3, C.red); },
  hangares: (k, w, d, h) => { k.row(3, d / 3, (y, i) => k.arch(0, y, w, d / 3 - 6, h, ['#b9c2c2', '#a5b2b6', '#c6c2b2'][i], false)); plane(k, -w * 0.95, 0, 0.9); },
  helipuerto: (k) => { k.cylinder(0, 0, 13, 0.7, '#5d6167', 0, 0, 20).cylinder(0, 0, 10, 0.1, C.white, 0.7, 0, 20).cylinder(0, 0, 9, 0.12, '#5d6167', 0.72, 0, 20).box(-2.6, 0, 1.4, 9, 0.12, C.white, 0.8).box(2.6, 0, 1.4, 9, 0.12, C.white, 0.8).box(0, 0, 4, 1.4, 0.12, C.white, 0.8); helicopter(k, 0, 0); },
  banderas: (k, w, _d, h) => { k.cylinder(0, 0, w * 0.46, 0.8, '#7fa35a', 0, 0, 20); for (let i = 0; i < 16; i++) { const a = (i / 16) * Math.PI * 2, x = Math.cos(a) * w * 0.4, y = Math.sin(a) * w * 0.4; k.beam([x, y, 0], [x, y, h], 0.22, C.white).box(x + 1.7, y, 3, 0.2, 2, [C.yellow, '#3d6ea8', C.red, C.green][i % 4], h - 2.4); } k.cylinder(0, 0, 3, 3, C.stone, 0, 0, 8); },
  heroes: (k) => { k.box(0, 0, 14, 8, 1, C.stone).box(-3, 0, 3, 4, 9, C.stone, 1).box(3, 0, 3, 4, 6, C.stone, 1); },
  transmicable: (k, w, d, h) => { k.box(0, 0, w, d * 0.6, 4, C.concrete, 0, 5).arch(0, 0, w, d * 0.8, h * 0.6, C.red, false, 4); },
  'puente-guadua': (k, w, d, h) => { for (const x of [-1, 1]) { for (let i = 0; i < 9; i++) { const y = (i / 8 - 0.5) * d, z = 6 + Math.sin((i / 8) * Math.PI) * 3, y2 = ((i + 1) / 8 - 0.5) * d, z2 = 6 + Math.sin(((i + 1) / 8) * Math.PI) * 3; if (i < 8) k.beam([x * w * 0.18, y, z], [x * w * 0.18, y2, z2], 0.4, C.bamboo); k.beam([x * w * 0.18, y, z], [x * w * 0.18, y, z + 4], 0.2, C.bamboo); } k.beam([x * w * 0.2, -d / 2, 0], [x * w * 0.2, -d / 4, 8], 0.45, C.bamboo).beam([x * w * 0.2, d / 2, 0], [x * w * 0.2, d / 4, 8], 0.45, C.bamboo); } k.gable(0, 0, w * 0.6, d, h - 1.4, 0.6, '#8b6a3f', 1); },
  'puente-comun': (k, w, d, h) => { for (const x of [-w / 2, w / 2]) k.box(x, 0, 1, d, 1.4, C.stone, 1.2); for (let i = -2; i <= 2; i++) k.box(0, i * d * 0.19, w + 3, 3, 2.9, C.stone, -3); for (const x of [-1, 1]) for (const y of [-1, 1]) k.taper(rect(x * w * 0.5, y * d * 0.5, 2, 2), 0, [[0.9, h * 0.7], [0.01, h]], C.stone); },
  'palo-ahorcado': (k) => { k.beam([0, 0, -1], [0.6, 0.3, 7], 0.5, '#8a7558').beam([0.6, 0.3, 6], [3, 0.6, 10], 0.3, '#8a7558').beam([0.6, 0.3, 6.4], [-1.8, 1, 10.4], 0.3, '#8a7558').dome(3, 0.6, 3, 9, '#5d7f4d', 0.7, 7).dome(-2, 1, 3.2, 9.6, '#64874f', 0.7, 7).dome(0.6, 0, 2.6, 11, '#6d8f55', 0.8, 7); },
  'cerro-cable': (k, _w, _d, h) => { for (const [x, y, z] of [[0, 0, h], [14, 6, h * 0.8], [-12, -8, h * 0.66]] as const) for (let i = 0; i < 6; i++) k.beam([x, y, (z * i) / 6], [x, y, (z * (i + 1)) / 6], 0.9 - i * 0.1, i % 2 ? C.white : C.red); k.box(6, -4, 9, 6, 4, C.concrete); },
  'parque-nacional': (k, _w, _d, h) => { k.box(0, 0, 7, 7, 3, C.brick).box(0, 0, 4, 4, h - 6, C.brick, 3).box(0, 0, 4.6, 4.6, 3, C.stone, h - 6).taper(rect(0, 0, 5, 5), h - 3, [[0.01, 4]], C.teja); },
  'simon-bolivar': (k, _w, _d, h) => { k.box(-60, -30, 30, 16, 2, C.stone).row(5, 6, (x) => k.box(x - 60, -36, 1.4, 1.4, h - 3, C.white, 2)).box(-60, -36, 32, 3, 1.4, C.white, h - 1); },
  'salto-tequendama': (k) => { k.box(24, 18, 22, 16, 11, C.paper, 0, 1).taper(rect(24, 18, 23, 17), 11, [[0.6, 6]], '#6f5a4c').cylinder(13, 10, 4, 15, C.paper, 0, 1, 8).cone(13, 10, 4.6, 7, 15, '#6f5a4c').box(4, 0, 12, 5, 0.8, C.wood, 0); },
  'cementerio-central': (k, w, d, h) => { k.prism(wedge(0, 0, w * 0.3, w * 0.36, 0, Math.PI * 1.98, 26).map(([x, y]) => [x, y * (d / w)]), 0, 5, C.white, 0, C.teja).box(0, 2, 10, 16, h * 0.7, C.white).gable(0, 2, 11, 17, h * 0.7, 0.7, C.dark).box(0, -d * 0.44, w * 0.5, 4, 6, C.white).box(0, -d * 0.44, 9, 5, h, C.stone); for (let i = 0; i < 26; i++) k.box(Math.cos(i * 2.4) * (9 + (i % 5) * 3), Math.sin(i * 2.4) * (6 + (i % 4) * 2.4), 1.4, 1.4, 1.6 + (i % 3), C.paper); },
  'san-juan-dios': (k, w, d, h) => { for (const y of [-d * 0.32, 0, d * 0.32]) k.box(-w * 0.22, y, w * 0.42, 9, h * 0.55, '#c9b28c', 0, 1).gable(-w * 0.22, y, w * 0.43, 10, h * 0.55, 0.7, C.teja); k.box(w * 0.26, 0, 13, d * 0.7, h * 0.6, '#c9b28c', 0, 1).gable(w * 0.26, 0, 14, d * 0.72, h * 0.6, 0.6, C.teja).box(w * 0.26, 0, 5, 5, h, '#c9b28c').cone(w * 0.26, 0, 4, 4, h, C.dark, 4); },
  'distrito-graffiti': (k) => { ['#e4572e', '#2a9d8f', '#f2b134', '#7b4fa3', '#e76f8a', '#2f6fb2'].forEach((c, i) => k.box((i - 2.5) * 11, (i % 2) * 7 - 3, 9.6, 1, 6 + (i % 3), c)); },
  cuan: (k, w, d, h) => { for (const [x, y, a, b, z] of [[-w * 0.3, 0, 10, d * 0.9, h], [w * 0.02, d * 0.26, 9, d * 0.44, h * 0.8], [w * 0.3, -d * 0.06, 10, d * 0.84, h]] as const) { for (let i = -2; i <= 2; i++) k.box(x, y + (i * b) / 5, 1, 1, 3.4, C.concrete); k.box(x, y, a, b, z - 3.4, C.paper, 3.4, 2); } },
  'peaje-andes': (k, w, d, h) => { k.box(0, 0, w, d, 1, C.white, h - 1).row(6, w / 6, (x) => k.box(x, 0, 1.4, d * 0.7, h - 1, C.yellow)); },
  invernaderos: () => {},
  'obelisco-martires': (k) => { k.box(0, 0, 9, 9, 0.6, C.stone).box(0, 0, 6.4, 6.4, 0.6, C.stone, 0.6).box(0, 0, 3.6, 3.6, 3.4, C.stone, 1.2).box(0, 0, 4.2, 4.2, 0.4, C.white, 4.6).taper(rect(0, 0, 2.3, 2.3), 5, [[0.62, 11.6], [0.01, 13.2]], C.stone); for (const [x, y] of [[-4, -4], [4, -4], [4, 4], [-4, 4]]) k.box(x, y, 0.8, 0.8, 1.3, C.stone, 0.6); },
  'parque-kennedy-cayetano': (k, w, d, h) => { k.cylinder(0, 0, w * 0.48, h * 0.44, '#d9d3c5', 0, 2, 28).cylinder(0, 0, w * 0.5, 1.2, C.white, h * 0.44, 0, 28).dome(0, 0, w * 0.49, h * 0.5, '#ece8dd', 0.46, 28); for (let i = 0; i < 14; i++) { const a = (i / 14) * Math.PI * 2; k.box(Math.cos(a) * w * 0.5, Math.sin(a) * w * 0.5, 1.5, 1.5, h * 0.5, '#c5502f'); } },
  'mirador-aviones': (k) => { ['#c5362c', '#4f86b8', '#e7b73a', '#efeadb', '#5d8a55'].forEach((c, i) => k.box((i - 2) * 4, 0, 1.9, 4.2, 0.9, c, 0.4).box((i - 2) * 4, -0.2, 1.7, 2.2, 0.7, '#38424a', 1.3)); },
  autoconstruida: (k, w, d, h) => { k.box(0, 0, w * 0.8, d * 0.8, h * 0.34, C.brick, 0, 5).box(2, 1, w * 0.7, d * 0.7, h * 0.3, '#e3a24f', h * 0.34, 1).box(-1, -1, w * 0.6, d * 0.6, h * 0.3, '#6fa7a0', h * 0.64, 1); },
  'templete-periodistas': (k, _w, _d, h) => { k.cylinder(0, 0, 5, 0.9, C.stone, 0, 0, 12); for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2; k.cylinder(Math.cos(a) * 3.8, Math.sin(a) * 3.8, 0.4, h * 0.55, C.stone, 0.9, 0, 6); } k.cylinder(0, 0, 4.6, 0.9, C.stone, h * 0.6, 0, 12).dome(0, 0, 4, h * 0.66, C.stone, 0.8, 12); },
  'media-torta': (k, w) => { for (let i = 0; i < 6; i++) k.prism(wedge(0, -8, 9 + i * 3, 12 + i * 3, 0.35, 2.8, 12), 0, 1 + i * 1.1, C.concrete); k.box(0, -14, 16, 7, 1.2, C.wood).arch(0, -16, 18, 6, 8, C.white, true); void w; },
  'estacion-usaquen': (k, w, d, h) => station(k, w, d, h), 'estacion-fontibon': (k, w, d, h) => station(k, w, d, h),
  'velodromo-salitre': (k, w, d) => track(k, w, d), 'primero-mayo': (k, w, d) => track(k, w, d),
  'palacio-deportes': (k, w, d, h) => { k.cylinder(0, 0, w * 0.48, h * 0.4, C.concrete, 0, 0, 18).dome(0, 0, w * 0.49, h * 0.4, C.white, 0.5, 18); void d; },
  'embalse-san-rafael': deck, 'mirador-calera': deck, 'juan-rey': deck, 'mirador-sabana': deck, 'mirador-nevados': deck, 'laguna-paramo': deck, 'alto-aguadora': (k) => { k.beam([0, 0, 0], [0, 0, 9], 0.4, C.white).beam([-2.4, 0, 6.6], [2.4, 0, 6.6], 0.4, C.white); },
  humedal: (k) => { for (let i = 0; i < 16; i++) k.box((i - 8) * 6, Math.sin(i * 0.7) * 6, 6.6, 1.8, 0.3, C.wood, 0.7); deck(k); },
  'mirador-suba': (k, _w, _d, h) => { for (const x of [-4, 4]) for (const y of [-4, 4]) k.beam([x, y, 0], [x * 0.7, y * 0.7, h], 0.4, C.wood); k.box(0, 0, 9, 9, 0.6, C.wood, h - 1).gable(0, 0, 9, 9, h + 2.4, 0.5, C.teja, 0); },
};
/** Estadio: graderías escalonadas en dos anillos, costillas de concreto por fuera con los pasillos a la vista, y cancha a su medida real. */
const stadium = (k: Kit, w: number, d: number, h: number, color: string, silla = ['#b8392f', '#3f6fa3', '#d9a62f', '#3f6fa3'], techo = true) => {
  const m = 1 / (k.place.escala ?? 1), N = 48, dentro: Point = [Math.min(50 * m, w * 0.33), Math.min(73 * m, d * 0.36)], fuera: Point = [w * 0.47, d * 0.47], paso = (Math.PI * 2) / N, medio = h * 0.36;
  const p = (t: number, i: number, z: number): [number, number, number] => { const a = (i - 0.5) * paso; return [(dentro[0] + (fuera[0] - dentro[0]) * t) * Math.cos(a), (dentro[1] + (fuera[1] - dentro[1]) * t) * Math.sin(a), z]; };
  const banda = (t0: number, t1: number, z0: number, z1: number, i: number, tinta: string, luz = 1) => k.cara([p(t0, i, z0), p(t1, i, z1), p(t1, i + 1, z1), p(t0, i + 1, z0)], tinta, luz);
  for (let i = 0; i < N; i++) {
    const puerta = i % 12 === 0, tribuna = silla[Math.floor(((i + 6) % N) / 12)], v = (n: number) => 0.86 + (((i * 7 + n * 13) % 11) / 11) * 0.26;
    // Anillo bajo, abierto en cuatro bocas; el alto pasa por encima.
    if (!puerta) { for (let g = 0; g < 9; g++) { const t0 = (g / 9) * 0.44, t1 = ((g + 1) / 9) * 0.44, z0 = 1.2 * m + (medio * 0.86 * g) / 9, z1 = z0 + (medio * 0.86) / 9; banda(t0, t0, g ? z0 - (medio * 0.86) / 9 : 0, z0, i, '#a9a397', 0.85); banda(t0, t1, z0, z0, i, i % 4 === 2 ? '#bdb6a8' : tribuna, v(g)); void z1; } k.bulto([p(0, i, 0), p(1, i, 0), p(1, i + 1, 0), p(0, i + 1, 0)].map(([x, y]): Point => [x, y]), h * 0.9); }
    else { for (const e of [i, i + 1]) { const cara = [p(0, e, 0), p(1, e, 0), p(1, e, medio), p(0.44, e, medio), p(0, e, 1.2 * m)] as [number, number, number][]; k.cara(cara, '#8f897d').cara([...cara].reverse(), '#8f897d'); } k.cara([p(0.44, i, medio), p(0.44, i + 1, medio), p(1, i + 1, medio), p(1, i, medio)], '#6d685f'); }
    for (let g = 0; g < 11; g++) { const t0 = 0.48 + (g / 11) * 0.46, t1 = 0.48 + ((g + 1) / 11) * 0.46, z0 = medio + ((h * 0.94 - medio) * (g + 1)) / 12, antes = medio + ((h * 0.94 - medio) * g) / 12; banda(t0, t0, g ? antes : medio * 0.8, z0, i, '#b3ad9f', 0.85); banda(t0, t1, z0, z0, i, i % 4 === 2 ? '#bdb6a8' : tribuna, v(g + 5)); }
    // Antepecho y tres pasillos por fuera: losa, baranda y la sombra del fondo.
    banda(0.94, 0.94, h * 0.88, h, i, color); banda(0.94, 1, h, h, i, color, 1.05); if (!puerta) {
      const muro = (z0: number, z1: number, tinta: string, r = 0.86, u0 = 0, u1 = 1, luz = 1) => k.cara([p(r, i + u0, z0), p(r, i + u1, z0), p(r, i + u1, z1), p(r, i + u0, z1)], tinta, luz);
      muro(0, 2.3 * m, tribuna, 0.86, 0, 1, 0.92); muro(2.3 * m, medio, '#b9b1a1'); muro(medio, h * 0.9, '#7d766b', 0.86, 0, 1, i % 3 ? 1 : 1.2);
      if (i % 3 === 1) { muro(0, 2.7 * m, '#3d4347', 0.865, 0.3, 0.7); muro(2.7 * m, 3.3 * m, '#efeadb', 0.866, 0.26, 0.74); } else if (i % 3 === 2) muro(1.1 * m, 2 * m, '#2f3336', 0.865, 0.34, 0.66);
    }
    for (const z of [medio, h * 0.66, h * 0.93]) { k.cara([p(1.01, i + 1, z - 0.7 * m), p(1.01, i, z - 0.7 * m), p(1.01, i, z + 1.05 * m), p(1.01, i + 1, z + 1.05 * m)].reverse() as [number, number, number][], color, 1.06); banda(0.86, 1.01, z, z, i, '#8f897d'); k.cara([p(0.86, i, z - 0.7 * m), p(0.86, i + 1, z - 0.7 * m), p(1.01, i + 1, z - 0.7 * m), p(1.01, i, z - 0.7 * m)], '#5a554e'); }
    // Costillas inclinadas que se abren hacia arriba.
    const [bx, by] = p(1.02, i, 0), [cx, cy] = p(1.09, i, 0); k.beam([bx, by, -1], [cx, cy, h * 1.03], 0.75 * m, color); if (!puerta && i % 6 === 3) k.cara([p(1, i, 0), p(1, i + 1, 0), p(0.88, i + 1, medio), p(0.88, i, medio)], '#99938a');
    // Techo volado sobre oriental y occidental.
    const lado = Math.abs(Math.cos(i * paso)); if (techo && lado > 0.62) { const z = h + 5 * m, q = [p(0.42, i, z + 1.4 * m), p(1.07, i, z - 1.2 * m), p(1.07, i + 1, z - 1.2 * m), p(0.42, i + 1, z + 1.4 * m)] as [number, number, number][]; k.cara(q, '#e6e3da').cara([...q].reverse(), '#b9b5aa'); const [x0, y0] = p(0.99, i, 0), [x1, y1] = p(0.55, i, 0); k.beam([x0, y0, h * 0.95], [x0, y0, z - m], 0.45 * m, C.steel).beam([x0, y0, z + 3 * m], [x1, y1, z + 1.2 * m], 0.28 * m, C.steel); }
  }
  // Cancha con franjas de poda, cal, arcos y vallas.
  k.prism(circle(0, 0, dentro[0], 40, dentro[1]), -2, 2.12, '#5a7d3c'); const L = Math.min(105 * m, dentro[1] * 1.44), A = L * 0.648; for (let i = 0; i < 12; i++) k.prism(rect(0, ((i + 0.5) / 12 - 0.5) * L, A, L / 12), 0.12, 0.04, i % 2 ? '#6c9a44' : '#7dab50');
  const cal = (x: number, y: number, a: number, b: number) => k.prism(rect(x, y, Math.max(a, 0.16 * m), Math.max(b, 0.16 * m)), 0.16, 0.025, '#f4f1e6'); for (const s of [-1, 1]) { cal((s * A) / 2, 0, 0, L); cal(0, (s * L) / 2, A, 0); const f = (v: number) => (s * L) / 2 - s * v * m; for (const [a, b] of [[40.3, 16.5], [18.3, 5.5]]) { cal(0, f(b), a * m, 0); for (const e of [-1, 1]) cal((e * a * m) / 2, f(b / 2), 0, b * m); } for (const e of [-1, 1]) k.beam([e * 3.66 * m, (s * L) / 2, 0.1], [e * 3.66 * m, (s * L) / 2, 2.44 * m], 0.08, C.white); k.beam([-3.66 * m, (s * L) / 2, 2.44 * m], [3.66 * m, (s * L) / 2, 2.44 * m], 0.08, C.white); }
  cal(0, 0, A, 0); for (let i = 0; i < 24; i++) { const a = (i / 24) * Math.PI * 2, r = 9.15 * m; cal(Math.cos(a) * r, Math.sin(a) * r, 0.9 * m, 0.9 * m * 0.3); }
};
/** Coliseo de barrio con todo adentro: caja de concreto, franja de vidrio, bandas de colores y cubierta en diente. */
const cefe = (k: Kit, w: number, d: number, h: number) => {
  const tintas = k.place.id === 'cometas' ? ['#d9512c', '#e7b73a', '#3f86a8', '#5d8a55', '#b0427a'] : ['#2f7f8c', '#e6e0d0', '#e08a35', '#2f5f86', '#8fb34a'], n = Math.round(w / 5);
  k.box(0, d * 0.05, w * 0.94, d * 0.86, h * 0.3, '#c5beb0', 0, 5).box(0, d * 0.05, w, d * 0.9, h * 0.44, '#d8d2c4', h * 0.3); k.row(n, w / n, (x, i) => k.box(x, -d * 0.41, (w / n) * 0.72, 0.8, h * 0.44, tintas[(i * 3 + (i >> 2)) % 5], h * 0.3));
  k.row(4, d * 0.21, (y) => k.gable(0, y + d * 0.05, w * 0.96, d * 0.2, h * 0.74, 0.34, '#9aa3a5', 0.95)); k.box(-w * 0.3, -d * 0.44, w * 0.2, d * 0.1, h * 0.28, C.glass, 0, 3).box(-w * 0.3, -d * 0.49, w * 0.26, d * 0.12, 0.6, C.white, h * 0.28).box(w * 0.36, -d * 0.3, w * 0.16, d * 0.24, h, tintas[0], 0, 1);
};
const track = (k: Kit, w: number, d: number) => { for (let i = 0; i < 24; i++) { const a = (i / 24) * Math.PI * 2, b = ((i + 1) / 24) * Math.PI * 2; for (const [r0, r1, h] of [[0.7, 0.8, 0.6], [0.8, 0.9, 1.8], [0.9, 1, 3.4]]) k.prism(wedge(0, 0, r0, r1, a, b, 1).map(([x, y]): Point => [x * w * 0.5, y * d * 0.5]), 0, h, '#c79a68'); } k.prism(circle(0, 0, w * 0.35, 20, d * 0.35), 0, 0.3, '#6fa152'); };
const station = (k: Kit, w: number, d: number, h: number) => { k.box(0, 0, w * 0.7, d * 0.6, h * 0.6, C.brick, 0, 1).gable(0, 0, w * 0.74, d * 0.8, h * 0.6, 0.6, C.teja, 0.3).box(0, d * 0.42, w, 3, 0.8, C.stone).box(w * 0.2, 0, 3.4, 3.4, h * 1.1, C.brick); };
const coaster = (k: Kit, x: number, y: number, rx: number, ry: number, h: number, color: string) => { const p = (i: number): [number, number, number] => { const a = (i / 40) * Math.PI * 2; return [x + Math.cos(a) * rx, y + Math.sin(a * 2) * ry * 0.5 + Math.sin(a) * ry * 0.5, 3 + h * (0.5 + 0.5 * Math.sin(a * 3 + 0.6)) * (0.5 + 0.5 * Math.cos(a))]; }; for (let i = 0; i < 40; i++) { k.beam(p(i), p(i + 1), 0.45, color); if (i % 3 === 0) { const q = p(i); k.beam([q[0], q[1], 0], q, 0.2, C.white); } } };
const plane = (k: Kit, x: number, y: number, s: number) => { const c = C.white; k.beam([x - 16 * s, y, 4.4 * s], [x + 14 * s, y, 4.4 * s], 2 * s, c).beam([x - 2 * s, y, 3.8 * s], [x + 5 * s, y - 16 * s, 4.6 * s], 0.9 * s, c).beam([x - 2 * s, y, 3.8 * s], [x + 5 * s, y + 16 * s, 4.6 * s], 0.9 * s, c).beam([x + 11 * s, y, 6 * s], [x + 15 * s, y, 11 * s], 0.9 * s, C.red).beam([x + 12 * s, y - 5 * s, 6 * s], [x + 12 * s, y + 5 * s, 6 * s], 0.5 * s, c); for (const e of [-1, 1]) k.beam([x - 2 * s, y + e * 6 * s, 3 * s], [x + 2 * s, y + e * 6 * s, 3 * s], 1.1 * s, C.steel); };
const helicopter = (k: Kit, x: number, y: number) => { k.taper(circle(x, y, 1.7, 8, 3), 1.6, [[1.05, 1], [0.7, 2.2], [0.01, 2.6]], C.yellow).beam([x, y + 2, 3], [x, y + 9, 3.6], 0.35, C.yellow).beam([x - 6, y, 4.6], [x + 6, y, 4.6], 0.14, C.dark).beam([x, y - 6, 4.6], [x, y + 6, 4.6], 0.14, C.dark).beam([x - 1.5, y - 2.4, 1], [x - 1.5, y + 2.6, 1], 0.12, C.dark).beam([x + 1.5, y - 2.4, 1], [x + 1.5, y + 2.6, 1], 0.12, C.dark); };

/** Centro comercial bogotano: cajas de ladrillo a distintas alturas, pilastras, vitrinas, claraboya larga, portón de vidrio y máquinas en la terraza. La entrada mira a la avenida. */
const mall = (k: Kit, w: number, d: number, h: number) => {
  const suerte = [...k.place.id].reduce((s, c) => (s * 31 + c.charCodeAt(0)) >>> 0, 7), muro = ['#a9573c', '#c8b799', '#b5673f', '#8f4f3b', '#d3cbbb'][suerte % 5], otro = ['#d8cfbd', '#a9573c', '#6e7f88', '#c9b48c', '#9a5a41'][(suerte >> 3) % 5], lado = suerte & 1 ? 1 : -1, bajo = h * 0.6;
  k.box(0, d * 0.06, w, d * 0.88, bajo, muro, 0, 0).box(lado * w * 0.3, d * 0.2, w * 0.36, d * 0.54, h * 0.4, otro, bajo, 0).box(-lado * w * 0.33, -d * 0.12, w * 0.3, d * 0.44, h * 0.18, muro, bajo, 0);
  // Frente de vitrinas bajo una marquesina, con pilastras cada siete metros.
  k.box(0, -d * 0.4, w * 0.96, d * 0.08, 4.6, C.paper, 0, 5).box(0, -d * 0.415, w * 0.98, d * 0.1, 0.5, C.concrete, 4.6); const n = Math.max(4, Math.round(w / 7)); k.row(n, (w * 0.96) / n, (x, i) => { if (Math.abs(x) > w * 0.11) k.box(x, -d * 0.385, 1.1, 1.4, bajo + (i % 3 ? 0.6 : 1.5), otro); });
  k.box(0, -d * 0.4, w * 0.17, d * 0.17, h * 0.86, C.glass, 0, 3).box(0, -d * 0.47, w * 0.23, d * 0.1, 0.7, C.white, 5.4).box(-w * 0.1, -d * 0.505, 0.6, 0.6, 5.4, C.steel).box(w * 0.1, -d * 0.505, 0.6, 0.6, 5.4, C.steel);
  // Claraboya sobre el pasillo y todo lo que nadie mira en la terraza.
  k.arch(0, d * 0.08, w * 0.94, d * 0.12, h * 0.16, '#9fb7bd', false, bajo); for (let i = 0; i < 9; i++) { const x = (((suerte >> i) % 17) / 17 - 0.5) * w * 0.84, y = d * (0.24 + ((suerte >> (i + 4)) % 9) * 0.022); if (lado * x < w * 0.08) k.box(x, y, 3.4, 2.4, 1.9, C.steel, bajo, 0, '#5f676b'); }
  k.box(lado * w * 0.3, d * 0.2, w * 0.38, d * 0.56, 0.7, C.concrete, h).box(0, d * 0.06, w + 0.8, d * 0.88 + 0.8, 0.6, C.concrete, bajo - 0.5);
  // Rampa de parqueadero por un costado.
  k.box(-lado * w * 0.42, d * 0.42, w * 0.13, d * 0.16, h * 0.34, C.concrete, bajo, 2);
};
/** Edificio público: placa de concreto sobre columnas, aletas de sombra, escalinata y torre de escaleras. */
const civic = (k: Kit, w: number, d: number, h: number) => {
  const alto = h > 24, cuerpo = alto ? h * 0.24 : h * 0.62; k.box(0, 0, w, d, cuerpo, '#c9c1b0', 0, 2).box(0, -d * 0.44, w * 1.02, d * 0.16, 0.7, C.concrete, cuerpo); const n = Math.max(4, Math.round(w / 5)); k.row(n, (w * 0.94) / n, (x) => k.box(x, -d * 0.49, 0.7, 1.4, cuerpo, C.white));
  if (alto) { k.box(w * 0.08, d * 0.1, w * 0.66, d * 0.42, h - cuerpo, '#b9694b', cuerpo, 2); k.row(n, (w * 0.62) / n, (x) => k.box(x + w * 0.08, -d * 0.12, 0.5, 1, h - cuerpo, C.paper, cuerpo)); }
  k.box(-w * 0.36, d * 0.1, w * 0.12, d * 0.3, alto ? h * 0.98 : h, C.brick, 0, 1).box(0, -d * 0.56, w * 0.4, d * 0.1, 0.5, C.stone).box(0, -d * 0.6, w * 0.44, d * 0.1, 0.25, C.stone); for (const x of [-w * 0.3, -w * 0.27, -w * 0.24]) k.box(x, -d * 0.62, 0.16, 0.16, 9, C.white);
};
const BY_KIND: Record<string, (k: Kit, w: number, d: number, h: number) => void> = {
  religioso: (k, w, d, h) => church(k, w, d, h, { 'iglesia-nieves': '#d8b98c', 'iglesia-san-francisco': '#cdb893', porciuncula: '#b7b3aa', 'santa-teresita': '#aeaaa2' }[k.place.id] ?? C.white, k.place.id === 'porciuncula' ? C.dark : C.teja, k.place.id === 'porciuncula' ? 2 : 1, 1.2),
  mercado: (k, w, d, h) => market(k, w, d, h, '#d9a25c'), torre: (k, w, d, h) => tower(k, w, d, h, k.place.id === 'gobernacion' ? '#c2b9a5' : '#8099a5', k.place.id === 'gobernacion' ? 2 : 3),
  transporte: portal, comercio: mall, gobierno: civic,
  universidad: (k, w, d, h) => { k.box(-w * 0.26, 0, w * 0.4, d * 0.9, h * 0.7, C.brick, 0, 2).box(w * 0.24, d * 0.2, w * 0.44, d * 0.46, h, '#a9583f', 0, 2).box(w * 0.26, -d * 0.28, w * 0.36, d * 0.3, h * 0.5, C.brick, 0, 2); },
  museo: (k, w, d, h) => { k.box(0, 0, w * 0.86, d * 0.86, h * 0.66, C.white, 0, 1).gable(0, 0, w * 0.94, d * 0.94, h * 0.66, 0.4, C.teja, 0.1); },
  cultura: (k, w, d, h) => { const modern = ['cinemateca', 'mambo', 'el-tintal', 'julio-mario', 'biblioteca-tunal', 'gabriel-garcia', 'centro-memoria'].includes(k.place.id); if (modern) k.box(0, 0, w, d, h * 0.62, k.place.id === 'mambo' || k.place.id === 'gabriel-garcia' ? C.brick : C.concrete, 0, 2).box(-w * 0.12, d * 0.06, w * 0.6, d * 0.6, h * 0.38, k.place.id === 'gabriel-garcia' ? C.brick : '#c9c2b4', h * 0.62, 2); else k.box(0, 0, w * 0.96, d * 0.96, h * 0.8, C.stone, 0, 1).gable(0, 0, w, d, h * 0.8, 0.3, C.teja, 0.1); },
  patrimonio: (k, w, d, h) => { for (const [x, y, a, b] of [[0, -d * 0.36, w, d * 0.24], [0, d * 0.36, w, d * 0.24], [-w * 0.38, 0, w * 0.22, d * 0.5], [w * 0.38, 0, w * 0.22, d * 0.5]] as const) k.box(x, y, a, b, h * 0.6, C.white, 0, 1).gable(x, y, a + 1, b + 1, h * 0.6, 0.6, C.teja); },
  arte: (k, w, d, h) => { k.box(0, 0, w, d, h, '#8d8b86', 0, 2, '#4d4c4a'); }, deporte: (k, w, d, h) => (k.place.id === 'estadio-olaya' ? HEROES['estadio-techo'](k, w, d, h) : k.place.id === 'country-club' ? BY_KIND.patrimonio(k, w, d, h) : cefe(k, w, d, h)),
};

/** Bolívar de pie en su plaza, de bronce. */
function statue(plan: Plan) {
  const p = plan.places.find((o) => o.id === 'plaza-bolivar')!, one = new People('oficinista', 1, { bronce: '#3f4a3f' }); one.mesh.frustumCulled = true;
  one.mesh.scale.setScalar(1.75); one.mesh.position.set(p.pos[0], plan.terrain.height(0, 0) + 4.9, -p.pos[1]); one.mesh.rotation.y = Math.PI - (p.giro * Math.PI) / 180; one.step(0, 0.7, 0.35); return one.mesh;
}

/** Lugares que se levantan con piezas de estación. */
export const esTerminal = (p: Place) => p.id.startsWith('portal-') || p.id === 'transmicable';
export function landmarks(plan: Plan, material: THREE.Material, colliders: Collider[]) {
  const group = new THREE.Group(), t = plan.terrain;
  const zones = new Map<string, Solid>(), carta = new Solid();
  for (const place of plan.places) {
    if (plan.cuadras.some((q) => inside(place.pos, q.contorno)) || esEmblema(place.id) || place.id === TOROS || place.id === QUINTA || esTorre(place) || esConjunto(place)) continue;
    const key = `${Math.floor(place.pos[0] / 900)},${Math.floor(place.pos[1] / 900)}`;
    // Portales, terminal del cable y plazas de mercado se arman por piezas: su volumen solo hace falta en la carta.
    const porPiezas = esTerminal(place) || esPlaza(place) || place.id === SANTUARIO, muros = placeWalls.length; let solid = porPiezas ? carta : zones.get(key); if (!solid) zones.set(key, (solid = new Solid()));
    // Se apoya en el punto más alto de su huella; los muros bajan hasta cubrir el desnivel.
    const e = place.escala ?? 1, [w, d] = (place.planta ?? [8 * e, 8 * e]).map((v) => v / e);
    const probe = new Kit(solid, place, 0, []);
    // En los predios grandes el terreno puede subir por la mitad: se mira cada quince metros.
    const nx = Math.max(2, Math.ceil((w * e) / 15)), ny = Math.max(2, Math.ceil((d * e) / 15)), pisos = Array.from({ length: (nx + 1) * (ny + 1) }, (_, i) => t.height(...probe.at([((i % (nx + 1)) / nx - 0.5) * w, (Math.floor(i / (nx + 1)) / ny - 0.5) * d]))), orden = [...pisos].sort((p, q) => p - q), z = (Math.min(w, d) * e >= 45 && orden[Math.floor(orden.length * 0.85)] - orden[0] < 2.5 ? orden[Math.floor(orden.length * 0.85)] : orden[orden.length - 1]) + (place.categoria === 'cerro' ? 0 : 0.16);
    // La Catedral se apoya en su frente, a la altura de la Plaza, y la loma sube por los costados.
    const frente = place.id === 'catedral-primada' ? Math.max(...[-0.5, -0.25, 0, 0.25, 0.5].map((v) => t.crudo(...probe.at([-w / 2 - ATRIO.vuelo / e, v * d])))) + 1.35 : undefined; if (frente !== undefined) t.parches.push(pisoDelAtrio(place, frente, t));
    const kit = new Kit(solid, place, place.id === 'plaza-bolivar' ? t.height(0, 0) + 0.1 : (frente ?? z), porPiezas ? [] : colliders, Math.max(3, z - orden[0] + 1));
    (HEROES[place.id] ?? (place.planta ? BY_KIND[place.categoria] : undefined))?.(kit, w, d, place.alto ? place.alto / e : 6); if (porPiezas) placeWalls.length = muros;
  }
  const extra = new Solid();
  // El Liévano, el Capitolio y el Colón se levantan con piezas: aquí van lo que se pisa, lo que estorba y los volúmenes de atrás.
  for (const e of emblemasDe(plan)) {
    t.parches.push(pisoDe(e, (x, y) => t.crudo(x, y))); for (const [x0, x1, f0, f1, tope, base] of e.bultos) colliders.push({ ring: e.anillo(x0, x1, f0, f1), top: e.z + tope, ...(base === undefined ? {} : { base: e.z + base }) });
    for (const c of e.cuerpos) { const ring = e.anillo(c.x - c.ancho / 2, c.x + c.ancho / 2, c.hasta, c.desde); extra.walls(ring, e.z + c.z0 - (c.z0 ? 0 : 5), e.z + c.z1, tone(c.color), 0, 0.31, e.z, c.z1); if (c.aguas) extra.hip(ring, e.z + c.z1, c.aguas, tone(c.techo ?? c.color)); else extra.cap(ring, e.z + c.z1, tone(c.techo ?? c.color, 0.95)); }
  }
  toros(plan, extra, colliders); santuario(plan, colliders); casona(plan, carta, colliders); volumenes(plan, extra, colliders); greenhouses(plan, extra); cables(plan, extra); waterfall(plan, group); group.add(statue(plan));
  for (const solid of [...zones.values(), extra]) if (!solid.empty) { const mesh = new THREE.Mesh(solid.geometry(), material); mesh.castShadow = mesh.receiveShadow = true; mesh.name = 'lugares'; group.add(mesh); }
  { const mesh = new THREE.Mesh(carta.geometry(), material); mesh.name = 'lugares'; mesh.visible = false; group.add(mesh); }
  return group;
}

/** La Santamaría se arma por piezas: aquí va lo que se pisa, lo que frena y un volumen metido entre los gajos para verla desde muy lejos. */
function toros(plan: Plan, solid: Solid, colliders: Collider[]) {
  const q = plaza(plan); if (!q) return; const t = plan.terrain; t.parches.push({ alza: 0, en(x, y) { if (Math.abs(x - q.centro[0]) > 50 || Math.abs(y - q.centro[1]) > 50) return undefined; const h = pisoEn(...q.local([x, y])); return h === undefined ? undefined : q.z + h; } }); colliders.push(...topes(q));
  const P = (r: number, j: number, h: number): [number, number, number] => { const a = ((j - 0.5) * Math.PI) / 18, p = q.punto(r * Math.sin(a), r * Math.cos(a)); return [p[0], p[1], q.z + h]; };
  for (let j = 1; j < GAJOS; j++) { solid.quad([P(43.3, j + 1, 0), P(43.3, j, 0), P(43.3, j, 12.1), P(43.3, j + 1, 12.1)], tone(C.brick)); solid.quad([P(43.3, j + 1, 12.1), P(43.3, j, 12.1), P(42.3, j, 12.1), P(42.3, j + 1, 12.1)], tone(C.brick, 0.9)); solid.quad([P(42.3, j + 1, 11.9), P(42.3, j, 11.9), P(24.3, j, 1.7), P(24.3, j + 1, 1.7)], tone('#caa98a')); }
}

/** Monserrate: pisos de la plaza, la iglesia y la subida, con sus muros. */
function santuario(plan: Plan, colliders: Collider[]) {
  const q = cima(plan); if (!q) return; const centro = q.punto(-10, -3); colliders.push(...topesDeLaCima(q));
  plan.terrain.parches.push({ alza: 0, en(x, y) { if (Math.abs(x - centro[0]) > 82 || Math.abs(y - centro[1]) > 82) return undefined; const h = pisoEnCima(...q.local([x, y])); return h === undefined ? undefined : q.z + h; } });
}

/** Quinta de Bolívar: lo que se pisa y lo que frena; el volumen es solo para la carta. */
function casona(plan: Plan, carta: Solid, colliders: Collider[]) {
  const q = quinta(plan); if (!q) return; const s = sueloDeLaQuinta(plan), C = CASA, aro = (x0: number, x1: number, f0: number, f1: number): Ring => [q.punto(x0, f0), q.punto(x0, f1), q.punto(x1, f1), q.punto(x1, f0)];
  colliders.push(...topesDeLaQuinta(plan).map((t) => ({ ring: t.ring.map((p) => q.punto(...p)), top: COTA + t.top, ...(t.base === undefined ? {} : { base: COTA + t.base }) })));
  plan.terrain.parches.push({ alza: 0, en(x, y) { const p = q.local([x, y]); return enLote(...p) ? COTA + s.en(...p) : undefined; } });
  const casa = (r: Ring, z: number, alto: number, techo: number, muro = '#f3e4bd') => { const a = r.reduce((v, p, i) => v + p[0] * r[(i + 1) % 4][1] - r[(i + 1) % 4][0] * p[1], 0) > 0 ? r : [...r].reverse(); carta.walls(a, z - 2, z + alto, tone(muro)); carta.hip(a, z + alto, techo, tone('#b05a3c')); };
  casa(aro(-C.corredor, C.corredor, C.fondo, C.frente), COTA, 3, 2.4); for (const e of [-1, 1]) casa(e < 0 ? aro(-C.muro, -C.ala, C.fin, C.fondo) : aro(C.ala, C.muro, C.fin, C.fondo), COTA, 3, 1.4, '#e6ac93'); casa(aro(-C.comedor, C.comedor, C.fin, C.atras), COTA, 3.9, 1.7); casa(aro(BANO.x - 3.1, BANO.x + 3.1, BANO.f - BANO.fondo, BANO.f), COTA + ALTO_Z, 3.5, 1);
  for (const p of tapia(plan)) { const l = Math.hypot(p.b[0] - p.a[0], p.b[1] - p.a[1]), g = TAPIA.grueso / 2, n: Point = [((p.b[1] - p.a[1]) / l) * g, (-(p.b[0] - p.a[0]) / l) * g], r = ([[p.a[0] + n[0], p.a[1] + n[1]], [p.b[0] + n[0], p.b[1] + n[1]], [p.b[0] - n[0], p.b[1] - n[1]], [p.a[0] - n[0], p.a[1] - n[1]]] as Ring).map((o) => q.punto(...o)), a = r.reduce((v, o, i) => v + o[0] * r[(i + 1) % 4][1] - r[(i + 1) % 4][0] * o[1], 0) > 0 ? r : [...r].reverse(); carta.walls(a, COTA + p.pie, COTA + p.z, tone('#f7f1e3')); carta.cap(a, COTA + p.z, tone('#b05a3c')); }
}

function greenhouses(plan: Plan, solid: Solid) {
  for (const g of plan.greens.filter((o) => o.tipo === 'cultivo')) {
    const [a, b, , d] = g.ring, w = Math.hypot(b[0] - a[0], b[1] - a[1]), h = Math.hypot(d[0] - a[0], d[1] - a[1]);
    const u: Point = [(b[0] - a[0]) / w, (b[1] - a[1]) / w], v: Point = [(d[0] - a[0]) / h, (d[1] - a[1]) / h];
    for (let i = 0; i < Math.floor(w / 11); i++) for (let j = 0; j < Math.floor(h / 62); j++) {
      const ring = ([[0, 0], [10, 0], [10, 56], [0, 56]] as Point[]).map(([x, y]): Point => [a[0] + u[0] * (x + i * 11 + 1) + v[0] * (y + j * 62 + 2), a[1] + u[1] * (x + i * 11 + 1) + v[1] * (y + j * 62 + 2)]);
      const z = Math.min(...ring.map((p) => plan.terrain.height(...p)));
      solid.walls(ring, z - 0.5, z + 3.4, tone('#e9ece4')); solid.hip(ring, z + 3.4, 0.5, tone(i % 3 ? '#f6f7f1' : '#e6ebe6'), 1);
    }
  }
}

/** Pilonas y cables de TransMiCable, funicular y teleférico; la cabina la mueve el recorrido. */
function cables(plan: Plan, solid: Solid) {
  const t = plan.terrain;
  for (const r of lineasAereas(plan)) {
    for (const d of r.pilonas) if (r.palo) { const p = r.path.sample(d); beam(solid, [p.x, p.y, t.height(p.x, p.y) - 1], [p.x, p.y, r.altura(d)], 0.7, r.palo); }
    const L = r.path.length, n = Math.ceil(L / 9), en = (d: number, s: number) => { const p = r.path.sample(d); return [p.x + p.dy * s, p.y - p.dx * s, r.altura(d)]; };
    for (let i = 0; i < n; i++) for (const s of [-r.vano, r.vano]) beam(solid, en((L * i) / n, s), en((L * (i + 1)) / n, s), 0.05, '#3a3d42');
  }
}
const spot = (plan: Plan, id: string) => plan.places.find((p) => p.id === id)!.pos;
export const funicularTrack = (plan: Plan): Ring => funicular(plan).path.line;
/** TransMiCable y teleférico, con su rasante y sus apoyos. Las pilonas del primero son piezas y no se dibujan aquí. */
export const lineasAereas = (plan: Plan): (Pick<Aereo, 'path' | 'altura' | 'pilonas' | 'vano' | 'estaciones'> & { palo?: string })[] => { const { path, altura, torres } = teleferico(plan); return [transmicable(plan), { path, vano: 2.2, estaciones: [{ d: 0 }, { d: path.length }] as Aereo['estaciones'], pilonas: torres.map((p) => p.d), altura }]; };
export const cableRoutes = (plan: Plan): { line: Ring }[] => [{ line: plan.lines.find((l) => l.modo === 'cable')!.trazado! }, { line: teleferico(plan).path.line }];

function waterfall(plan: Plan, group: THREE.Group) {
  const river = plan.rivers.find((r) => r.id === 'rio-bogota')!, t = plan.terrain;
  const lip = river.line.reduce((best, p) => (Math.abs(p[1] + 2780) < Math.abs(best[1] + 2780) ? p : best));
  const top = t.height(lip[0], lip[1] + 14) + 1, bottom = t.height(lip[0], lip[1] - 60);
  const fall = new THREE.Mesh(new THREE.PlaneGeometry(26, top - bottom, 6, 14), new THREE.MeshPhongMaterial({ color: '#dfeef0', transparent: true, opacity: 0.86, side: THREE.DoubleSide, emissive: '#5a7c86', emissiveIntensity: 0.25 }));
  const p = fall.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.pow(Math.max(0, 0.5 - p.getY(i) / (top - bottom)), 0.55) * 16 + Math.sin(i * 3.1) * 0.7);
  fall.geometry.computeVertexNormals(); fall.position.set(lip[0], (top + bottom) / 2, -lip[1] - 2); fall.name = 'cascada'; group.add(fall);
  const mist = new THREE.Mesh(new THREE.IcosahedronGeometry(26, 1), new THREE.MeshBasicMaterial({ color: '#eef4f2', transparent: true, opacity: 0.32, depthWrite: false })); mist.scale.y = 0.45; mist.position.set(lip[0], bottom + 6, -lip[1] + 22); group.add(mist);
}
