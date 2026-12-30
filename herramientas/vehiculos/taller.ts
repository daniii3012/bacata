// Taller de latonería: el cuerpo nace como un volumen continuo y sobre su piel se cortan juntas, vidrios, farolas y parrillas.
// Metros; x hacia la derecha de quien maneja, y arriba, z hacia atrás desde la trompa.
import * as THREE from 'three';
import { vacia, type Malla } from './malla.ts';

export type P2 = [number, number]; export type Plano = (u: number, v: number) => number; export type Campo = (x: number, y: number, z: number) => number;
export const mezcla = (a: number, b: number, t: number) => a + (b - a) * t;
export const paso = (a: number, b: number, v: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
/** Unión e intersección con chaflán redondo de radio `r`. */
export const une = (a: number, b: number, r: number) => { const h = Math.max(r - Math.abs(a - b), 0) / (r || 1); return Math.min(a, b) - h * h * r * 0.25; };
export const corta = (a: number, b: number, r: number) => -une(-a, -b, r);

/** Curva cerrada o abierta que pasa por los puntos. */
export function curva(p: P2[], cerrada = false, n = 10): P2[] {
  const out: P2[] = [], m = p.length, at = (i: number) => (cerrada ? p[(i + m) % m] : p[Math.max(0, Math.min(m - 1, i))]);
  for (let i = 0; i < (cerrada ? m : m - 1); i++) { const [a, b, c, d] = [at(i - 1), at(i), at(i + 1), at(i + 2)]; for (let k = 0; k < n; k++) { const t = k / n, t2 = t * t, t3 = t2 * t; out.push([0, 1].map((q) => 0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t2 + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t3)) as P2); } }
  if (!cerrada) out.push(p[m - 1]); return out;
}
/** Contorno de esquinas; el tercer número es el radio con que se redondea cada una. */
export function contorno(p: [number, number, number?][]): P2[] {
  const m = p.length, out: P2[] = [];
  p.forEach(([x, y, r = 0], i) => { if (!r) { out.push([x, y]); return; } const a = p[(i + m - 1) % m], b = p[(i + 1) % m], la = Math.hypot(a[0] - x, a[1] - y), lb = Math.hypot(b[0] - x, b[1] - y), k = Math.min(r, la * 0.49, lb * 0.49), A: P2 = [x + ((a[0] - x) / la) * k, y + ((a[1] - y) / la) * k], B: P2 = [x + ((b[0] - x) / lb) * k, y + ((b[1] - y) / lb) * k]; for (let q = 0; q <= 6; q++) { const t = q / 6, s = 1 - t; out.push([s * s * A[0] + 2 * s * t * x + t * t * B[0], s * s * A[1] + 2 * s * t * y + t * t * B[1]]); } });
  return out;
}
/** Distancia con signo a un contorno cerrado: negativa adentro. */
export function adentro(p: P2[]): Plano {
  const n = p.length, d = new Float64Array(n * 5); p.forEach(([x, y], i) => { const [a, b] = p[(i + 1) % n], u = a - x, v = b - y; d.set([x, y, u, v, 1 / (u * u + v * v || 1)], i * 5); });
  return (u, v) => { let mejor = Infinity, dentro = false; for (let i = 0; i < n * 5; i += 5) { const px = u - d[i], py = v - d[i + 1], ex = d[i + 2], ey = d[i + 3]; let t = (px * ex + py * ey) * d[i + 4]; t = t < 0 ? 0 : t > 1 ? 1 : t; const qx = px - ex * t, qy = py - ey * t, l = qx * qx + qy * qy; if (l < mejor) mejor = l; if (d[i + 1] > v !== d[i + 1] + ey > v && u < d[i] + (ex * (v - d[i + 1])) / ey) dentro = !dentro; } return dentro ? -Math.sqrt(mejor) : Math.sqrt(mejor); };
}
/** Distancia a una línea abierta. */
export function linea(p: P2[]): Plano { return (u, v) => { let m = Infinity, s = 1; for (let i = 1; i < p.length; i++) { const [x, y] = p[i - 1], ex = p[i][0] - x, ey = p[i][1] - y, t = Math.min(1, Math.max(0, ((u - x) * ex + (v - y) * ey) / (ex * ex + ey * ey || 1))), qx = u - x - ex * t, qy = v - y - ey * t, l = Math.hypot(qx, qy); if (l < m - 1e-9) { m = l; s = ex * qy - ey * qx < 0 ? -1 : 1; } } return m * s; }; }
export const circulo = (cx: number, cy: number, r: number): Plano => (u, v) => Math.hypot(u - cx, v - cy) - r;
export const caja = (cx: number, cy: number, w: number, h: number, r = 0): Plano => (u, v) => { const a = Math.abs(u - cx) - w + r, b = Math.abs(v - cy) - h + r; return Math.hypot(Math.max(a, 0), Math.max(b, 0)) + Math.min(Math.max(a, b), 0) - r; };
/** Función suave de una variable que pasa por los puntos, sin pasarse de largo. */
export function suave(p: P2[]): (t: number) => number {
  const n = p.length, m = p.map((_, i) => { if (!i || i === n - 1) return 0; const a = (p[i][1] - p[i - 1][1]) / (p[i][0] - p[i - 1][0]), b = (p[i + 1][1] - p[i][1]) / (p[i + 1][0] - p[i][0]); return a * b <= 0 ? 0 : (2 * a * b) / (a + b); }); if (n > 1) { m[0] = (p[1][1] - p[0][1]) / (p[1][0] - p[0][0]); m[n - 1] = (p[n - 1][1] - p[n - 2][1]) / (p[n - 1][0] - p[n - 2][0]); }
  return (t) => { if (t <= p[0][0]) return p[0][1]; if (t >= p[n - 1][0]) return p[n - 1][1]; let i = 1; while (p[i][0] < t) i++; const [x0, y0] = p[i - 1], [x1, y1] = p[i], h = x1 - x0, u = (t - x0) / h, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * y0 + (u3 - 2 * u2 + u) * h * m[i - 1] + (3 * u2 - 2 * u3) * y1 + (u3 - u2) * h * m[i]; };
}

export type Tono = [number, number, number];
export const tono = (hex: string): Tono => { const n = parseInt(hex.slice(1), 16); return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255]; };
/** Una zona de la piel: dónde es, de qué está hecha y cuánto se hunde. `quita` la borra y `lente` le pone encima un vidrio claro. */
export type Zona = { en: (c: Punto) => boolean; fin: number; color: string; hondo?: number | ((c: Punto) => number); canto?: string; quita?: boolean; lente?: string; vidrio?: boolean };
export type Punto = { x: number; y: number; z: number; nx: number; ny: number; nz: number };
export type Corte = (p: Punto) => number;

/** Piel cortable. `forma`, si existe, vuelve a pegar al volumen los vértices nuevos. */
export class Piel {
  pos: number[] = []; nor: number[] = []; idx: number[] = [];
  private forma?: Campo;
  constructor(forma?: Campo) { this.forma = forma; }
  punto(i: number): Punto { const { pos: p, nor: n } = this; return { x: p[i * 3], y: p[i * 3 + 1], z: p[i * 3 + 2], nx: n[i * 3], ny: n[i * 3 + 1], nz: n[i * 3 + 2] }; }
  private pegar(x: number, y: number, z: number, vueltas: number): [number, number, number, number, number, number] {
    const f = this.forma!, e = 0.0016; let gx = 0, gy = 0, gz = 0;
    for (let k = 0; k <= vueltas; k++) { gx = f(x + e, y, z) - f(x - e, y, z); gy = f(x, y + e, z) - f(x, y - e, z); gz = f(x, y, z + e) - f(x, y, z - e); const l = gx * gx + gy * gy + gz * gz || 1; if (k === vueltas) break; const s = (Math.max(-0.02, Math.min(0.02, f(x, y, z))) * 2 * e) / l; x -= gx * s; y -= gy * s; z -= gz * s; }
    const l = Math.hypot(gx, gy, gz) || 1; return [x, y, z, gx / l, gy / l, gz / l];
  }
  vertice(x: number, y: number, z: number, n?: [number, number, number], vueltas = 1) { if (this.forma) { const q = this.pegar(x, y, z, vueltas); this.pos.push(q[0], q[1], q[2]); this.nor.push(q[3], q[4], q[5]); } else { this.pos.push(x, y, z); const l = Math.hypot(...n!) || 1; this.nor.push(n![0] / l, n![1] / l, n![2] / l); } return this.pos.length / 3 - 1; }
  /** Parte los triángulos por donde `f` vale cero. */
  cortar(f: Corte) {
    const n = this.pos.length / 3, v = new Float64Array(n); for (let i = 0; i < n; i++) { const q = f(this.punto(i)); v[i] = Math.abs(q) < 0.0005 ? 0 : q; }
    const nuevos = new Map<number, number>(), out: number[] = [], medio = (a: number, b: number) => { const k = a < b ? a * 4194304 + b : b * 4194304 + a; let m = nuevos.get(k); if (m === undefined) { const t = v[a] / (v[a] - v[b]), g = (d: number[], q: number) => mezcla(d[a * 3 + q], d[b * 3 + q], t); m = this.vertice(g(this.pos, 0), g(this.pos, 1), g(this.pos, 2), [g(this.nor, 0), g(this.nor, 1), g(this.nor, 2)]); nuevos.set(k, m); } return m; };
    for (let i = 0; i < this.idx.length; i += 3) {
      const t = [this.idx[i], this.idx[i + 1], this.idx[i + 2]], s = t.map((a) => Math.sign(v[a])); if (Math.min(...s) >= 0 || Math.max(...s) <= 0) { out.push(...t); continue; }
      const solo = s.includes(0) ? s.indexOf(0) : s.findIndex((a) => s.filter((b) => b === a).length === 1), a = t[solo], b = t[(solo + 1) % 3], c = t[(solo + 2) % 3];
      if (s[solo] === 0) { const m = medio(b, c); out.push(a, b, m, a, m, c); } else { const p = medio(a, b), q = medio(a, c); out.push(a, p, q, p, b, c, p, c, q); }
    }
    this.idx = out; return this;
  }
  /** Una junta fina: primero el eje y luego sus dos orillas. */
  junta(f: Corte, ancho = 0.003) { this.cortar(f); this.cortar((p) => Math.abs(f(p)) - ancho); return this; }
  espejo() { const n = this.pos.length / 3, m = new Map<number, number>(), viejos = this.idx; for (let i = 0; i < n; i++) { if (Math.abs(this.pos[i * 3]) < 1e-5) m.set(i, i); else { m.set(i, this.pos.length / 3); this.pos.push(-this.pos[i * 3], this.pos[i * 3 + 1], this.pos[i * 3 + 2]); this.nor.push(-this.nor[i * 3], this.nor[i * 3 + 1], this.nor[i * 3 + 2]); } } const mas: number[] = []; for (let i = 0; i < viejos.length; i += 3) mas.push(m.get(viejos[i])!, m.get(viejos[i + 2])!, m.get(viejos[i + 1])!); this.idx = [...viejos, ...mas]; return this; }
  /** Viste la piel: gana la primera zona que contenga el centro del triángulo. */
  vestir(zonas: Zona[], base: { fin: number; color: string }, a: Malla, vidrio: Malla) {
    const todas: Zona[] = [...zonas, { en: () => true, ...base }], de = new Int16Array(this.idx.length / 3), P = (i: number) => this.punto(i);
    for (let t = 0; t < de.length; t++) { const [p, q, r] = [0, 1, 2].map((k) => P(this.idx[t * 3 + k])), c = { x: 0, y: 0, z: 0, nx: 0, ny: 0, nz: 0 } as Punto; for (const k of ['x', 'y', 'z', 'nx', 'ny', 'nz'] as const) c[k] = (p[k] + q[k] + r[k]) / 3; de[t] = todas.findIndex((z) => z.en(c)); }
    const hondo = (z: Zona, i: number) => (typeof z.hondo === 'function' ? z.hondo(P(i)) : (z.hondo ?? 0)), sitio = (z: Zona, i: number) => { const p = P(i), h = hondo(z, i); return [p.x - p.nx * h, p.y - p.ny * h, p.z - p.nz * h] as const; }, puestos = new Map<string, number>();
    const poner = (d: Malla, z: Zona, n: number, i: number, fin: number, color: Tono, h0 = false) => { const k = `${d === a ? 'a' : 'v'}${h0 ? 'l' : ''}${n},${i}`; let m = puestos.get(k); if (m === undefined) { const p = P(i), q = h0 ? ([p.x, p.y, p.z] as const) : sitio(z, i); m = d.pos.length / 3; d.pos.push(...q); d.nor.push(p.nx, p.ny, p.nz); d.col.push(...color); d.fin.push(fin); puestos.set(k, m); } return m; };
    const lados = new Map<number, number>();
    for (let t = 0; t < de.length; t++) {
      const n = de[t], z = todas[n], ids = [0, 1, 2].map((k) => this.idx[t * 3 + k]);
      if (!z.quita) { const d = z.vidrio ? vidrio : a; for (const i of ids) d.idx.push(poner(d, z, n, i, z.fin, tono(z.color))); }
      if (z.lente) for (const i of ids) vidrio.idx.push(poner(vidrio, z, n, i, 13, tono(z.lente), true));
      for (let k = 0; k < 3; k++) {
        const p = ids[k], q = ids[(k + 1) % 3], k1 = p < q ? p * 4194304 + q : q * 4194304 + p, otro = lados.get(k1); if (otro === undefined) { lados.set(k1, t); continue; }
        const zb = todas[de[otro]]; if (de[otro] === n) continue; const h = [hondo(z, p), hondo(z, q), hondo(zb, p), hondo(zb, q)]; if (Math.max(Math.abs(h[0] - h[2]), Math.abs(h[1] - h[3])) < 0.0045) continue;
        const baja = h[0] + h[1] > h[2] + h[3] ? z : zb, tb = baja === z ? t : otro, [A, B, C, D] = [sitio(z, p), sitio(z, q), sitio(zb, q), sitio(zb, p)], u = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], np = P(p), w = [np.nx, np.ny, np.nz]; let N = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]];
        const c = [0, 1, 2].map((e) => [0, 1, 2].reduce((s, j) => s + this.pos[this.idx[tb * 3 + j] * 3 + e], 0) / 3 - A[e]); if (N[0] * c[0] + N[1] * c[1] + N[2] * c[2] < 0) N = N.map((e) => -e); const l = Math.hypot(...(N as [number, number, number])) || 1, m = a.pos.length / 3, color = tono(baja.canto ?? '#0c0c0e');
        for (const v of [A, B, C, D]) { a.pos.push(...v); a.nor.push(N[0] / l, N[1] / l, N[2] / l); a.col.push(...color); a.fin.push(baja.canto ? baja.fin : 7); } a.idx.push(m, m + 1, m + 2, m, m + 2, m + 3);
      }
    }
  }
}

/** Convierte un volumen en piel. Con `mitad` solo hace el lado derecho, listo para `espejo`. */
export function pelar(f: Campo, [x0, y0, z0]: number[], [x1, y1, z1]: number[], h: number, mitad = false, pegado = true): Piel {
  if (mitad) x0 = -h / 2; const nx = Math.ceil((x1 - x0) / h) + 1, ny = Math.ceil((y1 - y0) / h) + 1, nz = Math.ceil((z1 - z0) / h) + 1, d = new Float32Array(nx * ny * nz).fill(1), at = (i: number, j: number, k: number) => i + nx * (j + ny * k), B = 6;
  // Primero en bloques: donde el volumen queda lejos no vale la pena preguntar punto por punto.
  for (let k = 0; k < nz; k += B) for (let j = 0; j < ny; j += B) for (let i = 0; i < nx; i += B) {
    const c = f(x0 + (i + B / 2) * h, y0 + (j + B / 2) * h, z0 + (k + B / 2) * h), lejos = Math.abs(c) > B * h * 1.35;
    for (let c3 = k; c3 < Math.min(nz, k + B); c3++) for (let b = j; b < Math.min(ny, j + B); b++) for (let a = i; a < Math.min(nx, i + B); a++) d[at(a, b, c3)] = lejos ? c : f(x0 + a * h, y0 + b * h, z0 + c3 * h);
  }
  const piel = new Piel(pegado ? f : undefined), celda = new Int32Array(nx * ny * nz).fill(-1);
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    let sx = 0, sy = 0, sz = 0, n = 0, signo = 0; const v = [0, 1, 2, 3, 4, 5, 6, 7].map((q) => d[at(i + (q & 1), j + ((q >> 1) & 1), k + (q >> 2))]); for (const q of v) signo += q < 0 ? 1 : 0; if (!signo || signo === 8) continue;
    for (const [a, b] of [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]]) { if (v[a] < 0 === v[b] < 0) continue; const t = v[a] / (v[a] - v[b]); sx += (a & 1) + ((b & 1) - (a & 1)) * t; sy += ((a >> 1) & 1) + (((b >> 1) & 1) - ((a >> 1) & 1)) * t; sz += (a >> 2) + ((b >> 2) - (a >> 2)) * t; n++; }
    const m = piel.vertice(x0 + (i + sx / n) * h, y0 + (j + sy / n) * h, z0 + (k + sz / n) * h, [0, 1, 0], 3); if (mitad && i === 0) { piel.pos[m * 3] = 0; piel.nor[m * 3] = 0; } celda[at(i, j, k)] = m;
  }
  const cara = (a: number, b: number, c: number, e: number, derecho: boolean) => { if (a < 0 || b < 0 || c < 0 || e < 0) return; if (derecho) piel.idx.push(a, b, c, a, c, e); else piel.idx.push(a, c, b, a, e, c); };
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    const v = d[at(i, j, k)] < 0; if (v !== d[at(i + 1, j, k)] < 0) cara(celda[at(i, j - 1, k - 1)], celda[at(i, j, k - 1)], celda[at(i, j, k)], celda[at(i, j - 1, k)], v);
    if (i && v !== d[at(i, j + 1, k)] < 0) cara(celda[at(i - 1, j, k - 1)], celda[at(i - 1, j, k)], celda[at(i, j, k)], celda[at(i, j, k - 1)], v);
    if (i && v !== d[at(i, j, k + 1)] < 0) cara(celda[at(i - 1, j - 1, k)], celda[at(i, j - 1, k)], celda[at(i, j, k)], celda[at(i - 1, j, k)], v);
  }
  if (!pegado) { /* sin volumen: normales por geometría */ } return piel;
}

/** Junta piezas sueltas de three (cajas, tubos, tornos) en la malla del vehículo. */
export function pieza(d: Malla, g: THREE.BufferGeometry, fin: number, color: string, at: [number, number, number] = [0, 0, 0], giro: [number, number, number] = [0, 0, 0], lados: 'uno' | 'dos' = 'uno') {
  const M = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...giro, 'YXZ')).setPosition(...at), N = new THREE.Matrix3().getNormalMatrix(M), p = new THREE.Vector3(), c = tono(color);
  for (const s of lados === 'dos' ? [1, -1] : [1]) { const base = d.pos.length / 3, { position, normal } = g.attributes, ids = g.index ? Array.from(g.index.array) : Array.from({ length: position.count }, (_, i) => i); for (let i = 0; i < position.count; i++) { p.fromBufferAttribute(position, i).applyMatrix4(M); d.pos.push(p.x * s, p.y, p.z); p.fromBufferAttribute(normal, i).applyMatrix3(N).normalize(); d.nor.push(p.x * s, p.y, p.z); d.col.push(...c); d.fin.push(fin); } for (let i = 0; i < ids.length; i += 3) d.idx.push(ids[i] + base, ids[i + (s > 0 ? 1 : 2)] + base, ids[i + (s > 0 ? 2 : 1)] + base); }
}
/** Volumen suelto vestido de un solo material. */
export function bulto(d: Malla, f: Campo, lo: number[], hi: number[], h: number, fin: number, color: string, lados: 'uno' | 'dos' = 'uno') { const p = pelar(f, lo, hi, h); p.vestir([], { fin, color }, d, vacia()); if (lados === 'dos') { const n = p.pos.length / 3; for (let i = 0; i < n; i++) { p.pos[i * 3] *= -1; p.nor[i * 3] *= -1; } for (let i = 0; i < p.idx.length; i += 3) [p.idx[i + 1], p.idx[i + 2]] = [p.idx[i + 2], p.idx[i + 1]]; p.vestir([], { fin, color }, d, vacia()); } }
/** Bloque de cantos redondos, girado alrededor de su centro en el plano y–z. */
export const bloque = (cx: number, cy: number, cz: number, w: number, h: number, l: number, r: number, giro = 0): Campo => { const s = Math.sin(giro), c = Math.cos(giro); return (x, y, z) => { const v = y - cy, u = z - cz, a = Math.abs(x - cx) - w + r, b = Math.abs(v * c - u * s) - h + r, e = Math.abs(v * s + u * c) - l + r; return Math.hypot(Math.max(a, 0), Math.max(b, 0), Math.max(e, 0)) + Math.min(Math.max(a, b, e), 0) - r; }; };
