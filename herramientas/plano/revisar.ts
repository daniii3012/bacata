// Mide la composición: lo que hace que el mapa se pueda recorrer, se reconozca y tenga buenas vistas.
// Uso: node herramientas/plano/revisar.ts
import { readFile } from 'node:fs/promises';
import { buildCity, type City } from './generar.ts';
import { area, centroid, distanceToLine, inside, intersection, rectangle, ribbonsNear, type Point, type Ring } from './geometria.ts';
import { sample } from './terreno.ts';

const load = async <T>(name: string): Promise<T> => JSON.parse(await readFile(new URL(`../../datos/${name}.json`, import.meta.url), 'utf8'));
/** `sobre`: se mira desde la terraza de un lugar. `altura`: tamaño visible cuando el destino es paisaje. */
export type Vista = { id: string; nombre: string; desde: Point; hacia: string; sobre?: string; altura?: number };
type Rule = { regla: string; a: string; b: string; eje: 'x' | 'y'; signo: 1 | -1; maximo?: number };

const parcel = (p: City['places'][number]) => rectangle(p.pos, p.planta!, p.giro);

/** Tramos llanos del borde donde la ciudad termina de golpe: a 60 m de la última cuadra no hay ni camino, ni lote, ni río, ni parque. */
export function cortes(city: City) {
  const { relief, terrain } = city, contornos = [relief.perimetro, ...(relief.pueblos ?? []).map((p) => p.contorno)], lejos = (a: Point, b: Point) => Math.hypot(a[0] - b[0], a[1] - b[1]), cortes: { de: Point; a: Point; largo: number }[] = [];
  const lotes = city.orla.lotes.map((l) => centroid(l.ring)), casas = city.orla.casas.map((c) => centroid(c.ring));
  const hay = (p: Point) => contornos.some((r) => inside(p, r)) || city.rivers.some((r) => distanceToLine(p, r.eje) < r.ancho / 2 + 70) || city.greens.some((g) => inside(p, g.poligono)) || city.avenues.some((a) => a.tipo !== 'sendero' && distanceToLine(p, a.line) < 75) || lotes.some((c) => lejos(c, p) < 58) || casas.some((c) => lejos(c, p) < 58) || city.orla.caminos.some((c) => distanceToLine(p, c.line) < 58);
  for (const contorno of contornos) { const ring = area(contorno) < 0 ? [...contorno].reverse() : contorno; let previo: Point | undefined;
    ring.forEach((a, i) => { const b = ring[(i + 1) % ring.length], largo = lejos(a, b), n = Math.max(1, Math.round(largo / 40)), fuera: Point = [(b[1] - a[1]) / largo, (a[0] - b[0]) / largo]; for (let k = 0; k < n; k++) {
      const p: Point = [a[0] + ((b[0] - a[0]) * k) / n, a[1] + ((b[1] - a[1]) * k) / n], q: Point = [p[0] + fuera[0] * 60, p[1] + fuera[1] * 60];
      // En la ladera no hace falta: ahí el remate es el bosque.
      if (Math.abs(sample(terrain, q) - sample(terrain, p)) / 60 > 0.13 || hay(q)) { previo = undefined; continue; }
      if (previo) { cortes.at(-1)!.a = p; cortes.at(-1)!.largo += lejos(previo, p); } else cortes.push({ de: p, a: p, largo: 0 }); previo = p;
    } }); }
  return cortes.sort((a, b) => b.largo - a.largo);
}

export function overlaps(city: City) {
  const found: string[] = [];
  const built = city.places.filter((p) => p.planta);
  const lanes = city.avenues.map((a) => ({ line: a.line, width: a.ancho }));
  built.forEach((p, i) => {
    if (!p.sobreVia) {
      // El asfalto trae contornos y huecos con signo contrario: la suma con signo da el área real.
      const total = Math.abs(intersection([parcel(p)], ribbonsNear(lanes, p.pos, 160)).reduce((sum, ring) => sum + area(ring), 0));
      if (total > 40) found.push(`${p.id} pisa una avenida (${Math.round(total)} m²)`);
    }
    for (const q of built.slice(i + 1)) {
      if (Math.hypot(p.pos[0] - q.pos[0], p.pos[1] - q.pos[1]) > 330) continue;
      const shared = intersection([parcel(p)], [parcel(q)]).reduce((sum, ring) => sum + Math.abs(area(ring)), 0);
      if (shared > 10) found.push(`${p.id} se cruza con ${q.id} (${Math.round(shared)} m²)`);
    }
  });
  return found;
}

/** Rejilla de paso: todo lo que no es edificio ni agua, dentro del perímetro. Devuelve qué se alcanza a pie desde la plaza. */
export function reach(city: City, step = 4) {
  const [x0, y0, x1, y1] = city.relief.limites;
  const columns = Math.ceil((x1 - x0) / step), rows = Math.ceil((y1 - y0) / step);
  const state = new Uint8Array(columns * rows);
  const paint = (ring: Ring, value: number) => {
    const ys = ring.map((p) => p[1]);
    for (let row = Math.max(0, Math.floor((Math.min(...ys) - y0) / step)); row <= Math.min(rows - 1, (Math.max(...ys) - y0) / step); row++) {
      const y = y0 + (row + 0.5) * step;
      const cuts: number[] = [];
      for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) if (ring[i][1] > y !== ring[j][1] > y) cuts.push(((ring[j][0] - ring[i][0]) * (y - ring[i][1])) / (ring[j][1] - ring[i][1]) + ring[i][0]);
      cuts.sort((a, b) => a - b);
      for (let i = 0; i + 1 < cuts.length; i += 2) for (let c = Math.max(0, Math.ceil((cuts[i] - x0) / step - 0.5)); c <= Math.min(columns - 1, Math.floor((cuts[i + 1] - x0) / step - 0.5)); c++) state[row * columns + c] = value;
    }
  };
  paint(city.relief.perimetro, 1);
  for (const town of city.relief.pueblos ?? []) paint(town.contorno, 1);
  for (const b of city.buildings) paint(b.ring, 0);
  const start = Math.floor((0 - y0) / step) * columns + Math.floor((0 - x0) / step);
  const queue = [start];
  state[start] = 2;
  while (queue.length) {
    const at = queue.pop()!;
    for (const next of [at - 1, at + 1, at - columns, at + columns]) if (state[next] === 1) { state[next] = 2; queue.push(next); }
  }
  const open = state.reduce((sum, v) => sum + (v ? 1 : 0), 0), reached = state.reduce((sum, v) => sum + (v === 2 ? 1 : 0), 0);
  const near = ([x, y]: Point, radius: number) => {
    const r = Math.ceil(radius / step), cx = Math.floor((x - x0) / step), cy = Math.floor((y - y0) / step);
    for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) if (state[(cy + j) * columns + cx + i] === 2) return true;
    return false;
  };
  return { share: reached / open, near };
}

/** Distancia desde cada tramo de avenida hasta el hito A o B más cercano. */
export function rhythm(city: City) {
  const marks = city.places.filter((p) => p.nivel !== 'C').map((p) => p.pos);
  const gaps = city.avenues.filter((a) => a.tipo !== 'rural').flatMap((a) => a.line).filter((p) => inside(p, city.relief.perimetro))
    .map((p) => Math.min(...marks.map((m) => Math.hypot(m[0] - p[0], m[1] - p[1])))).sort((a, b) => a - b);
  return { median: gaps[Math.floor(gaps.length / 2)], p95: gaps[Math.floor(gaps.length * 0.95)], max: gaps[gaps.length - 1] };
}

/** Fracción del hito que se ve desde el punto, contando terreno y edificios. Prueba el centro y los dos costados. */
export function visible(city: City, { desde, hacia, sobre, altura }: Vista) {
  const place = city.places.find((p) => p.id === hacia)!;
  const deck = city.places.find((p) => p.id === sobre);
  const ground = sample(city.terrain, place.pos);
  const top = altura ?? place.alto ?? 6;
  const eye = sample(city.terrain, desde) + (deck?.alto ?? 0) + 1.7;
  const solids = [
    ...city.buildings.map((b) => ({ id: '', ring: b.ring, top: b.base + b.height })),
    ...city.places.filter((p) => p.planta && p.alto && p !== place && p !== deck).map((p) => ({ id: p.id, ring: parcel(p), top: sample(city.terrain, p.pos) + p.alto! })),
  ];
  const reach = Math.hypot(place.pos[0] - desde[0], place.pos[1] - desde[1]);
  const half = place.planta ? place.planta[0] * 0.42 : 0;
  const across: Point = [-(place.pos[1] - desde[1]) / reach, (place.pos[0] - desde[0]) / reach];
  return [0, -half, half].map((side) => {
    const [dx, dy] = [place.pos[0] + across[0] * side - desde[0], place.pos[1] + across[1] * side - desde[1]];
    const distance = Math.hypot(dx, dy);
    const [nx, ny] = [dx / distance, dy / distance];
    const stop = distance - (place.planta ? Math.max(...place.planta) / 2 + 4 : 12);
    let limit = -Infinity, blocker = 'nada';
    const block = (at: number, height: number, name: string) => {
      if (at > 3 && at < stop && (height - eye) / at > limit) { limit = (height - eye) / at; blocker = `${name} a ${Math.round(at)} m`; }
    };
    for (let at = 6; at < stop; at += 6) block(at, sample(city.terrain, [desde[0] + nx * at, desde[1] + ny * at]), 'terreno');
    const strip: Ring = [[desde[0] - ny * 0.4, desde[1] + nx * 0.4], [desde[0] + ny * 0.4, desde[1] - nx * 0.4], [desde[0] + dx + ny * 0.4, desde[1] + dy - nx * 0.4], [desde[0] + dx - ny * 0.4, desde[1] + dy + nx * 0.4]];
    for (const solid of solids) {
      // Descarta lo que no toca el rayo antes de recortar.
      let left = false, right = false;
      for (const p of solid.ring) { const side = (p[0] - desde[0]) * ny - (p[1] - desde[1]) * nx; if (side < 0.5) left = true; if (side > -0.5) right = true; }
      if (!left || !right) continue;
      for (const ring of intersection([solid.ring], [strip])) for (const p of ring) block((p[0] - desde[0]) * nx + (p[1] - desde[1]) * ny, solid.top, solid.id || 'edificio');
    }
    return { share: Math.max(0, Math.min(1, (top - (limit * distance + eye - ground)) / top)), blocker };
  }).reduce((a, b) => (b.share > a.share ? b : a));
}

export async function report(city: City) {
  const [views, rules] = await Promise.all([load<Vista[]>('vistas'), load<Rule[]>('reconocible')]);
  const at = (id: string) => city.places.find((p) => p.id === id)!.pos;
  const walk = reach(city);
  return {
    solapes: overlaps(city),
    alcanzable: walk.share,
    aislados: city.places.filter((p) => inside(p.pos, city.relief.perimetro) && !walk.near(p.pos, 70)).map((p) => p.id),
    ritmo: rhythm(city),
    vistas: views.map((v) => ({ ...v, ...visible(city, v) })),
    reglas: rules.map((r) => {
      const a = at(r.a), b = at(r.b), axis = r.eje === 'x' ? 0 : 1;
      const gap = (a[axis] - b[axis]) * r.signo;
      return { regla: r.regla, cumple: gap > 0 && (!r.maximo || gap <= r.maximo) };
    }),
    cortes: cortes(city),
    vacios: city.districts.filter((_, i) => !city.buildings.some((b) => b.district === i)).map((d) => d.id),
  };
}

if (process.argv[1]?.endsWith('revisar.ts')) {
  const city = await buildCity();
  const r = await report(city);
  console.log(`Alcanzable a pie: ${(r.alcanzable * 100).toFixed(1)} %`);
  console.log(`Hito más cercano desde una avenida: mediana ${Math.round(r.ritmo.median)} m, p95 ${Math.round(r.ritmo.p95)} m, máximo ${Math.round(r.ritmo.max)} m`);
  console.log('Solapes:', r.solapes.length ? '\n  ' + r.solapes.join('\n  ') : 'ninguno');
  console.log('Aislados:', r.aislados.join(', ') || 'ninguno', '· barrios sin edificios:', r.vacios.join(', ') || 'ninguno');
  console.log('Borde: tramo llano más largo sin nada afuera,', Math.round(r.cortes[0]?.largo ?? 0), 'm', r.cortes[0]?.de.map(Math.round) ?? '');
  console.log('Vistas:'); for (const v of r.vistas) console.log(`  ${v.share >= 0.3 ? 'sí' : 'NO'} ${v.share.toFixed(2)} ${v.nombre} · límite: ${v.blocker}`);
  console.log('Reglas incumplidas:', r.reglas.filter((x) => !x.cumple).map((x) => x.regla).join('; ') || 'ninguna');
}
