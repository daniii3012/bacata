// Horno de vehículos: recibe una malla con todos sus tornillos y entrega tres niveles livianos con la sombra de los rincones puesta.
import { MeshoptSimplifier as simplifier } from 'meshoptimizer';
import type { Nivel, Pieza } from '../../src/vehiculos/formato.ts';

await simplifier.ready;
export type Malla = { pos: number[]; nor: number[]; col: number[]; fin: number[]; idx: number[] };
export const vacia = (): Malla => ({ pos: [], nor: [], col: [], fin: [], idx: [] });
export const VIDRIO = 2;

/** Árbol de cajas para preguntar qué choca un rayo. */
export class Arbol {
  private caja: Float32Array; private hijo: Int32Array; private cuantos: Int32Array; private orden: Uint32Array; private n = 0;
  private t: Float32Array;
  constructor(pos: ArrayLike<number>, idx: ArrayLike<number>) {
    const m = idx.length / 3, c = new Float32Array(m * 3); this.t = new Float32Array(m * 9); this.orden = new Uint32Array(m).map((_, i) => i);
    for (let i = 0; i < m; i++) for (let k = 0; k < 3; k++) { let s = 0; for (let v = 0; v < 3; v++) { const p = pos[idx[i * 3 + v] * 3 + k]; this.t[i * 9 + v * 3 + k] = p; s += p; } c[i * 3 + k] = s / 3; }
    this.caja = new Float32Array(m * 2 * 6 + 12); this.hijo = new Int32Array(m * 2 + 2); this.cuantos = new Int32Array(m * 2 + 2);
    const armar = (a: number, b: number): number => {
      const yo = this.n++, o = yo * 6, B = this.caja; for (let k = 0; k < 3; k++) { B[o + k] = Infinity; B[o + 3 + k] = -Infinity; }
      const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
      for (let i = a; i < b; i++) { const q = this.orden[i]; for (let v = 0; v < 9; v++) { const p = this.t[q * 9 + v], k = v % 3; if (p < B[o + k]) B[o + k] = p; if (p > B[o + 3 + k]) B[o + 3 + k] = p; } for (let k = 0; k < 3; k++) { const p = c[q * 3 + k]; if (p < lo[k]) lo[k] = p; if (p > hi[k]) hi[k] = p; } }
      const eje = [0, 1, 2].sort((x, y) => hi[y] - lo[y] - hi[x] + lo[x])[0], medio = (lo[eje] + hi[eje]) / 2;
      if (b - a <= 4 || hi[eje] - lo[eje] < 1e-6) { this.hijo[yo] = a; this.cuantos[yo] = b - a; return yo; }
      let i = a, j = b - 1; while (i <= j) { if (c[this.orden[i] * 3 + eje] < medio) i++; else { const s = this.orden[i]; this.orden[i] = this.orden[j]; this.orden[j--] = s; } }
      if (i === a || i === b) i = (a + b) >> 1;
      armar(a, i); this.hijo[yo] = armar(i, b); return yo;
    };
    if (m) armar(0, m);
  }
  private pila = new Int32Array(128);
  /** Triángulo del último choque que se pidió completo. */ ultimo = -1;
  /** Distancia al primer choque antes de `lejos`; Infinity si pasa libre. Con `cualquiera` se conforma con el primero que encuentre. */
  rayo(x: number, y: number, z: number, dx: number, dy: number, dz: number, lejos: number, cualquiera = true) {
    if (!this.n) return Infinity;
    const { caja: B, hijo, cuantos, orden, t, pila } = this, ix = 1 / (dx || 1e-12), iy = 1 / (dy || 1e-12), iz = 1 / (dz || 1e-12); let s = 0, cerca = lejos, hubo = false; pila[s++] = 0;
    while (s) {
      const q = pila[--s], o = q * 6; let a = (B[o] - x) * ix, b = (B[o + 3] - x) * ix; if (a > b) { const w = a; a = b; b = w; }
      let c = (B[o + 1] - y) * iy, d = (B[o + 4] - y) * iy; if (c > d) { const w = c; c = d; d = w; } if (c > a) a = c; if (d < b) b = d;
      c = (B[o + 2] - z) * iz; d = (B[o + 5] - z) * iz; if (c > d) { const w = c; c = d; d = w; } if (c > a) a = c; if (d < b) b = d;
      if (b < a || b < 0 || a > cerca) continue;
      if (!cuantos[q]) { pila[s++] = hijo[q]; pila[s++] = q + 1; continue; }
      for (let i = hijo[q], fin = i + cuantos[q]; i < fin; i++) {
        const k = orden[i] * 9, ax = t[k], ay = t[k + 1], az = t[k + 2], e1x = t[k + 3] - ax, e1y = t[k + 4] - ay, e1z = t[k + 5] - az, e2x = t[k + 6] - ax, e2y = t[k + 7] - ay, e2z = t[k + 8] - az;
        const px = dy * e2z - dz * e2y, py = dz * e2x - dx * e2z, pz = dx * e2y - dy * e2x, det = e1x * px + e1y * py + e1z * pz; if (det > -1e-12 && det < 1e-12) continue;
        const f = 1 / det, sx = x - ax, sy = y - ay, sz = z - az, u = (sx * px + sy * py + sz * pz) * f; if (u < 0 || u > 1) continue;
        const rx = sy * e1z - sz * e1y, ry = sz * e1x - sx * e1z, rz = sx * e1y - sy * e1x, v = (dx * rx + dy * ry + dz * rz) * f; if (v < 0 || u + v > 1) continue;
        const h = (e2x * rx + e2y * ry + e2z * rz) * f; if (h > 1e-5 && h < cerca) { if (cualquiera) return h; cerca = h; hubo = true; this.ultimo = orden[i]; }
      }
    }
    return hubo ? cerca : Infinity;
  }
}
/** Direcciones parejas en la esfera. */
const esfera = (n: number) => Array.from({ length: n }, (_, i) => { const y = 1 - ((i + 0.5) / n) * 2, r = Math.sqrt(1 - y * y), a = i * 2.399963; return [Math.cos(a) * r, y, Math.sin(a) * r] as const; });

/** Deja solo los triángulos desde los que se alcanza a ver el cielo o la calle; `por` son las mallas que estorban. */
export function aLaVista(m: Malla, tapa: Arbol, rayos = 40, bajo = -0.75): Uint8Array {
  const dirs = esfera(rayos), out = new Uint8Array(m.idx.length / 3);
  for (let i = 0; i < out.length; i++) {
    const [a, b, c] = [0, 1, 2].map((v) => m.idx[i * 3 + v] * 3), P = m.pos, ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2];
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz); if (l < 1e-10) continue; nx /= l; ny /= l; nz /= l;
    // Un panel grande puede tener el centro tapado y verse por la orilla: se pregunta desde varios puntos.
    const puntos = 1 + Math.min(15, Math.floor(l / 0.012));
    mira: for (let q = 0; q < puntos; q++) { let u = q ? (q * 0.7549) % 1 : 1 / 3, w = q ? (q * 0.5698) % 1 : 1 / 3; if (u + w > 1) { u = 1 - u; w = 1 - w; } const x = P[a] + ux * u + vx * w, y = P[a + 1] + uy * u + vy * w, z = P[a + 2] + uz * u + vz * w;
    for (const [dx, dy, dz] of dirs) { if (dy < bajo) continue; const k = dx * nx + dy * ny + dz * nz, lado = k > 0 ? 1 : -1; if (Math.abs(k) < 0.06) continue; if (tapa.rayo(x + nx * lado * 0.0015, y + ny * lado * 0.0015, z + nz * lado * 0.0015, dx, dy, dz, 60) === Infinity) { out[i] = 1; break mira; } }
    }
  }
  return out;
}
export const filtrar = (m: Malla, deja: (tri: number) => boolean): Malla => ({ ...m, idx: m.idx.filter((_, i) => deja(Math.floor(i / 3))) });
export function unir(partes: Malla[]): Malla { const r = vacia(); for (const m of partes) { const base = r.pos.length / 3; for (const k of ['pos', 'nor', 'col', 'fin'] as const) for (const v of m[k]) r[k].push(v); for (const i of m.idx) r.idx.push(i + base); } return r; }

/** Une los vértices iguales y marca los de los bordes donde cambian el color o el acabado, para que una franja no se corra. */
function soldar(m: Malla) {
  const n = m.pos.length / 3, casas = new Map<string, number[]>(), a = new Uint32Array(n), marca = new Uint8Array(n);
  const lejos = (i: number, j: number) => Math.max(Math.abs(m.col[i * 3] - m.col[j * 3]), Math.abs(m.col[i * 3 + 1] - m.col[j * 3 + 1]), Math.abs(m.col[i * 3 + 2] - m.col[j * 3 + 2])) + (m.fin[i] === m.fin[j] ? 0 : 1);
  for (let i = 0; i < n; i++) {
    const k = `${Math.round(m.pos[i * 3] * 1e4)},${Math.round(m.pos[i * 3 + 1] * 1e4)},${Math.round(m.pos[i * 3 + 2] * 1e4)}`, casa = casas.get(k) ?? casas.set(k, []).get(k)!;
    const igual = casa.find((j) => lejos(i, j) < 0.01 && m.nor[i * 3] * m.nor[j * 3] + m.nor[i * 3 + 1] * m.nor[j * 3 + 1] + m.nor[i * 3 + 2] * m.nor[j * 3 + 2] > 0.94);
    a[i] = igual ?? i; if (igual === undefined) casa.push(i);
  }
  for (const casa of casas.values()) if (casa.length > 1 && casa.some((i) => lejos(i, casa[0]) > 0.06)) for (const i of casa) marca[i] = 2;
  return { idx: new Uint32Array(m.idx.map((i) => a[i])), marca };
}
/** Baja a `meta` triángulos sin separarse más de `error` metros de la forma original. */
export function simplificar(m: Malla, meta: number, error: number): Malla {
  const { idx, marca } = soldar(m), n = m.pos.length / 3; if (idx.length / 3 <= meta || idx.length < 60) return { ...m, idx: [...idx] };
  const datos = new Float32Array(n * 7); for (let i = 0; i < n; i++) { datos.set([m.nor[i * 3], m.nor[i * 3 + 1], m.nor[i * 3 + 2], m.col[i * 3], m.col[i * 3 + 1], m.col[i * 3 + 2], m.fin[i]], i * 7); }
  let [r, sobra] = simplifier.simplifyWithAttributes(idx, new Float32Array(m.pos), 3, datos, 7, [0.002, 0.002, 0.002, 0.02, 0.02, 0.02, 0.05], marca, Math.floor(meta) * 3, error, ['Permissive', 'Prune', 'ErrorAbsolute']);
  // De lejos los adornos sueltos impiden llegar a la meta: se juntan por cuadrícula.
  if (error > 0.03 && r.length / 3 > meta * 1.35) [r, sobra] = simplifier.simplifySloppy(r as Uint32Array<ArrayBuffer>, new Float32Array(m.pos), 3, null, Math.floor(meta) * 3, 0.05); void sobra;
  return { ...m, idx: [...r] };
}

/** De lejos cada triángulo lleva un solo color y un solo acabado: los del punto de la malla original que está tapando. */
export function repintar(m: Malla, de: Malla, arbol: Arbol, lejos: number): Malla {
  const r = vacia(), hechos = new Map<string, number>();
  for (let i = 0; i < m.idx.length; i += 3) {
    const v = [m.idx[i], m.idx[i + 1], m.idx[i + 2]], P = v.map((j) => [m.pos[j * 3], m.pos[j * 3 + 1], m.pos[j * 3 + 2]]), [a, b, c] = P, u = b.map((q, k) => q - a[k]), w = c.map((q, k) => q - a[k]);
    const n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(...n); if (l < 1e-9) continue; for (let k = 0; k < 3; k++) n[k] /= l;
    const votos = new Map<number, number[]>();
    for (const [p, q] of [[1 / 3, 1 / 3], [0.6, 0.2], [0.2, 0.6], [0.2, 0.2]]) { const o = a.map((x, k) => x + u[k] * p + w[k] * q); if (arbol.rayo(o[0] + n[0] * lejos, o[1] + n[1] * lejos, o[2] + n[2] * lejos, -n[0], -n[1], -n[2], lejos * 2.4, false) === Infinity) continue; const j = de.idx[arbol.ultimo * 3], f = de.fin[j], t = votos.get(f) ?? votos.set(f, [0, 0, 0, 0]).get(f)!; for (let k = 0; k < 3; k++) t[k] += de.col[j * 3 + k]; t[3]++; }
    if (!votos.size) for (const j of v) { const t = votos.get(m.fin[j]) ?? votos.set(m.fin[j], [0, 0, 0, 0]).get(m.fin[j])!; for (let k = 0; k < 3; k++) t[k] += m.col[j * 3 + k]; t[3]++; }
    const [fin, t] = [...votos].sort((x, y) => y[1][3] - x[1][3])[0], col = [0, 1, 2].map((k) => Math.round((t[k] / t[3]) * 40) / 40);
    for (const j of v) {
      let nor = [m.nor[j * 3], m.nor[j * 3 + 1], m.nor[j * 3 + 2]]; const recta = Math.hypot(...nor) > 0.4 && nor[0] * n[0] + nor[1] * n[1] + nor[2] * n[2] > 0.25; if (!recta) nor = n;
      const llave = `${j},${fin},${col}${recta ? '' : `,${n.map((q) => q.toFixed(1))}`}`; let k = hechos.get(llave); if (k === undefined) { k = r.pos.length / 3; hechos.set(llave, k); r.pos.push(m.pos[j * 3], m.pos[j * 3 + 1], m.pos[j * 3 + 2]); r.nor.push(...nor); r.col.push(...col); r.fin.push(fin); } r.idx.push(k);
    }
  } return r;
}

/** Cuánta luz del cielo le llega a cada vértice: 1 libre, 0 metido en un rincón. */
export function sombra(m: Malla, tapa: Arbol, piso = 0, rayos = 56) {
  const dirs = esfera(rayos), luz = new Float32Array(m.pos.length / 3).fill(-1);
  for (const i of m.idx) {
    if (luz[i] >= 0) continue;
    const [x, y, z] = [m.pos[i * 3], m.pos[i * 3 + 1], m.pos[i * 3 + 2]], [nx, ny, nz] = [m.nor[i * 3], m.nor[i * 3 + 1], m.nor[i * 3 + 2]]; let suma = 0, total = 0;
    for (const [dx, dy, dz] of dirs) {
      const k = dx * nx + dy * ny + dz * nz; if (k < 0.08) continue; total += k; let d = tapa.rayo(x + nx * 0.006, y + ny * 0.006, z + nz * 0.006, dx, dy, dz, 1.6, false);
      if (dy < 0) d = Math.min(d, Math.max(0, (y - piso) / -dy) * 1.5); suma += k * Math.min(1, d / 1.6) ** 0.6;
    }
    luz[i] = total ? suma / total : 1;
  }
  return luz;
}

export class Paquete {
  private trozos: Uint8Array[] = []; private largo = 0;
  meter(b: Uint8Array) { const desde = this.largo, relleno = (4 - (b.length % 4)) % 4; this.trozos.push(b, new Uint8Array(relleno)); this.largo += b.length + relleno; return desde; }
  /** Vértice de 16 bytes: posición en milímetros, acabado, sombra, normal y color. */
  pieza(nombre: string, m: Malla, luz: Float32Array): Pieza | undefined {
    if (!m.idx.length) return;
    const nuevo = new Map<number, number>(), idx = m.idx.map((i) => nuevo.get(i) ?? nuevo.set(i, nuevo.size).get(i)!), n = nuevo.size, b = new Uint8Array(n * 16), d = new DataView(b.buffer);
    for (const [i, j] of nuevo) {
      const o = j * 16; for (let k = 0; k < 3; k++) { const v = Math.round(m.pos[i * 3 + k] * 1000); if (Math.abs(v) > 32766) throw new Error(`${nombre}: ${v} mm no cabe`); d.setInt16(o + k * 2, v, true); }
      d.setUint8(o + 6, m.fin[i]); d.setUint8(o + 7, Math.round(Math.min(1, Math.max(0, luz[i])) * 255));
      for (let k = 0; k < 3; k++) { d.setInt8(o + 8 + k, Math.round(m.nor[i * 3 + k] * 127)); d.setUint8(o + 12 + k, Math.round(Math.min(1, Math.max(0, m.col[i * 3 + k])) * 255)); }
    }
    const ancho = n > 65535 ? 4 : 2, lista = ancho === 4 ? new Uint32Array(idx) : new Uint16Array(idx);
    return { nombre, vertices: [this.meter(b), n], indices: [this.meter(new Uint8Array(lista.buffer)), idx.length, ancho] };
  }
  cerrar(ficha: object) {
    const texto = new TextEncoder().encode(JSON.stringify(ficha)), relleno = (4 - (texto.length % 4)) % 4, out = new Uint8Array(8 + texto.length + relleno + this.largo), d = new DataView(out.buffer);
    d.setUint32(0, 0x31564742, true); d.setUint32(4, texto.length + relleno, true); out.set(texto, 8); out.fill(32, 8 + texto.length, 8 + texto.length + relleno); let o = 8 + texto.length + relleno; for (const t of this.trozos) { out.set(t, o); o += t.length; } return out;
  }
}
export type Meta = { a: number; b: number; c: number };
/** Hornea un cuerpo rígido: `opaca` y `vidrio` en metros. Devuelve los tres niveles ya empacados. */
/** `adorno` son piezas finas (rejillas, plumillas, reflectores) que solo existen de cerca y no se simplifican. */
/** Con `directo` las mallas ya vienen separadas en exterior y salón (p. ej. desde Blender), así no se pierden ranuras finas ni mordazas. */
const POCOS = process.env.BORRADOR ? 0.35 : 1;
export function hornear(p: Paquete, opaca: Malla, vidrio: Malla, meta: Meta, piso = 0, fino = 1, adorno?: Malla, directo?: { salon: Malla; sobre?: Malla }): Record<'a' | 'b' | 'c', Nivel> {
  const luna = filtrar(vidrio, (i) => vidrio.fin[vidrio.idx[i * 3]] !== 13);
  if (directo) {
    const todo = unir([opaca, directo.salon]), solido = new Arbol(todo.pos, todo.idx);
    const cara = (nombre: string, m: Malla) => p.pieza(nombre, m, sombra(m, solido, piso, 56 * POCOS)), juntar = (...x: (Pieza | undefined)[]) => x.filter((q): q is Pieza => !!q);
    const nPiel = (opaca.idx.length + (directo.sobre?.idx.length ?? 0)) / 3, nSalon = directo.salon.idx.length / 3;
    const parte = nSalon ? meta.a * Math.min(0.88, Math.max(0.55, nPiel / (nPiel + nSalon))) : meta.a, suelta = (directo.sobre?.idx.length ?? 0) / 3;
    const a = juntar(cara('cuerpo', unir([simplificar(opaca, Math.max(parte * 0.4, parte - suelta), 0.004 * fino), ...(directo.sobre ? [directo.sobre] : []), ...(adorno ? [adorno] : [])])), cara('salon', simplificar(directo.salon, meta.a - parte, 0.015 * fino)), cara('vidrio', simplificar(vidrio, meta.a * 0.14, 0.002 * fino)));
    const lejos = unir([opaca, ...(directo.sobre ? [directo.sobre] : []), luna]), blanco = new Arbol(lejos.pos, lejos.idx);
    return { a, b: juntar(cara('cuerpo', repintar(simplificar(lejos, meta.b, 0.045), lejos, blanco, 0.09))), c: juntar(cara('cuerpo', repintar(simplificar(lejos, meta.c, 0.15), lejos, blanco, 0.22))) };
  }
  const solido = new Arbol(opaca.pos, opaca.idx), todo = unir([opaca, luna]), cerrado = new Arbol(todo.pos, todo.idx);
  const fuera = aLaVista(opaca, cerrado, 64 * POCOS), calle = aLaVista(opaca, cerrado, 48 * POCOS, -0.12), resto = filtrar(opaca, (i) => !fuera[i]), seVe = aLaVista(resto, solido, 36 * POCOS), piel = filtrar(opaca, (i) => !!fuera[i]), salon = filtrar(resto, (i) => !!seVe[i]), lunas = filtrar(vidrio, () => true);
  const cara = (nombre: string, m: Malla) => p.pieza(nombre, m, sombra(m, solido, piso, 56 * POCOS)), juntar = (...x: (Pieza | undefined)[]) => x.filter((q): q is Pieza => !!q);
  const nPiel = piel.idx.length / 3, nSalon = salon.idx.length / 3;
  const parte = meta.a * Math.min(0.8, Math.max(0.55, nPiel / (nPiel + nSalon)));
  const a = juntar(cara('cuerpo', unir([simplificar(piel, parte, 0.008 * fino), ...(adorno ? [adorno] : [])])), cara('salon', simplificar(salon, meta.a - parte, Math.min(0.035 * fino, fino < 1 ? 0.007 : 1))), cara('vidrio', simplificar(lunas, meta.a * 0.12, 0.003 * fino)));
  const lejos = unir([filtrar(opaca, (i) => !!calle[i]), luna]), blanco = new Arbol(lejos.pos, lejos.idx); return { a, b: juntar(cara('cuerpo', repintar(simplificar(lejos, meta.b, 0.05), lejos, blanco, 0.09))), c: juntar(cara('cuerpo', repintar(simplificar(lejos, meta.c, 0.16), lejos, blanco, 0.22))) };
}
export const cuenta = (n: Nivel) => n.reduce((s, q) => s + q.indices[1] / 3, 0);
