// Los hitos que se arman con piezas propias, juntos: así la ciudad los trata a todos igual.
import { CARMEN } from './carmen.ts';
import { siembraDe, situar, type Hito } from './hito.ts';
import { LOURDES } from './lourdes.ts';
import { PALACIO } from './palacio.ts';
import type { Plan, Ring } from './plano.ts';

export const HITOS: Hito[] = [PALACIO, CARMEN, LOURDES];
const porId = new Map(HITOS.map((h) => [h.id, h]));
export const hitoDe = (id: string) => porId.get(id);
const enMundo = (plan: Plan, que: (h: Hito) => Ring[]) => HITOS.flatMap((h) => { const s = situar(plan, h); return s ? que(h).map((r) => r.map((p) => s.punto(...p))) : []; });
export const huecosDeHitos = (plan: Plan) => enMundo(plan, (h) => h.huecos);
export const siembraDeHitos = (plan: Plan) => HITOS.flatMap((h) => siembraDe(plan, h));
export const andableDeHitos = (plan: Plan) => enMundo(plan, (h) => h.andable);
