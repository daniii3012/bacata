// Torres: dónde se para cada torre emblema y qué volumen tiene de lejos, y de qué se compone cada edificio alto del Centro Internacional. No dibuja piezas.
import { asiento, clasesDe, largo, type Color, type Lado } from './barrio.ts';
import type { Collider } from './ciudad.ts';
import { encoger, limpiar, type Manzana } from './colonial.ts';
import { alBorde, dado, type Point, type Ring } from './lote.ts';
import { tone, type Facade, type Solid } from './malla.ts';
import type { Building, Place, Plan } from './plano.ts';
import { traits } from './rasgos.ts';

/** Cuerpo de una torre: izquierda, derecha, fondo, frente, pie y tope, con su color y su fachada de lejos. */
type Cuerpo = [number, number, number, number, number, number, string, Facade];
type Ficha = { /** Lo que sube el conjunto para entrar a nivel. */ sube: number; cuerpos: Cuerpo[]; /** Lo que frena además de los cuerpos que tocan el piso. */ frena: [number, number, number, number, number][]; /** Losa que deja pasar por debajo. */ cubre?: [number, number, number, number, number] };
export const EMBLEMAS: Record<string, Ficha> = {
  colpatria: { sube: 0, cuerpos: [[-21, 21, -42.5, -0.5, 0, 6.5, '#b5b0a6', 5], [-18, 18, -39.5, -3.5, 6.5, 162.6, '#c9c4b8', 2]], frena: [] },
  avianca: { sube: 0, cuerpos: [[-9, 9, -28, -10, 0, 6.3, '#8f8a80', 5], [-19, 19, -38, 0, 6.8, 133.4, '#3f4b55', 3]], frena: [[15, 19, -4, 0, 6.8], [15, 19, -38, -34, 6.8], [-19, -15, -38, -34, 6.8], [-19, -15, -4, 0, 6.8]], cubre: [-19, 19, -38, 0, 6.2] },
  bacata: { sube: 0, cuerpos: [[-25.5, 25.5, -46, 0, 0, 10, '#b5b0a6', 5], [-23.4, 0.6, -27, -3, 10.4, 153.1, '#88a0ab', 3], [-23.4, -5.4, -27, -3, 153.1, 176.9, '#88a0ab', 3], [4.2, 22.2, -43, -19, 10.4, 125.9, '#a9b2b3', 3]], frena: [] },
  atrio: { sube: 2.4, cuerpos: [[-15, 15, -46, -16, -2.4, 163.1, '#7f97a4', 3]], frena: [[7.5, 23.5, -16, 0, 1.2], [-23.5, -7.5, -16, 0, 1.2]] },
  'avenida-chile': { sube: 0, cuerpos: [[-27, 27, -54, 0, 0, 6.4, '#b0654a', 5], [-22, -4, -28, -4, 6.8, 71.4, '#a9604a', 2], [4, 22, -49, -25, 6.8, 61.2, '#a9604a', 2]], frena: [] },
};
export const esTorre = (p: Pick<Place, 'id'>) => p.id in EMBLEMAS;

/** Lote con frente: `x` corre de lado a lado y `f` sale hacia la calle desde el centro de la fachada. */
export type Sitio = { id: string; nombre: string; origen: Point; /** Hacia dónde mira. */ m: Point; z: number; ancho: number; fondo: number };
export const planta = ({ origen, m }: Pick<Sitio, 'origen' | 'm'>, x: number, f: number): Point => [origen[0] - m[1] * x + m[0] * f, origen[1] + m[0] * x + m[1] * f];
/** Punto del mundo en las medidas del lote. */
export const enLote = ({ origen, m }: Pick<Sitio, 'origen' | 'm'>, x: number, y: number): Point => { const dx = x - origen[0], dy = y - origen[1]; return [-m[1] * dx + m[0] * dy, m[0] * dx + m[1] * dy]; };
export function sitioDe(plan: Plan, p: Place): Sitio {
  const frente = p.frente ?? 0, g = ((p.giro + frente) * Math.PI) / 180, m: Point = [Math.sin(g), Math.cos(g)], cruza = Math.round(frente / 90) % 2 !== 0, [w, d] = p.planta!, ancho = cruza ? d : w, fondo = cruza ? w : d, origen: Point = [p.pos[0] + (m[0] * fondo) / 2, p.pos[1] + (m[1] * fondo) / 2], s = { id: p.id, nombre: p.nombre, origen, m, z: 0, ancho, fondo };
  const cotas = Array.from({ length: 49 }, (_, i) => plan.terrain.crudo(...planta(s, ((i % 7) / 6 - 0.5) * ancho, (-Math.floor(i / 7) / 6) * fondo))).sort((a, b) => a - b); return { ...s, z: cotas[41] + 0.19 };
}
/** Piso a nivel de todo el lote, para caminarlo. */
export function nivelar(plan: Plan, lotes: Sitio[], margen: number) { plan.terrain.parches.push({ alza: 0, en(x, y) { for (const s of lotes) { if (Math.abs(x - s.origen[0]) + Math.abs(y - s.origen[1]) > (s.ancho + s.fondo) * 1.5) continue; const [u, f] = enLote(s, x, y); if (Math.abs(u) < s.ancho / 2 + margen && f < margen && f > -s.fondo - margen) return s.z; } return undefined; } }); }

const hechas = new WeakMap<Plan, (Sitio & { ficha: Ficha })[]>();
export function torresDe(plan: Plan) { let l = hechas.get(plan); if (!l) { l = plan.places.filter(esTorre).map((p) => ({ ...sitioDe(plan, p), ficha: EMBLEMAS[p.id] })); hechas.set(plan, l); nivelar(plan, l, 2.5); } return l; }
/** Volumen que se ve cuando las piezas ya no se dibujan. Va metido detrás de ellas. */
export function volumenes(plan: Plan, solid: Solid, colliders: Collider[]) {
  const METIDO = 0.75; for (const s of torresDe(plan)) {
    const z = s.z + s.ficha.sube, anillo = (x0: number, x1: number, f0: number, f1: number): Ring => [planta(s, x0, f1), planta(s, x1, f1), planta(s, x1, f0), planta(s, x0, f0)];
    for (const [x0, x1, f0, f1, z0, z1, tinte, fachada] of s.ficha.cuerpos) { const r = anillo(x0 + METIDO, x1 - METIDO, f0 + METIDO, f1 - METIDO); solid.walls(r, z + z0 - (z0 > 0 ? 0 : 1), z + z1, tone(tinte), fachada, 0.31, z + z0, z1 - z0); solid.cap(r, z + z1, tone(tinte, 0.85)); if (z0 <= 0) colliders.push({ ring: anillo(x0, x1, f0, f1), top: z + z1 }); }
    for (const [x0, x1, f0, f1, alto] of s.ficha.frena) colliders.push({ ring: anillo(x0, x1, f0, f1), top: s.z + alto });
  }
  for (const { torres } of conjuntosDe(plan)) for (const q of torres) { const r = encoger(q.anillo, METIDO); solid.walls(r, q.piso - 1, q.piso + q.alto - 0.1, q.tinte, q.estilos[q.principal] === 'cortina' ? 3 : 2, q.semilla, q.piso, q.alto, q.estilos[q.principal] !== 'ladrillo'); solid.cap(r, q.piso + q.alto - 0.1, tone('#8d877c')); colliders.push({ ring: q.anillo, top: q.piso + q.alto }); }
}

export type Estilo = 'franja' | 'reticula' | 'cortina' | 'parasol' | 'ladrillo';
/** Un edificio de oficinas: base de doble altura y pisos iguales hasta la azotea. */
export type Torre = { id: string; anillo: Ring; piso: number; alto: number; base: number; pisos: number; lados: Lado[]; principal: number; estilos: Estilo[]; /** Esquinas rectas que llevan machón. */ esquinas: boolean[]; bajos: 'col_zocalo' | 'bac_local' | 'chi_vitrina'; tinte: Color; hierro: string; azotea: { pieza: string; p: Point }[]; hacia: Point; gondola?: number; semilla: number };
export const esDeTorres = (tipologia: string) => tipologia === 'torres' || tipologia === 'oficinas';
export function torreDe(id: string, b: Building, m: Manzana, otros: Ring[], tipologia: string, suelo: (x: number, y: number) => number): Torre | undefined {
  const anillo = limpiar(b.ring), n = anillo.length; if (n < 3) return undefined; const rasgos = traits(b, tipologia), azar = dado(`torre ${id} ${b.tint}`), semilla = azar(), { calles, principal, piso } = asiento(anillo, m.ring, suelo, 6), clases = clasesDe(anillo, otros, calles), alto = b.base + b.height - piso, base = alto > 11 ? 6.8 : 3.4, pisos = Math.max(1, Math.round((alto - base) / 3.4));
  const lados = anillo.map((a, i): Lado => { const c = anillo[(i + 1) % n]; return { a, b: c, largo: largo(a, c), clase: clases[i], vanos: [] }; }), uno = <T,>(l: readonly T[]) => l[Math.floor(azar() * l.length)];
  const cara: Estilo = !rasgos.plaster ? 'ladrillo' : rasgos.kind === 3 ? (azar() < 0.62 ? 'cortina' : 'parasol') : azar() < 0.55 ? 'franja' : 'reticula', lado: Estilo = cara === 'ladrillo' ? 'ladrillo' : cara === 'cortina' ? uno(['cortina', 'parasol', 'cortina', 'franja'] as const) : cara === 'parasol' ? 'cortina' : cara === 'franja' ? uno(['franja', 'franja', 'reticula'] as const) : 'reticula';
  // La cara larga lleva un sistema y las cortas el otro: así son las torres de los setenta.
  const D = lados[principal], ux = (D.b[0] - D.a[0]) / D.largo, uy = (D.b[1] - D.a[1]) / D.largo, estilos = lados.map((l) => (Math.abs(((l.b[0] - l.a[0]) * ux + (l.b[1] - l.a[1]) * uy) / l.largo) > 0.7 ? cara : lado));
  const esquinas = lados.map((l, i) => { const a = lados[(i + n - 1) % n], c = ((a.b[0] - a.a[0]) * (l.b[1] - l.a[1]) - (a.b[1] - a.a[1]) * (l.b[0] - l.a[0])) / (a.largo * l.largo); return c > 0.9 && l.largo > 2.4 && a.largo > 2.4; });
  const cx = anillo.reduce((s, p) => s + p[0], 0) / n, cy = anillo.reduce((s, p) => s + p[1], 0) / n, azotea: Torre['azotea'] = [], pon = (pieza: string, dx: number, dy: number, aire: number) => { const p: Point = [cx + ux * dx + uy * dy, cy + uy * dx - ux * dy], q = alBorde(p, anillo).d; if (q > aire) azotea.push({ pieza, p }); };
  pon('per_maquinas', 0, 2, 4.4); if (azar() < 0.8) pon('per_enfriador', 5, 1.4, 2.2); if (azar() < 0.55) pon('per_enfriador', -5, 1.4, 2.2); if (alto > 45 ? azar() < 0.6 : azar() < 0.15) pon('per_antena', azar() < 0.5 ? -2 : 2, -4.6, 1.6);
  return { id, anillo, piso, alto, base, pisos, lados, principal, estilos, esquinas, bajos: cara === 'ladrillo' ? 'chi_vitrina' : azar() < 0.6 ? 'col_zocalo' : 'bac_local', tinte: rasgos.wall, hierro: uno(['#3b4347', '#5b5347', '#2f3a44', '#6a6d6b']), azotea, hacia: [ux, uy], gondola: alto > 26 && azar() < 0.2 ? principal : undefined, semilla };
}
export function* torres(m: Manzana, edificios: Building[], tipologia: string, suelo: (x: number, y: number) => number): Generator<Torre> { const anillos = m.edificios.map((i) => limpiar(edificios[i].ring)); for (const [k, i] of m.edificios.entries()) { const q = torreDe(`${m.id}-${k}`, edificios[i], m, anillos.filter((_, j) => j !== k), tipologia, suelo); if (q) yield q; } }

/** Torres corrientes en el lote de un lugar: centro, ancho y fondo en fracción del lote, y alto en metros. */
const CONJUNTOS: Record<string, [number, number, number, number, number][]> = { 'calle-100': [[0, 0, 0.8, 0.72, 86]], gobernacion: [[0, 0, 0.84, 0.72, 64]], 'centro-internacional': [[-0.27, 0.1, 0.29, 0.44, 122], [0.12, -0.23, 0.27, 0.38, 92], [0.34, 0.24, 0.23, 0.34, 69]] };
export const esConjunto = (p: Pick<Place, 'id'>) => p.id in CONJUNTOS;
const armados = new WeakMap<Plan, (Sitio & { torres: Torre[] })[]>();
export function conjuntosDe(plan: Plan) {
  const ya = armados.get(plan); if (ya) return ya;
  const lista = plan.places.filter(esConjunto).map((p) => { const s = sitioDe(plan, p), suelo = () => s.z, torres = CONJUNTOS[p.id].flatMap(([x, y, w, d, h], i) => { const a = (w * s.ancho) / 2, b = (d * s.fondo) / 2, u = x * s.ancho, v = (y - 0.5) * s.fondo, ring: Ring = [planta(s, u + a, v - b), planta(s, u - a, v - b), planta(s, u - a, v + b), planta(s, u + a, v + b)], q = torreDe(`${p.id}-${i}`, { district: 0, height: h, roof: 'plana', tint: 0.31 + i * 0.27, base: s.z, ring }, { id: 0, barrio: p.id, tipologia: 'torres', ring, edificios: [], centro: p.pos, radio: Math.hypot(a, b) }, [], 'torres', suelo); return q ? [q] : []; }); return { ...s, torres }; });
  armados.set(plan, lista); nivelar(plan, lista, 2.5); return lista;
}
