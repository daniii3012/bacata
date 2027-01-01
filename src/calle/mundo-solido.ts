// Qué se puede pisar: edificios por celdas y una rejilla de superficies (calle, agua, campo).
import { espejos, senderos } from '../mundo/verdes.ts';
import type { Collider } from '../mundo/ciudad.ts';
import { ACCESOS, alMundo, ANILLO, CALZADA, contorno, OBRAS, OJOS, PASEOS, PLAZAS, recintoDe } from '../mundo/campus.ts';
import { desniveles, type Desnivel } from '../mundo/desniveles.ts';
import { AUDITORIO, esquinas, HONDO, pisos, VANOS } from '../mundo/macarena.ts';
import { laderas, type Laderas } from '../mundo/laderas.ts';
import { ACERA_F, ALTO, ANDEN, CALLEJON, CAMINO, CASA, CONTORNO, espalda, GRADAS as PELDANOS, LOTE, MIRADOR, PLAZOLETA, quinta, TAPIA } from '../mundo/quinta-bolivar.ts';
import { ANDABLE, catedral } from '../mundo/catedral.ts';
import { andableDeHitos, canterosDeHitos, pradosDeHitos } from '../mundo/hitos.ts';
import { ALTA, cima, EXPLANADA, GRADAS, NAVE, PASOS, PATIO, TELE, TERRAZA } from '../mundo/monserrate.ts';
import { inside, type Plan, type Point, type Ring } from '../mundo/plano.ts';
import { empuje, type Bulto } from './bultos.ts';

const CELL = 24, FINE = 2.5;
/** Lo que se sube sin saltar: un escalón alto. De ahí para arriba, frena. */
const SALTO = 0.45;
/** Hasta dónde, por encima de los pies, un piso alto sigue siendo el que se viene pisando: cabe el tramo de escalera que se sube en un paso. */
const SUBE = 0.66;
export const FIELD = 0, STREET = 1, WATER = 2, BLOCK = 3, PLAZA = 4, ADOQUIN = 5;
/** Piso duro de a pie: la losa de una plaza o el adoquín de una calle peatonal, que va casi a ras. */
export const losa = (piso: number) => piso === PLAZA || piso === ADOQUIN;
/** Cuánto sube cada piso sobre el terreno, para que nadie camine hundido. */
export const LIFT = [0.2, 0.05, 0, 0.17, 0.2, 0.04];

export class SolidWorld {
  /** Cosas del andén que hay cerca: círculos x, y, radio. */
  obstacles: [number, number, number][] = [];
  /** Obstáculos que no cambian: fuente, bancas y materas de las cuadras de autor. */
  fijos: [number, number, number][] = [];
  /** Lo mismo en las manzanas de teja que están levantadas en este momento. */
  vivos: [number, number, number][] = [];
  /** Quienes están de pie o van pasando al lado. */
  gente: [number, number, number][] = [];
  /** Vehículos cercanos, quietos o andando, con su forma. */
  bultos: Bulto[] = [];
  /** Verjas, setos y portones de las manzanas levantadas. */
  cajas: Bulto[] = [];
  /** Cielos rasos de los interiores: la cámara no puede pasar de ahí. */
  techos: { ring: Ring; z: number; abierto?: boolean }[] = [];
  private cells = new Map<number, number[]>();
  private surface: Uint8Array; private hundidas: Desnivel[]; private loma: Laderas;
  private columns: number; private rows: number;
  constructor(private plan: Plan, private colliders: Collider[]) {
    colliders.forEach((c, i) => {
      const xs = c.ring.map((p) => p[0]), ys = c.ring.map((p) => p[1]);
      for (let x = Math.floor((Math.min(...xs) - 2) / CELL); x <= Math.floor((Math.max(...xs) + 2) / CELL); x++) for (let y = Math.floor((Math.min(...ys) - 2) / CELL); y <= Math.floor((Math.max(...ys) + 2) / CELL); y++) { const k = x * 8192 + y; (this.cells.get(k) ?? this.cells.set(k, []).get(k)!).push(i); }
    });
    this.hundidas = desniveles(plan); this.loma = laderas(plan);
    const [x0, y0, x1, y1] = plan.limits;
    this.columns = Math.ceil((x1 - x0) / FINE); this.rows = Math.ceil((y1 - y0) / FINE);
    this.surface = new Uint8Array(this.columns * this.rows);
    for (const p of plan.perimeters) this.paint(p, STREET);
    for (const f of plan.floors) this.paint(f.rings[0], STREET);
    for (const b of plan.blocks) this.paint(b.rings[0], BLOCK);
    for (const r of plan.rivers) if (r.ancho > 6) this.stroke(r.line, r.ancho - 1, WATER);
    for (const g of plan.greens) if (g.tipo === 'lago') this.paint(g.ring, WATER); else if (g.tipo !== 'pista' && g.tipo !== 'cultivo') this.paint(g.ring, g.tipo === 'asfalto' ? STREET : g.tipo === 'plaza' ? PLAZA : g.tipo === 'ciclorruta' ? BLOCK : FIELD, WATER);
    for (const v of senderos(plan)) this.stroke(v.linea, v.medio * 2 + 0.4, PLAZA);
    for (const g of plan.greens) if (g.tipo === 'lago') this.paint(g.ring, WATER); else if (g.tipo === 'humedal') for (const l of espejos(g.ring)) this.paint(l, WATER);
    for (const p of plan.places) if (p.planta && p.categoria === 'plaza') { const a = (p.giro * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a), w = p.planta[0] / 2 + (p.despeje ?? 3), h = p.planta[1] / 2 + (p.despeje ?? 3); this.paint(([[-w, -h], [w, -h], [w, h], [-w, h]] as Point[]).map(([x, y]): Point => [p.pos[0] + x * c + y * s, p.pos[1] - x * s + y * c]), PLAZA); }
    for (const q of plan.cuadras) this.paint(q.contorno, STREET);
    for (const l of plan.orla.lotes) if (l.tipo !== 'pasto') this.paint(l.ring, STREET);
    for (const c of plan.orla.caminos) this.stroke(c.line, c.ancho + 1, STREET);
    // Donde una calle peatonal cruza una plaza se ve la losa, que va más alta.
    for (const a of plan.avenues) if (a.tipo === 'peatonal') this.stroke(a.line, a.ancho + 1.5, ADOQUIN, PLAZA); else this.stroke(a.line, a.ancho + 1.5, STREET);
    if (recintoDe(plan.greens)) {
      const eje = [...ANILLO, ANILLO[0]].map(alMundo); this.stroke(eje, CALZADA + 4.4, BLOCK); for (const a of ACCESOS) this.stroke(a.linea.map(alMundo), a.ancho + 3.2, BLOCK);
      for (const p of PASEOS) this.stroke(p.linea.map(alMundo), p.ancho, PLAZA); for (const r of [...PLAZAS, ...OJOS.map((o) => o.pista)]) this.paint(r.map(alMundo), PLAZA);
      for (const o of OBRAS) this.paint(contorno(o, 1.6), PLAZA);
      this.stroke(eje, CALZADA, STREET); for (const a of ACCESOS) this.stroke(a.linea.map(alMundo), a.ancho, STREET);
    }
    for (const v of this.loma.vias) for (const m of v.miradores) this.paint(m.anillo, PLAZA);
    { const q = quinta(plan), caja = (x0: number, x1: number, f0: number, f1: number): Ring => [[x0, f0], [x1, f0], [x1, f1], [x0, f1]]; if (q) { const pinta = (r: Ring, que: number) => this.paint(r.map((p) => q.punto(...p)), que), L = LOTE, T = TAPIA; pinta(CONTORNO, BLOCK); pinta([[T.x0 + 0.8, T.f1 - 0.8], [T.x1 - 0.8, T.f1 - 0.8], [T.x1 - 0.8, espalda(T.x1) + 1.2], [T.x0 + 0.8, espalda(T.x0) + 1.2]], FIELD); for (const [a, b] of [[T.x0, PLAZOLETA.x0], [PLAZOLETA.x1, T.x1]]) pinta(caja(a, b, T.f1, ACERA_F), FIELD);
      const C = CASA, m = CAMINO.medio + 0.4, w = CALLEJON + 0.3; for (const r of [caja(PLAZOLETA.x0, PLAZOLETA.x1, T.f1, L.f1), caja(-m, m, ANDEN.f1, T.f1 + 1), caja(-w, w, ALTO.f0, ANDEN.f0 + 0.3), caja(ALTO.x0 - 0.4, ALTO.x1 + 0.3, ALTO.f1 - 0.5, C.fin), ...PELDANOS.map((g) => { const [cx, cf] = [0, 1].map((e) => g.ring.reduce((v, p) => v + p[e], 0) / 4); return g.ring.map((p): Point => { const d = Math.hypot(p[0] - cx, p[1] - cf) || 1; return [p[0] + ((p[0] - cx) / d) * 0.55, p[1] + ((p[1] - cf) / d) * 0.55]; }); }), Array.from({ length: 12 }, (_, i): Point => [MIRADOR.x + (MIRADOR.r + 0.4) * Math.cos(i * 0.5236), MIRADOR.f + (MIRADOR.r + 0.4) * Math.sin(i * 0.5236)])]) pinta(r, PLAZA); } }
    { const q = cima(plan), caja = (o: { x: number; f: number; largo: number; ancho: number }): Ring => [[o.x - o.largo, o.f], [o.x, o.f], [o.x, o.f + o.ancho], [o.x - o.largo, o.f + o.ancho]]; if (q) for (const r of [TERRAZA, EXPLANADA, PATIO, [[-14.5, NAVE.fin - 11], [11.7, NAVE.fin - 11], [11.7, 1], [-14.5, 1]] as Ring, ...GRADAS.map((g) => g.ring), ...PASOS.map((p) => p.ring), caja(ALTA), caja(TELE)]) this.paint(r.map((p) => q.punto(...p)), PLAZA); }
    { const q = catedral(plan); if (q) for (const r of ANDABLE) this.paint(r.map((p) => q.punto(...p)), PLAZA); } for (const r of pradosDeHitos(plan)) this.paint(r, FIELD); for (const r of andableDeHitos(plan)) this.paint(r, PLAZA); for (const r of canterosDeHitos(plan)) this.paint(r, FIELD);
    // La sede de la Macarena: nada de pasto bajo sus pisos.
    for (const p of pisos()) this.paint(esquinas(p.t), PLAZA); for (const v of VANOS) this.paint(esquinas([v.x0, v.x1, v.frente - 4, v.frente + HONDO]), PLAZA); this.paint(esquinas(AUDITORIO.t), PLAZA);
  }
  private paint(ring: Ring, value: number, keep = -1) {
    const [x0, y0] = this.plan.limits, ys = ring.map((p) => p[1]);
    for (let row = Math.max(0, Math.floor((Math.min(...ys) - y0) / FINE)); row <= Math.min(this.rows - 1, (Math.max(...ys) - y0) / FINE); row++) {
      const y = y0 + (row + 0.5) * FINE, cuts: number[] = [];
      for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) if (ring[i][1] > y !== ring[j][1] > y) cuts.push(((ring[j][0] - ring[i][0]) * (y - ring[i][1])) / (ring[j][1] - ring[i][1]) + ring[i][0]);
      cuts.sort((a, b) => a - b);
      for (let i = 0; i + 1 < cuts.length; i += 2) for (let c = Math.max(0, Math.ceil((cuts[i] - x0) / FINE - 0.5)); c <= Math.min(this.columns - 1, Math.floor((cuts[i + 1] - x0) / FINE - 0.5)); c++) if (this.surface[row * this.columns + c] !== keep) this.surface[row * this.columns + c] = value;
    }
  }
  private stroke(line: Ring, width: number, value: number, keep = -1) {
    for (let i = 1; i < line.length; i++) {
      const [a, b] = [line[i - 1], line[i]], size = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, u = [(b[0] - a[0]) / size, (b[1] - a[1]) / size], h = width / 2, e = Math.min(2, h);
      this.paint([[a[0] - u[0] * e - u[1] * h, a[1] - u[1] * e + u[0] * h], [b[0] + u[0] * e - u[1] * h, b[1] + u[1] * e + u[0] * h], [b[0] + u[0] * e + u[1] * h, b[1] + u[1] * e - u[0] * h], [a[0] - u[0] * e + u[1] * h, a[1] - u[1] * e - u[0] * h]], value, keep);
    }
  }
  /** Cuánto sube el piso sobre el terreno; el suelo fino de las cuadras ya viene exacto. Quien va por el andén lo dice: el borde de la calle solo se conoce en cuadros de dos metros y medio. */
  lift(x: number, y: number, z = Infinity, anden = false) {
    if (this.loma.suelo(x, y) !== undefined) return this.loma.mirador(x, y) ? 0.01 : 0.14;
    for (const h of this.hundidas) { const u = h.ubica(x, y); if (!u || u.h < 0.3) continue; const p = h.tablero(x, y); return p && z > this.plan.terrain.height(x, y) - 2.6 ? (p.t.pie ? (p.t.propio ? 0.17 : 0.05) : Math.abs(p.lado) > p.t.calzada ? 0.18 : 0.05) : 0.05; }
    return this.suave(x, y, anden);
  }
  /** Altura del piso para quien está a `z`: en un puente hay dos, el tablero y la calzada de abajo; en un edificio, uno por planta. */
  piso(x: number, y: number, z = Infinity) {
    let g = this.loma.suelo(x, y) ?? this.plan.terrain.height(x, y);
    if (z < Infinity) for (const a of this.plan.terrain.altos) for (const h of a(x, y)) if (h > g && h < z + SUBE) g = h;
    for (const h of this.hundidas) { const u = h.ubica(x, y); if (!u || u.h < 0.02) continue; return z > g - 2.6 && h.tablero(x, y) ? g : h.corte(u, x, y); }
    return g;
  }
  /** Vientre del puente que queda encima de `z`, o infinito a cielo abierto. */
  techo(x: number, y: number, z: number) {
    for (const h of this.hundidas) { const u = h.ubica(x, y); if (!u || u.h < 3 || !h.tablero(x, y, 0.3)) continue; const g = this.plan.terrain.height(x, y); if (z < g - 2.6) return g - h.grueso(u); }
    return Infinity;
  }
  private suave(x: number, y: number, anden = false) { const p = this.plan.terrain.parches.find((q) => q.en(x, y) !== undefined); return p ? (p.alza ?? 0) : anden ? Math.max(LIFT[BLOCK], LIFT[this.at(x, y)]) : LIFT[this.at(x, y)]; }
  at(x: number, y: number) {
    const c = Math.floor((x - this.plan.limits[0]) / FINE), r = Math.floor((y - this.plan.limits[1]) / FINE);
    return c < 0 || r < 0 || c >= this.columns || r >= this.rows ? WATER : this.surface[r * this.columns + c];
  }
  /** Saca un círculo de los edificios. Devuelve el punto corregido y la normal del choque. Sin `cajas`, quien llama se cuida de vehículos y verjas con su propia forma. */
  resolve(x: number, y: number, radius: number, feet: number, cajas = true): { x: number; y: number; hit?: Point } {
    let hit: Point | undefined;
    for (let pass = 0; pass < 3; pass++) {
      let moved = false;
      for (const i of this.cells.get(Math.floor(x / CELL) * 8192 + Math.floor(y / CELL)) ?? []) {
        const { ring, top, base } = this.colliders[i];
        if (top < feet + SALTO || (base !== undefined && feet < base)) continue;
        let best = Infinity, nx = 0, ny = 0, within = false;
        for (let k = 0, j = ring.length - 1; k < ring.length; j = k++) {
          const [ax, ay] = ring[j], [bx, by] = ring[k], dx = bx - ax, dy = by - ay;
          const t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1))), ox = x - ax - dx * t, oy = y - ay - dy * t, d = Math.hypot(ox, oy);
          if (d < best) { best = d; nx = ox / (d || 1); ny = oy / (d || 1); }
          if (by > y !== ay > y && x < ((ax - bx) * (y - by)) / (ay - by) + bx) within = !within;
        }
        if (!within && best >= radius) continue;
        const push = within ? best + radius : radius - best, sign = within ? -1 : 1;
        x += nx * push * sign; y += ny * push * sign; hit = [nx * sign, ny * sign]; moved = true;
      }
      if (cajas) for (const cosas of [this.bultos, this.cajas]) for (const b of cosas) { if (feet > b.z + b.alto - 0.3 || feet + 1.7 < b.z) continue; const e = empuje(b, x, y, radius * 0.9); if (!e) continue; const l = Math.hypot(...e) || 1; x += e[0]; y += e[1]; hit = [e[0] / l, e[1] / l]; moved = true; }
      for (const lista of [this.obstacles, this.fijos, this.vivos, this.gente]) for (const [ox, oy, r] of lista) { const dx = x - ox, dy = y - oy, d = Math.hypot(dx, dy), gap = r + radius * 0.8; if (d >= gap) continue; const nx = d ? dx / d : 1, ny = d ? dy / d : 0; x = ox + nx * gap; y = oy + ny * gap; hit = [nx, ny]; moved = true; }
      if (!moved) break;
    }
    return { x, y, hit };
  }
  /** Cielo raso sobre un punto, si está bajo techo. Con `z`, el primero que queda por encima de esa altura: en un edificio hay uno por piso. */
  raso(x: number, y: number, z?: number) { if (z === undefined) return this.techos.find((t) => inside([x, y], t.ring))?.z; let r: number | undefined; for (const t of this.techos) if (t.z > z + 1.2 && (r === undefined || t.z < r) && inside([x, y], t.ring)) r = t.z; return r; }
  /** Bajo un techo sin paredes, como el de una estación o una plaza de mercado, sigue llegando la luz de la calle. */
  encerrado(x: number, y: number) { return this.techos.some((t) => !t.abierto && inside([x, y], t.ring)); }
  /** Altura del techo sobre un punto, o −∞ si está despejado. Con `z`, no cuenta lo que quede por encima de un paso. */
  roof(x: number, y: number, z = Infinity) {
    let top = -Infinity;
    for (const i of this.cells.get(Math.floor(x / CELL) * 8192 + Math.floor(y / CELL)) ?? []) {
      const { ring, top: t, base } = this.colliders[i]; if (t <= top || (base !== undefined && z < base)) continue;
      let within = false;
      for (let k = 0, j = ring.length - 1; k < ring.length; j = k++) if (ring[k][1] > y !== ring[j][1] > y && x < ((ring[j][0] - ring[k][0]) * (y - ring[k][1])) / (ring[j][1] - ring[k][1]) + ring[k][0]) within = !within;
      if (within) top = t;
    }
    return top;
  }
  /** Punto libre más cercano, de preferencia sobre calle. */
  free(x: number, y: number, radius = 2): Point {
    for (const wanted of [STREET, -1]) for (let r = 0; r < 160; r += 3) for (let a = 0; a < 360; a += Math.max(12, 220 / (r + 1))) {
      const px = x + r * Math.cos((a * Math.PI) / 180), py = y + r * Math.sin((a * Math.PI) / 180), s = this.at(px, py);
      if (s === WATER || (wanted >= 0 && s !== wanted && !losa(s))) continue;
      const q = this.resolve(px, py, radius, this.piso(px, py)); if (!q.hit) return [px, py];
    }
    return [x, y];
  }
}
