// Relieve comprimido: sabana casi plana que cae al occidente, piedemonte, cerros y ríos.
import { distanceToLine, inside, noise, type Point, type Ring } from './geometria.ts';

export type Relief = {
  limites: [number, number, number, number];
  paso: number;
  perimetro: Ring;
  /** Cascos separados del perímetro principal, como La Calera. */
  pueblos?: { nombre: string; contorno: Ring }[];
  /** `espalda`: altura del altiplano que queda a la derecha de la cumbre, en el sentido de sus puntos. */
  cumbres: { nombre: string; ancho: number; espalda?: number; anchoEspalda?: number; puntos: [number, number, number][] }[];
  abismos?: { nombre: string; ancho: number; hondo: number; puntos: Ring }[];
  /** Cruces cuya altura manda la ciudad de al lado: la vía que sube al cerro arranca de ahí. */
  amarres?: { nombre: string; pos: Point; altura: number }[];
  /** Lugares trazados sobre su propia ladera: ahí no se acuesta el cerro. */
  intactos?: { nombre: string; pos: Point; radio: number }[];
  /** Pueblos que nacieron en lo más tendido del piedemonte: ahí la loma sube como mucho con esa pendiente, y se va soltando en `orilla` metros. */
  mansos?: { nombre: string; pos: Point; radio: number; orilla: number; pendiente: number }[];
  /** Redondeles nivelados del todo, con su talud alrededor. */
  /** Bordes donde el terreno da al vacío: desde ahí la ladera cae por lo menos con esa pendiente. */
  filos?: { nombre: string; borde: [Point, Point]; hacia: Point; altura: number; pendiente: number }[];
  explanadas?: { nombre: string; pos: Point; radio: number; altura: number }[];
};
export type Grid = { x0: number; y0: number; step: number; columns: number; rows: number; heights: Float32Array };

const soft = (value: number) => { const k = Math.max(0, Math.min(1, value)); return k * k * (3 - 2 * k); };
/** De qué lado de la cuerda completa cae un punto: `behind` positivo es la espalda; `past`, cuánto se pasa de la punta. */
function side(line: [number, number, number][], x: number, y: number) {
  let near = Infinity, behind = 0, past = 0;
  for (let i = 1; i < line.length; i++) {
    const [ax, ay] = line[i - 1], [bx, by] = line[i], dx = bx - ax, dy = by - ay, size = Math.hypot(dx, dy);
    const raw = ((x - ax) * dx + (y - ay) * dy) / (size * size), t = Math.max(0, Math.min(1, raw)), d = Math.hypot(x - ax - t * dx, y - ay - t * dy);
    const off = (dy * (x - ax) - dx * (y - ay)) / size;
    // En un vértice empatan dos tramos: manda el que lo ve más de frente.
    if (d > near + 1e-6 || (d > near - 1e-6 && Math.abs(off) <= Math.abs(behind))) continue;
    near = d; behind = off; past = (i === 1 && raw < 0) ? -raw * size : (i === line.length - 1 && raw > 1) ? (raw - 1) * size : 0;
  }
  return { behind, past };
}

/** Altura de los cerros sin las calles: el máximo de las cumbres, con cañadas. */
function ridgeHeight(relief: Relief, x: number, y: number) {
  let height = 0;
  for (const { ancho, espalda, anchoEspalda, puntos } of relief.cumbres) {
    const { behind, past } = side(puntos, x, y), last = puntos.length - 1; let andado = (puntos[0][0] + puntos[0][1] * 3) * 0.6;
    // Más allá de la punta de la cuerda el altiplano no se corta: se va perdiendo ladera abajo.
    const table = espalda === undefined || behind <= 0 ? 0 : past ? soft(behind / (past * 1.1 + Math.min(60, past * 1.5))) : 1;
    for (let i = 1; i <= last; i++) {
      const [ax, ay, az] = puntos[i - 1], [bx, by, bz] = puntos[i];
      const dx = bx - ax, dy = by - ay;
      const t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))), tramo = Math.hypot(dx, dy), desde = andado; andado += tramo;
      const d = Math.hypot(x - ax - t * dx, y - ay - t * dy);
      // Las cañadas bajan perpendiculares a la cuerda: varían a lo largo y se abren ladera abajo.
      // Cuchillas anchas, de unos 100 m, con quebradas más finas encima: un cerro de verdad no se pliega como un acordeón.
      const along = (desde + t * tramo) / 100;
      const reach = (ancho + ((anchoEspalda ?? ancho) - ancho) * table) * (1 + 0.16 * noise(along * 0.8, 0.5, 7));
      const k = Math.max(0, 1 - d / reach);
      if (k === 0) continue;
      const gully = (0.15 * noise(along, d / 350, 3) + 0.035 * noise(along * 2.6, d / 180, 11)) * Math.sin(Math.PI * k);
      const eased = t * t * (3 - 2 * t);
      const top = az + (bz - az) * eased, floor = (espalda ?? 0) * table;
      height = Math.max(height, floor + (top - floor) * Math.max(0, Math.pow(k, 1.42) + gully * k));
    }
    if (table) height = Math.max(height, (espalda! + 9 * noise(x / 210, y / 210, 21)) * table);
  }
  return height;
}

function chasm(relief: Relief, p: Point) {
  let depth = 0;
  for (const { ancho, hondo, puntos } of relief.abismos ?? []) {
    const k = Math.min(1, Math.max(0, 1 - distanceToLine(p, puntos) / ancho) * 2.2);
    // Solo se hunde aguas abajo del primer punto: ahí queda el filo de la cascada.
    const past = Math.min(1, Math.max(0, (puntos[0][1] - p[1]) / 14));
    depth = Math.max(depth, hondo * k * k * (3 - 2 * k) * past);
  }
  return depth;
}

/** Perfil que respeta una pendiente máxima: el promedio entre rellenar los huecos y cortar las lomas. */
function ease(line: Ring, z: number[], grade: number) {
  const gap = line.map((p, i) => (i ? Math.hypot(p[0] - line[i - 1][0], p[1] - line[i - 1][1]) * grade : 0)), fill = [...z], cut = [...z];
  for (let i = 1; i < z.length; i++) { fill[i] = Math.max(fill[i], fill[i - 1] - gap[i]); cut[i] = Math.min(cut[i], cut[i - 1] + gap[i]); }
  for (let i = z.length - 2; i >= 0; i--) { fill[i] = Math.max(fill[i], fill[i + 1] - gap[i + 1]); cut[i] = Math.min(cut[i], cut[i + 1] + gap[i + 1]); }
  return z.map((_, i) => (fill[i] + cut[i]) / 2);
}

/** Altura de cada vértice de cada vía, con las alturas de los cruces compartidas. */
function profiles(grid: Grid, roads: { line: Ring; width: number; grade: number }[], anchors: NonNullable<Relief['amarres']> = []) {
  const levels = roads.map(({ line }) => {
    let z = line.map((p) => sample(grid, p));
    for (let pass = 0; pass < 6; pass++) z = z.map((value, i) => (i === 0 || i === z.length - 1 ? value : (z[i - 1] + value * 2 + z[i + 1]) / 4));
    return z;
  });
  const boxes = roads.map(({ line }) => [Math.min(...line.map((p) => p[0])), Math.min(...line.map((p) => p[1])), Math.max(...line.map((p) => p[0])), Math.max(...line.map((p) => p[1]))]);
  const meets: { a: number; i: number; b: number; j: number }[] = [];
  roads.forEach((ra, a) => ra.line.forEach(([x, y], i) => roads.forEach((rb, b) => {
    if (a === b) return; const near = Math.min(ra.width, rb.width) / 2 + 3, o = boxes[b];
    if (x < o[0] - near || y < o[1] - near || x > o[2] + near || y > o[3] + near) return;
    let best = Infinity, j = 0; rb.line.forEach((p, n) => { const d = Math.hypot(p[0] - x, p[1] - y); if (d < best) { best = d; j = n; } });
    if (best < near + 5 && [j - 1, j].some((n) => n >= 0 && n + 1 < rb.line.length && distanceToLine([x, y], [rb.line[n], rb.line[n + 1]]) < near)) meets.push({ a, i, b, j });
  })));
  // Una vía corta que sube mucho no puede cumplir la norma: toma la pendiente pareja que la lleva arriba.
  const steepest = roads.map(({ line, grade }, r) => Math.max(grade, (1.1 * Math.abs(levels[r].at(-1)! - levels[r][0])) / line.reduce((sum, p, i) => sum + (i ? Math.hypot(p[0] - line[i - 1][0], p[1] - line[i - 1][1]) : 0), 0)));
  const fixed = roads.flatMap(({ line }, r) => anchors.flatMap(({ pos, altura }) => line.flatMap((p, i) => (Math.hypot(p[0] - pos[0], p[1] - pos[1]) < 2 ? [{ r, i, altura }] : []))));
  const hold = () => { for (const { r, i, altura } of fixed) levels[r][i] = altura; };
  for (let round = 0; round < 120; round++) {
    hold();
    roads.forEach(({ line }, r) => { levels[r] = ease(line, levels[r], steepest[r]); });
    for (const { a, i, b, j } of meets) { const wa = roads[a].width, wb = roads[b].width, z = (levels[a][i] * wa + levels[b][j] * wb) / (wa + wb); levels[a][i] = levels[b][j] = z; }
  }
  hold();
  return levels;
}

/** Pendiente que aguanta cada celda: dentro de la ciudad la de una calle que se sube a pie; afuera, la que quiera el cerro. */
const DE_BARRIO = 0.26, DE_CERRO = 1.6, AFUERA = 80, RELLENO = 0.2;
function aguante(grid: Grid, ciudad: Ring[], intactos: NonNullable<Relief['intactos']>, mansos: NonNullable<Relief['mansos']>) {
  const { x0, y0, step, columns, rows } = grid, lejos = new Float32Array(columns * rows).fill(Infinity);
  for (const ring of ciudad) {
    const xs = ring.map((p) => p[0]), ys = ring.map((p) => p[1]), c1 = Math.min(columns - 1, Math.ceil((Math.max(...xs) - x0) / step)), r1 = Math.min(rows - 1, Math.ceil((Math.max(...ys) - y0) / step));
    for (let row = Math.max(0, Math.floor((Math.min(...ys) - y0) / step)); row <= r1; row++) for (let column = Math.max(0, Math.floor((Math.min(...xs) - x0) / step)); column <= c1; column++) if (inside([x0 + column * step, y0 + row * step], ring)) lejos[row * columns + column] = 0;
  }
  barrer(grid, (i, j, d) => { if (lejos[j] + d < lejos[i]) lejos[i] = lejos[j] + d; }, 1);
  return lejos.map((d, i) => { const x = x0 + (i % columns) * step, y = y0 + Math.floor(i / columns) * step; for (const { pos, radio } of intactos) d = Math.max(d, AFUERA - Math.max(0, Math.hypot(x - pos[0], y - pos[1]) - radio)); let t = DE_BARRIO + (DE_CERRO - DE_BARRIO) * soft(d / AFUERA); for (const { pos, radio, orilla, pendiente } of mansos) t += (Math.min(t, pendiente) - t) * (1 - soft((Math.hypot(x - pos[0], y - pos[1]) - radio) / orilla)); return t; });
}
/** Recorre la malla de ida y vuelta llevando a cada celda lo que saben sus ocho vecinas. */
function barrer({ step, columns, rows }: Grid, lleva: (i: number, vecina: number, d: number) => void, vueltas: number) {
  const g = step * Math.SQRT2;
  for (let v = 0; v < vueltas; v++) for (const s of [1, -1]) for (let a = 0; a < rows; a++) for (let b = 0; b < columns; b++) {
    const row = s > 0 ? a : rows - 1 - a, column = s > 0 ? b : columns - 1 - b, i = row * columns + column, w = column - s >= 0 && column - s < columns, e = column + s >= 0 && column + s < columns, n = row - s >= 0 && row - s < rows;
    if (w) lleva(i, i - s, step); if (n) { lleva(i, i - s * columns, step); if (w) lleva(i, i - s * columns - s, g); if (e) lleva(i, i - s * columns + s, g); }
  }
}
/** Acuesta las laderas habitadas: casi todo es cortar la loma, y un poco rellenar el valle. */
function acostar(grid: Grid, tope: Float32Array) {
  const h = grid.heights, corte = h.slice(), relleno = h.slice(), k = (i: number, j: number) => (tope[i] + tope[j]) / 2;
  // Lo más tendido que una calle se consigue cortando: si además rellenara, levantaría el barrio de abajo.
  barrer(grid, (i, j, d) => { const s = k(i, j) * d, r = Math.max(k(i, j), DE_BARRIO) * d; if (corte[j] + s < corte[i]) corte[i] = corte[j] + s; if (relleno[j] - r > relleno[i]) relleno[i] = relleno[j] - r; }, 4);
  for (let i = 0; i < h.length; i++) h[i] = corte[i] + (relleno[i] - corte[i]) * RELLENO * soft(tope[i] / DE_BARRIO);
}
/** Después de trazar las vías quedan cortes duros a los lados: se reparten por la manzana sin tocar la calzada. */
function repartir({ step, columns, rows, heights: h }: Grid, tope: Float32Array, fijo: Float32Array) {
  const vivas: number[] = []; for (let r = 1; r < rows - 1; r++) for (let c = 1; c < columns - 1; c++) { const i = r * columns + c; if (tope[i] < 0.6 && fijo[i] < 0.97) vivas.push(i); }
  for (let v = 0; v < 160; v++) for (let n = 0; n < vivas.length; n++) {
    const i = vivas[v % 2 ? vivas.length - 1 - n : n], s = tope[i] * step; let baja = 0, sube = 0;
    for (const j of [i - 1, i + 1, i - columns, i + columns]) { const d = h[i] - h[j]; if (d - s > baja) baja = d - s; if (-d - s > sube) sube = -d - s; } h[i] += (sube - baja) * 0.5;
  }
}

export function buildTerrain(relief: Relief, roads: { line: Ring; width: number; grade: number }[], water: { eje: Ring; ancho: number }[], predios: Ring[] = [], terrazas: Ring[] = [], /** Terrazas que se hacen aunque la loma sea suave, a la altura del punto por donde se entra. */ parejas: { predio: Ring; entra?: Point; /** Altura fija del piso, cuando la calle no sirve de guía. */ cota?: number }[] = []): Grid {
  const [x0, y0, x1, y1] = relief.limites;
  const step = relief.paso;
  const columns = Math.round((x1 - x0) / step) + 1, rows = Math.round((y1 - y0) / step) + 1;
  const heights = new Float32Array(columns * rows);
  for (let row = 0; row < rows; row++) for (let column = 0; column < columns; column++) {
    const x = x0 + column * step, y = y0 + row * step;
    // La Candelaria sube unos 32 m entre la Séptima y la Circunvalar.
    const slope = Math.max(0, (x + 80 - y * 0.24) / 442);
    const base = 16 + x * 0.011 + 28 * Math.pow(Math.min(1.25, slope), 1.7) * Math.exp(-Math.pow((y - 80) / 697, 2));
    heights[row * columns + column] = base + ridgeHeight(relief, x, y) + noise(x / 90, y / 90, 5) * 0.5 - chasm(relief, [x, y]);
  }
  const grid = { x0, y0, step, columns, rows, heights };
  const tope = aguante(grid, [relief.perimetro, ...(relief.pueblos ?? []).map((p) => p.contorno)], relief.intactos ?? [], relief.mansos ?? []); acostar(grid, tope);

  // Cada vía se asienta: su perfil no pasa de la pendiente que admite, en los cruces todas llegan a la
  // misma altura, y la ladera se corta o se rellena a los lados.
  const levels = profiles(grid, roads, relief.amarres), weight = new Float32Array(heights.length), sum = new Float32Array(heights.length), total = new Float32Array(heights.length);
  const near = new Float32Array(heights.length).fill(Infinity), level = new Float32Array(heights.length);
  roads.forEach(({ line, width }, r) => {
    const z = levels[r], flat = width / 2 + 3, touched: number[] = [], spread = new Map<number, number>();
    for (let i = 1; i < line.length; i++) {
      const [ax, ay] = line[i - 1], [bx, by] = line[i];
      // Cuanto más hondo el corte, más ancho el talud.
      const cut = Math.max(Math.abs(z[i - 1] - sample(grid, line[i - 1])), Math.abs(z[i] - sample(grid, line[i]))), reach = flat + Math.max(20, Math.min(80, cut * 1.8));
      const dx = bx - ax, dy = by - ay, size = dx * dx + dy * dy || 1;
      const c0 = Math.max(0, Math.floor((Math.min(ax, bx) - reach - x0) / step)), c1 = Math.min(columns - 1, Math.ceil((Math.max(ax, bx) + reach - x0) / step));
      const r0 = Math.max(0, Math.floor((Math.min(ay, by) - reach - y0) / step)), r1 = Math.min(rows - 1, Math.ceil((Math.max(ay, by) + reach - y0) / step));
      for (let row = r0; row <= r1; row++) for (let column = c0; column <= c1; column++) {
        const x = x0 + column * step, y = y0 + row * step;
        const t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / size));
        const d = Math.hypot(x - ax - t * dx, y - ay - t * dy), index = row * columns + column;
        if (d > reach || d >= near[index]) continue;
        if (near[index] === Infinity) touched.push(index);
        near[index] = d; level[index] = z[i - 1] + (z[i] - z[i - 1]) * t; spread.set(index, reach);
      }
    }
    for (const index of touched) {
      const d = near[index], k = d <= flat ? 1 : 1 - (d - flat) / (spread.get(index)! - flat), pull = Math.pow(d <= flat ? 4 - (3 * d) / flat : k, 5) + 1e-9;
      weight[index] = Math.max(weight[index], k); sum[index] += level[index] * pull; total[index] += pull; near[index] = Infinity;
    }
  });
  for (let i = 0; i < heights.length; i++) if (weight[i]) {
    const k = weight[i] * weight[i] * (3 - 2 * weight[i]);
    heights[i] += (sum[i] / total[i] - heights[i]) * k;
  }
  // Los predios grandes se explanan: nadie construye un estadio sobre un terreno torcido. Las laderas de verdad se respetan.
  for (const predio of predios) {
    const xs = predio.map((p) => p[0]), ys = predio.map((p) => p[1]), borde = 30, c0 = Math.max(0, Math.floor((Math.min(...xs) - borde - x0) / step)), c1 = Math.min(columns - 1, Math.ceil((Math.max(...xs) + borde - x0) / step)), r0 = Math.max(0, Math.floor((Math.min(...ys) - borde - y0) / step)), r1 = Math.min(rows - 1, Math.ceil((Math.max(...ys) + borde - y0) / step));
    const celdas: [number, number][] = []; let suma = 0, n = 0, alto = -Infinity, bajo = Infinity;
    for (let row = r0; row <= r1; row++) for (let column = c0; column <= c1; column++) { const p: Point = [x0 + column * step, y0 + row * step], i = row * columns + column, d = inside(p, predio) ? 0 : distanceToLine(p, [...predio, predio[0]]); if (d > borde) continue; celdas.push([i, d]); if (d < 6) { suma += heights[i]; n++; alto = Math.max(alto, heights[i]); bajo = Math.min(bajo, heights[i]); } }
    if (!n || alto - bajo > 6) continue; const nivel = suma / n;
    for (const [i, d] of celdas) { const k = 1 - soft((d - 11) / (borde - 11)); heights[i] += (nivel - heights[i]) * k * (d < 1 ? 1 : 1 - weight[i]); }
  }
  // En ladera el edificio se apoya en una terraza a la altura de la calle por donde se entra. Los conjuntos grandes conservan algo de pendiente.
  const vial = weight.slice();
  for (const { predio, entra, cota } of [...terrazas.map((predio): (typeof parejas)[number] => ({ predio })), ...parejas]) {
    const xs = predio.map((p) => p[0]), ys = predio.map((p) => p[1]), lado = Math.min(Math.hypot(xs[1] - xs[0], ys[1] - ys[0]), Math.hypot(xs[2] - xs[1], ys[2] - ys[1])), lejos = 80;
    const c0 = Math.max(0, Math.floor((Math.min(...xs) - lejos - x0) / step)), c1 = Math.min(columns - 1, Math.ceil((Math.max(...xs) + lejos - x0) / step)), r0 = Math.max(0, Math.floor((Math.min(...ys) - lejos - y0) / step)), r1 = Math.min(rows - 1, Math.ceil((Math.max(...ys) + lejos - y0) / step));
    const celdas: [number, number][] = []; let suma = 0, n = 0, alto = -Infinity, bajo = Infinity, calle = 0, peso = 0;
    for (let row = r0; row <= r1; row++) for (let column = c0; column <= c1; column++) {
      const p: Point = [x0 + column * step, y0 + row * step], i = row * columns + column, d = inside(p, predio) ? 0 : distanceToLine(p, [...predio, predio[0]]); if (d > lejos) continue; celdas.push([i, d]);
      if (d < 6) { suma += heights[i]; n++; alto = Math.max(alto, heights[i]); bajo = Math.min(bajo, heights[i]); }
      if (d < 45 && vial[i] > 0.85) { const w = Math.exp(-d / 9); calle += heights[i] * w; peso += w; }
    }
    if (!n || (cota === undefined && alto - bajo <= (entra ? 0.4 : 8.5))) continue; const medio = suma / n, entrada = peso ? calle / peso : medio, nivel = cota ?? (entra ? sample(grid, entra) : entrada + Math.max(-3, Math.min(3, medio - entrada))), resto = lado > 60 ? 0.2 : 0, borde = 11 + Math.max(24, Math.min(68, (alto - bajo) * 1.2));
    for (const [i, d] of celdas) { const k = 1 - soft((d - 8) / (borde - 8)); heights[i] += (nivel + (heights[i] - medio) * resto - heights[i]) * k * (d < 1 ? 1 : d < 10 ? 1 - soft((vial[i] - 0.85) * 10) : 1 - weight[i]); weight[i] = Math.max(weight[i], k); }
  }
  repartir(grid, tope, weight);
  for (const { pos, radio, altura } of relief.explanadas ?? []) for (let i = 0; i < heights.length; i++) { const d = Math.hypot(x0 + (i % columns) * step - pos[0], y0 + Math.floor(i / columns) * step - pos[1]) - radio; if (d < 26) heights[i] += (altura - heights[i]) * (1 - soft(d / 26)); }
  for (const { borde: [a, b], hacia, altura, pendiente } of relief.filos ?? []) { const l = Math.hypot(b[0] - a[0], b[1] - a[1]); for (let i = 0; i < heights.length; i++) { const x = x0 + (i % columns) * step - a[0], y = y0 + Math.floor(i / columns) * step - a[1], d = x * hacia[0] + y * hacia[1], s = (x * (b[0] - a[0]) + y * (b[1] - a[1])) / l; if (d <= 0 || d > 38 || s < -40 || s > l + 40) continue; heights[i] = Math.min(heights[i], altura - pendiente * d + Math.max(0, -s, s - l) * 1.2); } }
  // Los ríos excavan su cauce.
  for (const { eje, ancho } of water) {
    if (ancho < 12) continue;
    const reach = ancho * 1.1, depth = new Map<number, number>();
    for (let i = 1; i < eje.length; i++) {
      const [a, b] = [eje[i - 1], eje[i]];
      const cell = (value: number, from: number, last: number) => Math.max(0, Math.min(last, Math.round((value - from) / step)));
      for (let row = cell(Math.min(a[1], b[1]) - reach, y0, rows - 1); row <= cell(Math.max(a[1], b[1]) + reach, y0, rows - 1); row++) for (let column = cell(Math.min(a[0], b[0]) - reach, x0, columns - 1); column <= cell(Math.max(a[0], b[0]) + reach, x0, columns - 1); column++) {
        const d = distanceToLine([x0 + column * step, y0 + row * step], [a, b]);
        const index = row * columns + column;
        if (d < reach) depth.set(index, Math.max(depth.get(index) ?? 0, 2.6 * (1 - d / reach)));
      }
    }
    // Bajo una vía no se excava: ahí queda el puente.
    for (const [index, cut] of depth) heights[index] -= cut * (1 - weight[index]);
  }
  return grid;
}

export function sample({ x0, y0, step, columns, rows, heights }: Grid, [x, y]: Point) {
  const fx = Math.max(0, Math.min(columns - 1.001, (x - x0) / step)), fy = Math.max(0, Math.min(rows - 1.001, (y - y0) / step));
  const c = Math.floor(fx), r = Math.floor(fy), u = fx - c, v = fy - r;
  const a = heights[r * columns + c], b = heights[r * columns + c + 1], d = heights[(r + 1) * columns + c], e = heights[(r + 1) * columns + c + 1];
  return (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + e * u) * v;
}
