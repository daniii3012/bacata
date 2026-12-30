// Cuadras de autor: reemplazan un pedazo del plano generado por manzanas, casas y suelo trazados a mano.
import { readdir, readFile } from 'node:fs/promises';
import { alBorde, capilla, dentro, local, mundo, pisoErmita, suave, trazarCasa, type Cuadra, type Point, type Ring } from '../../src/mundo/lote.ts';
import type { Grid } from './terreno.ts';

export type Parche = { u0: number; v0: number; paso: number; columnas: number; filas: number; alturas: Float32Array };

export async function leerCuadras(root: URL): Promise<Cuadra[]> {
  const carpeta = new URL('datos/cuadras/', root), nombres = (await readdir(carpeta)).filter((n) => n.endsWith('.json')).sort();
  return Promise.all(nombres.map(async (n) => JSON.parse(await readFile(new URL(n, carpeta), 'utf8'))));
}

/** Altura gruesa con los mismos triángulos y el mismo redondeo que usa el visor. */
export function gruesa({ x0, y0, step, columns, heights }: Grid, x: number, y: number) {
  const fx = (x - x0) / step, fy = (y - y0) / step, c = Math.floor(fx), r = Math.floor(fy), u = fx - c, v = fy - r, at = (i: number, j: number) => Math.round(heights[j * columns + i] * 50) / 50;
  const a = at(c, r), b = at(c + 1, r), d = at(c, r + 1), e = at(c + 1, r + 1);
  return u + v <= 1 ? a + (b - a) * u + (d - a) * v : e + (d - e) * (1 - u) + (b - e) * (1 - v);
}

/** Suelo fino: plaza casi plana, gradería, callejón nivelado de lado a lado y empate con la ladera en los bordes. */
export function parche(q: Cuadra, grid: Grid, paso = 0.5): Parche {
  const us = q.region.map((p) => p[0]), vs = q.region.map((p) => p[1]), u0 = Math.floor(Math.min(...us)) - 1, v0 = Math.floor(Math.min(...vs)) - 1, columnas = Math.ceil((Math.max(...us) + 1 - u0) / paso) + 1, filas = Math.ceil((Math.max(...vs) + 1 - v0) / paso) + 1;
  const natural = (p: Point) => gruesa(grid, ...mundo(q, p)), { plaza } = q, { gradas: g } = plaza, rad = Math.PI / 180, sube = g.escalones * g.contrahuella, hondo = g.escalones * g.huella;
  const base = (u: number) => plaza.nivel + plaza.cae * u, pie = base(g.centro[0] + g.desde), este = Math.max(...plaza.contorno.map((p) => p[0]));
  const enPlaza = ([u, v]: Point) => {
    const r = Math.hypot(u - g.centro[0], v - g.centro[1]), a = Math.atan2(v - g.centro[1], u - g.centro[0]) / rad;
    if (r > g.desde && a > g.angulos[0] && a < g.angulos[1]) return pie + sube * Math.min(1, (r - g.desde) / hondo);
    return u < 5.5 ? base(u) : base(5.5) + (pie + sube - base(5.5)) * suave((u - 5.5) / (este - 5.5));
  };
  const suelto = (p: Point) => { if (dentro(p, plaza.contorno)) return enPlaza(p); const { d, en } = alBorde(p, plaza.contorno), k = suave(d / 17); return enPlaza(en) * (1 - k) + natural(p) * k; };
  const ejes: { eje: Ring; medio: number }[] = [{ eje: q.callejon, medio: 2.4 }, { eje: [[-10.4, -15], [-10, -42]], medio: 3 }];
  const alturas = new Float32Array(columnas * filas);
  for (let j = 0; j < filas; j++) for (let i = 0; i < columnas; i++) {
    const p: Point = [u0 + i * paso, v0 + j * paso]; let h = suelto(p);
    if (!dentro(p, plaza.contorno)) for (const { eje, medio } of ejes) { const { d, en } = alBorde(p, eje, false), k = suave((d - medio) / 3); if (k < 1) h = suelto(en) * (1 - k) + h * k; }
    const borde = dentro(p, q.region) ? alBorde(p, q.region).d : 0, k = suave(borde / 3.5); alturas[j * columnas + i] = natural(p) * (1 - k) + h * k;
  }
  // Donde se puede entrar, el piso de adentro queda a nivel de la puerta.
  const hecho: Parche = { u0, v0, paso, columnas, filas, alturas }, calle = Float32Array.from(alturas), suelo = (u: number, v: number) => alturaEn({ ...hecho, alturas: calle }, u, v);
  for (const { anillo, piso } of [...q.lotes.filter((l) => l.entrar).map((l) => trazarCasa(q, l, suelo)), { anillo: capilla(q), piso: pisoErmita(q, suelo) }]) for (let j = 0; j < filas; j++) for (let i = 0; i < columnas; i++) { const p: Point = [u0 + i * paso, v0 + j * paso]; if (dentro(p, anillo) && alBorde(p, anillo).d > 0.45) alturas[j * columnas + i] = piso; }
  return hecho;
}
export function alturaEn({ u0, v0, paso, columnas, filas, alturas }: Parche, u: number, v: number) {
  const fu = Math.max(0, Math.min(columnas - 1.001, (u - u0) / paso)), fv = Math.max(0, Math.min(filas - 1.001, (v - v0) / paso)), c = Math.floor(fu), r = Math.floor(fv), a = fu - c, b = fv - r, at = (i: number, j: number) => alturas[j * columnas + i];
  return (at(c, r) * (1 - a) + at(c + 1, r) * a) * (1 - b) + (at(c, r + 1) * (1 - a) + at(c + 1, r + 1) * a) * b;
}
export { dentro, local, mundo, trazarCasa, type Cuadra };
