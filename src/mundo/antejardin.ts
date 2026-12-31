// Antejardín: lo que hay entre el muro y el andén. Cercas, pasos y muretes que comparten las casas inglesas y los edificios de ladrillo.
import { desplazar, en, largo, type Lado } from './barrio.ts';
import { alBorde, dentro, type Point, type Ring } from './lote.ts';

/** Pieza puesta sobre un lado: `x` a lo largo, `z` sobre el piso de la casa y `f` hacia afuera. */
export type Suelta = { pieza: string; l: Lado; x: number; z: number; f: number; giro?: number; escala?: [number, number, number] };
export type Tramo = { l: Lado; x0: number; x1: number };
export type Acceso = { /** Lado por el que se entra. */ i: number; x: number; w: number; que: 'puerta' | 'carro' };
export type Cerca = { lados: Lado[]; tramos: Tramo[]; muretes: Tramo[]; pasos: { l: Lado; x: number; w: number; que: Acceso['que'] }[] };
export type Camino = { l: Lado; x: number; w: number; mat: 'laja' | 'concreto' };
/** Ladrillo visto: la textura trae su color y el tinte solo lo acerca al que se ve de lejos. */
export const alLadrillo = (c: number[]): [number, number, number] => { const base = [0.381, 0.115, 0.06], r = c.map((v, i) => v / base[i]), m = Math.max(...r); return r.map((v) => 0.55 + 0.45 * (v / m)) as [number, number, number]; };
/** Ladrillo de los edificios: lleva la textura al tono que le tocó, a escala para que muro y piezas se tiñan igual. */
export const cocido = (c: number[]): [number, number, number] => { const base = [0.381, 0.115, 0.06]; return c.map((v, i) => Math.min(1, (0.25 + (0.75 * v) / base[i]) / 2.6)) as [number, number, number]; };

/** Cierra el antejardín a `hondo` metros del muro y deja abiertos los accesos. */
export function cercar(anillo: Ring, clases: Lado['clase'][], calles: number[], otros: Ring[], hondo: number, accesos: Acceso[]): Cerca {
  const n = anillo.length, medio = (i: number) => { const a = anillo[i], c = anillo[(i + 1) % n], q = en(a, c, largo(a, c) / 2, 0); let d = 9; for (const o of otros) d = Math.min(d, dentro(q, o) ? 0 : alBorde(q, o).d); return Math.min(0.7, Math.max(0, d / 2 - 0.12)); };
  const fuera = desplazar(anillo, clases.map((c, i) => (calles.includes(i) ? hondo : c === 'medianera' ? 0 : medio(i)))), lados = fuera.map((a, i): Lado => { const b = fuera[(i + 1) % n]; return { a, b, largo: largo(a, b), clase: clases[i], vanos: [] }; }), tramos: Tramo[] = [], muretes: Tramo[] = [], pasos: Cerca['pasos'] = [];
  lados.forEach((l, i) => {
    if (!calles.includes(i)) { for (const s of [-1, 1]) if (calles.includes((i + s + n) % n)) muretes.push({ l, x0: s < 0 ? 0 : Math.max(0, l.largo - hondo - 0.4), x1: s < 0 ? Math.min(l.largo, hondo + 0.4) : l.largo }); return; }
    let x = 0; const a = anillo[i], b = anillo[(i + 1) % n]; for (const c of accesos.filter((c) => c.i === i).sort((p, q) => p.x - q.x)) { const p = en(a, b, c.x, hondo), at = Math.hypot(p[0] - l.a[0], p[1] - l.a[1]); if (at - c.w / 2 - x > 0.25) tramos.push({ l, x0: x, x1: at - c.w / 2 }); x = at + c.w / 2; pasos.push({ l, x: at, w: c.w, que: c.que }); }
    if (l.largo - x > 0.25) tramos.push({ l, x0: x, x1: l.largo });
  });
  return { lados, tramos, muretes, pasos };
}
