// Dónde va cada estación de TransMilenio: por qué eje corre, dónde empieza su rampa y cuánto ocupa. Lo usan la estación, el viaducto del metro y los buses.
import { CEBRA } from './cruces.ts';
import { crucesDe } from './desniveles.ts';
import { Path, type Plan, type Point } from './plano.ts';

/** Largos desde el pie de la rampa hacia adentro: rampa, entrada, primer vagón, puente descubierto y segundo vagón. */
export const RAMPA = 9.3, ENTRADA = 5, UNO = 24, PUENTE = 6, DOS = 28, FIN = -(RAMPA + ENTRADA + UNO + PUENTE + DOS), CENTRO_PUENTE = -(RAMPA + ENTRADA + UNO + PUENTE / 2);
/** Centro de cada vagón, para que los buses sepan dónde parar. */
export const VAGONES = [-(RAMPA + ENTRADA + UNO / 2), -(RAMPA + ENTRADA + UNO + PUENTE + DOS / 2)];
export type Sitio = { nombre: string; linea: string; /** Avenida, si corre por una. */ id: string; eje: Path; ancho: number; /** Pie de la rampa en metros del eje, y hacia dónde queda la calle por la que se entra. */ pie: number; w: 1 | -1; /** No hay cruce cerca: la cebra la pone la estación. */ cebra: boolean };
const hechos = new WeakMap<Plan, Sitio[]>();
export function estacionesDeBus(plan: Plan): Sitio[] {
  const ya = hechos.get(plan); if (ya) return ya; const red = crucesDe(plan);
  const lista = plan.stations.filter((s) => s.tipo === 'bus').map((s): Sitio => {
    const g = (s.giro * Math.PI) / 180, D: Point = [Math.sin(g), Math.cos(g)]; let eje: Path | undefined, id = '', ancho = 0;
    for (const a of plan.avenues) { if (a.tipo === 'sendero' || a.ancho <= ancho) continue; const p = new Path(a.line), q = p.nearest(...s.pos); if (q.distance > 5) continue; const v = p.sample(q.where); if (Math.abs(v.dx * D[0] + v.dy * D[1]) > 0.9) { eje = p; id = a.id; ancho = a.ancho; } }
    if (!eje) eje = new Path([[s.pos[0] - D[0] * 90, s.pos[1] - D[1] * 90], [s.pos[0] + D[0] * 90, s.pos[1] + D[1] * 90]]);
    const u0 = eje.nearest(...s.pos).where; let w: 1 | -1 = 1, pie = u0 + 35.5, cebra = true, cerca = 62;
    for (const c of red.pasos.get(id) ?? []) { const adelante = c.de - u0, atras = u0 - c.a; if (adelante > 0 && adelante < cerca) { cerca = adelante; w = 1; pie = c.de - CEBRA - 2.4; cebra = false; } if (atras > 0 && atras < cerca) { cerca = atras; w = -1; pie = c.a + CEBRA + 2.4; cebra = false; } }
    return { nombre: s.nombre, linea: s.linea, id, eje, ancho, pie, w, cebra };
  });
  hechos.set(plan, lista); return lista;
}
