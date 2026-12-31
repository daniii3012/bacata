// Orla: lo que hay entre la última cuadra y el campo. Las calles siguen como caminos de tierra, las casas se espacian y aparecen lotes.
import { area, centroid, distanceToLine, inside, random, rectangle, type Point, type Ring } from './geometria.ts';
import { sample, type Grid } from './terreno.ts';
import { esDeTeja } from '../../src/mundo/colonial.ts';

type Casa = { ring: Ring; height: number; roof: string; district: number; tint: number; base: number };
export type Lote = { tipo: 'huerta' | 'pasto' | 'barro' | 'cancha'; ring: Ring };
export type Camino = { line: Ring; ancho: number };
type Entrada = {
  urbano: Ring[]; calles: { line: Ring; width: number; district: number }[]; manzanas: { shape: { outer: Ring }; district: number }[];
  tipologias: string[]; vias: { line: Ring; ancho: number }[]; rios: { eje: Ring; ancho: number; ronda?: number }[]; vedado: Ring[]; terreno: Grid;
};
/** Qué tan poblada sale la orla según el barrio que termina ahí. */
const POBLADA: Record<string, number> = { popular: 0.95, ladera: 1, comercio: 0.7, casa: 0.6, pueblo: 0.75, bodega: 0.42, conjunto: 0.4, 'conjunto-alto': 0.35, oficinas: 0.2 };
const CELDA = 60, clave = (x: number, y: number) => `${Math.floor(x / CELDA)},${Math.floor(y / CELDA)}`;

export function orla({ urbano, calles, manzanas, tipologias, vias, rios, vedado, terreno }: Entrada) {
  // Las casas sueltas de los barrios de teja no son parte de ninguna manzana: se visten como casa corriente.
  const campesina = tipologias.indexOf('casa');
  const next = random('orla'), caminos: Camino[] = [], lotes: Lote[] = [], casas: Casa[] = [];
  const h = (p: Point) => sample(terreno, p), pendiente = (p: Point) => Math.hypot(h([p[0] + 8, p[1]]) - h([p[0] - 8, p[1]]), h([p[0], p[1] + 8]) - h([p[0], p[1] - 8])) / 16;
  // Vías y ríos por celdas: solo se mide contra lo que pasa cerca.
  const trazos = new Map<string, { a: Point; b: Point; libre: number }[]>();
  const anota = (line: Ring, libre: number) => { for (let i = 1; i < line.length; i++) { const a = line[i - 1], b = line[i], g = libre + 12; for (let x = Math.floor((Math.min(a[0], b[0]) - g) / CELDA); x <= Math.floor((Math.max(a[0], b[0]) + g) / CELDA); x++) for (let y = Math.floor((Math.min(a[1], b[1]) - g) / CELDA); y <= Math.floor((Math.max(a[1], b[1]) + g) / CELDA); y++) { const k = `${x},${y}`; (trazos.get(k) ?? trazos.set(k, []).get(k)!).push({ a, b, libre }); } } };
  for (const v of vias) anota(v.line, v.ancho / 2 + 5); for (const r of rios) anota(r.eje, r.ancho / 2 + (r.ronda ?? 10) + 4);
  const cajas = [...urbano, ...vedado].map((ring) => ({ ring, x0: Math.min(...ring.map((p) => p[0])), x1: Math.max(...ring.map((p) => p[0])), y0: Math.min(...ring.map((p) => p[1])), y1: Math.max(...ring.map((p) => p[1])) }));
  const campo = (p: Point) => !cajas.some((c) => p[0] > c.x0 && p[0] < c.x1 && p[1] > c.y0 && p[1] < c.y1 && inside(p, c.ring)) && !(trazos.get(clave(...p)) ?? []).some((t) => distanceToLine(p, [t.a, t.b]) < t.libre);
  const cabe = (ring: Ring) => ring.every(campo) && campo(centroid(ring));
  const vecinos = new Map<string, { p: Point; r: number }[]>();
  const suelto = (p: Point, r: number) => { for (const dx of [-1, 0, 1]) for (const dy of [-1, 0, 1]) if ((vecinos.get(clave(p[0] + dx * CELDA, p[1] + dy * CELDA)) ?? []).some((o) => Math.hypot(o.p[0] - p[0], o.p[1] - p[1]) < o.r + r)) return false; return true; };
  const ocupa = (p: Point, r: number) => { const k = clave(...p); (vecinos.get(k) ?? vecinos.set(k, []).get(k)!).push({ p, r }); };

  // 1. Dónde se corta cada calle de barrio contra el borde.
  const bordes = manzanas.map((m) => ({ c: centroid(m.shape.outer), m })), salidas: { p: Point; u: Point; district: number }[] = [];
  for (const { line, district } of calles) for (let i = 1; i < line.length; i++) for (const ring of urbano) for (let j = 0; j < ring.length; j++) {
    const a = line[i - 1], b = line[i], c = ring[j], d = ring[(j + 1) % ring.length], r: Point = [b[0] - a[0], b[1] - a[1]], s: Point = [d[0] - c[0], d[1] - c[1]], den = r[0] * s[1] - r[1] * s[0]; if (Math.abs(den) < 1e-9) continue;
    const t = ((c[0] - a[0]) * s[1] - (c[1] - a[1]) * s[0]) / den, v = ((c[0] - a[0]) * r[1] - (c[1] - a[1]) * r[0]) / den; if (t < 0 || t >= 1 || v < 0 || v >= 1) continue;
    const p: Point = [a[0] + r[0] * t, a[1] + r[1] * t], size = Math.hypot(...r), giro = Math.sign(area(ring)) || 1, fuera: Point = [(s[1] / Math.hypot(...s)) * giro, (-s[0] / Math.hypot(...s)) * giro];
    let u: Point = [r[0] / size, r[1] / size]; const cara = u[0] * fuera[0] + u[1] * fuera[1]; if (Math.abs(cara) < 0.42) continue; if (cara < 0) u = [-u[0], -u[1]];
    if (!bordes.some((o) => o.m.district === district && Math.hypot(o.c[0] - p[0], o.c[1] - p[1]) < 110 && distanceToLine(p, [...o.m.shape.outer, o.m.shape.outer[0]]) < 13)) continue;
    salidas.push({ p, u, district });
  }

  // 2. Cada salida, si hay campo, sigue como camino que se va torciendo.
  const brotes: Point[] = [];
  // La segunda vuelta es para los tramos que se quedaron sin nada: ninguna cuadra plana termina de golpe.
  for (const vuelta of [0, 1]) for (const { p, u, district } of salidas) {
    const falta = vuelta === 1; if (falta && brotes.some((o) => Math.hypot(o[0] - p[0], o[1] - p[1]) < 95)) continue;
    const tipo = tipologias[district], poblada = Math.max(falta ? 0.45 : 0, POBLADA[tipo] ?? 0.12), dado = falta ? 0 : next(), lado = next(), largo = 60 + next() * 130 + (poblada > 0.7 ? 40 : 0), curva = (next() - 0.5) * 0.012;
    if (dado > 0.3 + poblada * 0.6 || brotes.some((o) => Math.hypot(o[0] - p[0], o[1] - p[1]) < 34)) continue;
    const ladera = pendiente([p[0] + u[0] * 26, p[1] + u[1] * 26]); if (ladera > (poblada > 0.7 ? 0.62 : 0.2)) continue;
    const line: Ring = [[p[0] - u[0] * 3, p[1] - u[1] * 3], p]; let rumbo = Math.atan2(u[1], u[0]), q = p;
    for (let d = 9; d < largo * (ladera > 0.3 ? 0.55 : 1); d += 9) { rumbo += curva * 9 + (next() - 0.5) * 0.1; const s: Point = [q[0] + Math.cos(rumbo) * 9, q[1] + Math.sin(rumbo) * 9]; if (d > 9 && !campo(s)) break; line.push(s); q = s; }
    if (line.length < 5) continue; brotes.push(p); const ancho = 3.4 + next() * 1.6; caminos.push({ line, ancho });

    // 3. Casas a los lados: seguidas junto a la ciudad y cada vez más solas.
    const total = (line.length - 2) * 9, en = (d: number) => { const i = Math.min(line.length - 2, 1 + Math.floor(d / 9)), k = d / 9 - (i - 1), a = line[i], b = line[i + 1] ?? line[i], w = line[i + 1] ? 1 : 0, du = [line[i + w][0] - line[i + w - 1][0], line[i + w][1] - line[i + w - 1][1]], n = Math.hypot(du[0], du[1]) || 1; return { x: a[0] + (b[0] - a[0]) * k, y: a[1] + (b[1] - a[1]) * k, dx: du[0] / n, dy: du[1] / n }; };
    for (const w of lado < 0.5 ? [1, -1] : [-1, 1]) for (let d = 5 + next() * 5; d < total - 4; d += 8 + next() * 7) {
      const galpon = tipo === 'bodega' && next() < 0.4, frente = galpon ? 13 + next() * 8 : 5.6 + next() * 4, fondo = galpon ? 18 + next() * 10 : 6.5 + next() * 5, tinta = next(), pisos = next(), corre = next() * 3.5;
      if (next() > poblada * Math.pow(1 - d / (total + 14), 0.75)) continue; const s = en(d), o = ancho / 2 + 1.6 + corre + fondo / 2, c: Point = [s.x + s.dy * w * o, s.y - s.dx * w * o], radio = Math.hypot(frente, fondo) / 2;
      const ring = rectangle(c, [frente, fondo], (Math.atan2(s.dy, -s.dx) * 180) / Math.PI + (next() - 0.5) * 7), alturas = ring.map(h); if (!cabe(ring) || !suelto(c, radio * 0.82) || Math.max(...alturas) - Math.min(...alturas) > 4.2) continue; ocupa(c, radio * 0.82);
      const niveles = galpon ? 2 : pisos < 0.62 || d > total * 0.6 ? 1 : pisos < 0.93 ? 2 : 3; casas.push({ ring: area(ring) < 0 ? ring.reverse() : ring, height: niveles * 2.75, roof: galpon ? 'plana' : tinta < 0.45 ? 'teja' : tinta < 0.7 ? 'terraza' : 'plana', district: esDeTeja(tipo) ? campesina : district, tint: Math.floor(next() * 256), base: Math.min(...alturas) });
    }

    // 4. Lotes: huertas, potreros cercados, barro y de vez en cuando una cancha.
    if (ladera < 0.16) for (const w of [1, -1]) for (let d = 14 + next() * 12; d < total - 20; ) {
      const largoLote = 26 + next() * 26, hondo = 22 + next() * 26, dado = next(), a = en(d), b = en(Math.min(total, d + largoLote)), m = ancho / 2 + 1.4; d += largoLote + 3 + next() * 10;
      const at = (s: typeof a, o: number): Point => [s.x + s.dy * w * o, s.y - s.dx * w * o], ring: Ring = [at(a, m), at(b, m), at(b, m + hondo), at(a, m + hondo)], c = centroid(ring);
      if (!cabe(ring) || lotes.some((l) => { const q = centroid(l.ring); return Math.hypot(q[0] - c[0], q[1] - c[1]) < 200 && (Math.hypot(q[0] - c[0], q[1] - c[1]) < 26 || l.ring.some((v) => inside(v, ring)) || ring.some((v) => inside(v, l.ring))); })) continue;
      lotes.push({ tipo: dado < 0.36 ? 'huerta' : dado < 0.74 ? 'pasto' : dado < 0.94 || largoLote < 36 ? 'barro' : 'cancha', ring });
    }
  }
  return { caminos, lotes, casas };
}
