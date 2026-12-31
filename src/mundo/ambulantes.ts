// Vendedores de la calle: qué puesto va en cada andén, según el barrio. Lo consultan las piezas, los postes y los carros parqueados para no estorbarse.
import { dado, type Point, type Ring } from './lote.ts';
import type { Plan } from './plano.ts';

export type Puesto = { pieza: string; /** Metros a lo largo del costado `lado` de la manzana. */ d: number; lado: number; ancho: number; p: Point; mira: Point; /** Altura sobre el andén: los de la calzada van más abajo. */ z: number; calzada: boolean; tinte?: string; frena: [number, number, number][]; vende?: Point; compra?: Point; sombrilla?: Point };
/** Medio ancho, distancia del centro al sardinel y si se para en la calzada. */
const MEDIDAS: Record<string, [number, number, boolean?]> = { ofi_tintos: [0.53, 0.6], ofi_frutas: [0.8, 0.78], ofi_arepas: [0.68, 0.74], ofi_obleas: [0.53, 0.62], ofi_jugos: [0.7, 0.7], ofi_dulces: [0.5, 0.58], ofi_perros: [1.08, 0.86, true], ofi_flores: [1.02, 0.6], ofi_periodicos: [0.89, 0.55], ofi_plastico: [0.9, 0.72], ofi_libros: [1.2, 0.55], ofi_lustrabotas: [0.53, 0.66], ofi_verdulero: [1.18, 0.95, true], ofi_reciclaje: [1.26, 1.05, true], ofi_bultos: [0.76, 0.5], ofi_basura: [0.62, 0.4], ofi_guacales: [0.5, 0.52] };
type Oferta = [string, number][];
const COMUN: Oferta = [['tintos', 4], ['arepas', 3], ['dulces', 3], ['frutas', 2], ['obleas', 1], ['jugos', 2], ['perros', 2]];
const OFERTA: Record<string, Oferta> = {
  'san-victorino': [['plastico', 6], ['tintos', 3], ['dulces', 2], ['jugos', 3], ['arepas', 2], ['frutas', 2], ['obleas', 1]], paloquemao: [['flores', 5], ['verdulero', 4], ['frutas', 4], ['guacales', 4], ['bultos', 4], ['tintos', 2], ['jugos', 1]], restrepo: [['lustrabotas', 3], ['tintos', 3], ['plastico', 3], ['arepas', 2], ['jugos', 2], ['dulces', 2]],
  martires: [['tintos', 4], ['reciclaje', 3], ['arepas', 2], ['bultos', 2], ['plastico', 2], ['verdulero', 1]], talleres: [['tintos', 4], ['perros', 2], ['arepas', 2], ['reciclaje', 2]], republicano: [['lustrabotas', 3], ['periodicos', 3], ['tintos', 3], ['libros', 2], ['obleas', 2], ['dulces', 3], ['plastico', 2], ['flores', 1]],
  torres: [['periodicos', 3], ['tintos', 4], ['dulces', 3], ['lustrabotas', 1], ['obleas', 2], ['perros', 2], ['libros', 1], ['jugos', 2]], popular: [['arepas', 3], ['verdulero', 3], ['perros', 3], ['frutas', 2], ['reciclaje', 2], ['guacales', 1], ['tintos', 1]], casa: [['arepas', 2], ['verdulero', 2], ['perros', 2], ['reciclaje', 1], ['flores', 1]], inglesa: [['tintos', 2], ['flores', 2], ['obleas', 1], ['dulces', 1]],
};
/** Ganas de vender por costado de manzana. */
const GANAS: Record<string, number> = { comercio: 0.8, republicano: 0.62, torres: 0.55, popular: 0.2, casa: 0.07, inglesa: 0.05 };
const TINTES: Record<string, string[]> = { ofi_silla: ['#c23a2b'], ofi_reciclaje: ['#7a5a3a'] }, VIVOS = ['#c4372c', '#1f7f8c', '#d99a26', '#2f7a4a', '#c8577a', '#2f5d9c'];
const area = (r: Ring) => r.reduce((s, p, i) => { const q = r[(i + 1) % r.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) / 2;

const hechos = new WeakMap<Plan, Map<number, Puesto[]>>();
/** Los puestos de una manzana. `calle` dice si un punto cae en calzada de barrio, por donde se puede parar una zorra. */
export function ambulantes(plan: Plan, index: number, calle: (x: number, y: number) => boolean): Puesto[] {
  const ya = hechos.get(plan) ?? hechos.set(plan, new Map()).get(plan)!, antes = ya.get(index); if (antes) return antes; const out: Puesto[] = []; ya.set(index, out);
  const b = plan.blocks[index], D = plan.districts[b.district], ganas = GANAS[D.tipologia]; if (!ganas || b.autor || b.orilla) return out; const azar = dado(`ambulantes ${index}`), oferta = OFERTA[D.id] ?? OFERTA[D.tipologia] ?? COMUN, raw = b.rings[0], ring: Ring = area(raw) > 0 ? raw : [...raw].reverse();
  const saca = (l: Oferta) => { let r = azar() * l.reduce((s, [, n]) => s + n, 0); for (const [k, n] of l) if ((r -= n) < 0) return `ofi_${k}`; return `ofi_${l[0][0]}`; };
  ring.forEach((a, lado) => {
    const c = ring[(lado + 1) % ring.length], L = Math.hypot(c[0] - a[0], c[1] - a[1]); if (L < 20) return; const ux = (c[0] - a[0]) / L, uy = (c[1] - a[1]) / L, en = (d: number, f: number): Point => [a[0] + ux * d + uy * f, a[1] + uy * d - ux * f], postes = L > 14 ? Array.from({ length: Math.max(1, Math.round(L / 27)) }, (_, k, n = Math.max(1, Math.round(L / 27))) => ((k + 0.5) * L) / n) : [];
    for (let d = 10.5 + azar() * 4; d < L - 10; d += 6.5 + azar() * 13) {
      if (azar() > ganas) continue; const pieza = saca(oferta), [w, dentro, puedeCalle] = MEDIDAS[pieza], calzada = !!puedeCalle && calle(...en(d, 1.1)) && calle(...en(d, 4)); if (puedeCalle && !calzada) continue; if (!calzada && postes.some((p) => Math.abs(p - d) < w + 0.4)) d += w + 0.9; if (d > L - 9.5) break;
      const f = calzada ? dentro : -dentro, p = en(d, f), vende = !['ofi_bultos', 'ofi_guacales', 'ofi_basura'].includes(pieza), lado2 = azar() < 0.5 ? -1 : 1, de = calzada ? dentro - 1.35 : -dentro - 0.95, compra = vende && azar() < 0.38 ? en(d - lado2 * 0.3, de) : undefined;
      out.push({ pieza, d, lado, ancho: w, p, mira: en(d, f - 6), z: calzada ? -0.13 : 0, calzada, tinte: TINTES[pieza]?.[0] ?? VIVOS[Math.floor(azar() * VIVOS.length)], frena: (w > 0.75 ? [-w / 2, w / 2] : [0]).map((x) => [...en(d + x, f), Math.min(0.62, w > 0.75 ? w * 0.55 : w)] as [number, number, number]), vende: vende ? (pieza === 'ofi_lustrabotas' ? en(d, f - 0.95) : en(d + lado2 * (w + 0.32), f)) : undefined, compra: pieza === 'ofi_lustrabotas' ? undefined : compra, sombrilla: !calzada && ['ofi_arepas', 'ofi_obleas'].includes(pieza) && azar() < 0.55 ? en(d - lado2 * (w + 0.3), f) : undefined });
    }
    // Bolsas de basura al pie de un poste, donde el camión las recoge.
    for (const p of postes) if (azar() < ganas * 0.22 && !out.some((s) => s.lado === lado && Math.abs(s.d - p - 0.95) < s.ancho + 0.8)) out.push({ pieza: 'ofi_basura', d: p + 0.95, lado, ancho: 0.62, p: en(p + 0.95, -0.42), mira: en(p + 0.95, -6), z: 0, calzada: false, frena: [[...en(p + 0.95, -0.42), 0.45]] });
  });
  return out;
}
