// Vías de ladera: qué lleva la Circunvalar a cada lado. Del cerro, un muro de piedra que aguanta la tierra;
// de la ciudad, un antepecho con baranda y, en las crestas, miradores volados.
// Es solo cuentas, sin dibujo: lo usan el suelo, la siembra, quien camina y las pruebas.
import type { Collider } from './ciudad.ts';
import { libreDeHitos } from './hitos.ts';
import { enPredio } from './macarena.ts';
import { inside, Path, type Avenue, type Plan, type Point, type Ring } from './plano.ts';

/** Medidas en metros desde el eje. El andén termina en `ANDEN`. */
export const ANDEN = 8.6, CARA = 8.78, LOMO = 0.52, BROCAL = [8.66, 8.98] as const, ZOCALO = 0.46, PASAMANO = 1.08;
const PASO = 2, MINIMO = 0.6, MAXIMO = 4.2;
/** Miradores: sobre qué vía, en qué metro, medio largo por el andén y cuánto se asoman. */
const MIRADORES = [
  { id: 'mirador-pinos', nombre: 'Mirador de los Pinos', via: 'circunvalar', d: 1376, medio: 16, vuelo: 12.4 },
  { id: 'mirador-luna', nombre: 'Mirador de la Media Luna', via: 'circunvalar', d: 3519, medio: 15, vuelo: 12 },
];

/** Un corte del muro: dónde va, de qué altura a qué altura y qué tan adentro llega el relleno. */
export type Corte = { d: number; p: Point; n: Point; pie: number; cima: number; fondo: number };
export type Mirador = { id: string; nombre: string; via: Avenue; path: Path; d: number; medio: number; vuelo: number; z: number; /** Filo hacia el vacío, de un extremo al otro. */ filo: Point[]; anillo: Ring };
export type Brocal = { d: number; p: Point; n: Point; z: number };
export type Ladero = { via: Avenue; path: Path; muros: Corte[][]; brocales: Brocal[][]; miradores: Mirador[] };

type Mapa = Pick<Plan, 'avenues' | 'terrain' | 'blocks' | 'places' | 'greens'>;
const suave = (k: number) => { const u = Math.max(0, Math.min(1, k)); return u * u * (3 - 2 * u); };

export class Laderas {
  readonly vias: Ladero[] = []; private celdas = new Set<number>();
  private mapa: Mapa;
  constructor(mapa: Mapa) { this.mapa = mapa;
    for (const via of mapa.avenues) if (via.laderas?.length) this.vias.push(this.trazar(via));
    const marca = ([x, y]: Point) => { for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) this.celdas.add(celda(x + i * 8, y + j * 8)); };
    for (const v of this.vias) { for (const m of v.muros) for (const c of m) for (let l = 9; l < 9 + c.fondo + 4; l += 5) marca([c.p[0] + c.n[0] * l, c.p[1] + c.n[1] * l]); for (const m of v.miradores) { m.anillo.forEach(marca); for (let s = -m.medio; s <= m.medio; s += 6) for (let l = 9; l < ANDEN + m.vuelo; l += 5) marca(lado(m.path, m.d + s, -l)); } }
  }
  private trazar(via: Avenue): Ladero {
    const { terrain: t } = this.mapa, path = new Path(via.line), alto = (d: number, l: number) => t.height(...lado(path, d, l)), n = Math.floor(path.length / PASO);
    const enHitos = libreDeHitos(this.mapa as Plan), caja = cajaDe(via.line, 40), toca = (r: Ring) => { const c = cajaDe(r, 0); return c[0] < caja[2] && c[1] < caja[3] && c[2] > caja[0] && c[3] > caja[1]; }, cerca = { manzanas: this.mapa.blocks.filter((b) => !b.orilla && toca(b.rings[0])).map((b) => ({ r: b.rings[0], caja: cajaDe(b.rings[0], 0) })), lugares: this.mapa.places.filter((p) => p.planta && toca([p.pos])), verdes: this.mapa.greens.filter((g) => g.tipo === 'ladera' && g.id.startsWith(`ladera-${via.id}-`)).map((g) => g.ring) };
    const eje = this.mapa.avenues.filter((a) => a !== via && toca(a.line)).map((a) => ({ path: new Path(a.line), m: a.ancho / 2 + 2.5, caja: cajaDe(a.line, a.ancho) })), en = ([x, y]: Point, c: number[]) => x > c[0] && y > c[1] && x < c[2] && y < c[3];
    const libre = (d: number, l: number) => { const p = lado(path, d, l); return !(l > 0 && enPredio(...p)) && cerca.verdes.some((r) => inside(p, r)) && !cerca.manzanas.some((m) => en(p, m.caja) && inside(p, m.r)) && !eje.some((a) => en(p, a.caja) && a.path.nearest(...p).distance < a.m) && !cerca.lugares.some((q) => Math.hypot(q.pos[0] - p[0], q.pos[1] - p[1]) < Math.hypot(...q.planta!) / 2 + 1.5) && enHitos(...p); };
    const miradores = balcones(via.id, path).map((m): Mirador => ({ ...m, via, path, z: Math.max(alto(m.d, 0), alto(m.d, -ANDEN)) + 0.17, anillo: [...m.filo, ...Array.from({ length: 15 }, (_, i): Point => lado(path, m.d + m.medio - (i * m.medio) / 7, -(ANDEN - 0.24)))] }));
    // Muro: lo que sube la tierra junto al andén, parejo de un corte al otro y sin escalones en las puntas.
    const crudo = Array.from({ length: n + 1 }, (_, i) => { const d = i * PASO; return [9.5, 12, 14.5].every((l) => libre(d, l)) ? Math.max(0, Math.min(MAXIMO, (alto(d, 16) - alto(d, CARA)) * 0.75 + 0.25)) : -1; });
    const techo = crudo.map((h, i) => { let k = MAXIMO; for (let j = -8; j <= 8; j++) if ((crudo[i + j] ?? -1) < 0) k = Math.min(k, Math.abs(j) * 0.55); return h < 0 ? 0 : k; });
    const media = crudo.map((_, i) => { let s = 0, w = 0; for (let j = -5; j <= 5; j++) { const h = crudo[i + j]; if (h === undefined || h < 0) continue; const k = 6 - Math.abs(j); s += h * k; w += k; } return w ? Math.min(techo[i], s / w) : 0; });
    const muros: Corte[][] = []; let tramo: Corte[] = [];
    for (let i = 0; i <= n + 1; i++) {
      const h = media[i] ?? 0; if (h >= MINIMO) { const d = i * PASO, s = path.sample(d), pie = alto(d, CARA); tramo.push({ d, p: [s.x, s.y], n: [s.dy, -s.dx], pie, cima: pie + h, fondo: 2.4 + h * 2.7 }); continue; }
      if (tramo.length > 12) muros.push(tramo); tramo = [];
    }
    for (const m of muros) { const k = m.length; m.forEach((c, i) => { const punta = Math.min(i, k - 1 - i), h = c.cima - c.pie; c.cima = c.pie + h * (0.28 + 0.72 * suave(punta / 3)); }); }
    // Antepecho: donde la tierra cae hacia la ciudad y no hay mirador.
    const cae = Array.from({ length: n + 1 }, (_, i) => { const d = i * PASO; return libre(d, -10.5) && !miradores.some((m) => Math.abs(d - m.d) < m.medio + 0.5) && alto(d, -8.7) - Math.min(alto(d, -13), alto(d, -17)) > 1.3; });
    const brocales: Brocal[][] = []; for (let i = 0; i <= n; ) { if (!cae[i]) { i++; continue; } let j = i, ultimo = i; while (j <= n && j - ultimo < 6 && (cae[j] || (libre(j * PASO, -10.5) && !miradores.some((m) => Math.abs(j * PASO - m.d) < m.medio + 0.5)))) { if (cae[j]) ultimo = j; j++; } if (ultimo - i > 4) brocales.push(Array.from({ length: ultimo - i + 1 }, (_, k): Brocal => { const d = (i + k) * PASO, s = path.sample(d); return { d, p: [s.x, s.y], n: [-s.dy, s.dx], z: alto(d, -8.8) }; })); i = Math.max(j, ultimo + 1); }
    return { via, path, muros, brocales, miradores };
  }
  /** Altura del relleno detrás del muro o del piso del mirador; nada donde el terreno sigue como estaba. */
  suelo(x: number, y: number): number | undefined {
    if (!this.celdas.has(celda(x, y))) return undefined; const t = this.mapa.terrain;
    for (const v of this.vias) {
      const q = this.en(v, x, y); if (!q) continue;
      if (q.l < 0) { const m = v.miradores.find((o) => inside([x, y], o.anillo)); if (!m) continue; return pisoMirador(m, t, q.d, -q.l); }
      const c = corteEn(v, q.d); if (c && q.l > CARA && q.l < CARA + LOMO + c.fondo) return rellenoEn(c, q.l, t.height(x, y), t.height(...lado(v.path, q.d, CARA + LOMO)));
    }
    return undefined;
  }
  mirador(x: number, y: number) { if (!this.celdas.has(celda(x, y))) return undefined; for (const v of this.vias) for (const m of v.miradores) if (inside([x, y], m.anillo)) return m; return undefined; }
  /** Metro de la vía y metros al lado: positivos hacia el cerro. */
  en(v: Ladero, x: number, y: number) { const n = v.path.nearest(x, y); if (n.distance > 34 || n.where <= 0 || n.where >= v.path.length) return undefined; const s = v.path.sample(n.where); return { d: n.where, l: (x - s.x) * s.dy - (y - s.y) * s.dx < 0 ? -n.distance : n.distance }; }
  /** Dónde queda una mata o un árbol: sobre el relleno, en su sitio, o en ninguna parte si ahí va el muro o el mirador. */
  siembra<T extends { x: number; y: number; z?: number; kind: string }>(s: T): T | undefined {
    const baja = ['mata', 'flores', 'junco'].includes(s.kind); if (!this.celdas.has(celda(s.x, s.y))) return s;
    for (const v of this.vias) { const q = this.en(v, s.x, s.y); if (!q) continue; if (q.l < 0) { if (v.miradores.some((m) => Math.abs(q.d - m.d) < m.medio + 2 && -q.l < ANDEN + m.vuelo + 1.5)) return undefined; if (!baja && v.miradores.some((m) => Math.abs(q.d - m.d) < m.medio + 26 && -q.l < 34)) return undefined; continue; } if (corteEn(v, q.d) && q.l < CARA + LOMO + (baja ? 0.5 : 1.6)) return undefined; }
    const z = this.suelo(s.x, s.y); return z === undefined ? s : { ...s, z };
  }
  choques(): Collider[] {
    const out: Collider[] = []; for (const v of this.vias) {
      for (const m of v.muros) for (let i = 1; i < m.length; i++) out.push({ ring: [lado(v.path, m[i - 1].d, CARA), lado(v.path, m[i].d, CARA), lado(v.path, m[i].d, CARA + LOMO), lado(v.path, m[i - 1].d, CARA + LOMO)], top: Math.max(m[i - 1].cima, m[i].cima) + 0.1 });
      for (const b of v.brocales) for (let i = 1; i < b.length; i++) out.push({ ring: [lado(v.path, b[i - 1].d, -BROCAL[0]), lado(v.path, b[i].d, -BROCAL[0]), lado(v.path, b[i].d, -BROCAL[1]), lado(v.path, b[i - 1].d, -BROCAL[1])], top: Math.max(b[i - 1].z, b[i].z) + PASAMANO });
      for (const m of v.miradores) { for (let i = 1; i < m.filo.length; i++) { const [a, b] = [m.filo[i - 1], m.filo[i]], k = adentro(a, b, 0.42); out.push({ ring: [a, b, k[1], k[0]], top: m.z + PASAMANO, base: m.z - 1.4 }); } out.push({ ring: m.anillo, top: m.z - 1.1 }); }
    }
    return out;
  }
}
/** Los miradores de una vía con su filo: medio óvalo que sale del andén. Los usa también el generador, para quitarles el pasto de debajo. */
export function balcones(via: string, path: Path) {
  const cuantos = 36, e = 2 / 2.6;
  return MIRADORES.filter((m) => m.via === via && m.d + m.medio < path.length).map((m) => ({ ...m, filo: Array.from({ length: cuantos + 1 }, (_, i): Point => { const a = (i / cuantos) * Math.PI, c = Math.cos(a); return lado(path, m.d - Math.sign(c) * Math.pow(Math.abs(c), e) * m.medio, -(ANDEN + m.vuelo * Math.pow(Math.sin(a), e))); }) }));
}
/** Punto a `l` metros del eje; positivo es la derecha del trazado. */
export function lado(path: Path, d: number, l: number): Point { const p = path.sample(d); return [p.x + p.dy * l, p.y - p.dx * l]; }
/** El mismo borde corrido hacia adentro del mirador. El filo va en el sentido de la vía, así que adentro queda a la derecha. */
export function adentro(a: Point, b: Point, m: number): [Point, Point] { const s = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, x = ((b[1] - a[1]) / s) * m, y = (-(b[0] - a[0]) / s) * m; return [[a[0] + x, a[1] + y], [b[0] + x, b[1] + y]]; }
/** El piso arranca a ras del andén y a los tres metros ya está a nivel. */
export function pisoMirador(m: Mirador, t: { height(x: number, y: number): number }, d: number, l: number) { const borde = t.height(...lado(m.path, d, -Math.min(l, ANDEN))) + 0.195; return borde + (m.z - borde) * suave((l - ANDEN) / 3); }
/** El relleno sale plano de la cima del muro y se acuesta sobre el cerro. */
export function rellenoEn(c: Corte, l: number, terreno: number, tras: number) { const u = Math.max(0, Math.min(1, (l - CARA - LOMO) / c.fondo)); return terreno + (c.cima - 0.1 - tras) * Math.pow(1 - u, 1.7) + 0.2 * (1 - u); }
export function corteEn(v: Ladero, d: number): Corte | undefined {
  for (const m of v.muros) { if (d < m[0].d || d > m[m.length - 1].d) continue; const i = Math.min(m.length - 2, Math.floor((d - m[0].d) / PASO)), a = m[i], b = m[i + 1], k = (d - a.d) / (b.d - a.d), mez = (x: number, y: number) => x + (y - x) * k; return { d, p: [mez(a.p[0], b.p[0]), mez(a.p[1], b.p[1])], n: a.n, pie: mez(a.pie, b.pie), cima: mez(a.cima, b.cima), fondo: mez(a.fondo, b.fondo) }; }
  return undefined;
}
const celda = (x: number, y: number) => Math.floor(x / 8) * 65536 + Math.floor(y / 8);
const cajaDe = (line: Ring, m: number) => { const xs = line.map((p) => p[0]), ys = line.map((p) => p[1]); return [Math.min(...xs) - m, Math.min(...ys) - m, Math.max(...xs) + m, Math.max(...ys) + m]; };

const hechas = new WeakMap<Avenue[], Laderas>();
export function laderas(mapa: Mapa): Laderas { let l = hechas.get(mapa.avenues); if (!l) hechas.set(mapa.avenues, (l = new Laderas(mapa))); return l; }
