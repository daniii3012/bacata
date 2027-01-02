// Un hito es un lugar que se levanta con piezas propias: su frente, sus pisos, lo que estorba y por dónde pasea la gente.
// Todo va en metros de su propio frente: `x` a la derecha de quien lo mira y `f` hacia esa persona. No dibuja nada.
import type { Species, Spot } from '../arte/arboles.ts';
import type { Plan, Point, Ring } from './plano.ts';

export type Tope = { ring: Ring; top: number; base?: number };
export type Crudo = (x: number, f: number) => number;
export type Sitio = { z: number; F: Point; U: Point; punto(x: number, f: number): Point; local(p: Point): Point };
/** Cuerpo sencillo para la carta: x0, x1, f0, f1, alto, color, desde qué altura y color del techo. */
export type Bulto = [x0: number, x1: number, f0: number, f1: number, alto: number, color: string, z?: number, techo?: string];
/** Cuerpo de planta libre: contorno, tope, color, desde qué altura y color del techo. */
export type Prisma = [planta: Ring, tope: number, color: string, z: number, techo?: string];
export type Hito = {
  id: string; /** Hacia dónde da el frente, antes del giro del lote. */ mira: 'sur' | 'occidente' | 'oriente'; /** Dónde queda, cuando no es un lugar de la lista. */ lote?: { pos: Point; giro: number }; /** Dónde arranca quien empieza aquí y hacia qué punto mira. Sin esto arranca en el centro del lote. */ llegada?: [en: Point, mira: Point]; /** Del centro del lote al centro del frente. */ corre: number; frente: number;
  /** Altura de la cota cero. `crudo` da el terreno bajo un punto del frente. */ cota(crudo: (x: number, f: number) => number): number;
  /** Círculo que lo encierra, para descartar rápido. */ centro: Point; radio: number;
  /** Piso hecho a mano sobre la cota cero. Con `loma`, solo manda donde queda por encima de la losa de la plaza, que va esos metros sobre el terreno. `crudo` da el terreno contado desde la misma cota. */
  pisos: { loma?: number; en(x: number, f: number, crudo: Crudo): number | undefined }[];
  /** Lo que se pisa por encima de eso: pisos altos y escaleras entre ellos, todas las alturas de un punto. */ altos?(x: number, f: number): number[];
  topes(): Tope[]; /** Donde la loma pasaría por encima del piso. */ huecos: Ring[]; andable: Ring[]; rondas: Ring[]; bultos: Bulto[]; /** Lo mismo para plantas que no son cajas. */ prismas?: Prisma[]; /** Jardín propio pegado al terreno. */ prados?: Ring[]; /** Canteros con pasto a ras del piso del hito. */ cesped?: Ring[]; /** Donde el bosque del cerro no siembra nada. */ claros?: Ring[];
  /** Macizos que se ven cuando las piezas ya no se dibujan: van metidos detrás de ellas. */ macizos?: Prisma[];
  /** El barrio le pone su andén alrededor. */ anden?: boolean | /** También abierto en los huecos, para pisos más bajos que la acera. */ 'calado'; /** Árboles y matas propios, con su especie y cuánto se levanta su tierra. */ siembra?: [x: number, f: number, talla: number, especie: Species, alza?: number, /** La altura va contada desde la cota cero, no desde el terreno. */ fija?: boolean][];
};

export const caja = (x0: number, x1: number, f0: number, f1: number): Ring => [[Math.min(x0, x1), Math.min(f0, f1)], [Math.max(x0, x1), Math.min(f0, f1)], [Math.max(x0, x1), Math.max(f0, f1)], [Math.min(x0, x1), Math.max(f0, f1)]];
export const rueda = (x: number, f: number, r: number, n = 10): Ring => Array.from({ length: n }, (_, i): Point => [x + r * Math.cos((i * 2 * Math.PI) / n), f + r * Math.sin((i * 2 * Math.PI) / n)]);
/** Lista de estorbos que se va llenando. */
export function estorbos() {
  const out: Tope[] = [], echar = (ring: Ring, top: number, base?: number) => { out.push({ ring, top, ...(base === undefined ? {} : { base }) }); };
  return { out, pon: (x0: number, x1: number, f0: number, f1: number, top: number, base?: number) => echar(caja(x0, x1, f0, f1), top, base), redondo: (x: number, f: number, r: number, top: number, base?: number) => echar(rueda(x, f, r), top, base), anillo: echar };
}

const hechos = new WeakMap<object, Map<string, Sitio>>();
export function situar(plan: Plan, h: Hito): Sitio | undefined {
  const l = h.lote ?? plan.places.find((p) => p.id === h.id); if (!l) return undefined; const suyos = hechos.get(plan) ?? hechos.set(plan, new Map()).get(plan)!, ya = suyos.get(h.id); if (ya) return ya;
  const g = (l.giro * Math.PI) / 180, F: Point = h.mira === 'sur' ? [-Math.sin(g), -Math.cos(g)] : h.mira === 'occidente' ? [-Math.cos(g), Math.sin(g)] : [Math.cos(g), -Math.sin(g)], U: Point = [-F[1], F[0]], cx = l.pos[0] + U[0] * h.corre + F[0] * h.frente, cy = l.pos[1] + U[1] * h.corre + F[1] * h.frente;
  const punto = (x: number, f: number): Point => [cx + U[0] * x + F[0] * f, cy + U[1] * x + F[1] * f];
  const s: Sitio = { z: h.cota((x, f) => plan.terrain.crudo(...punto(x, f))), F, U, punto, local: ([x, y]) => [(x - cx) * U[0] + (y - cy) * U[1], (x - cx) * F[0] + (y - cy) * F[1]] };
  suyos.set(h.id, s); return s;
}
export const topesEn = (s: Sitio, h: Hito): Tope[] => h.topes().map((t) => ({ ring: t.ring.map((p) => s.punto(...p)), top: s.z + t.top, ...(t.base === undefined ? {} : { base: s.z + t.base }) }));
/** Altura del piso propio del hito en un punto de su frente, contando la losa de afuera cuando manda ella. */
export function pisoDe(h: Hito, x: number, f: number, losa = -Infinity, crudo: Crudo = () => 0) { for (const p of h.pisos) { const v = p.en(x, f, crudo); if (v !== undefined && (p.loma === undefined || v > losa)) return v; } return undefined; }

/** Lo sembrado, en su lugar del mundo. */
export const siembraDe = (plan: Plan, h: Hito): Spot[] => { const s = situar(plan, h); return s ? (h.siembra ?? []).map(([x, f, size, kind, alza, fija]) => { const p = s.punto(x, f); return { x: p[0], y: p[1], size, kind, ...(alza ? { z: (fija ? s.z : plan.terrain.crudo(...p)) + alza } : {}) }; }) : []; };

/** Pone sus pisos en el terreno y sus estorbos en la lista. */
export function asentar(plan: Plan, h: Hito, colliders: Tope[]) {
  const s = situar(plan, h); if (!s) return; const t = plan.terrain, [cx, cy] = s.punto(...h.centro), r = h.radio; colliders.push(...topesEn(s, h)); const crudo: Crudo = (x, f) => t.crudo(...s.punto(x, f)) - s.z;
  if (h.altos) t.altos.push((x, y) => (Math.abs(x - cx) > r || Math.abs(y - cy) > r ? [] : h.altos!(...s.local([x, y])).map((z) => s.z + z)));
  for (const { loma, en } of h.pisos) t.parches.push({ alza: loma ?? 0, obra: true, en(x, y) { if (Math.abs(x - cx) > r || Math.abs(y - cy) > r) return undefined; const v = en(...s.local([x, y]), crudo); if (v === undefined) return undefined; const z = s.z + v - (loma ?? 0); return loma === undefined || z > t.crudo(x, y) ? z : undefined; } });
}
