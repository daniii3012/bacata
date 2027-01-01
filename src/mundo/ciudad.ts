// Levanta la ciudad a partir del plano: relieve, suelo, edificios, árboles y agua.
import * as THREE from 'three';
import { ACCESOS, alCampus, alMundo, ANILLO, CALZADA, libre as despejado, PASEOS } from './campus.ts';
import { landmarks } from './lugares.ts';
import { metro } from './metro.ts';
import { Casco, Drape, Solid, tone } from './malla.ts';
import { esDeTeja, pedazos, vecino } from './colonial.ts';
import { esPlaza } from './mercado.ts';
import { ANTETECHO, esRepublicano } from './republicano.ts';
import { CEBRA, libres, LINEA, trozo } from './cruces.ts';
import { crucesDe, desniveles } from './desniveles.ts';
import { area, centroid, inside, Path, pisaVia, seeded, type Building, type Plan, type Point, type Ring } from './plano.ts';
import { Trees, type Species, type Spot } from '../arte/arboles.ts';
import { espejos, senderos } from './verdes.ts';
import { cargarFlora, type Esqueletos } from '../arte/flora.ts';
import { dirtMaterial, facadeMaterial, groundMaterial, landMaterial, waterMaterial } from '../arte/materia.ts';
import { GROUND } from './tema.ts';
import { lejania } from './lejania.ts';
import { linderos, potrero } from './sabana.ts';
import { traits } from './rasgos.ts';
import { contornoPatio, vecindario } from './barrio.ts';
import { laderas } from './laderas.ts';
import { aMundo as enLadera, ANCHO, libreEnSede } from './macarena.ts';
import { huecoDe as huecoDeLaCatedral, ID as CATEDRAL } from './catedral.ts';
import { hitoDe, huecosDe, huecosDeHitos, libreDeHitos, pradosDeHitos, siembraDeHitos } from './hitos.ts';
import { jardinDeLaCima, libreEnCima, vistaALaCima } from './monserrate.ts';
import { enLote, huecoDe, ID as QUINTA, quinta, siembra as jardinDeLaQuinta } from './quinta-bolivar.ts';
import { rellenos, zanjas } from './zanjas.ts';
import type { Farol } from '../arte/detalle.ts';

const TILE = 640;
/** `base` es desde qué altura estorba: por debajo se pasa. */
export type Collider = { ring: Ring; top: number; base?: number };
/** Volúmenes lejanos: `casco` apaga los que ya se levantaron con detalle. */
export type City = { group: THREE.Group; casco: Casco; colliders: Collider[]; water: THREE.Mesh[]; trees: Trees; facades: THREE.Material; faroles: Farol[] };

export async function buildCity(plan: Plan, progress: (share: number, text: string) => void, options: { treeShare: number }): Promise<City> {
  const group = new THREE.Group(), flora = cargarFlora();
  const breathe = () => new Promise((resolve) => setTimeout(resolve));
  progress(0.1, 'Levantando los cerros'); await breathe();
  const horizonte = lejania(plan, (x, y, z, slope) => landColor(plan, x, y, z, slope)); group.add(relief(plan), horizonte.mesh);
  progress(0.3, 'Trazando calles y andenes'); await breathe();
  const { meshes, water } = ground(plan);
  group.add(...meshes);
  progress(0.55, 'Construyendo barrio por barrio'); await breathe();
  const colliders: Collider[] = [];
  const facades = facadeMaterial();
  const casco = new Casco(); group.add(...buildings(plan, facades, colliders, casco));
  progress(0.8, 'Poniendo los lugares en su sitio'); await breathe();
  const hundidas = zanjas(plan, facades, colliders), tierra = rellenos(plan); if (tierra) group.add(tierra); colliders.push(...laderas(plan).choques());
  group.add(landmarks(plan, facades, colliders), metro(plan, facades, colliders), hundidas.group);
  progress(0.92, 'Sembrando urapanes y eucaliptos'); await breathe();
  const trees = plant(plan, options.treeShare, [...hundidas.matas, ...horizonte.arboles], await flora);
  group.add(trees.group);
  progress(1, 'Listo');
  return { group, casco, colliders, water, trees, facades, faroles: hundidas.faroles };
}

/** Color del campo según altura, pendiente y zona. */
function landColor(plan: Plan, x: number, y: number, z: number, slope: number): [number, number, number] {
  const patch = Math.sin(x * 0.011 + Math.sin(y * 0.013) * 2) * Math.cos(y * 0.009);
  // El páramo entra de a pocos, con entrantes de monte: no hay una raya donde empiece.
  const raya = (v: number) => { const k = Math.min(1, Math.max(0, v)); return k * k * (3 - 2 * k); }, frio = raya((-2080 - y + patch * 150 + Math.sin(x * 0.006) * 90) / 520) * raya((z - 105) / 90), paramo = frio > 0.5;
  let base = tone(GROUND.pasture, 1 + patch * 0.07); const alto = tone(GROUND.paramo, 1 + patch * 0.09); base = [0, 1, 2].map((i) => base[i] + (alto[i] - base[i]) * frio) as typeof base;
  const wood = (1 - frio) * Math.min(1, Math.max(0, (slope - 0.1) / 0.16) + Math.max(0, (z - 120) / 228) * 0.8);
  const leaf = tone(patch > 0.25 ? GROUND.pine : GROUND.forest, 0.92 + patch * 0.1);
  base = [0, 1, 2].map((i) => base[i] + (leaf[i] - base[i]) * wood) as typeof base;
  // En lo plano, cada potrero tiene su verde: pasto recién cortado, kikuyo alto, tierra arada o rastrojo.
  if (!paramo && wood < 0.5) { const { tinte } = potrero(x, y), mezcla = 1 - wood * 2, capa = tinte < 0.3 ? tone(GROUND.pasture, 0.86) : tinte < 0.55 ? tone(GROUND.forest, 1.12) : tinte < 0.72 ? tone('#b5b063') : tinte < 0.8 ? tone('#8a6f4b') : base; base = [0, 1, 2].map((i) => base[i] + (capa[i] - base[i]) * 0.55 * mezcla) as typeof base; }
  const stone = Math.min(1, Math.max(0, (slope - 1.35) / 0.7) * 0.7);
  const rock = tone(GROUND.rock);
  return [0, 1, 2].map((i) => base[i] + (rock[i] - base[i]) * stone) as typeof base;
}

function relief(plan: Plan) {
  const t = plan.terrain, group = new THREE.Group();
  const material = landMaterial();
  const urban = new Uint8Array(t.columns * t.rows);
  for (let r = 0; r < t.rows; r++) for (let c = 0; c < t.columns; c++) if (plan.perimeters.some((p) => inside([t.x0 + c * t.step, t.y0 + r * t.step], p))) urban[r * t.columns + c] = 1;
  const size = 80;
  for (let r0 = 0; r0 < t.rows - 1; r0 += size) for (let c0 = 0; c0 < t.columns - 1; c0 += size) {
    const rows = Math.min(size, t.rows - 1 - r0), columns = Math.min(size, t.columns - 1 - c0);
    const position = new Float32Array((rows + 1) * (columns + 1) * 3), normal = new Float32Array(position.length), color = new Float32Array(position.length), index: number[] = [];
    let k = 0;
    for (let r = r0; r <= r0 + rows; r++) for (let c = c0; c <= c0 + columns; c++) {
      const x = t.x0 + c * t.step, y = t.y0 + r * t.step, z = t.at(c, r);
      const gx = (t.at(Math.min(t.columns - 1, c + 1), r) - t.at(Math.max(0, c - 1), r)) / (2 * t.step), gy = (t.at(c, Math.min(t.rows - 1, r + 1)) - t.at(c, Math.max(0, r - 1))) / (2 * t.step), s = Math.hypot(gx, gy, 1);
      normal.set([-gx / s, 1 / s, gy / s], k * 3); position.set([x, z, -y], k * 3); color.set(landColor(plan, x, y, z, t.slope(x, y, t.step)), k * 3); k++;
    }
    for (let r = 0; r < rows; r++) for (let c = 0; c < columns; c++) {
      const g = (r0 + r) * t.columns + c0 + c;
      // Dentro de la ciudad el suelo lo pone la capa urbana.
      if (urban[g] && urban[g + 1] && urban[g + t.columns] && urban[g + t.columns + 1]) continue;
      const a = r * (columns + 1) + c, b = a + 1, d = a + columns + 1, e = d + 1;
      index.push(a, b, d, b, e, d);
    }
    if (!index.length) continue;
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(position, 3)); geometry.setAttribute('normal', new THREE.BufferAttribute(normal, 3)); geometry.setAttribute('color', new THREE.BufferAttribute(color, 3)); geometry.setIndex(index);
    const mesh = new THREE.Mesh(geometry, material); mesh.receiveShadow = true; mesh.name = 'relieve';
    group.add(mesh);
  }
  return group;
}

/** Contorno del búho apenas por fuera de su calzada: separa el prado de adentro del bosque de afuera. */
const HOLGURA: Ring = ANILLO.map(([u, v]) => { const d = Math.hypot(u, v) || 1; return [u - (u / d) * 1.5, v - (v / d) * 1.5]; });
/** Anillo vial del campus con sus andenes claros, que son los que dibujan el búho desde el cerro. */
function sueloCampus(vias: Drape, andenes: Drape) {
  const eje = [...ANILLO, ANILLO[0]].map(alMundo), h = CALZADA / 2; vias.ribbon(eje, -h - 0.3, h + 0.3, tone(GROUND.avenue), 0.02); for (const s of [-1, 1]) { andenes.ribbon(eje, s < 0 ? -h - 2.2 : h, s < 0 ? -h : h + 2.2, tone('#ded5c1'), 0.2); andenes.ribbon(eje, s < 0 ? -h - 0.2 : h, s < 0 ? -h : h + 0.2, tone('#f1ead9'), 0.21); }
  for (const a of ACCESOS) { const l = a.linea.map(alMundo), w = a.ancho / 2; vias.ribbon(l, -w - 0.3, w + 0.3, tone(GROUND.avenue), 0.025); for (const s of [-1, 1]) andenes.ribbon(l, s < 0 ? -w - 1.6 : w, s < 0 ? -w : w + 1.6, tone('#d3cab6'), 0.195); }
}

function ground(plan: Plan) {
  const t = plan.terrain;
  const layers = Array.from({ length: 6 }, () => new Drape(t)), tierra = new Drape(t);
  const [, streets, avenues, blocks, parks, marks] = layers, zanjones = desniveles(plan);
  /** Lo que queda a nivel de un pedazo de vía: la parte hundida la dibuja su zanja. */
  const aNivel = (id: string, tramos: [number, number][]) => { for (const r of zanjones.flatMap((z) => z.tramos)) if (r.via.id === id) tramos = tramos.flatMap(([a, b]): [number, number][] => (b <= r.de || a >= r.a ? [[a, b]] : [[a, r.de], [r.a, b]].filter(([p, q]) => q - p > 0.5) as [number, number][])); return tramos; };
  // Las cuadras de autor traen su propio suelo: aquí queda el hueco.
  for (const p of plan.perimeters) streets.polygon([p, ...[...plan.cuadras.map((q) => q.contorno), ...zanjones.map((z) => z.hueco(0.2)), ...huecoDe(plan), ...huecoDeLaCatedral(plan), ...huecosDeHitos(plan)].filter((r) => inside(r[0], p))], tone(GROUND.asphalt));
  const blockTones = plan.districts.map((d) => tone(d.tipologia === 'bodega' ? '#b3b0a6' : d.tipologia.startsWith('conjunto') || ['inglesa', 'campus', 'ladrillo', 'ladrillo-ladera'].includes(d.tipologia) ? '#a9b184' : GROUND.block));
  // En la loma, el corazón de la manzana es kikuyo, monte seco o tierra pisada.
  const LOMA = ['#93a05c', '#8a9655', '#a3a565', '#a58a63'].map((c) => tone(c));
  for (const [i, b] of plan.blocks.entries()) {
    if (b.autor) continue;
    blocks.polygon(b.rings, plan.districts[b.district].tipologia === 'ladera' ? LOMA[(i * 7) % 4] : blockTones[b.district], 0.14);
    // Donde la manzana es jardín, el andén va aparte por todo el borde.
    if (blockTones[b.district] !== tone(GROUND.block) || plan.districts[b.district].tipologia === 'ladera') { const r = b.rings[0], ring = area(r) > 0 ? r : [...r].reverse(); blocks.ribbon([...ring, ring[0]], -2.3, 0, tone(GROUND.block), 0.16); }
  }
  const red = crucesDe(plan);
  for (const a of plan.avenues) {
    const half = a.ancho / 2;
    if (a.tipo === 'sendero') { tierra.huella(a.line, a.ancho, 0.06); continue; }
    if (a.tipo === 'peatonal') { /* El adoquín llega hasta los andenes, que se dibujan encima. */ avenues.ribbon(a.line, -half - 4, half + 4, tone('#c2a184'), 0.03); marks.ribbon(a.line, -1.1, 1.1, tone(a.id === 'eje-ambiental' ? GROUND.water : '#a9583f'), 0.04, a.id === 'eje-ambiental' ? undefined : [5, 5]); continue; }
    if (a.tipo !== 'rural') { const entero = new Path(a.line); for (const [de, hasta] of aNivel(a.id, [[0, entero.length]])) avenues.ribbon(trozo(entero, de, hasta), -half, half, tone(GROUND.avenue), 0.02); } else avenues.ribbon(a.line, -half, half, tone(GROUND.avenue), 0.02);
    if (a.tipo === 'rural') { marks.ribbon(a.line, -0.16, 0.16, tone(GROUND.yellow), 0.04, [6, 8]); for (const s of [-half + 0.7, half - 0.7]) marks.ribbon(a.line, s - 0.1, s + 0.1, tone(GROUND.line), 0.04); continue; }
    const path = new Path(a.line), pasos = red.pasos.get(a.id) ?? [], inicio = a.tipo === 'troncal' ? 7.6 : a.ancho >= 20 ? 1.2 : 0;
    // El separador y las líneas se cortan en los cruces.
    for (const [desde, hasta] of libres(path, pasos)) {
      // Dos carriles de TransMilenio por sentido, junto al separador.
      if (a.tipo === 'troncal') for (const [de, fin] of aNivel(a.id, [[desde, hasta]])) marks.ribbon(trozo(path, de, fin), -7.6, 7.6, tone(GROUND.troncal), 0.03);
      for (const [de, fin] of aNivel(a.id, [[Math.min(hasta, desde ? desde + CEBRA + 2 : 0), Math.max(desde, hasta < path.length ? hasta - CEBRA - 2 : hasta)]])) {
      const corta = trozo(path, de, fin);
      if (a.tipo === 'troncal') {
        marks.ribbon(corta, -1.3, 1.3, tone(GROUND.curb), 0.05);
      } else if (a.ancho >= 20) { marks.ribbon(corta, -1.2, 1.2, tone(GROUND.curb), 0.05); marks.ribbon(corta, -0.94, 0.94, tone(GROUND.median), 0.065); }
      else marks.ribbon(corta, -0.14, 0.14, tone(GROUND.yellow), 0.05);
      for (let lane = inicio + 3.3; lane < half - 2.4; lane += 3.3) for (const s of [-lane, lane]) marks.ribbon(corta, s - 0.09, s + 0.09, tone(GROUND.line), 0.05, [3.5, 6]);
      }
    }
    // Cebra y línea de pare a cada lado del cruce.
    for (const q of pasos) for (const w of [1, -1]) {
      const cebra = w > 0 ? q.de - CEBRA : q.a + CEBRA, pare = w > 0 ? q.de - LINEA : q.a + LINEA; if (pare < 4 || pare > path.length - 4) continue;
      const cruza = (d: number, lado: number): Point => { const p = path.sample(d); return [p.x + p.dy * lado, p.y - p.dx * lado]; };
      marks.ribbon([cruza(cebra, -half + 0.5), cruza(cebra, half - 0.5)], -1.6, 1.6, tone(GROUND.line), 0.055, [0.5, 0.6]);
      marks.ribbon([cruza(pare, w * (inicio && a.tipo !== 'troncal' ? 1.3 : 0.25)), cruza(pare, w * (half - 0.4))], -0.2, 0.2, tone(GROUND.line), 0.055);
    }
  }
  const greenTone: Record<string, string> = { parque: GROUND.park, plaza: GROUND.plaza, humedal: GROUND.wetland, pista: GROUND.field, asfalto: GROUND.runway, cultivo: '#b9a47c', ladera: GROUND.forest, jardin: GROUND.park, ciclorruta: '#8a5a4a', campus: '#58713c' };
  for (const g of plan.greens) {
    if (g.tipo === 'lago') continue;
    for (const parte of g.partes ?? [[g.ring, ...huecosDe(plan, g.id)]]) (g.tipo === 'asfalto' ? marks : parks).polygon(parte, tone(g.tipo === 'campus' && inside(alCampus(parte[0][0]), HOLGURA) ? '#82974f' : greenTone[g.tipo]), g.tipo === 'asfalto' ? 0.05 : 0.18);
    if (g.tipo === 'campus') { sueloCampus(avenues, blocks); continue; }
    if (g.id.startsWith('pista')) {
      const [a, b, c, d] = g.ring, start: Point = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], end: Point = [(c[0] + d[0]) / 2, (c[1] + d[1]) / 2];
      const line = Array.from({ length: 60 }, (_, i): Point => [start[0] + ((end[0] - start[0]) * i) / 59, start[1] + ((end[1] - start[1]) * i) / 59]);
      marks.ribbon(line, -0.6, 0.6, tone(GROUND.line), 0.08, [30, 22]);
    }
  }
  // Cada lugar trae su propio piso: atrio de piedra en las plazas y andén alrededor de los edificios.
  for (const p of plan.places) if (p.planta && p.id !== QUINTA && p.id !== CATEDRAL && !(hitoDe(p.id) && !hitoDe(p.id)!.anden) && !plan.cuadras.some((q) => inside(p.pos, q.contorno))) {
    const a = (p.giro * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a), plaza = p.categoria === 'plaza', extra = p.despeje ?? 3;
    const at = ([x, y]: Point): Point => [p.pos[0] + x * c + y * s, p.pos[1] - x * s + y * c];
    const w = p.planta[0] / 2 + extra, h = p.planta[1] / 2 + extra;
    // En los barrios de teja el andén lo ponen las manzanas y lo demás es calle de piedra.
    if (!plaza && esDeTeja(plan.districts[vecino(p.pos, plan.blocks).district].tipologia)) continue;
    if (!plaza && plan.greens.some((g) => g.tipo !== 'plaza' && inside(p.pos, g.ring))) continue;
    // La cancha de los estadios es de pasto: el andén deja el hueco.
    const cancha = p.id === 'el-campin' ? [Array.from({ length: 40 }, (_, i): Point => at([Math.cos((i / 40) * Math.PI * 2) * p.planta![0] * 0.37, Math.sin((i / 40) * Math.PI * 2) * p.planta![1] * 0.37]))] : /* Las plazas de mercado traen su propio piso. */ esPlaza(p) ? [([[-1, -1], [-1, 1], [1, 1], [1, -1]] as Point[]).map(([i, j]) => at([i * (p.planta![0] / 2 - 1.2), j * (p.planta![1] / 2 - 1.2)]))] : hitoDe(p.id)?.anden === 'calado' ? huecosDe(plan, p.id) : [];
    parks.polygon([([[-w, -h], [w, -h], [w, h], [-w, h]] as Point[]).map(at), ...cancha], tone(plaza ? GROUND.plaza : GROUND.block), plaza ? 0.2 : 0.16);
    if (plaza && !hitoDe(p.id)) for (let v = -Math.floor(h / 10) * 10; v <= h; v += 10) marks.ribbon([at([-w, v]), at([w, v])], -0.35, 0.35, tone('#a98f6d'), 0.205);
  }
  for (const r of pradosDeHitos(plan)) parks.polygon([r], tone(GROUND.park), 0.18);
  // La orla: caminos de tierra con lomo de pasto, y lotes de huerta, barro, potrero o cancha.
  const LOTE: Record<string, string> = { huerta: '#6d5539', pasto: '#8f9a4c', barro: '#a58a63', cancha: '#a9875a' };
  for (const l of plan.orla.lotes) {
    parks.polygon([l.ring], tone(LOTE[l.tipo], 0.92 + ((l.ring[0][0] * 7 + l.ring[0][1] * 3) % 10) * 0.016), 0.05); const [a, b, c, d] = l.ring, mix = (p: Point, q: Point, k: number): Point => [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k];
    if (l.tipo === 'huerta') { const n = Math.floor(Math.hypot(d[0] - a[0], d[1] - a[1]) / 1.7); for (let i = 1; i < n; i++) marks.ribbon([mix(a, d, i / n), mix(b, c, i / n)], -0.34, 0.34, tone(i % 7 < 4 ? '#6f8f3d' : '#8ea548'), 0.12); }
    if (l.tipo === 'cancha') { const m = (u: number, v: number) => mix(mix(a, b, u), mix(d, c, u), v); marks.ribbon([m(0.06, 0.08), m(0.94, 0.08), m(0.94, 0.92), m(0.06, 0.92), m(0.06, 0.08)], -0.07, 0.07, tone('#e9dfc8'), 0.08); marks.ribbon([m(0.5, 0.08), m(0.5, 0.92)], -0.07, 0.07, tone('#e9dfc8'), 0.08); }
  }
  for (const c of plan.orla.caminos) tierra.huella(c.line, c.ancho, 0.07);
  for (const v of senderos(plan)) marks.ribbon(v.linea, -v.medio, v.medio, tone(GROUND.path), 0.2);

  const meshes = layers.slice(1).map((layer, i) => { const mesh = new THREE.Mesh(layer.geometry(), groundMaterial(i + 1)); mesh.receiveShadow = true; mesh.renderOrder = i; mesh.name = ['calles', 'avenidas', 'manzanas', 'verdes', 'marcas'][i]; return mesh; });
  const caminos = new THREE.Mesh(tierra.geometry(), dirtMaterial()); caminos.receiveShadow = true; caminos.renderOrder = 6; caminos.name = 'caminos'; meshes.push(caminos);

  const water: THREE.Mesh[] = [];
  const wet = new Drape(t);
  for (const r of plan.rivers) wet.ribbon(r.line, -r.ancho / 2, r.ancho / 2, tone(r.id === 'rio-bogota' ? '#6e8a72' : GROUND.water), 0);
  const pools = new Drape(t);
  for (const g of plan.greens) if (g.tipo === 'humedal') for (const l of espejos(g.ring)) pools.polygon([l], tone(GROUND.water), 0.24);
  // El río va por debajo de las avenidas: donde se cruzan se lee un puente.
  const river = new THREE.Mesh(wet.geometry(), waterMaterial(1.5)), pond = new THREE.Mesh(pools.geometry(), waterMaterial(5)); pond.renderOrder = 6; river.name = 'rio'; pond.name = 'laguna'; water.push(river, pond);
  const espejo = waterMaterial(6.7); espejo.vertexColors = false; espejo.color.set(GROUND.water);
  for (const g of plan.greens) if (g.tipo === 'lago') {
    const level = Math.min(...g.ring.map((p) => t.height(...p))) + 0.35;
    const shape = new THREE.Shape(g.ring.map(([x, y]) => new THREE.Vector2(x, y)));
    const lake = new THREE.Mesh(new THREE.ShapeGeometry(shape), espejo);
    // El agua es un plano: se sube hasta cubrir el relieve bajo ella.
    let top = level; for (const p of g.ring) for (const k of [0, 0.35, 0.7]) { const c = centroid(g.ring); top = Math.max(top, t.height(c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k) + 0.2); }
    lake.rotation.x = -Math.PI / 2; lake.position.y = Math.min(top, level + 3); lake.renderOrder = 7; water.push(lake);
  }
  return { meshes: [...meshes, ...water], water };
}

/** `muro` cambia el color que le tocaría por suerte y `liso` dice si va pañetado o en ladrillo. */
export function raise(solid: Solid, b: Building, type: string, muro?: [number, number, number], liso?: boolean) {
  const { next, wall: suerte, roof, kind, seed, plaster: suyo } = traits(b, type), plaster = liso ?? suyo, foot = (b.pie ?? b.base) - 0.6, top = b.base + b.height, center = centroid(b.ring), wall = muro ?? suerte;
  const shrink = (k: number): Ring => b.ring.map((p) => [center[0] + (p[0] - center[0]) * k, center[1] + (p[1] - center[1]) * k]);
  if (b.roof === 'teja' || b.roof === 'aguda') { solid.walls(b.ring, foot, top, wall, kind, seed, b.base, b.height, plaster, b.culatas); const reach = Math.min(...b.ring.map((p) => Math.hypot(p[0] - center[0], p[1] - center[1]))); solid.hip(shrink(1 + 0.62 / reach), top - 0.12, b.roof === 'teja' ? 0.42 : 0.85, roof, b.roof === 'aguda' ? b.culata ?? 0.8 : 0.2); return; }
  if (b.roof === 'escalonada' && b.height > 14) {
    const cut = top - 3.1;
    solid.walls(b.ring, foot, cut, wall, kind, seed, b.base, b.height, plaster); solid.cap(b.ring, cut - 0.05, roof);
    const up = b.atico ?? shrink(0.74); solid.walls(up, cut, top + 0.6, wall, kind, seed, b.base, b.height, plaster); solid.cap(up, top, roof); return;
  }
  if (b.roof === 'diente' && b.ring.length <= 6) { solid.walls(b.ring, foot, top, wall, kind, seed, b.base, b.height, plaster); solid.hip(b.ring, top, 0.24, roof, 0.95); return; }
  solid.walls(b.ring, foot, top + 0.7, wall, kind, seed, b.base, b.height, plaster, b.culatas); solid.cap(b.ring, top, roof);
  const box = (at: Point, w: number, h: number, color: [number, number, number], z = top) => { const r: Ring = [[at[0] - w, at[1] - w], [at[0] + w, at[1] - w], [at[0] + w, at[1] + w], [at[0] - w, at[1] + w]]; solid.walls(r, z, z + h, color, 0, seed, z, h, plaster); solid.cap(r, z + h, tone('#8d877c')); };
  if (b.roof === 'terraza') { if (next() < 0.6) box(shrinkPoint(b.ring[0], center, 0.55), 1.3, 2.3, wall); if (next() < 0.45) box(shrinkPoint(b.ring[2 % b.ring.length], center, 0.5), 0.6, 1.7, tone('#33475c')); }
  else if (b.height > 24) box(center, 3, 3.4, tone('#8b8780'));
}
const shrinkPoint = (p: Point, c: Point, k: number): Point => [c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k];


function buildings(plan: Plan, material: THREE.Material, colliders: Collider[], casco: Casco) {
  // Antes de levantar nada, las casas de barrio se asientan a nivel de su calle.
  const tiles = new Map<string, Solid>(); vecindario(plan);
  // En una cuesta la calle de arriba puede ir por el techo de la casa de abajo: el muro frena hasta ahí también.
  const tope = (b: Building, ring = b.ring) => Math.max(b.base + b.height, 1.9 + Math.max(...ring.map((p, i) => { const q = ring[(i + 1) % ring.length]; return Math.max(plan.terrain.height(...p), plan.terrain.height((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)); })));
  for (const [i, b] of plan.buildings.entries()) {
    if (b.autor) { /* Los del campus traen sus propios choques: tienen galería y patio. */ if (b.autor[0] >= 0 && !plan.cuadras[b.autor[0]].lotes[b.autor[1]].entrar) colliders.push({ ring: b.ring, top: tope(b) }); continue; }
    // Los barrios de teja los levanta `piezas/manzanas.ts`, manzana por manzana.
    if (esDeTeja(plan.districts[b.district].tipologia)) { for (const ring of pedazos(b.ring)) colliders.push({ ring, top: tope(b, ring) }); continue; }
    // El Centro republicano también: su primer piso es más alto y remata en antetecho.
    if (esRepublicano(plan.districts[b.district].tipologia)) { colliders.push({ ring: b.ring, top: b.base + b.height + 0.7 + ANTETECHO }); continue; }
    const key = `${Math.floor(b.ring[0][0] / TILE)},${Math.floor(b.ring[0][1] / TILE)}`;
    let solid = tiles.get(key);
    if (!solid) tiles.set(key, (solid = new Solid()));
    const desde = solid.indices; raise(solid, b, plan.districts[b.district].tipologia); casco.anotar(i, solid, desde);
    colliders.push({ ring: b.ring, top: tope(b) }); const patio = contornoPatio(b); if (patio) colliders.push({ ring: patio, top: Math.max(...patio.map((p) => plan.terrain.height(...p))) + 1.9 });
  }
  return [...tiles.values()].map((solid) => { const g = solid.geometry(), mesh = new THREE.Mesh(g, material); casco.enlazar(solid, g); mesh.castShadow = mesh.receiveShadow = true; mesh.name = 'edificios'; return mesh; });
}

/** Árboles por lugar: urapanes en parques, eucaliptos y pinos en ladera, frailejones en el páramo. */
type Mezcla = Partial<Record<Species, number>>;
/** Qué crece en cada parte: [árboles de copa, árboles altos]. */
const MEZCLAS: Record<string, [Mezcla, Mezcla]> = {
  parque: [{ urapan: 24, nogal: 14, caucho: 13, acacia: 13, sietecueros: 12, chicala: 9, pimiento: 6, cerezo: 6, palma: 3 }, { eucalipto: 34, pino: 38, cipres: 28 }],
  ladera: [{ acacia: 36, sietecueros: 20, urapan: 20, cerezo: 14, nogal: 10 }, { eucalipto: 40, pino: 42, cipres: 18 }],
  campus: [{ urapan: 34, nogal: 16, acacia: 14, caucho: 12, sietecueros: 8, cerezo: 8, chicala: 6, palma: 2 }, { eucalipto: 40, pino: 32, cipres: 28 }],
  jardin: [{ urapan: 34, caucho: 22, chicala: 15, nogal: 13, sietecueros: 10, pimiento: 6 }, { eucalipto: 64, pino: 24, cipres: 12 }],
  anden: [{ sietecueros: 20, urapan: 19, caucho: 15, chicala: 15, cerezo: 13, pimiento: 11, nogal: 7 }, { eucalipto: 60, pino: 25, cipres: 15 }],
  separador: [{ urapan: 34, chicala: 24, caucho: 14, yuca: 12, sietecueros: 10, palma: 6 }, { eucalipto: 1 }],
  monte: [{ acacia: 38, urapan: 24, sietecueros: 16, nogal: 14, cerezo: 8 }, { eucalipto: 42, pino: 36, cipres: 22 }],
  sabana: [{ acacia: 44, sauce: 30, urapan: 16, cerezo: 10 }, { eucalipto: 56, pino: 22, cipres: 22 }],
  orilla: [{ sauce: 78, acacia: 22 }, { eucalipto: 1 }],
  lote: [{ cerezo: 28, pimiento: 26, nogal: 18, acacia: 16, yuca: 12 }, { eucalipto: 1 }],
};
function plant(plan: Plan, share: number, matas: Spot[], huesos: Esqueletos) {
  const next = seeded(20301), t = plan.terrain;
  const round: number[][] = [], tall: number[][] = [], frail: number[][] = [], palmas: number[][] = [];
  // Todo lo sembrado desde el último corte queda con la mezcla de ese lugar.
  const cortes: { mezcla: string; copa: number; alto: number }[] = [], corte = (mezcla: string) => { cortes.push({ mezcla, copa: round.length, alto: tall.length }); };
  const lakes = [...plan.greens.filter((g) => g.tipo === 'lago').map((g) => g.ring), ...plan.greens.filter((g) => g.tipo === 'humedal').flatMap((g) => espejos(g.ring))];
  const near = (ring: Ring, x: number, y: number, r: number) => ring.some((p, i) => { const q = ring[(i + 1) % ring.length], dx = q[0] - p[0], dy = q[1] - p[1], k = Math.max(0, Math.min(1, ((x - p[0]) * dx + (y - p[1]) * dy) / (dx * dx + dy * dy || 1))); return Math.hypot(x - p[0] - dx * k, y - p[1] - dy * k) < r; });
  const solids = plan.places.filter((p) => p.planta);
  const clear = (x: number, y: number) => !lakes.some((l) => inside([x, y], l) || near(l, x, y, 4)) && !solids.some((p) => Math.hypot(p.pos[0] - x, p.pos[1] - y) < Math.hypot(...p.planta!) / 2 + 2);
  for (const g of plan.greens) {
    if (!['parque', 'humedal'].includes(g.tipo)) continue;
    const xs = g.ring.map((p) => p[0]), ys = g.ring.map((p) => p[1]), c = centroid(g.ring);
    const count = ((Math.max(...xs) - Math.min(...xs)) * (Math.max(...ys) - Math.min(...ys)) / 190) * share;
    for (let i = 0; i < count; i++) {
      const x = Math.min(...xs) + next() * (Math.max(...xs) - Math.min(...xs)), y = Math.min(...ys) + next() * (Math.max(...ys) - Math.min(...ys));
      if (!inside([x, y], g.ring) || !clear(x, y) || plan.avenues.some((a) => pisaVia(a, x, y))) continue;
      if (g.tipo === 'humedal' && !near(g.ring, x, y, 26)) continue;
      if (g.ring.some((p) => { const l = new Path([p, c]); return l.nearest(x, y).distance < 3.4; })) continue;
      (next() < 0.8 ? round : tall).push([x, y, 0.75 + next() * 0.75]);
    }
  }
  corte('parque');
  // Juncos en la orilla del agua, en matorrales con claros para asomarse.
  const orillas = seeded(2719); for (const g of plan.greens) if (g.tipo === 'humedal') for (const l of espejos(g.ring)) { const path = new Path([...l, l[0]]), giro = area(l) > 0 ? 1 : -1; for (let d = 0; d < path.length; d += 0.55 + orillas() * 0.8) { if (Math.sin(d * 0.09 + l[0][0]) < -0.45) continue; const p = path.sample(d), o = (orillas() - 0.35) * 3.4 * giro; matas.push({ x: p.x + p.dy * o, y: p.y - p.dx * o, size: 0.75 + orillas() * 0.6, kind: 'junco' }); } }
  // Las laderas de las vías panorámicas: pinos y eucaliptos del lado del cerro; del lado de la ciudad, matas y poco árbol para no tapar la vista.
  const lomas = seeded(9127);
  for (const g of plan.greens) {
    if (g.tipo !== 'ladera') continue; const cerro = g.id.includes('cerro'), xs = g.ring.map((p) => p[0]), ys = g.ring.map((p) => p[1]), x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.max(...xs) - x0, h = Math.max(...ys) - y0;
    for (let i = 0; i < (w * h / (cerro ? 26 : 15)) * share; i++) {
      const x = x0 + lomas() * w, y = y0 + lomas() * h, dado = lomas(), talla = lomas(); if (!inside([x, y], g.ring) || near(g.ring, x, y, 1.2) || !clear(x, y)) continue;
      if (dado < (cerro ? 0.45 : 0.86)) matas.push({ x, y, size: 0.6 + talla * 0.9, kind: 'mata' }); else if (!near(g.ring, x, y, cerro ? 4 : 9)) (cerro && dado < 0.92 ? tall : round).push([x, y, 0.8 + talla * 0.9]);
    }
  }
  corte('ladera');
  // En el campus los edificios están sueltos entre prado y árboles viejos. Lleva su propia semilla para no mover los demás.
  const grove = seeded(4711);
  for (const b of plan.blocks) {
    if (plan.districts[b.district].tipologia !== 'campus') continue;
    const ring = b.rings[0], xs = ring.map((p) => p[0]), ys = ring.map((p) => p[1]), x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.max(...xs) - x0, h = Math.max(...ys) - y0;
    const built = plan.buildings.filter((o) => o.ring.some((p) => p[0] > x0 - 5 && p[0] < x0 + w + 5 && p[1] > y0 - 5 && p[1] < y0 + h + 5)).map((o) => o.ring);
    for (let i = 0; i < (w * h / 150) * share; i++) {
      const x = x0 + grove() * w, y = y0 + grove() * h;
      if (!inside([x, y], ring) || near(ring, x, y, 3.5) || !clear(x, y) || built.some((o) => inside([x, y], o) || near(o, x, y, 3.5))) continue;
      (grove() < 0.75 ? round : tall).push([x, y, 0.85 + grove() * 0.75]);
    }
  }
  // Ciudad Universitaria: bosque alrededor del búho, prado claro adentro y árboles en hilera a lo largo de las alas y del anillo.
  for (const g of plan.greens) if (g.tipo === 'campus') {
    const monte = seeded(8123), xs = g.ring.map((p) => p[0]), ys = g.ring.map((p) => p[1]), x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.max(...xs) - x0, h = Math.max(...ys) - y0;
    for (let i = 0; i < (w * h / 62) * share; i++) { const p: Point = [x0 + monte() * w, y0 + monte() * h], q = alCampus(p), dado = monte(), talla = monte(), dentro = inside(q, ANILLO); if (!inside(p, g.ring) || near(g.ring, ...p, 4) || !despejado(q, dentro ? 3 : 2.2) || (dentro && (dado > 0.2 || Math.hypot(q[0], q[1] - 88) < 60))) continue; (talla < (dentro ? 0.8 : 0.62) ? round : tall).push([...p, 0.8 + monte() * (dentro ? 0.45 : 0.8)]); }
    const hilera = (l: Ring, lado: number, paso: number, talla: number) => { const path = new Path(l); for (let d = paso / 2; d < path.length; d += paso * (0.92 + monte() * 0.16)) { const s = path.sample(d), q: Point = [s.x + s.dy * lado, s.y - s.dx * lado]; if (despejado(q, 0.7)) round.push([...alMundo(q), talla * (0.85 + monte() * 0.3)]); } };
    for (const a of PASEOS) if (a.alameda) for (const k of [-1, 1]) hilera(a.linea, k * (a.ancho / 2 + 1.7), 8.5, 0.72); for (const k of [-1, 1]) hilera([...ANILLO, ANILLO[0]], k * (CALZADA / 2 + 4.2), 11, 0.85); for (const k of [-1, 1]) hilera(ACCESOS[0].linea, k * (ACCESOS[0].ancho / 2 + 3.4), 9, 0.9);
  }
  corte('campus');
  // El bosque que abraza la sede de la Macarena por detrás y por los costados, y los árboles viejos del prado de adelante.
  const bosque = seeded(1948); for (let i = 0; i < 620 * share; i++) { const x = -58 + bosque() * (ANCHO + 112), d = 12 + Math.sqrt(bosque()) * 118, dado = bosque(), talla = 0.7 + bosque() * 0.75, p = enLadera([x, d]); if (!libreEnSede(...p, dado < 0.24 ? 1.2 : 4) || (x > 0 && x < ANCHO && d < 40) || plan.avenues.some((a) => pisaVia(a, ...p))) continue; if (dado < 0.24) matas.push({ x: p[0], y: p[1], size: talla, kind: 'mata' }); else (dado < 0.62 ? round : tall).push([...p, talla]); }
  for (const [x, d, talla] of [[62, 6.4, 0.7], [76, 9, 1], [81, 17, 1.15], [90, 8, 0.9], [96, 20, 1.2], [-9, 9, 0.95], [-13, 19, 1.2], [20.5, 9.4, 0.7]]) round.push([...enLadera([x, d]), talla]);
  corte('ladera');
  // Franja verde de las avenidas: urapanes y eucaliptos en hilera, palmas camino al aeropuerto y matas entre árbol y árbol.
  const tren = plan.lines.find((l) => l.modo === 'tren'), viaTren = tren && new Path(tren.trazado!), vera = seeded(5501), franjas = new Map<string, Ring[]>(); for (const g of plan.greens) if (g.tipo === 'jardin') { const k = g.id.slice(7, g.id.lastIndexOf('-')); (franjas.get(k) ?? franjas.set(k, []).get(k)!).push(g.ring); }
  for (const a of plan.avenues) if (a.jardin) { const path = new Path(a.line); for (const w of [1, -1]) { const zonas = (franjas.get(`${a.id}-${w}`) ?? []).map((r) => ({ r, x: r[0][0], y: r[0][1] })), centro = w > 0 && a.jardin >= 6 ? (4.4 + a.jardin) / 2 : (1.5 + a.jardin) / 2;
    for (let d = 6; d < path.length; d += (8.5 + vera() * 4) / Math.max(0.4, share)) { const p = path.sample(d), dado = vera(), o = a.ancho / 2 + centro + (vera() - 0.5) * 1.2, x = p.x + p.dy * w * o, y = p.y - p.dx * w * o; if (!zonas.some((z) => Math.abs(z.x - x) < 1200 && Math.abs(z.y - y) < 1200 && inside([x, y], z.r)) || (viaTren && viaTren.nearest(x, y).distance < 3.4)) continue; if (dado < 0.24) matas.push({ x, y, size: 0.45 + vera() * 0.5, kind: 'mata' }); else if (dado < 0.9) (a.id === 'el-dorado' && dado < 0.5 ? palmas : dado < 0.78 ? round : tall).push([x, y, 0.62 + vera() * 0.5]); } } }
  corte('jardin');
  // Arbolado de avenidas: hilera en cada andén, con huecos, y otra más rala en el separador.
  const casillas = new Map<string, Ring[]>(), anden = (x: number, y: number) => (casillas.get(`${Math.floor(x / 60)},${Math.floor(y / 60)}`) ?? []).some((r) => inside([x, y], r));
  for (const b of plan.blocks) { const r = b.rings[0], xs = r.map((p) => p[0]), ys = r.map((p) => p[1]); for (let i = Math.floor(Math.min(...xs) / 60); i <= Math.floor(Math.max(...xs) / 60); i++) for (let j = Math.floor(Math.min(...ys) / 60); j <= Math.floor(Math.max(...ys) / 60); j++) { const k = `${i},${j}`; (casillas.get(k) ?? casillas.set(k, []).get(k)!).push(r); } }
  for (const a of plan.avenues) {
    if (['sendero', 'peatonal'].includes(a.tipo)) continue;
    const path = new Path(a.line), rural = a.tipo === 'rural', pasos = crucesDe(plan).pasos.get(a.id) ?? [], zanjones = desniveles(plan);
    for (let d = 9; d < path.length; d += (rural ? 26 : 17) / Math.max(0.35, share)) for (const s of [-1, 1]) {
      if (next() < (rural ? 0.5 : 0.36)) continue;
      const p = path.sample(d + next() * 4), off = rural ? a.ancho / 2 + 3 + next() * 4 : a.ancho / 2 + 1.25;
      const x = p.x + p.dy * s * off, y = p.y - p.dx * s * off;
      if (rural && plan.perimeters.some((r) => inside([x, y], r))) continue;
      if (a.jardin && !rural) continue;
      if (!rural && (!anden(x, y) || plan.avenues.some((o) => o !== a && Math.abs(o.line[0][0] - x) < 4000 && pisaVia(o, x, y)))) continue;
      (rural && next() < 0.7 ? tall : round).push([x, y, rural ? 0.8 + next() * 0.6 : 0.55 + next() * 0.4]);
    }
    corte('anden');
    if (['avenida', 'arteria'].includes(a.tipo) && a.ancho >= 20) for (let d = 20; d < path.length - 12; d += 19 / Math.max(0.35, share)) { if (next() < 0.42) continue; const u = d + next() * 6, p = path.sample(u); if (!pasos.some((q) => u > q.de - 9 && u < q.a + 9) && !zanjones.some((z) => z.ubica(p.x, p.y)) && !plan.avenues.some((o) => o !== a && pisaVia(o, p.x, p.y))) round.push([p.x, p.y, 0.48 + next() * 0.3]); }
    corte('separador');
  }
  const [x0, y0, x1, y1] = plan.limits;
  // Las casas sueltas de la orla, por celdas, para no sembrarles un árbol en la sala.
  const sueltas = new Map<string, Ring[]>(); for (const b of plan.buildings) { const [x, y] = b.ring[0]; if (plan.perimeters.some((r) => inside([x, y], r))) continue; const k = `${Math.floor(x / 40)},${Math.floor(y / 40)}`; (sueltas.get(k) ?? sueltas.set(k, []).get(k)!).push(b.ring); }
  const enCasa = (x: number, y: number) => { for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) if ((sueltas.get(`${Math.floor(x / 40) + i},${Math.floor(y / 40) + j}`) ?? []).some((r) => inside([x, y], r) || near(r, x, y, 2))) return true; return false; };
  const tries = 70000 * share;
  for (let i = 0; i < tries; i++) {
    const x = x0 + next() * (x1 - x0), y = y0 + next() * (y1 - y0), z = t.height(x, y);
    if (plan.perimeters.some((r) => inside([x, y], r)) || !clear(x, y)) continue;
    const slope = t.slope(x, y), paramo = z > 130 && next() < (-2150 - y) / 420;
    if (paramo) { if (slope < 0.7) frail.push([x, y, 0.7 + next() * 0.8]); continue; }
    const chance = Math.min(0.95, Math.max(0, slope - 0.12) * 2.2 + Math.max(0, z - 120) / 400) + 0.025;
    if (slope > 1.25 || next() > chance || plan.avenues.some((a) => pisaVia(a, x, y)) || plan.greens.some((g) => ['pista', 'cultivo'].includes(g.tipo) && inside([x, y], g.ring))) continue;
    (next() < 0.55 ? tall : round).push([x, y, 0.9 + next() * 0.9]);
  }
  // La falda: donde la ciudad topa con el cerro, el bosque arranca en la última casa y se aclara loma arriba.
  const falda = seeded(8807);
  for (const ring of plan.perimeters) { const giro = area(ring) > 0 ? 1 : -1; ring.forEach((a, i) => {
    const b = ring[(i + 1) % ring.length], largo = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / largo, uy = (b[1] - a[1]) / largo;
    for (let n = largo * 5.6 * share; n > 0; n--) {
      // De cada once, cinco suben por la ladera hasta el filo.
      const arriba = n % 11 < 5, d = falda() * largo, hondo = arriba ? 130 + falda() * 470 : 3 + Math.pow(falda(), 1.6) * 220, x = a[0] + ux * d + uy * hondo * giro, y = a[1] + uy * d - ux * hondo * giro, talla = falda(), dado = falda(), s = t.slope(x, y); if (s < 0.13 || s > 1.2 || dado > 0.35 + s * 2) continue;
      if (plan.perimeters.some((r) => inside([x, y], r)) || !clear(x, y) || plan.avenues.some((v) => pisaVia(v, x, y)) || plan.greens.some((g) => ['pista', 'cultivo', 'asfalto', 'plaza'].includes(g.tipo) && inside([x, y], g.ring)) || plan.orla.caminos.some((c) => Math.abs(c.line[0][0] - x) < 260 && Math.abs(c.line[0][1] - y) < 260 && near(c.line, x, y, c.ancho / 2 + 1.5)) || plan.orla.lotes.some((l) => Math.abs(l.ring[0][0] - x) < 70 && Math.abs(l.ring[0][1] - y) < 70 && inside([x, y], l.ring)) || enCasa(x, y)) continue;
      if (hondo < 14 && talla < 0.4) matas.push({ x, y, size: 0.7 + talla * 1.4, kind: 'mata' }); else (talla < 0.72 ? tall : round).push([x, y, 0.75 + falda() * 0.95]);
    } }); }
  // La cara de Monserrate que mira a la ciudad: monte tupido en los claros, con mata baja donde la ladera se para.
  const tupir = (semilla: number, x0: number, x1: number, y0: number, y1: number) => { const m = seeded(semilla), k = 9, celdas = new Set([...round, ...tall].map(([x, y]) => `${Math.floor(x / k)},${Math.floor(y / k)}`)); for (let x = x0; x < x1; x += 8.6) for (let y = y0; y < y1; y += 8.6) { const a = x + (m() - 0.5) * 7, b = y + (m() - 0.5) * 7, dado = m(), talla = m(), s = t.slope(a, b); if (dado > 0.82 * Math.min(1, share * 1.2) || s < 0.3 || celdas.has(`${Math.floor(a / k)},${Math.floor(b / k)}`) || plan.perimeters.some((r) => inside([a, b], r) || near(r, a, b, 5)) || !clear(a, b) || plan.avenues.some((v) => pisaVia(v, a, b)) || enCasa(a, b)) continue; if (s > 1.7) matas.push({ x: a, y: b, size: 0.9 + talla, kind: 'mata' }); else (dado < 0.34 ? tall : round).push([a, b, (s > 1.15 ? 0.5 : 0.7) + talla * 0.55]); } return m; };
  /* Lo mismo en el escarpe que se ve detrás de la iglesia de Usaquén. */ tupir(4417, 1580, 1760, 2880, 3200);
  { const m = tupir(3152, 690, 1240, 215, 660);
    // Cerca de la cima, matorral de páramo bajo: tupido, con manchas de flor.
    for (let x = 1020; x < 1290; x += 3.7) for (let y = 335; y < 610; y += 3.7) { const a = x + (m() - 0.5) * 3.4, b = y + (m() - 0.5) * 3.4, dado = m(), talla = m(), mancha = Math.sin(a * 0.071) + Math.sin(b * 0.083 + a * 0.021); if (dado > (0.36 + mancha * 0.2) * Math.min(1, share * 1.2) || t.slope(a, b) > 1.9 || !clear(a, b) || plan.avenues.some((v) => pisaVia(v, a, b))) continue; matas.push({ x: a, y: b, size: 0.85 + talla * talla * 1.5, kind: talla > 0.93 && dado < 0.2 ? 'chicala' : talla > 0.87 && dado < 0.2 ? 'sietecueros' : dado < 0.05 ? 'flores' : 'mata' }); } }
  corte('monte');
  // La Sabana: hileras de eucalipto y cercas vivas en los linderos, y sauces a la orilla de los ríos.
  const campo = seeded(6113), pistas = plan.greens.filter((g) => ['pista', 'cultivo', 'asfalto'].includes(g.tipo)).map((g) => g.ring), orla = plan.orla.lotes.map((l) => ({ r: l.ring, c: centroid(l.ring) }));
  const libre = (x: number, y: number, m = 0) => !plan.perimeters.some((r) => inside([x, y], r)) && !pistas.some((r) => inside([x, y], r)) && !plan.avenues.some((a) => pisaVia(a, x, y)) && !plan.orla.caminos.some((c) => Math.abs(c.line[0][0] - x) < 260 && Math.abs(c.line[0][1] - y) < 260 && near(c.line, x, y, c.ancho / 2 + 1)) && (m > 0 || !orla.some((l) => Math.abs(l.c[0] - x) < 60 && Math.abs(l.c[1] - y) < 60 && inside([x, y], l.r))) && clear(x, y);
  const rios = plan.rivers.map((r) => ({ path: new Path(r.line), m: r.ancho / 2 }));
  linderos([x0 + 30, y0 + 30, x1 - 30, y1 - 30], 7.5, ([x, y], suerte, i) => {
    if (suerte > 0.66 || (i * 7 + Math.floor(suerte * 100)) % 23 === 0) return; const a = x + (campo() - 0.5) * 1.6, b = y + (campo() - 0.5) * 1.6, talla = campo(), z = t.height(a, b);
    if (z > 95 || t.slope(a, b) > 0.11 || !libre(a, b) || rios.some((r) => r.path.nearest(a, b).distance < r.m + 5)) return;
    if (suerte < 0.3) tall.push([a, b, 0.75 + suerte + talla * 0.35]); else if (suerte < 0.46) (talla < 0.3 ? round : tall).push([a, b, 0.6 + talla * 0.5]); else matas.push({ x: a, y: b, size: 0.9 + talla * 0.8, kind: 'mata' });
  });
  corte('sabana');
  for (const r of rios) for (let d = 6; d < r.path.length; d += 9 + campo() * 9) for (const w of [-1, 1]) { const s = r.path.sample(d), o = r.m + 3 + campo() * 7, x = s.x + s.dy * w * o, y = s.y - s.dx * w * o, dado = campo(); if (dado > 0.72 || !libre(x, y) || t.slope(x, y) > 0.9) continue; if (dado < 0.34) matas.push({ x, y, size: 0.8 + campo(), kind: 'mata' }); else round.push([x, y, 0.55 + campo() * 0.55]); }
  corte('orilla');
  // Linderos de los lotes de la orla: mata, cerca y algún árbol de sombra.
  for (const l of plan.orla.lotes) l.ring.forEach((a, i) => { const b = l.ring[(i + 1) % 4], largo = Math.hypot(b[0] - a[0], b[1] - a[1]); if (campo() < 0.34) return; for (let d = 1; d < largo; d += 2.6 + campo() * 3.5) { const x = a[0] + ((b[0] - a[0]) * d) / largo, y = a[1] + ((b[1] - a[1]) * d) / largo; if (!libre(x, y, 1)) continue; if (campo() < 0.13) round.push([x, y, 0.5 + campo() * 0.45]); else matas.push({ x, y, size: 0.5 + campo() * 0.7, kind: 'mata' }); } });
  corte('lote');
  const azar = (x: number, y: number) => Math.abs(Math.sin(x * 12.9 + y * 78.2) * 43758.5) % 1;
  // Cada mancha de ciudad tiene su árbol: seis de cada diez salen del sorteo de la cuadra y el resto va por su cuenta.
  const elige = (m: Mezcla, x: number, y: number): Species => { const kinds = Object.entries(m) as [Species, number][], total = kinds.reduce((t, [, n]) => t + n, 0), propio = azar(y, x) > 0.6; let h = (propio ? azar(x, y) : azar(Math.floor(x / 130) + 0.37, Math.floor(y / 130) + 0.71)) * total; return kinds.find(([, n]) => (h -= n) < 0)?.[0] ?? kinds[0][0]; };
  const sembrar = (list: number[][], lado: 0 | 1): Spot[] => { let c = 0; return list.map(([x, y, size], i) => { while (i >= (lado ? cortes[c].alto : cortes[c].copa)) c++; return { x, y, size, kind: elige(MEZCLAS[cortes[c].mezcla][lado], x, y) }; }); };
  const fijo = (list: number[][], kind: Species): Spot[] => list.map(([x, y, size]) => ({ x, y, size, kind }));
  // Una mata de cada siete florece, menos en el monte alto.
  for (const m of matas) if (m.kind === 'mata' && azar(m.y, m.x) < 0.14 && (m.z ?? t.height(m.x, m.y)) < 70) m.kind = 'flores';
  const loma = laderas(plan), enCima = libreEnCima(plan), enHitos = libreDeHitos(plan), vista = vistaALaCima(plan), casona = quinta(plan), fueraDeLaQuinta = (s: { x: number; y: number }) => !casona || !enLote(...casona.local([s.x, s.y])); return new Trees(t, [...[...sembrar(round, 0), ...sembrar(tall, 1), ...fijo(frail, 'frailejon'), ...fijo(palmas, 'palma'), ...matas].map((s): Spot => (['mata', 'flores'].includes(s.kind) || vista(s.x, s.y, s.size) ? s : { ...s, kind: 'mata', size: Math.min(2, 0.9 + s.size * 0.6) })).filter((s) => libreEnSede(s.x, s.y, ['mata', 'flores'].includes(s.kind) ? 0.7 : 2.6) && (['mata', 'flores'].includes(s.kind) ? enCima(s.x, s.y, 0.7) : enCima(s.x, s.y, 2.8))).filter((s) => fueraDeLaQuinta(s) && enHitos(s.x, s.y)).flatMap((s) => loma.siembra(s) ?? []), ...jardinDeLaCima(plan), ...jardinDeLaQuinta(plan), ...siembraDeHitos(plan)], huesos);
}
