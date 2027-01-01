// Cruces de avenidas: dónde se encuentran, qué pedazo de cada vía queda adentro y a quién le toca pasar.
import { Path, type Avenue, type Point, type Ring } from './plano.ts';

/** Pedazo de una avenida que queda dentro de un cruce, en metros desde el comienzo de su trazado. */
export type Paso = { cruce: number; turno: number; de: number; a: number; /** Dónde pasa de verdad otra vía; entre uno y otro sigue el separador. */ huecos: [number, number][] };
/** `turno` son los segundos que tiene cada vía, contando lo que tarda en vaciarse el cruce. */
export type Cruce = { x: number; y: number; turnos: number; turno: number; desfase: number; /** Segundos en verde, si no son los de siempre. */ verde?: number };
export type Cruces = { lista: Cruce[]; pasos: Map<string, Paso[]> };
/** Dónde para la trompa y dónde va la cebra, contando desde el borde del cruce. */
export const PARE = 5.8, LINEA = 5.1, CEBRA = 2.5;
const VERDE = 13, VERDE_ANILLO = 24, AMARILLO = 2.6, DESPEJE = 2.6;

const hechos = new WeakMap<Avenue[], Cruces>();
/** `hondas` son los pedazos hundidos de cada vía: ahí se cruza por puente y no hay turno. */
export function cruces(avenidas: Avenue[], hondas: { via: string; de: number; a: number }[] = []): Cruces {
  const ya = hechos.get(avenidas); if (ya) return ya;
  const vias = avenidas.filter((a) => !['rural', 'sendero', 'peatonal'].includes(a.tipo)), caminos = new Map(vias.map((a) => [a.id, new Path(a.line)]));
  type Toque = { x: number; y: number; ramas: { id: string; d: number; medio: number }[]; /** Dar la vuelta a una glorieta es más largo que cruzar derecho. */ rodea?: boolean };
  const toques: Toque[] = [];
  vias.forEach((a, i) => vias.slice(i + 1).forEach((b) => {
    for (let k = 1; k < a.line.length; k++) for (let l = 1; l < b.line.length; l++) {
      const [p, q, r, s] = [a.line[k - 1], a.line[k], b.line[l - 1], b.line[l]], d = (q[0] - p[0]) * (s[1] - r[1]) - (q[1] - p[1]) * (s[0] - r[0]); if (Math.abs(d) < 1e-6) continue;
      const u = ((r[0] - p[0]) * (s[1] - r[1]) - (r[1] - p[1]) * (s[0] - r[0])) / d, v = ((r[0] - p[0]) * (q[1] - p[1]) - (r[1] - p[1]) * (q[0] - p[0])) / d; if (u < 0 || u > 1 || v < 0 || v > 1) continue;
      const m = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.hypot(s[0] - r[0], s[1] - r[1]), seno = Math.max(0.35, Math.abs(d) / (m * n)), coseno = Math.sqrt(1 - Math.min(1, seno * seno)), medio = (propia: number, otra: number) => (otra / 2 + (propia / 2) * coseno) / seno;
      const ramas = [{ id: a.id, d: caminos.get(a.id)!.at[k - 1] + m * u, medio: medio(a.ancho, b.ancho) }, { id: b.id, d: caminos.get(b.id)!.at[l - 1] + n * v, medio: medio(b.ancho, a.ancho) }];
      const redondel = [a, b].flatMap((v) => v.glorietas ?? []).find((g) => Math.hypot(g.x - p[0] - (q[0] - p[0]) * u, g.y - p[1] - (q[1] - p[1]) * u) < 4); if (redondel) for (const r of ramas) r.medio = redondel.radio + 0.5;
      if (ramas.some((r) => hondas.some((h) => h.via === r.id && r.d >= h.de && r.d <= h.a))) continue;
      // Si una empieza donde la otra acaba y siguen derecho, es la misma calle con otro nombre.
      const punta = ramas.every((r) => { const l = caminos.get(r.id)!.length; return r.d < 1 || r.d > l - 1; }), fuera = (o: number) => { const r = ramas[o], c = caminos.get(r.id)!, s = c.sample(r.d), w = r.d < 1 ? 1 : -1; return [s.dx * w, s.dy * w]; };
      if (punta) { const [f, g] = [fuera(0), fuera(1)]; if (f[0] * g[0] + f[1] * g[1] < -0.5) continue; }
      toques.push({ x: p[0] + (q[0] - p[0]) * u, y: p[1] + (q[1] - p[1]) * u, ramas, rodea: !!redondel });
    }
  }));
  // Los toques muy cercanos son un mismo cruce: si no, alguien quedaría parado en la mitad del vecino.
  const padre = toques.map((_, i) => i), raiz = (i: number): number => (padre[i] === i ? i : (padre[i] = raiz(padre[i])));
  toques.forEach((p, i) => toques.slice(0, i).forEach((q, j) => { if (Math.hypot(p.x - q.x, p.y - q.y) < 32) padre[raiz(i)] = raiz(j); }));
  const porVia = new Map<string, { i: number; de: number; a: number }[]>(); toques.forEach((t, i) => { for (const r of t.ramas) (porVia.get(r.id) ?? porVia.set(r.id, []).get(r.id)!).push({ i, de: r.d - r.medio, a: r.d + r.medio }); });
  for (const lista of porVia.values()) { lista.sort((p, q) => p.de - q.de); for (let k = 1; k < lista.length; k++) if (lista[k].de - lista[k - 1].a < 2 * PARE + 6) padre[raiz(lista[k].i)] = raiz(lista[k - 1].i); }
  const grupos = new Map<number, Toque[]>(); toques.forEach((t, i) => { const r = raiz(i); (grupos.get(r) ?? grupos.set(r, []).get(r)!).push(t); });
  const lista: Cruce[] = [], pasos = new Map<string, Paso[]>();
  for (const grupo of grupos.values()) {
    const x = grupo.reduce((s, t) => s + t.x, 0) / grupo.length, y = grupo.reduce((s, t) => s + t.y, 0) / grupo.length, ids = [...new Set(grupo.flatMap((t) => t.ramas.map((r) => r.id)))], cruce = lista.length; let largo = 0;
    ids.forEach((id, turno) => {
      const huecos: [number, number][] = []; for (const [de, a] of grupo.flatMap((t) => t.ramas.filter((o) => o.id === id)).map((o): [number, number] => [o.d - o.medio, o.d + o.medio]).sort((p, q) => p[0] - q[0])) { const u = huecos[huecos.length - 1]; if (u && de - u[1] < 9) u[1] = Math.max(u[1], a); else huecos.push([de, a]); }
      const de = huecos[0][0], a = huecos[huecos.length - 1][1]; largo = Math.max(largo, a - de); (pasos.get(id) ?? pasos.set(id, []).get(id)!).push({ cruce, turno, de, a, huecos });
    });
    const rodea = grupo.some((t) => t.rodea), turno = (rodea ? VERDE_ANILLO : VERDE) + AMARILLO + DESPEJE + (rodea ? /* Un articulado que alcanzó el último amarillo termina de dar la vuelta antes de que la otra vía llegue al anillo, cuatro segundos después de arrancar. */ (largo * 1.3 + 2 * PARE + 20) / 8 - 4 : Math.max(0, largo - 45) / 11); lista.push({ x, y, turnos: ids.length, turno, desfase: Math.abs(Math.sin(x * 12.9 + y * 7.3) * 4375.5) % (turno * ids.length), ...(rodea ? { verde: VERDE_ANILLO } : {}) });
  }
  for (const p of pasos.values()) p.sort((q, r) => q.de - r.de);
  const todo = { lista, pasos }; hechos.set(avenidas, todo); return todo;
}
/** 0 sigue, 1 amarillo, 2 pare. */
export function luz(c: Cruce, turno: number, reloj: number): 0 | 1 | 2 {
  if (c.turnos < 2) return 0;
  const t = (reloj + c.desfase) % (c.turno * c.turnos), mio = t - turno * c.turno, verde = c.verde ?? VERDE;
  return mio < 0 || mio >= verde + AMARILLO ? 2 : mio < verde ? 0 : 1;
}
/** Un pedazo del camino, con sus quiebres. */
export function trozo(path: Path, desde: number, hasta: number): Ring {
  const p = path.sample(desde), q = path.sample(hasta), medio = path.line.filter((_, i) => path.at[i] > desde + 0.05 && path.at[i] < hasta - 0.05);
  return [[p.x, p.y], ...medio, [q.x, q.y]] as Point[];
}
/** Lo que queda de una avenida al quitarle los cruces. */
export function libres(path: Path, pasos: Paso[] = []): [number, number][] {
  const out: [number, number][] = []; let desde = 0;
  for (const [de, a] of pasos.flatMap((p) => p.huecos)) { if (de - desde > 1) out.push([desde, de]); desde = Math.max(desde, a); }
  if (path.length - desde > 1) out.push([desde, path.length]); return out;
}
