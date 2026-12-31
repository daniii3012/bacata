// Cubierta: la geometría de un techo a cuatro aguas, la misma de lejos, de cerca y para apoyarle cosas encima.
import { boxOf } from './malla.ts';
import type { Point, Ring } from './lote.ts';

export type Cubierta = { /** Contorno del alero. */ r: Ring; /** Puntas de la cumbrera, con la altura sobre el alero. */ cima: [number, number, number][]; /** A cuál punta sube una esquina. */ lado: (p: Point) => 0 | 1; /** Altura del faldón de un lado sobre el alero. */ faldon: (i: number, p: Point) => number };
/** `sube` es la pendiente y `culata` qué tan parados van los extremos: 0 a cuatro aguas, 1 a dos. */
export function cubierta(ring: Ring, sube: number, culata: number, vuela = 0.62): Cubierta {
  const cx = ring.reduce((s, p) => s + p[0], 0) / ring.length, cy = ring.reduce((s, p) => s + p[1], 0) / ring.length, alcance = Math.min(...ring.map((p) => Math.hypot(p[0] - cx, p[1] - cy))), e = 1 + vuela / alcance;
  const r = ring.map((p): Point => [cx + (p[0] - cx) * e, cy + (p[1] - cy) * e]), b = boxOf(r), medio = Math.max(0, (b.length - b.width * (1 - culata)) / 2), z = (b.width / 2) * sube, cima = [-medio, medio].map((d): [number, number, number] => [b.center[0] + b.long[0] * d, b.center[1] + b.long[1] * d, z]), lado = (p: Point) => ((p[0] - b.center[0]) * b.long[0] + (p[1] - b.center[1]) * b.long[1] < 0 ? 0 : 1);
  const faldon = (i: number, p: Point) => { const a = r[i], c = r[(i + 1) % r.length], l = Math.hypot(c[0] - a[0], c[1] - a[1]), n = [-(c[1] - a[1]) / l, (c[0] - a[0]) / l], t = cima[lado(a)], hondo = Math.max(0.05, (t[0] - a[0]) * n[0] + (t[1] - a[1]) * n[1]); return (((p[0] - a[0]) * n[0] + (p[1] - a[1]) * n[1]) / hondo) * z; };
  return { r, cima, lado, faldon };
}
