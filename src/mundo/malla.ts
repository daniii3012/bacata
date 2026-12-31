// Constructores de malla: suelo pegado al terreno y volúmenes con fachada.
import earcut from 'earcut';
import * as THREE from 'three';
import type { Point, Ring, Terrain } from './plano.ts';

class Numbers {
  data: Float32Array;
  size = 0;
  constructor(start = 4096) { this.data = new Float32Array(start); }
  push(...values: number[]) {
    if (this.size + values.length > this.data.length) { const next = new Float32Array(this.data.length * 2 + values.length); next.set(this.data); this.data = next; }
    for (const v of values) this.data[this.size++] = v;
  }
  done() { return this.data.slice(0, this.size); }
}
const rgb = new Map<string, [number, number, number]>();
/** Color en espacio lineal, guardado para no convertirlo mil veces. */
export function tone(hex: string, shade = 1): [number, number, number] {
  let c = rgb.get(hex);
  if (!c) { const k = new THREE.Color(hex); c = [k.r, k.g, k.b]; rgb.set(hex, c); }
  return shade === 1 ? c : [c[0] * shade, c[1] * shade, c[2] * shade];
}

/** Parte un polígono convexo por las líneas de una rejilla de triángulos. */
export function enCeldas(poly: number[], x0: number, y0: number, step: number, emit: (piece: number[]) => void) {
  slice(poly, 1 / step, 0, x0 / step, (a) => slice(a, 0, 1 / step, y0 / step, (b) => slice(b, 1 / step, 1 / step, (x0 + y0) / step, emit)));
}
function slice(poly: number[], a: number, b: number, origin: number, next: (piece: number[]) => void) {
  let min = Infinity, max = -Infinity;
  for (let i = 0; i < poly.length; i += 2) { const d = poly[i] * a + poly[i + 1] * b - origin; if (d < min) min = d; if (d > max) max = d; }
  let rest = poly;
  for (let k = Math.floor(min + 1e-7) + 1; k < max - 1e-7; k++) {
    const low: number[] = [], high: number[] = [];
    for (let i = 0; i < rest.length; i += 2) {
      const j = (i + 2) % rest.length;
      const da = rest[i] * a + rest[i + 1] * b - origin - k, db = rest[j] * a + rest[j + 1] * b - origin - k;
      if (da <= 0) low.push(rest[i], rest[i + 1]);
      if (da >= 0) high.push(rest[i], rest[i + 1]);
      if ((da < 0 && db > 0) || (da > 0 && db < 0)) { const t = da / (da - db), x = rest[i] + (rest[j] - rest[i]) * t, y = rest[i + 1] + (rest[j + 1] - rest[i + 1]) * t; low.push(x, y); high.push(x, y); }
    }
    if (low.length >= 6) next(low);
    rest = high;
    if (rest.length < 6) return;
  }
  next(rest);
}

/** Parte polígonos por las mismas líneas de la malla del terreno para que calquen su relieve. */
type Tinte = [number, number, number] | ((x: number, y: number) => [number, number, number]);
export class Drape {
  private position = new Numbers(1 << 16);
  private color = new Numbers(1 << 16);
  private terrain: Terrain;
  constructor(terrain: Terrain) { this.terrain = terrain; }

  polygon(rings: Ring[], color: [number, number, number], lift = 0) {
    const flat: number[] = [], holes: number[] = [];
    rings.forEach((ring, i) => { if (i) holes.push(flat.length / 2); for (const p of ring) flat.push(p[0], p[1]); });
    const index = earcut(flat, holes.length ? holes : undefined, 2);
    for (let i = 0; i < index.length; i += 3) this.convex([0, 1, 2].flatMap((k) => [flat[index[i + k] * 2], flat[index[i + k] * 2 + 1]]), color, lift);
  }
  /** Franja a lo largo de una línea; `from` y `to` son metros a izquierda y derecha del eje. */
  ribbon(line: Ring, from: number, to: number, color: [number, number, number], lift = 0, dash?: [number, number]) {
    const normals = line.map((_, i) => {
      const a = line[Math.max(0, i - 1)], b = line[Math.min(line.length - 1, i + 1)];
      const size = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      return [(b[1] - a[1]) / size, -(b[0] - a[0]) / size];
    });
    let run = 0;
    for (let i = 1; i < line.length; i++) {
      const [a, b, n, m] = [line[i - 1], line[i], normals[i - 1], normals[i]];
      const size = Math.hypot(b[0] - a[0], b[1] - a[1]);
      const pieces: [number, number][] = [];
      if (!dash) pieces.push([0, 1]);
      else {
        const period = dash[0] + dash[1];
        for (let k = Math.floor(run / period) * period; k < run + size; k += period) { const p = Math.max(0, (k - run) / size), q = Math.min(1, (k + dash[0] - run) / size); if (q > p) pieces.push([p, q]); }
      }
      run += size;
      const at = (t: number, side: number) => [a[0] + (b[0] - a[0]) * t + (n[0] + (m[0] - n[0]) * t) * side, a[1] + (b[1] - a[1]) * t + (n[1] + (m[1] - n[1]) * t) * side];
      for (const [p, q] of pieces) this.convex([...at(p, from), ...at(p, to), ...at(q, to), ...at(q, from)], color, lift);
    }
  }
  /** Camino de tierra: en el color viajan los metros al eje y el medio ancho, para que el material dibuje huellas y orillas. */
  huella(line: Ring, ancho: number, lift = 0) {
    const w = ancho / 2 + 0.9, normales = line.map((_, i): Point => { const a = line[Math.max(0, i - 1)], b = line[Math.min(line.length - 1, i + 1)], s = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[1] - a[1]) / s, -(b[0] - a[0]) / s]; });
    for (let i = 1; i < line.length; i++) {
      const [a, b, n, m] = [line[i - 1], line[i], normales[i - 1], normales[i]], dx = b[0] - a[0], dy = b[1] - a[1], s = Math.hypot(dx, dy) || 1;
      this.convex([a[0] - n[0] * w, a[1] - n[1] * w, a[0] + n[0] * w, a[1] + n[1] * w, b[0] + m[0] * w, b[1] + m[1] * w, b[0] - m[0] * w, b[1] - m[1] * w], (x, y) => [((x - a[0]) * dy - (y - a[1]) * dx) / s, ancho / 2, 0], lift);
    }
  }
  private convex(poly: number[], color: Tinte, lift: number) { const { x0, y0, step } = this.terrain; enCeldas(poly, x0, y0, step, (c) => this.emit(c, color, lift)); }
  private emit(piece: number[], color: Tinte, lift: number) {
    let sum = 0;
    for (let i = 0, j = piece.length - 2; i < piece.length; j = i, i += 2) sum += piece[j] * piece[i + 1] - piece[i] * piece[j + 1];
    if (Math.abs(sum) < 1e-3) return;
    const put = (i: number) => { this.position.push(piece[i], this.terrain.height(piece[i], piece[i + 1]) + lift, -piece[i + 1]); this.color.push(...(typeof color === 'function' ? color(piece[i], piece[i + 1]) : color)); };
    for (let i = 2; i + 2 < piece.length; i += 2) { put(0); put(sum > 0 ? i : i + 2); put(sum > 0 ? i + 2 : i); }
  }
  geometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(this.position.done(), 3));
    g.setAttribute('color', new THREE.BufferAttribute(this.color.done(), 3)); g.computeVertexNormals();
    return g;
  }
}

/** Clases de fachada que entiende el material: 0 lisa, 1 ventanas sueltas, 2 franjas de vidrio, 3 torre de vidrio, 4 bodega, 5 vitrina abajo, 6 vidrio limpio de estación. Con `plaster` se suma 10: pañete pintado en vez de ladrillo. */
export type Facade = 0 | 1 | 2 | 3 | 4 | 5 | 6;

const BAY: Record<number, [number, number]> = { 0: [3, 3], 1: [3.1, 2.8], 2: [5.4, 3.4], 3: [1.7, 3.4], 4: [7, 8], 5: [3.4, 3.1], 6: [2.2, 2.6] };
/** Módulo de ventana ajustado para que quepa un número entero en el ancho y en el alto. */
export function bay(kind: number, seed: number, size: number, tall: number): [number, number] {
  const [w, h] = BAY[kind], want = kind === 1 ? w - 0.3 + seed * 0.9 : w;
  return [Math.min(9.9, size / Math.max(1, Math.round(size / want))), Math.min(9.4, tall / Math.max(1, Math.round(tall / h)))];
}
const pack = ([w, h]: [number, number]) => Math.floor(w * 100) + h / 10;
/** Bloque sin pañetar: lo que de una casa de barrio no da a la calle. */
const CULATA = tone('#9c5e44');
/** Volúmenes con atributos de fachada: `facade` = metros a lo largo, metros sobre el piso, clase + azar, módulo empacado. */
export class Solid {
  private position = new Numbers(1 << 14);
  private color = new Numbers(1 << 14);
  private facade = new Numbers(1 << 14);
  private index: number[] = [];
  private count = 0;

  quad(points: number[][], color: [number, number, number], facade: number[] = [0, 0, 0, 0, 0, 0, 0, 0], kind = 10, module = pack(BAY[Math.floor(kind) % 10])) {
    points.forEach((p, i) => { this.position.push(p[0], p[2], -p[1]); this.color.push(...color); this.facade.push(facade[i * 2] ?? 0, facade[i * 2 + 1] ?? 0, kind, module); });
    this.index.push(this.count, this.count + 1, this.count + 2);
    if (points.length === 4) this.index.push(this.count, this.count + 2, this.count + 3);
    this.count += points.length;
  }
  walls(ring: Ring, z0: number, z1: number, color: [number, number, number], kind: Facade = 0, seed = 0, ground = z0, tall = z1 - ground, plaster = true, culatas?: (desde: Point) => boolean) {
    for (const { a, b, size, luck } of wallsOf(ring, seed)) {
      const cruda = culatas?.(a);
      this.quad([[...a, z0], [...b, z0], [...b, z1], [...a, z1]], cruda ? CULATA : color, [0, z0 - ground, size, z0 - ground, size, z1 - ground, 0, z1 - ground], (size < 2 && kind < 4 ? 0 : kind) + luck + (plaster && !cruda ? 10 : 0), pack(bay(kind, luck, size, Math.max(1, tall))));
    }
  }
  cap(ring: Ring, z: number, color: [number, number, number]) {
    const flat = ring.flat(), index = earcut(flat);
    for (const p of ring) { this.position.push(p[0], z, -p[1]); this.color.push(...color); this.facade.push(0, 0, 0, 300.3); }
    for (let i = 0; i < index.length; i += 3) this.index.push(this.count + index[i], this.count + index[i + 1], this.count + index[i + 2]);
    this.count += ring.length;
  }
  /** Tejado a dos o cuatro aguas sobre un contorno convexo: sube hasta un caballete en el eje largo. */
  hip(ring: Ring, z: number, pitch: number, color: [number, number, number], gable = 0) {
    const b = boxOf(ring);
    const rise = (b.width / 2) * pitch, half = Math.max(0, (b.length - b.width * (1 - gable)) / 2);
    const ridge = [-half, half].map((k) => [b.center[0] + b.long[0] * k, b.center[1] + b.long[1] * k, z + rise]);
    const side = (p: Point) => ((p[0] - b.center[0]) * b.long[0] + (p[1] - b.center[1]) * b.long[1] < 0 ? ridge[0] : ridge[1]);
    const ccw = signed(ring) > 0;
    for (let i = 0; i < ring.length; i++) {
      const a = ring[ccw ? i : ring.length - 1 - i], c = ring[ccw ? (i + 1) % ring.length : (2 * ring.length - 2 - i) % ring.length];
      const ra = side(a), rc = side(c);
      this.quad(ra === rc ? [[...a, z], [...c, z], rc] : [[...a, z], [...c, z], rc, ra], color, undefined, 0);
    }
    return rise;
  }
  get empty() { return this.count === 0; }
  /** Índices que lleva: sirve para saber qué tramo ocupa cada edificio. */
  get indices() { return this.index.length; }
  geometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(this.position.done(), 3));
    g.setAttribute('color', new THREE.BufferAttribute(this.color.done(), 3));
    g.setAttribute('facade', new THREE.BufferAttribute(this.facade.done(), 4));
    g.setIndex(this.count > 65535 ? new THREE.BufferAttribute(new Uint32Array(this.index), 1) : new THREE.BufferAttribute(new Uint16Array(this.index), 1));
    return g;
  }
}

/** Paredes de un contorno en orden, con su suerte: la usan el muro y el relieve cercano para coincidir. Cada una empieza su propia cuenta y las ventanas quedan centradas. */
export function wallsOf(ring: Ring, seed: number) {
  const ccw = signed(ring) > 0, out: { a: Point; b: Point; size: number; luck: number }[] = []; let run = 0;
  for (let i = 0; i < ring.length; i++) {
    const a = ring[ccw ? i : ring.length - 1 - i], b = ring[ccw ? (i + 1) % ring.length : (2 * ring.length - 2 - i) % ring.length], size = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (size < 0.05) continue; out.push({ a, b, size, luck: ((seed + run * 0.013) % 1) * 0.98 }); run += size;
  }
  return out;
}
const signed = (ring: Ring) => ring.reduce((s, p, i) => { const q = ring[(i + 1) % ring.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0);

export function boxOf(ring: Ring) {
  let best: { area: number; long: Point; length: number; width: number; center: Point } | undefined;
  for (let i = 0; i < ring.length; i++) {
    const a = ring[i], b = ring[(i + 1) % ring.length], size = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (size < 0.5) continue;
    const u: Point = [(b[0] - a[0]) / size, (b[1] - a[1]) / size], v: Point = [-u[1], u[0]];
    let u0 = Infinity, u1 = -Infinity, v0 = Infinity, v1 = -Infinity;
    for (const p of ring) { const s = p[0] * u[0] + p[1] * u[1], t = p[0] * v[0] + p[1] * v[1]; u0 = Math.min(u0, s); u1 = Math.max(u1, s); v0 = Math.min(v0, t); v1 = Math.max(v1, t); }
    const total = (u1 - u0) * (v1 - v0);
    if (best && best.area <= total) continue;
    const mu = (u0 + u1) / 2, mv = (v0 + v1) / 2, center: Point = [u[0] * mu + v[0] * mv, u[1] * mu + v[1] * mv];
    best = u1 - u0 >= v1 - v0 ? { area: total, long: u, length: u1 - u0, width: v1 - v0, center } : { area: total, long: v, length: v1 - v0, width: u1 - u0, center };
  }
  return best!;
}
/** Apaga y prende edificios sueltos dentro de las mallas grandes, dejando su tramo de índices en un solo punto. */
export class Casco {
  private tramos = new Map<number, { solid: Solid; desde: number; hasta: number }>(); private indices = new Map<Solid, THREE.BufferAttribute>(); private apagados = new Map<number, Uint32Array | Uint16Array>();
  anotar(i: number, solid: Solid, desde: number) { this.tramos.set(i, { solid, desde, hasta: solid.indices }); }
  enlazar(solid: Solid, g: THREE.BufferGeometry) { const i = g.getIndex() as THREE.BufferAttribute; i.setUsage(THREE.DynamicDrawUsage); this.indices.set(solid, i); }
  ver(edificios: number[], si: boolean) {
    for (const e of edificios) {
      const t = this.tramos.get(e), dato = t && this.indices.get(t.solid); if (!t || !dato || si !== this.apagados.has(e)) continue; const a = dato.array as Uint32Array;
      if (si) { a.set(this.apagados.get(e)!, t.desde); this.apagados.delete(e); } else { this.apagados.set(e, a.slice(t.desde, t.hasta)); a.fill(a[t.desde], t.desde, t.hasta); }
      dato.addUpdateRange(t.desde, t.hasta - t.desde); dato.needsUpdate = true;
    }
  }
}
