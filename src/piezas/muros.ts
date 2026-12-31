// Muros y tejas a mano: lo que comparten las casas de barrio, las inglesas y los edificios de ladrillo.
import earcut from 'earcut';
import type { Muro, Vano } from '../mundo/barrio.ts';
import type { Cubierta } from '../mundo/cubierta.ts';
import type { Point, Ring } from '../mundo/lote.ts';
import { color, type Color, type Marco, type Masa } from './kit.ts';

export type P3 = [number, number, number];
export const CEMENTO = color('#ddd2bc');
const BLANCO: Color = [1, 1, 1], MADERO = color('#8a6a4a'), CREMA = color('#efe3c8');
export const tinteDe = (m: Muro): Color => (typeof m.tinte === 'string' ? color(m.tinte) : m.tinte), por = (c: Color, k: number): Color => [c[0] * k, c[1] * k, c[2] * k];

/** Un piso de muro entre `z0` y `z1` con sus huecos. Detrás de cada pieza queda un fondo para cuando ella se apaga. */
export function pared(m: Masa, k: Marco, z0: number, z1: number, vanos: Vano[], ao: (x: number, z: number) => number, muro: Muro, suerte: number, pintura: Color) {
  const c = tinteDe(muro), mat = muro.mat, quiebre = z0 + 0.95 < z1 - 0.5 ? z0 + 0.95 : z1, su = mat === 'panete' ? 0.3 : 0.5, canto = mat === 'panete' ? 0.06 : 0.08;
  const pon = (x: number, y: number, s: number, t: number) => { if (y - x < 0.01 || t - s < 0.01) return; const n = Math.max(1, Math.ceil((y - x) / 4.5)); for (let i = 0; i < n; i++) { const a = x + ((y - x) * i) / n, b = x + ((y - x) * (i + 1)) / n; m.cara([k.p(a, s), k.p(b, s), k.p(b, t), k.p(a, t)], mat, c, { uv: [[a, s], [b, s], [b, t], [a, t]].map(([u, v]) => [u + suerte * 9, v]), ao: [ao(a, s), ao(b, s), ao(b, t), ao(a, t)], canto, suerte: su }); } };
  const P = (x: number, y: number, s: number, t: number) => { if (s < quiebre && t > quiebre) { pon(x, y, s, quiebre); pon(x, y, quiebre, t); } else pon(x, y, s, t); };
  let x = 0; for (const v of [...vanos].sort((p, q) => p.x - q.x)) {
    const a = v.x - v.ancho / 2, b = v.x + v.ancho / 2, s = v.z, t = v.z + v.alto, h = -v.hondo, tienda = v.pieza === 'bar_tienda', jamba = tienda ? CREMA : mat === 'panete' ? por(c, 0.9) : CEMENTO, o = { ao: [0.85, 0.45, 0.45, 0.85], suerte: 0.3, ...(tienda ? { luz: 0.1 } : {}) }; P(x, a, z0, z1); P(a, b, z0, s); P(a, b, t, z1); x = b; if (v.hueco) continue;
    m.cara([k.p(a, s), k.p(a, s, h), k.p(a, t, h), k.p(a, t)], 'panete', jamba, o).cara([k.p(b, s, h), k.p(b, s), k.p(b, t), k.p(b, t, h)], 'panete', jamba, { ...o, ao: [0.45, 0.85, 0.85, 0.45] }).cara([k.p(a, t), k.p(a, t, h), k.p(b, t, h), k.p(b, t)], 'panete', jamba, { ...o, ao: 0.45 }).cara([k.p(a, s, h), k.p(a, s), k.p(b, s), k.p(b, s, h)], tienda ? 'laja' : 'concreto', jamba, { ...o, ao: 0.75 });
    const fondo: P3[] = [k.p(a, s, h), k.p(b, s, h), k.p(b, t, h), k.p(a, t, h)];
    if (v.pieza.includes('ventana')) { const w = v.ancho * 0.5; m.cara(fondo, 'vidrio', BLANCO, { uv: [[0.5 - w * 0.64, 0], [0.5 + w * 0.64, 0], [0.5 + w * 0.64, v.alto], [0.5 - w * 0.64, v.alto]], suerte: ((v.x * 0.37 + v.z * 0.29 + suerte) % 1) / 3.7 }); } else m.cara(fondo, tienda ? 'panete' : 'esmalte', tienda ? CREMA : por(pintura, 0.8), { ao: tienda ? 0.6 : 0.7, luz: tienda ? 0.12 : 0, suerte });
  }
  P(x, k.largo, z0, z1);
}

/** Hileras de teja: arrancan en `a`, se reparten a lo largo de `U` y corren por `V` hasta `tope`. */
export function hileras(m: Masa, a: P3, U: number[], V: number[], N: number[], l: number, tope: (u: number) => number, tono: Color) {
  const P = (u: number, v: number, d: number): P3 => [0, 1, 2].map((i) => a[i] + U[i] * u + V[i] * v + N[i] * d) as P3, vuelta = (U[1] * V[2] - U[2] * V[1]) * N[0] + (U[2] * V[0] - U[0] * V[2]) * N[1] + (U[0] * V[1] - U[1] * V[0]) * N[2] < 0, pon = (q: P3[], c: Color, ao: number[], suerte: number) => { if (vuelta) { q.reverse(); ao = [...ao].reverse(); } m.cara(q, 'teja', c, { suerte, canto: 0.12, ao }); };
  const n = Math.max(2, Math.round(l / 0.27)), w = l / n; for (let i = 0; i < n; i++) { const x = i * w, y = x + w / 2, z = x + w, k = 0.9 + ((i * 0.618) % 1) * 0.2, c: Color = [tono[0] * k, tono[1] * k, tono[2] * k], su = 0.35 + ((i * 0.37) % 1) * 0.25; pon([P(x, 0, 0), P(y, 0, 0.085), P(y, tope(y), 0.085), P(x, tope(x), 0)], c, [0.6, 1, 1, 0.6], su); pon([P(y, 0, 0.085), P(z, 0, 0), P(z, tope(z), 0), P(y, tope(y), 0.085)], c, [1, 0.6, 0.6, 1], su); }
}
/** Un faldón de teja: hileras acanaladas que suben del alero y se cortan contra las limatesas. */
export function canales(m: Masa, f: P3[], tono: Color) {
  const [a, b] = f, dx = b[0] - a[0], dz = b[2] - a[2], l = Math.hypot(dx, dz), U = [dx / l, 0, dz / l], resta = (p: P3): P3 => [p[0] - a[0], p[1] - a[1], p[2] - a[2]], c = resta(f[2]), cu = c[0] * U[0] + c[2] * U[2], V0 = [c[0] - U[0] * cu, c[1], c[2] - U[2] * cu], h = Math.hypot(...V0), V = V0.map((v) => v / h), N = [U[1] * V[2] - U[2] * V[1], U[2] * V[0] - U[0] * V[2], U[0] * V[1] - U[1] * V[0]], s = N[1] < 0 ? -1 : 1;
  const corte = [[0, 0], ...f.slice(2).reverse().map((p) => { const q = resta(p); return [q[0] * U[0] + q[2] * U[2], q[0] * V[0] + q[1] * V[1] + q[2] * V[2]]; }), [l, 0]]; if (corte.some((p, i) => i && p[0] < corte[i - 1][0] - 1e-6)) { m.cara(f, 'teja', tono, { ao: 0.95, suerte: 0.45 }); return; }
  const tope = (u: number) => { for (let i = 1; i < corte.length; i++) if (u <= corte[i][0] || i === corte.length - 1) { const [p, q] = [corte[i - 1], corte[i]], w = q[0] - p[0]; return w < 1e-6 ? q[1] : p[1] + ((q[1] - p[1]) * Math.max(0, Math.min(w, u - p[0]))) / w; } return 0; };
  hileras(m, a, U, V, N.map((v) => v * s), l, tope, tono);
}
/** Techo de teja a cuatro aguas sobre la cubierta que le toca: faldones, alero de madera, limatesas y caballete. */
export function tejado(m: Masa, { r, cima, lado }: Cubierta, z: number, tono: Color, caballete = true) {
  const C = cima.map((p): P3 => [p[0], z + p[2], -p[1]]);
  r.forEach((p, i) => { const q = r[(i + 1) % r.length], u = lado(p), v = lado(q), P = (s: Point, y: number): P3 => [s[0], y, -s[1]]; canales(m, u === v ? [P(p, z), P(q, z), C[u]] : [P(p, z), P(q, z), C[v], C[u]], tono); m.cara([P(p, z - 0.13), P(q, z - 0.13), P(q, z), P(p, z)], 'madera', MADERO, { ao: 0.8, canto: 0.4 });
    lomo(m, P(p, z), C[u], tono); if (!i && caballete) lomo(m, C[0], C[1], tono); });
  cara(m, r, z - 0.13, 'madera', por(MADERO, 0.7), 0.5, -1);
}
/** Limatesa o caballete: un lomo de teja boca abajo. */
export function lomo(m: Masa, s: P3, t: P3, tono: Color, w = 0.1) { const dx = t[0] - s[0], dz = t[2] - s[2], l = Math.hypot(dx, dz); if (l < 0.05) return; const nx = (-dz / l) * w, nz = (dx / l) * w; for (const g of [-1, 1]) m.cara([[s[0] + nx * g, s[1] - 0.01, s[2] + nz * g], [t[0] + nx * g, t[1] - 0.01, t[2] + nz * g], [t[0], t[1] + 0.09, t[2]], [s[0], s[1] + 0.09, s[2]]], 'teja', por(tono, 0.86), { ao: 1, suerte: 0.2, canto: 0.5 }); }
export function cara(m: Masa, r: Ring, z: number, mat: Parameters<Masa['cara']>[1], c: Color, ao: number, arriba = 1) { const plano = r.flat(), ind = earcut(plano); for (let i = 0; i < ind.length; i += 3) m.cara([0, 1, 2].map((q): P3 => [plano[ind[i + q] * 2], z, -plano[ind[i + q] * 2 + 1]]), mat, c, { ao, normal: [0, arriba, 0] }); }
