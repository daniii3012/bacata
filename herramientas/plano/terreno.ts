// Relieve comprimido: sabana casi plana que cae al occidente, piedemonte, cerros y ríos.
import { distanceToLine, noise, type Point, type Ring } from './geometria.ts';

export type Relief = {
  limites: [number, number, number, number];
  paso: number;
  perimetro: Ring;
  cumbres: { nombre: string; ancho: number; puntos: [number, number, number][] }[];
};
export type Grid = { x0: number; y0: number; step: number; columns: number; rows: number; heights: Float32Array };

/** Altura de los cerros sin las calles: el máximo de las cumbres, con cañadas. */
function ridgeHeight(relief: Relief, x: number, y: number) {
  let height = 0;
  for (const { ancho, puntos } of relief.cumbres) {
    for (let i = 1; i < puntos.length; i++) {
      const [ax, ay, az] = puntos[i - 1], [bx, by, bz] = puntos[i];
      const dx = bx - ax, dy = by - ay;
      const t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)));
      const d = Math.hypot(x - ax - t * dx, y - ay - t * dy);
      // Las cañadas bajan perpendiculares a la cuerda: varían a lo largo y se abren ladera abajo.
      const along = (ax + ay * 3) * 0.013 + (t * Math.hypot(dx, dy)) / 46;
      const reach = ancho * (1 + 0.16 * noise(along, 0.5, 7));
      const k = Math.max(0, 1 - d / reach);
      if (k === 0) continue;
      const gully = 0.17 * noise(along * 1.9, d / 260, 3) * Math.sin(Math.PI * k);
      const eased = t * t * (3 - 2 * t);
      height = Math.max(height, (az + (bz - az) * eased) * Math.max(0, Math.pow(k, 1.42) + gully * k));
    }
  }
  return height;
}

export function buildTerrain(relief: Relief, roads: { line: Ring; width: number }[], water: { eje: Ring; ancho: number }[]): Grid {
  const [x0, y0, x1, y1] = relief.limites;
  const step = relief.paso;
  const columns = Math.round((x1 - x0) / step) + 1, rows = Math.round((y1 - y0) / step) + 1;
  const heights = new Float32Array(columns * rows);
  for (let row = 0; row < rows; row++) for (let column = 0; column < columns; column++) {
    const x = x0 + column * step, y = y0 + row * step;
    // La Candelaria sube unos 24 m entre la Séptima y la Circunvalar.
    const slope = Math.max(0, (x + 60 - y * 0.24) / 330);
    const base = 16 + x * 0.011 + 21 * Math.pow(Math.min(1.25, slope), 1.7) * Math.exp(-Math.pow((y - 60) / 520, 2));
    heights[row * columns + column] = base + ridgeHeight(relief, x, y) + noise(x / 90, y / 90, 5) * 0.5;
  }
  const grid = { x0, y0, step, columns, rows, heights };

  // Cada vía se asienta: perfil suavizado a lo largo y mezcla con la ladera a los lados.
  const profiles = roads.map(({ line, width }) => {
    let z = line.map((p) => sample(grid, p));
    for (let pass = 0; pass < 6; pass++) z = z.map((value, i) => (i === 0 || i === z.length - 1 ? value : (z[i - 1] + value * 2 + z[i + 1]) / 4));
    return { line, width, z };
  });
  const target = new Float32Array(heights.length), weight = new Float32Array(heights.length);
  for (const { line, width, z } of profiles) {
    const flat = width / 2 + 3, reach = flat + 20;
    for (let i = 1; i < line.length; i++) {
      const [ax, ay] = line[i - 1], [bx, by] = line[i];
      const dx = bx - ax, dy = by - ay, size = dx * dx + dy * dy || 1;
      const c0 = Math.max(0, Math.floor((Math.min(ax, bx) - reach - x0) / step)), c1 = Math.min(columns - 1, Math.ceil((Math.max(ax, bx) + reach - x0) / step));
      const r0 = Math.max(0, Math.floor((Math.min(ay, by) - reach - y0) / step)), r1 = Math.min(rows - 1, Math.ceil((Math.max(ay, by) + reach - y0) / step));
      for (let row = r0; row <= r1; row++) for (let column = c0; column <= c1; column++) {
        const x = x0 + column * step, y = y0 + row * step;
        const t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / size));
        const d = Math.hypot(x - ax - t * dx, y - ay - t * dy);
        if (d > reach) continue;
        const k = d <= flat ? 1 : 1 - (d - flat) / (reach - flat);
        const index = row * columns + column;
        if (k > weight[index]) { weight[index] = k; target[index] = z[i - 1] + (z[i] - z[i - 1]) * t; }
      }
    }
  }
  for (let i = 0; i < heights.length; i++) {
    const k = weight[i] * weight[i] * (3 - 2 * weight[i]);
    heights[i] += (target[i] - heights[i]) * k;
  }
  // Los ríos excavan su cauce.
  for (const { eje, ancho } of water) for (let row = 0; row < rows; row++) for (let column = 0; column < columns; column++) {
    const x = x0 + column * step, y = y0 + row * step;
    if (ancho < 12) continue;
    const d = distanceToLine([x, y], eje);
    if (d < ancho * 1.1) heights[row * columns + column] -= 2.6 * (1 - d / (ancho * 1.1));
  }
  return grid;
}

export function sample({ x0, y0, step, columns, rows, heights }: Grid, [x, y]: Point) {
  const fx = Math.max(0, Math.min(columns - 1.001, (x - x0) / step)), fy = Math.max(0, Math.min(rows - 1.001, (y - y0) / step));
  const c = Math.floor(fx), r = Math.floor(fy), u = fx - c, v = fy - r;
  const a = heights[r * columns + c], b = heights[r * columns + c + 1], d = heights[(r + 1) * columns + c], e = heights[(r + 1) * columns + c + 1];
  return (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + e * u) * v;
}
