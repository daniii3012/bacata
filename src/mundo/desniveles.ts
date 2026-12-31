// Vías hundidas: por dónde bajan, qué tan hondo van y qué puentes les pasan por encima.
// Es solo cuentas, sin dibujo: lo usan el suelo, el tránsito, quien maneja y las pruebas.
import { cruces, trozo, type Cruces } from './cruces.ts';
import { Path, type Avenue, type Point, type Ring } from './plano.ts';

export type FuenteDesnivel = { id: string; nombre: string; fondo: number; entrada: number; salida: number; tramos: { via: string; de: number; a?: number }[]; puentes?: { nombre: string; via: string; d: number; ancho: number; pie?: boolean }[] };
/** `borde` es donde acaba el asfalto de abajo; `medio`, donde empieza el andén de arriba. */
export type Tramo = { via: Avenue; path: Path; de: number; a: number; desde: number; borde: number; medio: number };
/** Puente: el pedazo de camino que cruza, su medio ancho con andenes y lo que ocupa la calzada. */
export type Tablero = { nombre: string; path: Path; de: number; a: number; medio: number; calzada: number; propio: boolean; pie: boolean };
export type Punto = { x: number; y: number; dx: number; dy: number };
export type Ubicado = { tramo: Tramo; s: number; lado: number; h: number };
type Relieve = { height(x: number, y: number): number };
type Mapa = { avenues: Avenue[]; terrain: Relieve; desniveles?: FuenteDesnivel[] };

/** Carriles por sentido y dónde empiezan, contando desde el eje. */
export function calzada(a: Avenue) { const inicio = a.tipo === 'troncal' ? 7.6 : a.ancho >= 20 ? 1.2 : 0, carriles = Math.max(1, Math.floor((a.ancho / 2 - inicio - 1.6) / 3.3)); return { inicio, carriles, borde: inicio + carriles * 3.3 + 0.35 }; }
/** Como `sample`, pero sigue derecho si se pasa de las puntas. */
export function punto(path: Path, d: number): Punto { const s = path.sample(d), extra = d - Math.max(0, Math.min(path.length, d)); return { x: s.x + s.dx * extra, y: s.y + s.dy * extra, dx: s.dx, dy: s.dy }; }
/** Baja y sube con curvas suaves en las puntas y pendiente pareja en la mitad. */
const rampa = (t: number) => { const c = 0.22, m = 1 / (1 - c); if (t <= 0) return 0; if (t >= 1) return 1; if (t < c) return (m * t * t) / (2 * c); if (t > 1 - c) return 1 - (m * (1 - t) ** 2) / (2 * c); return m * (t - c / 2); };

export const MURO = 1.5, LOSA = 1, CARTELA = 0.62, ACERA = 2.1, PASO = 4;
export class Desnivel {
  readonly tramos: Tramo[] = []; readonly tableros: Tablero[] = []; readonly largo: number; readonly fuente: FuenteDesnivel;
  private eje: number[] = []; private caja: [number, number, number, number]; private t: Relieve;
  constructor(f: FuenteDesnivel, mapa: Mapa) {
    this.fuente = f; this.t = mapa.terrain; let desde = 0;
    for (const r of f.tramos) { const via = mapa.avenues.find((a) => a.id === r.via)!, entero = new Path(via.line), a = Math.min(entero.length, r.a ?? entero.length), path = new Path(trozo(entero, r.de, a)); this.tramos.push({ via, path, de: r.de, a, desde, borde: calzada(via).borde, medio: via.ancho / 2 }); desde += path.length; }
    this.largo = desde;
    // Rasante: el relieve del eje, alisado para que no se sientan los quiebres de la malla.
    const crudo = Array.from({ length: Math.ceil(this.largo / PASO) + 1 }, (_, i) => { const p = this.en(Math.min(this.largo, i * PASO)); return this.t.height(p.x, p.y); });
    this.eje = crudo.map((z, i) => { let suma = 0, n = 0; for (let k = Math.max(0, i - 4); k <= Math.min(crudo.length - 1, i + 4); k++) { suma += crudo[k]; n++; } const lejos = Math.min(1, Math.min(i, crudo.length - 1 - i) / 4); return z + (suma / n - z) * lejos; });
    const borde = this.tramos.flatMap((r) => r.path.line), xs = borde.map((p) => p[0]), ys = borde.map((p) => p[1]), m = Math.max(...this.tramos.map((r) => r.medio)) + 4; this.caja = [Math.min(...xs) - m, Math.min(...ys) - m, Math.max(...xs) + m, Math.max(...ys) + m];
    this.puentes(mapa.avenues);
  }
  /** Punto del eje a `s` metros de la entrada. */
  en(s: number): Punto & { tramo: Tramo } { const r = this.tramo(s); return { ...punto(r.path, s - r.desde), tramo: r }; }
  tramo(s: number) { let r = this.tramos[0]; for (const o of this.tramos) if (s >= o.desde) r = o; return r; }
  /** Cuánto va hundida la calzada. */
  hondo(s: number) { const f = this.fuente; return f.fondo * Math.min(rampa(s / f.entrada), rampa((this.largo - s) / f.salida)); }
  /** Altura de la calzada de abajo. */
  rasante(s: number) { const k = Math.max(0, Math.min(this.eje.length - 1.001, s / PASO)), i = Math.floor(k); return this.eje[i] + (this.eje[i + 1] - this.eje[i]) * (k - i) - this.hondo(s); }
  /** Rasante a `d` metros del comienzo de una de sus avenidas, si ahí va hundida. */
  deVia(id: string, d: number) { const r = this.tramos.find((o) => o.via.id === id); return r && d >= r.de && d <= r.a ? this.rasante(r.desde + d - r.de) : undefined; }
  ubica(x: number, y: number): Ubicado | undefined {
    const [x0, y0, x1, y1] = this.caja; if (x < x0 || y < y0 || x > x1 || y > y1) return;
    let mejor: Ubicado | undefined, cerca = Infinity;
    for (const r of this.tramos) {
      const n = r.path.nearest(x, y); if (n.distance > r.medio || n.distance >= cerca) continue;
      const p = r.path.sample(n.where), lado = (x - p.x) * p.dy - (y - p.y) * p.dx, largo = (x - p.x) * p.dx + (y - p.y) * p.dy, s = r.desde + n.where;
      // Más allá de la punta ya no hay zanja; en las uniones entre tramos se perdona la cuña.
      if (Math.abs(largo) > 0.05 && (s < 0.1 || s > this.largo - 0.1 || Math.abs(largo) > 6)) continue;
      cerca = n.distance; mejor = { tramo: r, s, lado, h: this.hondo(s) };
    }
    return mejor;
  }
  /** Altura del corte en un punto: calzada, muro bajo y talud hasta el andén. */
  corte(u: Ubicado, x: number, y: number) {
    const base = this.rasante(u.s), l = Math.abs(u.lado), { borde, medio } = u.tramo; if (l <= borde + 0.3) return base;
    const g = this.t.height(x, y), pie = base + Math.min(u.h, MURO), k = Math.min(1, (l - borde - 0.3) / Math.max(0.1, medio - 0.7 - borde - 0.3)); return Math.min(g, pie + (g - pie) * k);
  }
  /** Puente que tapa un punto. `lado` y `d` van sobre el camino del puente. */
  tablero(x: number, y: number, margen = 0) {
    for (const t of this.tableros) { const n = t.path.nearest(x, y), p = punto(t.path, n.where), largo = (x - p.x) * p.dx + (y - p.y) * p.dy, d = n.where + largo, lado = (x - p.x) * p.dy - (y - p.y) * p.dx; if (d >= t.de - margen && d <= t.a + margen && Math.abs(lado) <= t.medio + margen) return { t, d, lado }; }
    return undefined;
  }
  /** Grueso del puente: más delgado en la mitad de la luz, más hondo en los apoyos. */
  grueso(u: { lado: number; tramo: Tramo }) { const b = u.tramo.borde, x = Math.min(1, Math.abs(u.lado) / b); return LOSA + CARTELA * (b > 10 ? (2 * x - 1) ** 2 : x * x); }
  private puentes(avenidas: Avenue[]) {
    const propias = new Set(this.tramos.map((r) => r.via.id));
    for (const a of avenidas) {
      if (propias.has(a.id) || a.tipo === 'sendero') continue;
      const path = new Path(a.line), n = Math.ceil(path.length); let de = -1;
      for (let i = 0; i <= n; i++) {
        const p = path.sample(i), u = this.ubica(p.x, p.y), dentro = !!u && u.h > 0.3; if (dentro && de < 0) de = i;
        if (de >= 0 && (!dentro || i === n)) {
          // En diagonal, una esquina del puente llega al vacío después que la otra: se alarga hasta que las dos pisen firme.
          const ancho = a.ancho / 2 + ACERA, hueco = (d: number) => [-1, -0.5, 0.5, 1].some((k) => { const s = punto(path, d), u = this.ubica(s.x + s.dy * ancho * k, s.y - s.dx * ancho * k); return !!u && u.h > 0.3; });
          let a0 = de === 0 ? -1.6 : de - 1, a1 = dentro ? path.length + 1.6 : i + 1; if (de > 0) while (a0 > 0 && de - a0 < 40 && hueco(a0)) a0 -= 1; if (!dentro) while (a1 < path.length && a1 - i < 40 && hueco(a1)) a1 += 1;
          this.tableros.push({ nombre: a.nombre, path, de: a0, a: a1, medio: a.ancho / 2 + ACERA, calzada: a.tipo === 'peatonal' ? 0 : a.ancho / 2, propio: false, pie: a.tipo === 'peatonal' }); de = -1; }
      }
    }
    for (const q of this.fuente.puentes ?? []) { const r = this.tramos.find((o) => o.via.id === q.via)!, p = r.path.sample(q.d - r.de), m = r.medio + 1, path = new Path([[p.x - p.dy * m, p.y + p.dx * m], [p.x + p.dy * m, p.y - p.dx * m]] as Ring); this.tableros.push({ nombre: q.nombre, path, de: 0, a: path.length, medio: q.ancho / 2, calzada: q.pie ? 0 : q.ancho / 2 - ACERA, propio: true, pie: !!q.pie }); }
  }
  /** Contorno del hueco en la calle, `adentro` metros más angosto que la avenida. */
  hueco(adentro = 0): Ring {
    const lado = (w: number): Point[] => this.tramos.flatMap((r) => { const m = r.path.at, d = [0, ...m.slice(1, -1), r.path.length]; return d.map((k): Point => { const p = r.path.sample(k), q = r.path.sample(Math.max(0, k - 0.05)), dx = p.dx + q.dx, dy = p.dy + q.dy, l = Math.hypot(dx, dy) || 1, o = w * (r.medio - adentro); return [p.x + (dy / l) * o, p.y - (dx / l) * o]; }); });
    return [...lado(1), ...lado(-1).reverse()];
  }
  /** Pedazos de avenida tan hundidos que lo que cruza pasa por encima. */
  get hondas() { return this.tramos.map((r) => { let de = Infinity, a = -Infinity; for (let d = r.de; d <= r.a; d += 1) if (this.hondo(r.desde + d - r.de) > 3) { de = Math.min(de, d); a = Math.max(a, d); } return { via: r.via.id, de: de - 1, a: a + 1 }; }); }
}

const hechos = new WeakMap<Avenue[], Desnivel[]>();
export function desniveles(mapa: Mapa): Desnivel[] { let d = hechos.get(mapa.avenues); if (!d) hechos.set(mapa.avenues, (d = (mapa.desniveles ?? []).map((f) => new Desnivel(f, mapa)))); return d; }
/** Los cruces a nivel: los que tienen puente no llevan semáforo. */
export const crucesDe = (mapa: Mapa): Cruces => cruces(mapa.avenues, desniveles(mapa).flatMap((d) => d.hondas));
