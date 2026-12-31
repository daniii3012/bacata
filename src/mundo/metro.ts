// Metro Línea 1 (viaducto, estaciones y frente de obra) y carrilera del tren.
// Medidas del tren: 134 m, seis vagones, 2,90 m de ancho y 3,90 m de alto (Alcaldía de Bogotá, diciembre de 2026).
import * as THREE from 'three';
import type { Collider } from './ciudad.ts';
import { desniveles } from './desniveles.ts';
import { beam } from './lugares.ts';
import { Solid, tone, type Facade } from './malla.ts';
import { inside, Path, type Plan, type Point, type Ring } from './plano.ts';
import { CENTRO_PUENTE, estacionesDeBus, FIN } from './transmi.ts';

const CLEAR = 13.2, SPAN = 32;
/** Media estación, en metros del eje. */
export const HALF = 48;
const M = { concrete: '#c4c0b4', pale: '#d3d0c5', dark: '#8d8b84', rail: '#6c625a', steel: '#9da5a8', white: '#e7e5db', glass: '#7f9aa3', red: '#b9302a', yellow: '#e2ac2f', scaffold: '#c79a3c', brick: '#a9583f' };

export type Viaduct = { path: Path; built: number; height: (d: number) => number };
const cache = new WeakMap<Plan, Viaduct>();
/** Rasante del viaducto: sigue la ciudad con pendientes suaves y siempre libra las calles. */
export function viaduct(plan: Plan): Viaduct {
  const known = cache.get(plan); if (known) return known;
  const line = plan.lines.find((l) => l.modo === 'viaducto')!, path = new Path(line.trazado!), step = 10, n = Math.ceil(path.length / step) + 1;
  const ground = Array.from({ length: n }, (_, i) => { const p = path.sample(Math.min(path.length, i * step)); return plan.terrain.height(p.x, p.y); });
  let level = ground.map((_, i) => Math.max(...ground.slice(Math.max(0, i - 6), i + 7)));
  for (let pass = 0; pass < 4; pass++) level = level.map((_, i) => { const near = level.slice(Math.max(0, i - 7), i + 8); return near.reduce((a, b) => a + b, 0) / near.length; });
  level = level.map((v, i) => Math.max(v, ground[i] - 1.5) + CLEAR);
  const height = (d: number) => { const k = Math.max(0, Math.min(n - 1.001, d / step)), i = Math.floor(k); return level[i] + (level[i + 1] - level[i]) * (k - i); };
  const result = { path, built: path.length * (1 - (line.sinConstruir ?? 0)), height }; cache.set(plan, result); return result;
}

/** Perfil cerrado [lateral, altura] que se arrastra a lo largo del eje. */
function extrude(solid: Solid, sample: (d: number) => { x: number; y: number; dx: number; dy: number; z: number }, from: number, to: number, step: number, profile: Point[], color: string | ((side: number) => string), kind: Facade = 0) {
  const n = Math.max(1, Math.round((to - from) / step));
  const section = (d: number) => { const p = sample(d); return profile.map(([o, h]) => [p.x + p.dy * o, p.y - p.dx * o, p.z + h]); };
  let last = section(from);
  const cap = (s: number[][], flip: boolean) => { for (let i = 1; i + 1 < s.length; i++) solid.quad(flip ? [s[0], s[i], s[i + 1]] : [s[0], s[i + 1], s[i]], tone(typeof color === 'string' ? color : color(0), 0.85)); };
  cap(last, false);
  for (let k = 1; k <= n; k++) {
    const d0 = from + ((to - from) * (k - 1)) / n, d1 = from + ((to - from) * k) / n, next = section(d1);
    for (let i = 0; i < profile.length; i++) {
      const j = (i + 1) % profile.length, face = tone(typeof color === 'string' ? color : color(i));
      const low = Math.min(...profile.map((p) => p[1]));
      solid.quad([last[i], next[i], next[j], last[j]], face, [d0, profile[i][1] - low, d1, profile[i][1] - low, d1, profile[j][1] - low, d0, profile[j][1] - low], kind);
    }
    last = next;
  }
  cap(last, true);
}
const slab = (a: number, b: number, z0: number, z1: number): Point[] => [[a, z0], [a, z1], [b, z1], [b, z0]];

/** Corre una columna a lo largo del eje hasta que no quede en la calzada de una avenida que cruza. */
function clear(plan: Plan, path: Path, d: number) {
  const here = path.sample(d), crossing = plan.avenues.filter((a) => a.tipo !== 'sendero').map((a) => ({ a, path: new Path(a.line) })).filter(({ a, path: other }) => { const n = other.nearest(here.x, here.y); if (n.distance > a.ancho / 2 + 20) return false; const q = other.sample(n.where); return Math.abs(q.dx * here.dx + q.dy * here.dy) < 0.8; });
  if (!crossing.length) return d;
  const inside = (at: number) => { const p = path.sample(at); return crossing.reduce((sum, { a, path: other }) => { const off = other.nearest(p.x, p.y).distance; return sum + (off > 1.2 ? Math.max(0, a.ancho / 2 + 2 - off) : 0); }, 0); };
  let best = d, cost = inside(d);
  for (let shift = 1; shift <= 15 && cost > 0; shift++) for (const s of [shift, -shift]) { const c = inside(d + s); if (c < cost && d + s > 0) { best = d + s; cost = c; } }
  return best;
}

export function metro(plan: Plan, material: THREE.Material, colliders: Collider[]) {
  const group = new THREE.Group(), t = plan.terrain, v = viaduct(plan), tiles = new Map<number, Solid>();
  const tile = (d: number) => { const k = Math.floor(d / 520); let s = tiles.get(k); if (!s) tiles.set(k, (s = new Solid())); return s; };
  const at = (d: number) => ({ ...v.path.sample(Math.max(0, Math.min(v.path.length, d))), z: v.height(d) });
  const stations = plan.stations.filter((s) => s.tipo === 'metro').map((s) => ({ ...s, at: v.path.nearest(...s.pos).where }));
  const near = (d: number) => stations.find((s) => Math.abs(s.at - d) < HALF);

  // Tablero: viga cajón de concreto con pretiles.
  const box: Point[] = [[-4.7, 0], [4.7, 0], [4.7, -0.32], [2.3, -0.75], [1.9, -2.35], [-1.9, -2.35], [-2.3, -0.75], [-4.7, -0.32]];
  for (let d = 0; d < v.built; d += SPAN) {
    const end = Math.min(v.built, d + SPAN), s = tile(d);
    extrude(s, at, d + 0.06, end - 0.06, 8, box, (i) => (i === 0 ? M.dark : i >= 3 && i <= 5 ? M.concrete : M.pale));
    for (const side of [-1, 1]) {
      const mid = near((d + end) / 2);
      if (!mid) { extrude(s, at, d + 0.06, end - 0.06, 8, side < 0 ? slab(-4.85, -4.6, -0.5, 1.15) : slab(4.6, 4.85, -0.5, 1.15), M.pale); }
      for (const r of [1.35, 2.85]) extrude(s, at, d, end, 8, slab(side * r - 0.08, side * r + 0.08, 0.02, 0.24), M.rail);
      extrude(s, at, d, end, 16, slab(side * 2.1 - 1.25, side * 2.1 + 1.25, 0, 0.06), '#a5a197');
    }
  }
  // Columnas al centro de la vía, con capitel que se abre. Siguen aunque falte el tablero.
  // Sobre una vía hundida no hay dónde apoyar: la luz es larga y la viga se engruesa contra las dos pilas, como en la Caracas con 26.
  const largas: [number, number][] = []; for (const z of desniveles(plan)) { let de = -1; for (let d = 0; d <= v.path.length; d += 1) { const p = v.path.sample(d), u = z.ubica(p.x, p.y), dentro = !!u && u.h > 0.3; if (dentro && de < 0) de = d; if (!dentro && de >= 0) { largas.push([de - 4.5, d + 4.5]); de = -1; } } }
  for (const [a, b] of largas) {
    const s = tile(a), medio = (b - a) / 2, extra = (d: number) => { const u = d < a ? (a - d) / 26 : d > b ? (d - b) / 26 : Math.min(d - a, b - d) / (medio * 0.86); return 2.7 * Math.max(0, 1 - u) ** 2; }, corte = (d: number): number[][] => { const p = at(d), h = -2.3 - extra(d); return ([[-1.9, -2.2], [-1.72, h], [1.72, h], [1.9, -2.2]] as Point[]).map(([o, e]) => [p.x + p.dy * o, p.y - p.dx * o, p.z + e]); };
    for (let d = a - 26; d < b + 26; d += 2) { const p = corte(d), q = corte(d + 2); for (let k = 1; k < 4; k++) s.quad([p[k - 1], q[k - 1], q[k], p[k]], tone(k === 2 ? M.dark : M.concrete)); }
  }
  const sueltas = [...Array.from({ length: Math.ceil((v.path.length - 3) / SPAN) }, (_, i) => 3 + i * SPAN).filter((d) => !largas.some(([a, b]) => d > a - 13 && d < b + 13)).map((d) => clear(plan, v.path, d)), ...largas.flat()];
  // Donde el viaducto va encima de una estación de TransMilenio, las pilas caen pasada la cebra, en el puente descubierto y pasado el segundo vagón.
  const encima = estacionesDeBus(plan).flatMap((e) => { const [a, b, c] = [5.9, CENTRO_PUENTE, FIN - 2.4].map((d) => { const q = e.eje.sample(e.pie + d * e.w); return v.path.nearest(q.x, q.y); }); return b.distance < 6 ? [[a.where, b.where, c.where]] : []; }), pilas = [...sueltas.filter((d) => !encima.some((e) => d > Math.min(...e) - 9 && d < Math.max(...e) + 9)), ...encima.flat()].sort((a, b) => a - b);
  for (const d of pilas) {
    const p = at(d), s = tile(d), z0 = t.height(p.x, p.y), station = near(d), done = d < v.built, wide = station ? 7.6 : 2.6, gorda = largas.some((o) => o.includes(d)) ? 2.7 : 0, neck = p.z - 2.35 - gorda - (station ? 2.6 : 1.9), top = p.z - 2.35 - gorda;
    const ring = (w: number, l: number): Ring => ([[-w, -l], [-w * 0.6, -l * 1.15], [w * 0.6, -l * 1.15], [w, -l], [w, l], [w * 0.6, l * 1.15], [-w * 0.6, l * 1.15], [-w, l]] as Point[]).map(([a, b]) => [p.x + p.dy * a + p.dx * b, p.y - p.dx * a + p.dy * b]);
    const foot = ring(1.15, 0.85);
    s.walls(foot, z0 - 2, neck, tone(M.concrete)); s.walls(ring(1.45, 1.15), z0 - 2, z0 + 0.7, tone(M.dark)); s.cap(ring(1.45, 1.15), z0 + 0.7, tone(M.dark));
    if (done || d < v.built + SPAN * 3) {
      const low = foot, high = ring(wide, 1.05);
      for (let i = 0; i < 8; i++) { const j = (i + 1) % 8; s.quad([[...low[i], neck], [...low[j], neck], [...high[j], top], [...high[i], top]], tone(M.concrete, 0.96)); }
      s.cap(high, top, tone(M.pale));
    } else for (let i = 0; i < 8; i++) beam(s, [...ring(0.8, 0.6)[i], neck - 0.4], [...ring(0.8, 0.6)[i], neck + 1.8 + (i % 3) * 0.4], 0.05, '#7a4b34');
    colliders.push({ ring: ring(1.45, 1.15), top: neck });
  }

  // Andenes y cubierta se arman por piezas (`terminales.ts`): su volumen solo hace falta en la carta.
  const carta = new Solid();
  for (const s of stations) {
    const solid = tile(s.at), done = s.at + HALF < v.built, a = s.at - HALF, b = s.at + HALF, c = at(s.at);
    if (!done) { scaffold(solid, at, s.at); if (s.acceso) access(plan, solid, colliders, s.acceso, c, true, v.height(s.at)); continue; }
    for (const side of [-1, 1]) {
      const x = (k: number, w: number): [number, number] => (side > 0 ? [k, k + w] : [-k - w, -k]);
      extrude(carta, at, a, b, 12, slab(...x(4.7, 3.9), 0.62, 1.12), (i) => (i === 1 ? '#b9b2a2' : M.concrete));
      extrude(carta, at, a, b, 12, slab(...x(4.72, 0.12), 1.12, 1.2), M.yellow);
      extrude(carta, at, a, b, 4, slab(...x(4.84, 0.08), 1.12, 2.7), M.glass, 3);
      extrude(carta, at, a, b, 4, slab(...x(8.5, 0.14), -0.4, 1.9), M.white);
      extrude(carta, at, a, b, 4, slab(...x(8.52, 0.08), 1.9, 4.1), M.glass, 3);
      extrude(carta, at, a, b, 24, slab(...x(8.5, 0.18), 4.1, 4.5), M.red);
      for (let d = a + 4; d < b; d += 8) { const p = at(d), o = side * 8.3; beam(carta, [p.x + p.dy * o, p.y - p.dx * o, p.z + 1.1], [p.x + p.dy * o, p.y - p.dx * o, p.z + 6.2], 0.16, M.white); }
    }
    // Cubierta: bóveda baja, abierta al centro para el aire y la luz.
    const arc = (from: number, to: number, lift: number): Point[] => { const out: Point[] = [], n = 7, h = (o: number) => 6.1 + 2.9 * Math.cos((o / 10.6) * (Math.PI / 2)) + lift; for (let i = 0; i <= n; i++) { const o = from + ((to - from) * i) / n; out.push([o, h(o)]); } for (let i = n; i >= 0; i--) { const o = from + ((to - from) * i) / n; out.push([o, h(o) - 0.28]); } return out; };
    extrude(carta, at, a - 3, b + 3, 8, arc(-10.2, -1.5, 0), M.white); extrude(carta, at, a - 3, b + 3, 8, arc(1.5, 10.2, 0), M.white); extrude(carta, at, a - 3, b + 3, 4, arc(-2, 2, 0.5), M.glass, 3);
    if (s.acceso) access(plan, solid, colliders, s.acceso, c, false, v.height(s.at));
  }
  launcher(tile(v.built), at, v.built);
  spur(plan, tile(0), at);
  rails(plan, group, material);
  for (const solid of tiles.values()) if (!solid.empty) { const mesh = new THREE.Mesh(solid.geometry(), material); mesh.castShadow = mesh.receiveShadow = true; mesh.name = 'metro'; group.add(mesh); }
  if (!carta.empty) { const mesh = new THREE.Mesh(carta.geometry(), material); mesh.name = 'metro'; mesh.visible = false; group.add(mesh); }
  return group;
}
type Frame = (d: number) => { x: number; y: number; dx: number; dy: number; z: number };

/** Edificio de acceso con vitrina, escaleras a la vista y pasarela cerrada hasta el andén. */
function access(plan: Plan, solid: Solid, colliders: Collider[], a: { pos: Point; giro: number }, c: { x: number; y: number; dx: number; dy: number }, raw: boolean, deck: number) {
  const g = (a.giro * Math.PI) / 180, u: Point = [Math.sin(g), Math.cos(g)], n: Point = [Math.cos(g), -Math.sin(g)], side = Math.sign((c.x - a.pos[0]) * n[0] + (c.y - a.pos[1]) * n[1]) || 1;
  const ring = (w: number, l: number, o = 0): Ring => ([[-w, -l], [w, -l], [w, l], [-w, l]] as Point[]).map(([x, y]) => [a.pos[0] + n[0] * (x + o * side) + u[0] * y, a.pos[1] + n[1] * (x + o * side) + u[1] * y]);
  const z = Math.min(...ring(7.5, 12.5).map((p) => plan.terrain.height(...p))), top = deck + 5.4;
  colliders.push({ ring: ring(7.5, 12.5), top });
  if (raw) { for (let f = 0; f <= 3; f++) { const h = z + ((top - z) * f) / 3; solid.walls(ring(7.4, 12.4), h - 0.35, h, tone(M.concrete)); solid.cap(ring(7.4, 12.4), h, tone(M.concrete)); } for (const p of [...ring(6.8, 11.8), ...ring(6.8, 0.2)]) beam(solid, [...p, z - 1], [...p, top], 0.35, M.concrete); return; }
  solid.walls(ring(7.5, 12.5), z - 2, z + 5.2, tone(M.glass), 6, 0.2, z); solid.walls(ring(7.2, 12.2), z + 5.2, top - 1.6, tone('#8fa7ad'), 6, 0.4, z);
  for (const y of [-12.3, -4.2, 4.2, 12.3]) for (const s of [-1, 1]) beam(solid, [a.pos[0] + n[0] * 7.5 * s + u[0] * y, a.pos[1] + n[1] * 7.5 * s + u[1] * y, z - 1], [a.pos[0] + n[0] * 7.5 * s + u[0] * y, a.pos[1] + n[1] * 7.5 * s + u[1] * y, top], 0.32, M.pale);
  solid.walls(ring(8.3, 13.3), top - 1.6, top - 0.4, tone(M.red)); solid.cap(ring(8.3, 13.3), top - 0.4, tone(M.white)); solid.cap(ring(8.3, 13.3), top - 1.6, tone(M.white, 0.7));
  // Pasarela.
  const from: Point = [a.pos[0] + n[0] * 7 * side, a.pos[1] + n[1] * 7 * side], far = (c.x - from[0]) * n[0] * side + (c.y - from[1]) * n[1] * side - 8.4;
  if (far > 1) { const frame: Frame = (d) => ({ x: from[0] + n[0] * side * d, y: from[1] + n[1] * side * d, dx: n[0] * side, dy: n[1] * side, z: deck + 0.7 }); extrude(solid, frame, 0, far, 6, slab(-2, 2, -0.5, 0.3), M.pale); for (const s of [-1.95, 1.85]) extrude(solid, frame, 0, far, 3, slab(s, s + 0.1, 0.3, 2.7), M.glass, 6); extrude(solid, frame, 0, far, 6, slab(-2.2, 2.2, 2.7, 2.95), M.red); }
}
/** Estación en construcción: andamio, losa a medias y varillas. */
function scaffold(solid: Solid, at: Frame, center: number) {
  for (const side of [-1, 1]) for (let d = center - 34; d <= center + 34; d += 8.5) {
    const p = at(d), q = at(d + 8.5), foot = (r: ReturnType<Frame>, o: number, h: number) => [r.x + r.dy * o * side, r.y - r.dx * o * side, r.z + h];
    for (const o of [5.2, 8]) beam(solid, foot(p, o, -CLEAR), foot(p, o, 3 + ((d + center) % 3)), 0.09, M.scaffold);
    for (const h of [-9, -4.5, 0]) { beam(solid, foot(p, 8, h), foot(q, 8, h), 0.07, M.scaffold); beam(solid, foot(p, 5.2, h), foot(p, 8, h), 0.07, M.scaffold); }
    beam(solid, foot(p, 8, -9), foot(q, 8, -4.5), 0.05, M.scaffold);
  }
  extrude(solid, at, center - 34, center - 4, 8, slab(-8.4, 8.4, -0.4, 0), M.concrete);
}
/** Viga lanzadora: la máquina amarilla que pone las dovelas, detenida donde termina el tablero. */
function launcher(solid: Solid, at: Frame, built: number) {
  const a = built - 26, b = built + SPAN + 10, point = (d: number, o: number, h: number) => { const p = at(d); return [p.x + p.dy * o, p.y - p.dx * o, p.z + h]; };
  for (const o of [-3, 3]) { for (const h of [4.2, 7.4]) for (let d = a; d < b; d += 6) beam(solid, point(d, o, h), point(Math.min(b, d + 6), o, h), 0.24, M.yellow); for (let d = a, i = 0; d < b; d += 3, i++) beam(solid, point(d, o, i % 2 ? 4.2 : 7.4), point(d + 3, o, i % 2 ? 7.4 : 4.2), 0.13, M.yellow); }
  for (const d of [a + 4, built - 3, built + SPAN - 3]) for (const o of [-3, 3]) beam(solid, point(d, o, d > built ? -2.2 : 0), point(d, o, 4.2), 0.3, M.red);
  for (let d = a; d < b; d += 9) beam(solid, point(d, -3, 7.4), point(d, 3, 7.4), 0.14, M.yellow);
  // Dovela colgada, a medio camino de su sitio.
  const hang: Frame = (d) => { const p = at(built + 13 + d); return { ...p, z: p.z - 3.6 }; };
  extrude(solid, hang, 0, 3, 3, [[-4.7, 0], [4.7, 0], [4.7, -0.32], [2.3, -0.75], [1.9, -2.35], [-1.9, -2.35], [-2.3, -0.75], [-4.7, -0.32]], M.pale);
  for (const o of [-2.6, 2.6]) beam(solid, point(built + 14.5, o, -3.6), point(built + 14.5, o, 4.2), 0.07, '#3a3d42');
}
/** Ramal que baja al patio. */
function spur(plan: Plan, solid: Solid, at: Frame) {
  const yard = plan.places.find((p) => p.id === 'patio-metro'); if (!yard) return;
  const start = viaduct(plan).path.nearest(yard.pos[0] + 60, yard.pos[1]).where, s = at(start), end: Point = [yard.pos[0] + 52, yard.pos[1]], size = Math.hypot(end[0] - s.x, end[1] - s.y), u: Point = [(end[0] - s.x) / size, (end[1] - s.y) / size], low = plan.terrain.height(...end) + 6;
  const frame: Frame = (d) => ({ x: s.x + u[0] * d, y: s.y + u[1] * d, dx: u[0], dy: u[1], z: s.z + (low - s.z) * (d / size) });
  extrude(solid, frame, 3, size, 8, [[-3, 0], [3, 0], [3, -0.4], [1.4, -1.8], [-1.4, -1.8], [-3, -0.4]], M.concrete); for (const o of [-3.1, 2.9]) extrude(solid, frame, 3, size, 8, slab(o, o + 0.2, -0.4, 1.1), M.pale);
  for (let d = 18; d < size - 4; d += 20) { const p = frame(d); beam(solid, [p.x, p.y, plan.terrain.height(p.x, p.y) - 1], [p.x, p.y, p.z - 1.8], 0.7, M.concrete); }
}
/** Carrilera del tren de la Sabana, por la franja verde de sus avenidas. */
function rails(plan: Plan, group: THREE.Group, material: THREE.Material) {
  const line = plan.lines.find((l) => l.modo === 'tren'); if (!line) return;
  const path = new Path(line.trazado!), solid = new Solid(), t = plan.terrain, at: Frame = (d) => { const p = path.sample(Math.max(0, Math.min(path.length, d))); return { ...p, z: t.height(p.x, p.y) }; };
  // Sobre la franja verde va con balasto y traviesas; al cruzar una calle los rieles quedan embebidos en el pavimento.
  const franjas = plan.greens.filter((g) => g.tipo === 'jardin').map((g) => ({ ring: g.ring, x0: Math.min(...g.ring.map((p) => p[0])), x1: Math.max(...g.ring.map((p) => p[0])), y0: Math.min(...g.ring.map((p) => p[1])), y1: Math.max(...g.ring.map((p) => p[1])) })), verde = (d: number) => { const p = path.sample(d); return franjas.some((f) => p.x > f.x0 && p.x < f.x1 && p.y > f.y0 && p.y < f.y1 && inside([p.x, p.y], f.ring)); };
  const bordes = [0]; let como = verde(0.5); const suyo = [como]; for (let d = 1; d < path.length; d += 1) if (verde(d) !== como) { como = !como; if (d - bordes.at(-1)! < 3) { bordes.pop(); suyo.pop(); if (!bordes.length) { bordes.push(0); suyo.push(como); } } else { bordes.push(d); suyo.push(como); } } bordes.push(path.length);
  bordes.slice(1).forEach((hasta, i) => {
    const de = bordes[i]; if (hasta - de < 0.3) return;
    if (!suyo[i]) { // Entre el prado y la calle hay unos cinco metros de andén, más altos que la calzada.
      const u = suyo[i - 1] ? Math.min(hasta, de + 4.9) : de, v = suyo[i + 1] ? Math.max(u, hasta - 4.9) : hasta; for (const [a, b, h] of [[de, u, 0.195], [u, v, 0.085], [v, hasta, 0.195]]) if (b - a > 0.2) for (const o of [-0.5, 0.5]) extrude(solid, at, a, b, 6, slab(o - 0.05, o + 0.05, 0, h), M.rail);
      return; }
    extrude(solid, at, de, hasta, 6, [[-1.55, 0.1], [-1.2, 0.29], [1.2, 0.29], [1.55, 0.1], [1.55, -0.4], [-1.55, -0.4]], '#8b8174'); for (const o of [-0.5, 0.5]) extrude(solid, at, de, hasta, 6, slab(o - 0.05, o + 0.05, 0.28, 0.46), M.rail);
    for (let d = de + 0.4; d < hasta - 0.2; d += 1.6) { const p = at(d); beam(solid, [p.x + p.dy, p.y - p.dx, p.z + 0.31], [p.x - p.dy, p.y + p.dx, p.z + 0.31], 0.09, '#5c4636'); }
  });
  const mesh = new THREE.Mesh(solid.geometry(), material); mesh.receiveShadow = true; mesh.name = 'carrilera'; group.add(mesh);
}
