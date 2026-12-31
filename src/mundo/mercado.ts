// Plazas de mercado: cuántas naves caben en cada predio y qué puesto va en cada sitio. No dibuja nada.
import type { Place, Plan } from './plano.ts';
import { nivelar, sitioDe, type Sitio } from './torres.ts';

/** Corabastos es otra cosa: bodegas de mayorista, no una plaza de barrio. */
export const esPlaza = (p: Place) => p.categoria === 'mercado' && !!p.planta && p.id !== 'corabastos';
/** Nave de doce metros, con el pasillo por la mitad. */
export const NAVE = 12;
const MEZCLAS = [['frutas', 'hierbas granos', 'artesanias'], ['flores', 'pescado', 'verduras'], ['quesos granos', 'cocina', 'mesa_larga'], ['carnes', 'jugos', 'hierbas quesos'], ['frutas', 'verduras', 'persiana']], PLATOS = ['ajiaco', 'bandeja', 'caldo', 'lechona'];
/** `x` de lado a lado y `f` hacia la calle; `giro` en grados. */
export type Apoyo = { pieza: string; x: number; f: number; z: number; giro: number };
export type Puesto = Apoyo & { /** Lado del pasillo. */ s: 1 | -1 };
export type Plaza = Sitio & { ejes: number[]; puertas: number[]; calles: number[]; medio: number; inicio: number; prof: number; apoyos: Apoyo[]; puestos: Puesto[]; columnas: [number, number][]; muros: [number, number, number, number][] };

const hechas = new WeakMap<Plan, Plaza[]>();
export function plazas(plan: Plan): Plaza[] {
  const ya = hechas.get(plan); if (ya) return ya;
  const lista = plan.places.filter(esPlaza).map((p): Plaza => {
    const s = sitioDe(plan, p), n = Math.floor(s.ancho / NAVE), medio = (n * NAVE) / 2, prof = Math.floor((s.fondo - 7) / 3) * 3, inicio = Math.min(2, s.fondo - 6 - prof), ejes = Array.from({ length: n }, (_, i) => -medio + 6 + NAVE * i), puertas = ejes.filter((x) => [0, 6, 24, 30].includes(Math.abs(x)) && (Math.abs(x) !== 30 || n > 7)), calles: number[] = [], apoyos: Apoyo[] = [], puestos: Puesto[] = [], columnas: [number, number][] = [], muros: Plaza['muros'] = [];
    for (let y = 3; y < prof - 1; y += 12) calles.push(y); if (calles[calles.length - 1] < prof - 3) calles.push(prof - 3); const hilera: number[] = []; for (let y = 0; y <= prof; y += 6) hilera.push(y); if (hilera[hilera.length - 1] !== prof) hilera.push(prof);
    const pon = (pieza: string, x: number, y: number, z = 0, giro = 0): Apoyo => { const a = { pieza, x, f: -inicio - y, z, giro }; apoyos.push(a); return a; };
    for (let j = 0; j < prof / 3; j++) { for (let i = 0; i < n * 4; i++) pon('mer_piso', -medio + 3 * i + 1.5, j * 3); for (const x of ejes) pon('mer_techo', x, j * 3, 5); for (const k of [-1, 1]) pon('mer_muro', k * medio, j * 3 + 1.5, 0, k * 90); }
    for (const y of hilera) { for (const x of ejes) pon('mer_cercha', x, y, 5); for (let i = 0; i <= n; i++) { pon('mer_columna', -medio + i * NAVE, y); columnas.push([-medio + i * NAVE, -inicio - y]); } }
    for (const [y, giro] of [[0, 0], [prof, 180]] as const) { for (const x of puertas) pon('mer_portada', x, y + (giro ? 0.388 : -0.388), 0, giro); for (let i = 0; i < n * 4; i++) { const x = -medio + 1.5 + i * 3; if (puertas.some((u) => Math.abs(x - u) <= 3)) continue; pon('mer_muro', x, y, 0, giro); const u = muros[muros.length - 1], f = -inicio - y; if (u && u[2] < f && u[3] > f && Math.abs(u[1] - (x - 1.5)) < 0.01) u[1] = x + 1.5; else muros.push([x - 1.5, x + 1.5, f - 0.18, f + 0.18]); } for (const x of puertas) for (const k of [-1, 1]) muros.push([x + Math.min(k * 2.12, k * 3), x + Math.max(k * 2.12, k * 3), -inicio - y - 0.3, -inicio - y + 0.3]); }
    for (const k of [-1, 1]) muros.push([k * medio - 0.18, k * medio + 0.18, -inicio - prof, -inicio]);
    ejes.forEach((x, i) => { for (let j = 0; j + 1 < calles.length; j++) for (const s of [-1, 1] as const) {
      const a = calles[j], b = calles[j + 1], fila = x === ejes[n >> 1] && !j ? (s < 0 ? ['frutas', 'verduras', 'artesanias'] : ['flores', 'cocina', 'pescado']) : MEZCLAS[(i * 2 + j + (s > 0 ? 1 : 0)) % MEZCLAS.length];
      for (let k = 0; k < Math.floor((b - a - 3) / 3); k++) { const par = fila[k].split(' '); par.forEach((clave, l) => {
        const y = a + 1.5 + 3 * k + ((l + 0.5) * 3) / par.length; if (clave !== 'mesa_larga') { puestos.push({ ...pon(`mer_${clave}`, x + s * (clave === 'persiana' ? 1.332 : 1.2), y, 0, -90 * s), s }); return; }
        puestos.push({ ...pon('mer_mesa_larga', x + s * 1.61, y, 0, -90 * s), s }); PLATOS.forEach((plato, h) => { const u = [-0.9, -0.34, 0.34, 0.9][h]; pon(`mer_plato_${plato}`, x + s * 1.61, y + u, 0.801, -90 * s); pon('mer_butaca', x + s * 2.36, y + u); });
      }); }
    } });
    { const x = -medio + 3; pon('mer_descargue', x, prof + 3.13, 0, 180); muros.push([x - 3, x + 3, -inicio - prof - 4, -inicio - prof - 0.4]); pon('ofi_guacales', x + 0.755, prof + 1.38, 0.568); pon('ofi_bultos', x - 0.714, prof + 2.002, 0.568); }
    return { ...s, ejes, puertas, calles, medio, inicio, prof, apoyos, puestos, columnas, muros };
  });
  hechas.set(plan, lista); nivelar(plan, lista, 0.6); return lista;
}
