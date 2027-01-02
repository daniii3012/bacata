// Convierte los datos de autor (datos/*.json) en el plano de la ciudad: vías, manzanas, lotes y volúmenes.
// Uso: npm run plano
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { adelgazar, area, box, centroid, clean, difference, distanceToLine, halfPlane, inside, intersection, noise, offset, random, rectangle, ribbon, ribbonsNear, shapes, smooth, union, type Point, type Ring, type Shape } from './geometria.ts';
import { carrilera, follow, stops, type Line } from './lineas.ts';
import { alturaEn, dentro, leerCuadras, local, mundo, parche, trazarCasa } from './cuadras.ts';
import { buildTerrain, sample, type Relief } from './terreno.ts';
import { ANCHO, esquinas, ladera as tallar, volumenes } from '../../src/mundo/macarena.ts';
import { ID as QUINTA } from '../../src/mundo/quinta-bolivar.ts';
import { orla } from './orla.ts';
import { ACCESOS, alMundo, ANILLO, CALZADA, contorno, OBRAS, PLAZA } from '../../src/mundo/campus.ts';
import { HUELLA, predios } from '../../src/mundo/cable.ts';
import { balcones } from '../../src/mundo/laderas.ts';
import { Path, type Ladera, type Plan } from '../../src/mundo/plano.ts';
import { hitoDe, lotesCalados } from '../../src/mundo/hitos.ts';

const ROOT = new URL('../../', import.meta.url);
const load = async <T>(name: string): Promise<T> => JSON.parse(await readFile(new URL(`datos/${name}.json`, ROOT), 'utf8'));

export type Avenue = { id: string; nombre: string; tipo: string; ancho: number; /** Franja verde con ciclorruta a cada lado de la calzada. */ jardin?: number; nodos: (string | Point)[]; papel: string; laderas?: Ladera[]; glorietas?: { x: number; y: number; isla: number; radio: number }[] };
export type District = { id: string; nombre: string; distrito: string; semillas: Point[]; tipologia: string; calle: number; manzana: Point; giro: number; curva?: number; pisos?: Point; fusiona: string[]; lema: string };
export type Typology = { id: string; nombre: string; lote?: number; bloque?: Point; separacion?: number; pisos: Point; alturaPiso: number; cubierta: string; fondo?: number; retiro?: number; anden?: number; patio?: boolean; avenida?: number };
export type Place = { id: string; nombre: string; nivel: 'A' | 'B' | 'C'; categoria: string; real?: Point; pos: Point; giro: number; planta?: Point; despeje?: number; alto?: number; /** Altura fija de su terraza en la ladera. */ cota?: number; puntajes: number[]; puntaje: number; costo: number; interior: boolean; sobreVia?: boolean; /** Hacia dónde da la entrada, en grados desde el giro. */ frente?: number; esencia: string };
export type Green = { id: string; nombre: string; tipo: string; poligono: Ring; cerrado?: boolean };
export type Water = { id: string; nombre: string; ancho: number; ronda?: number; eje: Ring };
export type Building = { ring: Ring; height: number; roof: string; district: number; tint: number; base: number; autor?: [number, number] };

/** Pendiente máxima por tipo de vía: por una arteria pasa un articulado; por un sendero, solo quien camina. */
export const GRADE: Record<string, number> = { troncal: 0.07, arteria: 0.08, avenida: 0.09, secundaria: 0.13, peatonal: 0.12, rural: 0.13, sendero: 0.48 };

export async function buildCity() {
  const [lines, nodes, avenues, districts, typologies, places, greens, waters, relief] = await Promise.all([
    load<Line[]>('transmilenio'),
    load<Record<string, Point>>('nodos'), load<Avenue[]>('avenidas'), load<District[]>('barrios'), load<Typology[]>('tipologias'),
    load<Place[]>('lugares'), load<Green[]>('verdes'), load<Water[]>('aguas'), load<Relief>('relieve'),
  ]);
  const [west, south, east0, north0] = relief.limites;
  const kind = new Map(typologies.map((t) => [t.id, t]));

  const roads = avenues.map((a) => ({ ...a, line: smooth(a.nodos.map((n) => (typeof n === 'string' ? nodes[n] : n))) }));
  const rivers = waters.map((w) => ({ ...w, eje: smooth(w.eje) }));
  // Las estaciones intermedias del cable no son lugares del álbum, pero también necesitan su terraza en la loma.
  const deCable = lines.filter((l) => l.modo === 'cable').flatMap((l) => predios(l.trazado!)).filter((o) => !places.some((p) => p.planta && Math.hypot(p.pos[0] - o.pos[0], p.pos[1] - o.pos[1]) < 5)).map((o) => rectangle(o.pos, [HUELLA[0] + 4, HUELLA[1] + 4], o.giro));
  // Donde hay glorieta la calzada es un círculo entero y las manzanas le dan la curva.
  const redondeles = roads.flatMap((r) => (r.glorietas ?? []).map((g): Ring => Array.from({ length: 72 }, (_, i): Point => [g.x + Math.cos((i / 36) * Math.PI) * g.radio, g.y + Math.sin((i / 36) * Math.PI) * g.radio])));
  const asphalt = union([...roads.flatMap((r) => ribbon(r.line, r.ancho, true)), ...redondeles]);
  // Lo que la vía le quita a las manzanas: calzada más franja verde.
  const reserva = union([...roads.flatMap((r) => ribbon(r.line, r.ancho + 2 * (r.jardin ?? 0), true)), ...redondeles]);
  const water = union(rivers.flatMap((r) => ribbon(r.eje, r.ancho)));
  const banks = union(rivers.flatMap((r) => ribbon(r.eje, r.ancho + 2 * (r.ronda ?? 10))));
  const parks = greens.filter((g) => !['lago', 'asfalto', 'cultivo'].includes(g.tipo)).map((g) => g.poligono);
  const parcels = [...places.filter((p) => p.planta).map((p) => rectangle(p.pos, [p.planta![0] + 6, p.planta![1] + 6], p.giro)), ...deCable];

  // Rieles: el viaducto sigue su avenida con curvas amplias y el tren va por la franja verde del costado.
  const tracks = new Map(lines.filter((l) => l.trazado).map((l) => [l.id, l.modo === 'cable' ? l.trazado! : l.modo === 'tren' ? carrilera(l, roads) : follow(l.trazado!, roads, l.modo === 'viaducto' ? 24 : 12)]));
  const stations = stops(lines, tracks, roads, [...parcels, ...parks, ...greens.filter((g) => g.tipo === 'lago').map((g) => g.poligono)], asphalt);
  const corridor = lines.filter((l) => l.modo === 'viaducto').map((l) => ({ line: tracks.get(l.id)!, width: 13 }));
  // Celdas de 60 m por donde pasa el viaducto: solo ahí vale la pena medir con precisión.
  const passes = new Set(corridor.flatMap(({ line }) => line.flatMap(([x, y]) => [-1, 0, 1].flatMap((i) => [-1, 0, 1].map((j) => `${Math.floor(x / 60) + i},${Math.floor(y / 60) + j}`)))));
  const annexes = stations.flatMap((s) => (s.acceso ? [rectangle(s.acceso.pos, [17, 27], s.acceso.giro)] : []));

  const urban = [relief.perimetro, ...(relief.pueblos ?? []).map((p) => p.contorno)];

  // 1. Las avenidas y el agua parten el perímetro en sectores.
  const faces = shapes(difference(urban, [...reserva, ...banks])).filter((s) => Math.abs(area(s.outer)) > 700);

  // 2. Cada sector se reparte entre los barrios que tienen semilla dentro.
  const blocks: { shape: Shape; district: number; autor?: number }[] = [];
  const streets: { line: Ring; width: number; district: number }[] = [];
  /** Un barrio partido por avenidas se traza por pedazos: dónde cae cada calle, en metros sobre su este y su norte. */
  const tramas: { b: number; u: number[]; v: number[]; contornos: Ring[] }[] = [];
  const voids = [...parks, ...parcels];
  for (const face of faces) {
    const seeds = districts.flatMap((d, index) => d.semillas.map((point) => ({ point, index })));
    let mine = seeds.filter(({ point }) => inside(point, face.outer) && !face.holes.some((h) => inside(point, h)));
    if (!mine.length) {
      const middle = centroid(face.outer);
      mine = [seeds.reduce((a, b) => (Math.hypot(a.point[0] - middle[0], a.point[1] - middle[1]) <= Math.hypot(b.point[0] - middle[0], b.point[1] - middle[1]) ? a : b))];
    }
    for (const index of new Set(mine.map((s) => s.index))) {
      const cells: Ring[] = [];
      for (const seed of mine.filter((s) => s.index === index)) {
        let cell: Ring = [[west, south], [east0, south], [east0, north0], [west, north0]];
        for (const other of mine) {
          if (other.index === index) continue;
          const n: Point = [other.point[0] - seed.point[0], other.point[1] - seed.point[1]];
          const limit = (other.point[0] ** 2 + other.point[1] ** 2 - seed.point[0] ** 2 - seed.point[1] ** 2) / 2;
          cell = halfPlane(cell, n, limit);
        }
        cells.push(cell);
      }
      const several = new Set(mine.map((s) => s.index)).size > 1;
      const own = intersection([face.outer, ...face.holes], several ? offset(union(cells), -districts[index].calle / 2) : union(cells));
      divide(own, index);
    }
  }

  // 3. Calles locales según la trama del barrio y, por diferencia, las manzanas.
  function divide(cell: Ring[], index: number) {
    const d = districts[index];
    if (!cell.length) return;
    const points = cell.flat();
    const middle = d.semillas[0];
    const angle = (d.giro * Math.PI) / 180;
    const east: Point = [Math.cos(angle), -Math.sin(angle)], north: Point = [Math.sin(angle), Math.cos(angle)];
    const local = (p: Point): Point => [(p[0] - middle[0]) * east[0] + (p[1] - middle[1]) * east[1], (p[0] - middle[0]) * north[0] + (p[1] - middle[1]) * north[1]];
    const bend = d.curva ?? 0;
    const world = ([u, v]: Point): Point => {
      const du = bend * noise(u / 170, v / 120, index), dv = bend * noise(u / 120, v / 170, index + 50);
      return [middle[0] + (u + du) * east[0] + (v + dv) * north[0], middle[1] + (u + du) * east[1] + (v + dv) * north[1]];
    };
    const range = points.map(local);
    const u0 = Math.min(...range.map((p) => p[0])) - 30, u1 = Math.max(...range.map((p) => p[0])) + 30;
    const v0 = Math.min(...range.map((p) => p[1])) - 30, v1 = Math.max(...range.map((p) => p[1])) + 30;
    const next = random(`calles ${d.id}`);
    const lines: Ring[] = [];
    const sweep = (from: number, to: number, gap: number, make: (at: number) => Ring) => {
      const puestas: number[] = [];
      const start = -Math.round(-from / gap) * gap + gap / 2;
      for (let at = start - gap; at < to; at += gap) {
        const jitter = (next() - 0.5) * gap * 0.14;
        if (at > from) { lines.push(make(at + jitter)); puestas.push(+(at + jitter).toFixed(1)); }
      }
      return puestas;
    };
    const run = (from: number, to: number, point: (at: number) => Point) => {
      const line: Ring = [];
      const steps = bend ? Math.ceil((to - from) / 12) : 1;
      for (let i = 0; i <= steps; i++) line.push(world(point(from + ((to - from) * i) / steps)));
      return line;
    };
    const u = sweep(u0, u1, d.manzana[0] + d.calle, (at) => run(v0, v1, (v) => [at, v])), v = sweep(v0, v1, d.manzana[1] + d.calle, (at) => run(u0, u1, (w) => [w, at]));
    tramas.push({ b: index, u, v, contornos: cell.filter((r) => area(r) > 0) });

    const near = voids.filter((ring) => intersection([ring], cell).length);
    const free = difference(cell, near.length ? offset(union(near), 0.02) : []);
    const cut = union(lines.flatMap((line) => ribbon(line, d.calle)));
    const pieces = shapes(offset(offset(difference(free, cut), -1.6), 1.6));
    for (const line of lines) streets.push({ line, width: d.calle, district: index });
    for (const shape of pieces) {
      const outer = clean(shape.outer);
      if (outer.length >= 3 && Math.abs(area(outer)) > 130) blocks.push({ shape: { outer, holes: shape.holes.map((h) => clean(h)).filter((h) => h.length > 2) }, district: index });
    }
  }

  // Con las calles puestas, la portada de cada plaza de mercado da a la más cercana y el paso hasta ella queda abierto como plazoleta.
  const atrios: Ring[] = [];
  for (const p of places) if (p.categoria === 'mercado' && p.planta) {
    const cerca = blocks.filter((b) => b.shape.outer.some((q) => Math.hypot(q[0] - p.pos[0], q[1] - p.pos[1]) < 260)), salida = (f: number) => { const g = ((p.giro + f) * Math.PI) / 180, borde = p.planta![(f / 90) % 2 ? 0 : 1] / 2; for (let d = 3.5; d < 60; d += 0.5) { const q: Point = [p.pos[0] + Math.sin(g) * (borde + d), p.pos[1] + Math.cos(g) * (borde + d)]; if (!cerca.some((b) => inside(q, b.shape.outer))) return d; } return 60; };
    p.frente ??= [0, 180, 90, 270].map((f) => ({ f, d: salida(f) + (f % 180 ? 4 : 0) })).sort((a, b) => a.d - b.d)[0].f;
    const lado = (p.frente / 90) % 2, borde = p.planta[lado ? 0 : 1] / 2, largo = Math.max(9, salida(p.frente)), g = ((p.giro + p.frente) * Math.PI) / 180, r = borde + largo / 2; atrios.push(rectangle([p.pos[0] + Math.sin(g) * r, p.pos[1] + Math.cos(g) * r], [p.planta[lado] * 0.94, largo], p.giro + p.frente));
  }
  /** Punto del andén frente a la entrada. */
  const entra = (p: Place): Point => { const f = p.frente ?? 0, g = ((p.giro + f) * Math.PI) / 180, fondo = p.planta![Math.round(f / 90) % 2 ? 0 : 1] / 2 + 4; return [p.pos[0] + Math.sin(g) * fondo, p.pos[1] + Math.cos(g) * fondo]; };
  // Las plazas de mercado y las torres se recorren por dentro o por debajo: todo su piso va a nivel.
  const parejo = (p: Place) => !!p.planta && (p.categoria === 'mercado' || p.categoria === 'torre' || p.cota !== undefined) && p.id !== 'corabastos';
  const terrain = buildTerrain(relief, roads.map(({ line, ancho, tipo }) => ({ line, width: ancho, grade: GRADE[tipo] ?? 0.1 })), rivers, places.filter((p) => p.planta && Math.min(...p.planta) >= 45 && !p.sobreVia && !parejo(p) && p.id !== QUINTA).map((p) => rectangle(p.pos, p.planta!, p.giro)).concat(deCable), places.filter((p) => p.planta && !p.sobreVia && p.categoria !== 'plaza' && !parejo(p) && p.id !== QUINTA).map((p) => rectangle(p.pos, p.categoria === 'cerro' ? [p.planta![0] + 12, p.planta![1] + 16] : p.planta!, p.giro)).concat(deCable), places.filter(parejo).map((p) => ({ predio: rectangle(p.pos, p.planta!, p.giro), ...(p.cota === undefined ? { entra: entra(p) } : { cota: p.cota }) })));

  // La sede de la Macarena no se apoya en una terraza: se talla la ladera para que el edificio baje con ella.
  { const antes = { ...terrain, heights: terrain.heights.slice() }, natural = (p: Point) => sample(antes, p); terrain.heights.forEach((_, i) => { terrain.heights[i] = tallar([terrain.x0 + (i % terrain.columns) * terrain.step, terrain.y0 + Math.floor(i / terrain.columns) * terrain.step], natural); }); }

  // 4. Lotes y volúmenes.
  const buildings: Building[] = [];
  const pockets: Ring[] = [];
  const keepOut = [...parcels, ...parks];
  // Plazas que deben quedar abiertas hasta la fachada de los edificios que las rodean.
  const open = places.filter((p) => p.planta && p.despeje).map((p) => rectangle(p.pos, [p.planta![0] + 2 * p.despeje!, p.planta![1] + 2 * p.despeje!], p.giro));
  const curbs = roads.filter((r) => r.tipo !== 'peatonal').flatMap((r) => r.line.slice(1).map((b, i) => ({ a: r.line[i], b, reach: r.ancho / 2 + (r.jardin ?? 0) + 26 })));
  const nearAvenue = (p: Point) => curbs.some(({ a, b, reach }) => Math.abs(p[0] - (a[0] + b[0]) / 2) < reach + 14 && Math.abs(p[1] - (a[1] + b[1]) / 2) < reach + 14 && distanceToLine(p, [a, b]) < reach);

  // Conos visuales: lo que cruza una vista diseñada se queda por debajo de la línea que va del ojo a la mitad del destino.
  const conos = (await load<{ desde: Point; hacia: string; sobre?: string; altura?: number }[]>('vistas')).map(({ desde, hacia, sobre, altura }) => {
    const meta = places.find((p) => p.id === hacia)!, largo = Math.hypot(meta.pos[0] - desde[0], meta.pos[1] - desde[1]);
    const ojo = sample(terrain, desde) + (places.find((p) => p.id === sobre)?.alto ?? 0) + 1.7;
    return { desde, ojo, rumbo: [(meta.pos[0] - desde[0]) / largo, (meta.pos[1] - desde[1]) / largo] as Point, hasta: largo - (meta.planta ? Math.max(...meta.planta) / 2 : 12), sube: (sample(terrain, meta.pos) + (altura ?? meta.alto ?? 6) * 0.5 - ojo) / largo };
  });
  const techo = (ring: Ring) => Math.min(...conos.map(({ desde, ojo, rumbo: [x, y], hasta, sube }) => {
    const lejos = ring.map((p) => (p[0] - desde[0]) * x + (p[1] - desde[1]) * y), lado = ring.map((p) => (p[0] - desde[0]) * y - (p[1] - desde[1]) * x);
    const [de, a] = [Math.min(...lejos), Math.max(...lejos)];
    return a < 3 || de > hasta || Math.min(...lado) > 2 || Math.max(...lado) < -2 ? Infinity : ojo + Math.min(sube * Math.max(de, 3), sube * a);
  }));

  blocks.forEach(({ shape, district }) => {
    const d = districts[district];
    const type = kind.get(d.tipologia)!;
    const floors = d.pisos ?? type.pisos;
    const size = Math.abs(area(shape.outer));
    const middle = centroid(shape.outer);
    // El sorteo sale del sitio de la manzana: abrirle campo a un lugar no cambia los edificios del resto de la ciudad.
    const next = random(`${d.id} ${middle.map((v) => v.toFixed(1)).join(' ')}`);
    if (size < 260 || (size < 1500 && next() < 0.06)) { pockets.push(shape.outer); return; }
    const add = (ring: Ring, bonus = 0) => {
      const outline = clean(ring);
      if (outline.length < 3 || Math.abs(area(outline)) < 24 || open.some((ring) => inside(centroid(outline), ring)) || atrios.some((ring) => Math.hypot(ring[0][0] - outline[0][0], ring[0][1] - outline[0][1]) < 220 && intersection([ring], [outline]).length) || annexes.some((ring) => Math.hypot(ring[0][0] - outline[0][0], ring[0][1] - outline[0][1]) < 120 && intersection([ring], [outline]).length)) return;
      const c = centroid(outline), under = passes.has(`${Math.floor(c[0] / 60)},${Math.floor(c[1] / 60)}`) ? ribbonsNear(corridor, c, 45) : [];
      if (under.length && intersection(under, [outline]).length) return;
      const spread = Math.pow(next(), 1.5);
      const base = Math.min(...outline.map((p) => sample(terrain, p)));
      const count = Math.max(1, Math.min(Math.round(floors[0] + (floors[1] - floors[0]) * spread) + bonus, Math.floor((techo(outline) - base) / type.alturaPiso)));
      let roof = type.cubierta;
      if (roof === 'mixta') roof = next() < 0.45 ? 'teja' : 'terraza';
      buildings.push({ ring: outline, height: count * type.alturaPiso, roof, district, tint: Math.floor(next() * 256), base });
    };

    if (type.bloque) {
      // Conjuntos: barras o torres sueltas dentro de la manzana, separadas por jardín.
      const angle = d.giro + (next() < 0.5 ? 90 : 0);
      const [w, depth] = type.bloque;
      const gap = type.separacion!;
      const yard = offset([shape.outer, ...shape.holes], -7);
      if (!yard.length) { pockets.push(shape.outer); return; }
      const bounds = Math.sqrt(size) * 1.1;
      const a = (angle * Math.PI) / 180;
      let placed = 0;
      for (let i = -4; i <= 4; i++) for (let j = -4; j <= 4; j++) {
        const u = i * (w + gap * 0.7), v = j * (depth + gap);
        if (Math.abs(u) > bounds || Math.abs(v) > bounds) continue;
        const at: Point = [middle[0] + u * Math.cos(a) + v * Math.sin(a), middle[1] - u * Math.sin(a) + v * Math.cos(a)];
        const ring = rectangle(at, [w, depth], angle);
        const kept = intersection([ring], yard);
        if (kept.length !== 1 || Math.abs(area(kept[0])) < w * depth * 0.6) continue;
        add(kept[0]);
        placed++;
      }
      if (placed) return;
    }

    const target = type.lote ?? 340;
    const lots: Ring[] = [];
    const split = (ring: Ring, depth: number) => {
      const b = box(ring);
      if (!b) return;
      if (depth > 9 || (Math.abs(area(ring)) < target * 1.45 && b.length < b.width * 2.6)) { lots.push(ring); return; }
      const at = b.min + b.length * (0.5 + (next() - 0.5) * 0.16);
      split(halfPlane(ring, b.long, at), depth + 1);
      split(halfPlane(ring, [-b.long[0], -b.long[1]], -at), depth + 1);
    };
    split(shape.outer, 0);

    for (const lot of lots) {
      const ring = clean(lot);
      if (ring.length < 3 || Math.abs(area(ring)) < 28) continue;
      // El frente es el lado más largo que da a la calle; sin frente, el lote es patio de manzana.
      let front: { size: number; normal: Point; limit: number } | undefined;
      for (let i = 0; i < ring.length; i++) {
        const a = ring[i], b = ring[(i + 1) % ring.length];
        const length = Math.hypot(b[0] - a[0], b[1] - a[1]);
        const m: Point = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
        if (length < 3 || distanceToLine(m, [...shape.outer, shape.outer[0]]) > 0.4) continue;
        if (front && front.size >= length) continue;
        let normal: Point = [-(b[1] - a[1]) / length, (b[0] - a[0]) / length];
        const c = centroid(ring);
        if ((c[0] - m[0]) * normal[0] + (c[1] - m[1]) * normal[1] < 0) normal = [-normal[0], -normal[1]];
        front = { size: length, normal, limit: m[0] * normal[0] + m[1] * normal[1] };
      }
      if (!front) continue;
      const sidewalk = (type.anden ?? 2.4) + (type.retiro ?? 0);
      let body = halfPlane(ring, [-front.normal[0], -front.normal[1]], -(front.limit + sidewalk));
      body = halfPlane(body, front.normal, front.limit + sidewalk + (type.fondo ?? 24) * (0.86 + next() * 0.28));
      if (body.length < 3) continue;
      // Los demás lados a la calle también dejan andén.
      const inner = offset([shape.outer, ...shape.holes], -sidewalk);
      const kept = intersection([body], inner);
      const clear = kept.length ? difference(kept, keepOut.filter((k) => Math.hypot(k[0][0] - middle[0], k[0][1] - middle[1]) < 260 && intersection([k], kept).length)) : [];
      if (!clear.length) continue;
      const main = clear.reduce((a, b) => (Math.abs(area(a)) > Math.abs(area(b)) ? a : b));
      const bonus = type.avenida && nearAvenue(centroid(main)) ? Math.round(type.avenida * (0.4 + next() * 0.6)) : 0;
      if (next() < 0.03) continue;
      add(main, bonus);
    }
  });

  // 4b. Laderas: donde una vía bordea el cerro, el andén queda solo y lo demás vuelve a ser monte.
  const anden = 2.6, monte: Green[] = [], orillas = new Set<object>();
  for (const via of roads) { if (!via.laderas) continue; const path = new Path(via.line), medio = via.ancho / 2, otras = offset(union(roads.filter((o) => o !== via).flatMap((o) => ribbon(o.line, o.ancho))), 0.05); for (const l of via.laderas) for (const [w, ancho] of [[1, l.cerro], [-1, l.ciudad]]) {
    const franja = (de: number, a: number, desde: number, hasta: number) => { const quads: Ring[] = []; for (let d = de; d < a - 0.01; d += 6) { const p = path.sample(d), q = path.sample(Math.min(a, d + 6)), at = (s: typeof p, lado: number): Point => [s.x + s.dy * w * lado, s.y - s.dx * w * lado]; quads.push([at(p, desde), at(p, hasta), at(q, hasta), at(q, desde)]); } return union(quads.map((r) => (area(r) < 0 ? r.reverse() : r)).flatMap((r) => offset([r], 0.02))); };
    const zona = intersection(franja(l.de, l.a, medio - 0.3, medio + ancho), urban), verde = difference(zona, [...franja(0, path.length, 0, medio + anden), ...franja(0, path.length, -medio - 1, 0), ...offset(otras, 2.4), ...parcels, ...parks]);
    const puntos = zona.flat(), [bx0, by0, bx1, by1] = [Math.min(...puntos.map((p) => p[0])), Math.min(...puntos.map((p) => p[1])), Math.max(...puntos.map((p) => p[0])), Math.max(...puntos.map((p) => p[1]))], lejos = (r: Ring) => r.every((p) => p[0] < bx0) || r.every((p) => p[0] > bx1) || r.every((p) => p[1] < by0) || r.every((p) => p[1] > by1);
    for (let i = blocks.length - 1; i >= 0; i--) {
      if (orillas.has(blocks[i]) || lejos(blocks[i].shape.outer) || !intersection([blocks[i].shape.outer], zona).length) continue;
      const { shape, district } = blocks[i], rest = shapes(offset(offset(difference([shape.outer, ...shape.holes], zona), -1.2), 1.2)).filter((s) => Math.abs(area(s.outer)) > 90).sort((a, b) => Math.abs(area(b.outer)) - Math.abs(area(a.outer)));
      blocks.splice(i, 1, ...rest.slice(0, 1).map((s) => ({ shape: { outer: clean(s.outer), holes: s.holes }, district }))); for (const s of rest.slice(1)) blocks.push({ shape: { outer: clean(s.outer), holes: s.holes }, district });
    }
    const nucleo = offset(zona, -1.5);
    for (let i = buildings.length - 1; i >= 0; i--) if (!lejos(buildings[i].ring) && intersection([buildings[i].ring], nucleo).length) buildings.splice(i, 1);
    for (let i = pockets.length - 1; i >= 0; i--) if (!lejos(pockets[i]) && intersection([pockets[i]], nucleo).length) pockets.splice(i, 1);
    // El andén va por pedazos para que se vista solo el que queda cerca.
    for (let d = l.de; d < l.a - 4; d += 64) for (const s of shapes(difference(franja(d, Math.min(l.a, d + 64), medio, medio + anden), [...otras, ...parcels]))) {
      if (Math.abs(area(s.outer)) < 12) continue; const c = centroid(s.outer), cerca = districts.reduce((m, o, i) => { const e = Math.min(...o.semillas.map((p) => Math.hypot(p[0] - c[0], p[1] - c[1]))); return e < m[1] ? [i, e] : m; }, [0, Infinity]);
      const orilla = { shape: { outer: adelgazar(s.outer), holes: [] }, district: cerca[0] }; orillas.add(orilla); blocks.push(orilla);
    }
    shapes(verde).filter((s) => Math.abs(area(s.outer)) > 40).forEach((s, i) => monte.push({ id: `ladera-${via.id}-${l.de}-${w > 0 ? 'cerro' : 'ciudad'}-${i}`, nombre: via.nombre, tipo: 'ladera', poligono: adelgazar(s.outer) }));
  } }

  // Entre la ladera y el cerro quedaban astillas de calle junto a la Macarena: ahí también hay monte.
  { const zona = intersection([esquinas([-70, ANCHO + 90, 4, 150])], urban), via = roads.find((r) => r.id === 'circunvalar')!, puestos = [...monte.map((g) => g.poligono), ...blocks.map((b) => b.shape.outer)].filter((r) => r.some((p) => Math.hypot(p[0] - 730, p[1] - 560) < 260) && intersection([r], zona).length); shapes(difference(zona, [...offset(puestos, 0.05), ...ribbon(via.line, via.ancho + 2 * anden + 0.4), ...parcels, ...parks])).filter((s) => Math.abs(area(s.outer)) > 25).forEach((s, i) => monte.push({ id: `ladera-macarena-cerro-${i}`, nombre: via.nombre, tipo: 'ladera', poligono: adelgazar(s.outer) })); }

  // 4b'. Franja verde de las avenidas: sardinel, ciclorruta por un costado y jardín arbolado, con boca en cada calle que llega.
  const casilla = new Map<string, Ring[]>(), pon = (r: Ring) => { const xs = r.map((p) => p[0]), ys = r.map((p) => p[1]); for (let i = Math.floor(Math.min(...xs) / 60); i <= Math.floor(Math.max(...xs) / 60); i++) for (let j = Math.floor(Math.min(...ys) / 60); j <= Math.floor(Math.max(...ys) / 60); j++) { const k = `${i},${j}`; (casilla.get(k) ?? casilla.set(k, []).get(k)!).push(r); } };
  for (const b of blocks) pon(b.shape.outer); for (const r of [...parcels, ...parks]) pon(r); const lleno = (p: Point) => (casilla.get(`${Math.floor(p[0] / 60)},${Math.floor(p[1] / 60)}`) ?? []).some((r) => inside(p, r));
  // Tramos de vía por celdas, para no medir contra toda la ciudad.
  const tramosVia = new Map<string, { via: string; a: Point; b: Point; medio: number }[]>();
  for (const o of roads) if (o.tipo !== 'sendero') for (let i = 1; i < o.line.length; i++) { const a = o.line[i - 1], b = o.line[i], m = o.ancho / 2 + 10; for (let x = Math.floor((Math.min(a[0], b[0]) - m) / 60); x <= Math.floor((Math.max(a[0], b[0]) + m) / 60); x++) for (let y = Math.floor((Math.min(a[1], b[1]) - m) / 60); y <= Math.floor((Math.max(a[1], b[1]) + m) / 60); y++) { const k = `${x},${y}`; (tramosVia.get(k) ?? tramosVia.set(k, []).get(k)!).push({ via: o.id, a, b, medio: o.ancho / 2 }); } }
  // Orillas de río por franjas de 20 m: para saber si un punto cae dentro solo importan los bordes que cruzan su altura.
  const orillaRio = banks.filter((r) => area(r) > 0).map((r) => { const filas = new Map<number, [Point, Point][]>(); r.forEach((p, i) => { const q = r[(i + r.length - 1) % r.length]; for (let k = Math.floor(Math.min(p[1], q[1]) / 20); k <= Math.floor(Math.max(p[1], q[1]) / 20); k++) (filas.get(k) ?? filas.set(k, []).get(k)!).push([p, q]); }); return filas; });
  const enRio = ([x, y]: Point) => orillaRio.some((filas) => { let hit = false; for (const [p, q] of filas.get(Math.floor(y / 20)) ?? []) if (p[1] > y !== q[1] > y && x < ((q[0] - p[0]) * (y - p[1])) / (q[1] - p[1]) + p[0]) hit = !hit; return hit; });
  for (const via of roads) { if (!via.jardin) continue;
    const path = new Path(via.line), medio = via.ancho / 2, J = via.jardin, cerca = (p: Point, m: number) => (tramosVia.get(`${Math.floor(p[0] / 60)},${Math.floor(p[1] / 60)}`) ?? []).some((o) => o.via !== via.id && distanceToLine(p, [o.a, o.b]) < o.medio + m);
    for (const w of [1, -1]) {
      const at = (d: number, lado: number): Point => { const s = path.sample(d); return [s.x + s.dy * w * (medio + lado), s.y - s.dx * w * (medio + lado)]; }, pasa = (d: number) => lleno(at(d, J + 2)) && inside(at(d, J), relief.perimetro) && !(via.glorietas ?? []).some((g) => Math.min(Math.hypot(at(d, 0)[0] - g.x, at(d, 0)[1] - g.y), Math.hypot(at(d, J)[0] - g.x, at(d, J)[1] - g.y)) < g.radio + 1) && !cerca(at(d, 0), 0.6) && !cerca(at(d, J), 0.6) && !enRio(at(d, J / 2));
      const tramos: [number, number][] = []; let de = -1; for (let d = 0; d <= path.length + 2; d += 2) { const si = d <= path.length && pasa(d); if (si && de < 0) de = d; if (!si && de >= 0) { if (tramos.length && de - tramos.at(-1)![1] < 5) tramos.at(-1)![1] = d - 2; else tramos.push([de, d - 2]); de = -1; } }
      const franja = (a: number, b: number, l0: number, l1: number): Ring => { const n = Math.max(1, Math.ceil((b - a) / 9)), ds = Array.from({ length: n + 1 }, (_, i) => a + ((b - a) * i) / n), r = [...ds.map((d) => at(d, l0)), ...ds.reverse().map((d) => at(d, l1))]; return area(r) < 0 ? r.reverse() : r; };
      const sale = (r: Ring, m: number) => { const [x, y] = r[0], junto = parcels.filter((q) => Math.hypot(q[0][0] - x, q[0][1] - y) < 420); return junto.length && intersection([r], junto).length ? shapes(difference([r], offset(junto, m))).map((s) => s.outer).filter((q) => Math.abs(area(q)) > 14) : [r]; };
      for (const [a, b] of tramos) { if (b - a < 8) continue;
        const n = Math.max(1, Math.round((b - a) / 64)); for (let i = 0; i < n; i++) for (const r of sale(franja(a + ((b - a) * i) / n, a + ((b - a) * (i + 1)) / n, 0, J), -3)) { const c = centroid(r), barrio = districts.reduce((m, o, q) => { const e = Math.min(...o.semillas.map((p) => Math.hypot(p[0] - c[0], p[1] - c[1]))); return e < m[1] ? [q, e] : m; }, [0, Infinity]), orilla = { shape: { outer: r, holes: [] }, district: barrio[0] }; orillas.add(orilla); blocks.push(orilla); }
        const cicla = w > 0 && J >= 6; if (cicla) for (const r of sale(franja(a, b, 1.5, 3.8), -1)) monte.push({ id: `cicla-${via.id}-${Math.round(a)}`, nombre: 'Ciclorruta', tipo: 'ciclorruta', poligono: r });
        let c = a + 5; while (c < b - 12) { let e = c; while (e < b - 5 && !cerca(at(e, 0), 9)) e += 4; e = Math.min(e, b - 5); if (e - c > 9) for (const r of sale(franja(c, e, cicla ? 4.4 : 1.5, J - 0.2), 1)) monte.push({ id: `jardin-${via.id}-${w}-${Math.round(c)}`, nombre: via.nombre, tipo: 'jardin', poligono: r }); c = e + 4; }
      }
    }
  }

  // 4c. Orla: la ciudad no se corta, se va deshaciendo en caminos, casas sueltas y lotes.
  const borde = orla({ urbano: urban, calles: streets, manzanas: blocks, tipologias: districts.map((d) => d.tipologia), vias: roads, rios: rivers, vedado: [...greens.map((g) => g.poligono), ...parcels], terreno: terrain });
  buildings.push(...borde.casas);

  // 5. Cuadras de autor: donde hay una, sus manzanas y casas toman el lugar de lo generado.
  const cuadras = (await leerCuadras(ROOT)).map((q) => ({ ...q, parche: parche(q, terrain) }));
  cuadras.forEach((q, n) => {
    const region = q.region.map((p) => mundo(q, p)), district = districts.findIndex((d) => d.id === q.barrio), own = (p: Point) => dentro(local(q, p), q.region);
    for (let i = blocks.length - 1; i >= 0; i--) {
      const { shape, district: d } = blocks[i]; if (!intersection([shape.outer], [region]).length) continue;
      const rest = shapes(offset(offset(difference([shape.outer, ...shape.holes], [region]), -1), 1)).filter((s) => Math.abs(area(s.outer)) > 60);
      blocks.splice(i, 1, ...rest.map((s) => ({ shape: { outer: clean(s.outer), holes: s.holes }, district: d })));
    }
    for (let i = buildings.length - 1; i >= 0; i--) if (own(centroid(buildings[i].ring))) buildings.splice(i, 1);
    for (let i = pockets.length - 1; i >= 0; i--) if (own(centroid(pockets[i]))) pockets.splice(i, 1);
    for (const ring of q.manzanas) blocks.push({ shape: { outer: ring.map((p) => mundo(q, p)), holes: [] }, district, autor: n });
    q.lotes.forEach((lote, i) => { const casa = trazarCasa(q, lote, (u, v) => alturaEn(q.parche, u, v)); buildings.push({ ring: lote.contorno.map((p) => mundo(q, p)), height: casa.alto, roof: 'teja', district, tint: Math.floor(casa.semilla * 256), base: casa.piso, autor: [n, i] }); });
  });

  // 5b. Ciudad Universitaria: un solo recinto entre la 26, la NQS y el parque. Lo que había generado adentro se recorta y sus edificios vienen trazados.
  const anillo = ANILLO.map(alMundo), marcoCampus = ([[-126, -230], [300, -230], [300, 260], [-126, 260]] as Point[]).map(alMundo), vias = [...reserva, ...banks], parque = union(greens.filter((g) => g.id === 'simon-bolivar').map((g) => g.poligono));
  /* La lengüeta de parque que quedaría entre la oreja y el canal. */ const HOMBRO: Ring = [[-690, 1440], [-630, 1440], [-640, 1492], [-706, 1517]];
  const mayor = (r: Ring[]) => r.reduce((a, b) => (Math.abs(area(a)) > Math.abs(area(b)) ? a : b)), campus = clean(mayor(difference([mayor(union([...difference([marcoCampus], [...vias, ...parque]).filter((r) => inside(centroid(anillo), r)), ...offset([anillo], 15), HOMBRO]))], vias)));
  for (let i = blocks.length - 1; i >= 0; i--) {
    const { shape, district } = blocks[i]; if (!intersection([shape.outer], [campus]).length) continue;
    const rest = shapes(offset(offset(difference([shape.outer, ...shape.holes], offset([campus], 11)), -2), 2)).filter((s) => Math.abs(area(s.outer)) > 130);
    blocks.splice(i, 1, ...rest.map((s) => ({ shape: { outer: clean(s.outer), holes: s.holes }, district })));
  }
  const cerca = offset([campus], 13); for (let i = buildings.length - 1; i >= 0; i--) if (intersection([buildings[i].ring], cerca).length) buildings.splice(i, 1);
  for (let i = pockets.length - 1; i >= 0; i--) if (inside(centroid(pockets[i]), campus)) pockets.splice(i, 1);
  const universidad = districts.findIndex((d) => d.id === 'universidad');
  OBRAS.forEach((o, i) => { const ring = contorno(o); buildings.push({ ring, height: o.pisos * o.piso + 0.9, roof: 'plana', district: universidad, tint: (i * 37) % 256, base: ring.reduce((s, p) => s + sample(terrain, p), 0) / 4, autor: [-1, i] }); });
  // 5c. Sede de la Macarena: sus volúmenes van al mapa y el modelo lo levanta `piezas/macarena.ts`.
  volumenes().forEach((v, i) => buildings.push({ ring: v.ring, height: v.alto, roof: 'plana', district: universidad, tint: (i * 37) % 256, base: v.base, autor: [-2, i] }));
  // El punto del mapa es la plaza; el modelo suelto de antes sobra.
  const sitios = places.map((p) => (p.id === 'u-nacional' ? { ...p, pos: alMundo(PLAZA.centro).map((v) => +v.toFixed(1)) as Point, planta: undefined } : p));
  const verdes = greens.map((g) => (g.id === 'simon-bolivar' ? { ...g, poligono: mayor(difference(parque, [campus])) } : g)); verdes.push({ id: 'ciudad-universitaria', nombre: 'Ciudad Universitaria', tipo: 'campus', poligono: campus });

  // 6. Piso de piedra: las calles de los barrios de teja, sin las avenidas que los cruzan.
  const plazas = places.filter((p) => p.planta && p.categoria === 'plaza').map((p) => rectangle(p.pos, [p.planta![0] + 6, p.planta![1] + 6], p.giro));
  const pisos = districts.flatMap((d, index) => {
    if (kind.get(d.tipologia)!.cubierta !== 'teja') return [];
    const own = blocks.filter((b) => b.district === index).map((b) => b.shape.outer), zone = union(offset(union(own), d.calle * 1.05)), hoods = cuadras.map((q) => q.region.map((p) => mundo(q, p)));
    return shapes(difference(zone, [...blocks.map((b) => b.shape.outer), ...asphalt, ...banks, ...parks, ...plazas, ...hoods])).filter((s) => Math.abs(area(s.outer)) > 40).map((shape) => ({ district: index, shape }));
  });

  return { pisos, cuadras, nodes, avenues: roads, districts, tramas, typologies, places: sitios, orillas, orla: borde, greens: [...verdes, ...monte], rivers, relief, terrain, asphalt, water, banks, blocks, streets, buildings, pockets, lines, tracks, stations };
}

export type City = Awaited<ReturnType<typeof buildCity>>;

async function write(city: City) {
  const out = new URL('public/mundo/', ROOT);
  await mkdir(out, { recursive: true });
  const dm = (ring: Ring) => ring.flatMap(([x, y]) => [Math.round(x * 10), Math.round(y * 10)]);
  const roofs = ['plana', 'teja', 'aguda', 'escalonada', 'terraza', 'diente'];
  const calzadas: Calzada[] = city.avenues.filter((a) => !['sendero', 'peatonal'].includes(a.tipo)).map((a) => ({ caja: marco(a.line), franja: ribbon(a.line, a.ancho + 0.4) }));
  for (const a of city.avenues) if (a.laderas) for (const m of balcones(a.id, new Path(a.line))) calzadas.push({ caja: marco(m.filo), franja: offset([area(m.filo) < 0 ? [...m.filo].reverse() : m.filo], 0.25) });
  const interna = (l: Ring, ancho: number) => calzadas.push({ caja: marco(l), franja: ribbon(l, ancho + 0.4) }); interna([...ANILLO, ANILLO[0]].map(alMundo), CALZADA); for (const a of ACCESOS) interna(a.linea.map(alMundo), a.ancho);
  const lotes: Calzada[] = lotesCalados({ places: city.places, terrain: { crudo: (x: number, y: number) => sample(city.terrain, [x, y]) } } as unknown as Plan).map((r) => ({ caja: marco(r), franja: [area(r) < 0 ? [...r].reverse() : r] }));
  const plan = {
    limites: city.relief.limites,
    perimetro: dm(city.relief.perimetro),
    pueblos: (city.relief.pueblos ?? []).map((p) => dm(p.contorno)),
    avenidas: city.avenues.map(({ id, nombre, tipo, ancho, jardin, line, laderas, glorietas }) => ({ id, nombre, tipo, ancho, jardin, laderas, glorietas, eje: dm(line) })),
    barrios: city.districts,
    tramas: city.tramas.map((t) => ({ b: t.b, u: t.u, v: t.v, p: t.contornos.map(dm) })),
    manzanas: city.blocks.map((b) => ({ b: b.district, p: dm(b.shape.outer), h: b.shape.holes.map(dm), ...(city.orillas.has(b) ? { o: 1 } : {}) })),
    // Las manzanas y casas de autor van al final de cada lista, en orden.
    cuadras: city.cuadras.map(({ parche: { alturas: _, ...rejilla }, ...q }) => ({ ...q, rejilla })),
    deAutor: { manzanas: city.blocks.filter((b) => b.autor !== undefined).length, edificios: city.buildings.filter((b) => b.autor).map((b) => b.autor) },
    pisos: city.pisos.map(({ shape, district }) => ({ b: district, p: dm(shape.outer), h: shape.holes.map(dm) })),
    bolsillos: city.pockets.map(dm),
    orla: { caminos: city.orla.caminos.map((c) => ({ w: +c.ancho.toFixed(1), p: dm(c.line) })), lotes: city.orla.lotes.map((l) => ({ t: l.tipo, p: dm(l.ring) })) },
    cubiertas: roofs,
    // [barrio, altura en dm, cubierta, tono, base en dm, ...contorno en dm]
    edificios: city.buildings.map((b) => [b.district, Math.round(b.height * 10), roofs.indexOf(b.roof), b.tint, Math.round(b.base * 10), ...dm(b.ring)]),
    lugares: city.places,
    // `partes`: lo que de verdad se pinta cuando una calzada cruza el verde; cada parte es su contorno y sus huecos.
    verdes: city.greens.map((g) => { const partes = PISADOS.has(g.tipo) ? sinCalzada(g.poligono, hitoDe(g.id) ? calzadas : [...calzadas, ...lotes]) : undefined; return { ...g, poligono: dm(g.poligono), ...(partes ? { partes: partes.map((s) => s.map(dm)) } : {}) }; }),
    aguas: city.rivers.map((r) => ({ ...r, eje: dm(r.eje) })),
    distritos: await load('distritos'),
    vistas: await load('vistas'),
    desniveles: await load('desniveles'),
    transmilenio: city.lines.map((l) => (city.tracks.has(l.id) ? { ...l, trazado: city.tracks.get(l.id)!.map(([x, y]) => [+x.toFixed(2), +y.toFixed(2)]) } : l)),
    estaciones: city.stations.map((s) => ({ ...s, pos: s.pos.map((v) => +v.toFixed(1)), giro: +s.giro.toFixed(1), acceso: s.acceso && { pos: s.acceso.pos.map((v) => +v.toFixed(1)), giro: +s.acceso.giro.toFixed(1) } })),
    terreno: { x0: city.terrain.x0, y0: city.terrain.y0, paso: city.terrain.step, columnas: city.terrain.columns, filas: city.terrain.rows },
  };
  await writeFile(new URL('plano.json', out), JSON.stringify(plan));
  // Suelo fino de cada cuadra, uno tras otro, en medios centímetros.
  await writeFile(new URL('cuadras.bin', out), Buffer.from(Int16Array.from(city.cuadras.flatMap((q) => [...q.parche.alturas]), (h) => Math.round(h * 200)).buffer));
  await writeFile(new URL('terreno.bin', out), Buffer.from(Int16Array.from(city.terrain.heights, (h) => Math.round(h * 50)).buffer));
}

const PISADOS = new Set(['parque', 'plaza', 'humedal', 'ladera', 'jardin', 'campus']);
const marco = (r: Ring) => { const xs = r.map((p) => p[0]), ys = r.map((p) => p[1]); return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]; };
type Calzada = { caja: number[]; franja: Ring[] };
/** El verde sin las calzadas que lo cruzan, o nada si ninguna lo pisa. */
function sinCalzada(ring: Ring, vias: Calzada[]): Ring[][] | undefined {
  const c = marco(ring), junto = vias.filter(({ caja }) => caja[0] - 30 < c[2] && caja[2] + 30 > c[0] && caja[1] - 30 < c[3] && caja[3] + 30 > c[1]).flatMap((v) => v.franja);
  if (!junto.length || !intersection([ring], junto).some((r) => Math.abs(area(r)) > 6)) return undefined;
  return shapes(difference([ring], junto)).filter((s) => Math.abs(area(s.outer)) > 4).map((s) => [adelgazar(s.outer), ...s.holes.filter((h) => Math.abs(area(h)) > 4).map((h) => adelgazar(h))]);
}
if (process.argv[1] && import.meta.url === new URL(`file://${encodeURI(process.argv[1])}`).href) {
  const start = performance.now();
  const city = await buildCity();
  await write(city);
  const urban = [city.relief.perimetro, ...(city.relief.pueblos ?? []).map((p) => p.contorno)].reduce((sum, ring) => sum + Math.abs(area(ring)), 0) / 1e6;
  console.log(`Plano: ${city.blocks.length} manzanas, ${city.buildings.length} edificios, ${urban.toFixed(2)} km² urbanos, ${((performance.now() - start) / 1000).toFixed(1)} s`);
}
