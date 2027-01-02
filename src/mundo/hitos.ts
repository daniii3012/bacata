// Los hitos que se arman con piezas propias, juntos: así la ciudad los trata a todos igual.
import { CARMEN } from './carmen.ts';
import { ESTACION } from './estacion-baja.ts';
import { siembraDe, situar, type Hito } from './hito.ts';
import { LOURDES } from './lourdes.ts';
import { MUSEO } from './museo-oro.ts';
import { PALACIO } from './palacio.ts';
import { PANOPTICO } from './panoptico.ts';
import { inside, type Plan, type Point, type Ring } from './plano.ts';
import { SANTA_BARBARA } from './santa-barbara.ts';
import { SANTANDER } from './santander.ts';
import { TORRES_PARQUE } from './torres-parque.ts';
import { USAQUEN } from './usaquen.ts';
import { VICTORINO } from './victorino.ts';
import { VIRGILIO_BARCO } from './virgilio-barco.ts';
import { BANDERAS } from './banderas.ts';
import { VEINTE_JULIO } from './veinte-julio.ts';
import { CAMPIN } from './campin.ts';
import { GRAFFITI } from './graffiti.ts';
import { DORADO, TORRE } from './dorado.ts';
import { MIRADOR } from './mirador.ts';
import { PLANETARIO } from './planetario.ts';
import { SALITRE } from './salitre.ts';

export const HITOS: Hito[] = [PALACIO, CARMEN, LOURDES, TORRES_PARQUE, ESTACION, MUSEO, SANTANDER, VICTORINO, PANOPTICO, USAQUEN, SANTA_BARBARA, VIRGILIO_BARCO, BANDERAS, VEINTE_JULIO, CAMPIN, SALITRE, GRAFFITI, DORADO, TORRE, MIRADOR, PLANETARIO];
const porId = new Map(HITOS.map((h) => [h.id, h]));
export const hitoDe = (id: string) => porId.get(id);
/** El lugar en cuyo lote está un punto. */
export const lugarEn = (plan: Plan, x: number, y: number) => plan.places.find((p) => { if (!p.planta) return false; const g = (p.giro * Math.PI) / 180, s = Math.sin(g), c = Math.cos(g), dx = x - p.pos[0], dy = y - p.pos[1]; return Math.abs(dx * c - dy * s) < p.planta[0] / 2 && Math.abs(dx * s + dy * c) < p.planta[1] / 2; });
/** Dónde y con qué rumbo arranca quien escoge este lugar en el mapa. */
export function llegadaDe(plan: Plan, id: string): { en: Point; rumbo: number } | undefined { const h = porId.get(id), s = h?.llegada && situar(plan, h); if (!s) return undefined; const [en, hacia] = h!.llegada!.map((p) => s.punto(...p)); return { en, rumbo: Math.atan2(hacia[0] - en[0], hacia[1] - en[1]) }; }
const enMundo = (plan: Plan, que: (h: Hito) => Ring[]) => HITOS.flatMap((h) => { const s = situar(plan, h); return s ? que(h).map((r) => r.map((p) => s.punto(...p))) : []; });
/** Los huecos de uno solo. */
export const huecosDe = (plan: Plan, id: string): Ring[] => { const h = hitoDe(id), s = h && situar(plan, h); return s ? h.huecos.map((r) => r.map((p) => s.punto(...p))) : []; };
export const huecosDeHitos = (plan: Plan) => enMundo(plan, (h) => h.huecos);
/** Lotes que traen todo su piso: ahí no va ni el pasto ni los senderos del parque que los rodea. */
export const lotesCalados = (plan: Plan) => enMundo(plan, (h) => (h.anden === 'calado' ? h.huecos : []));
export const siembraDeHitos = (plan: Plan) => HITOS.flatMap((h) => siembraDe(plan, h));
export const pradosDeHitos = (plan: Plan) => enMundo(plan, (h) => h.prados ?? []);
/** Dice si un punto cae en un cantero de los que quedan a ras del piso. */
export function cespedDeHitos(plan: Plan) { const r = enMundo(plan, (h) => h.cesped ?? []).map((ring) => ({ ring, x0: Math.min(...ring.map((p) => p[0])), x1: Math.max(...ring.map((p) => p[0])), y0: Math.min(...ring.map((p) => p[1])), y1: Math.max(...ring.map((p) => p[1])) })); return (x: number, y: number) => r.some((c) => x > c.x0 && x < c.x1 && y > c.y0 && y < c.y1 && inside([x, y], c.ring)); }
export const canterosDeHitos = (plan: Plan) => enMundo(plan, (h) => h.cesped ?? []);
/** Dice si en un punto puede crecer el monte: en lo construido, no. */
export const libreDeHitos = (plan: Plan) => { const r = enMundo(plan, (h) => h.claros ?? []); return (x: number, y: number) => !r.some((o) => inside([x, y], o)); };
export const andableDeHitos = (plan: Plan) => enMundo(plan, (h) => h.andable);
