// Casas de barrio: asienta cada casa a nivel de su calle y decide pisos, vanos, materiales y terraza. No dibuja nada.
import { cubierta } from './cubierta.ts';
import { agrupar, limpiar, type Manzana } from './colonial.ts';
import { alBorde, dado, dentro, type Point, type Ring } from './lote.ts';
import type { Building, Plan } from './plano.ts';
import { traits } from './rasgos.ts';

const TIPOS = ['popular', 'ladera', 'casa'] as const; export type Tipo = (typeof TIPOS)[number];
export const esDeBarrio = (tipologia: string): tipologia is Tipo => (TIPOS as readonly string[]).includes(tipologia);
/** Grueso de la placa entre pisos y letreros que hay pintados: los primeros son de tienda de víveres. */
export const PLACA = 0.152, LETREROS = 18, DE_TIENDA = 7;
/** Hueco que deja cada pieza en el muro y hondura que necesita detrás. */
export const HUECOS: Record<string, [number, number, number]> = { bar_ventana: [1.5, 1.2, 0.2], bar_ventana_corrediza: [1.5, 1.2, 0.22], bar_ventana_larga: [2.4, 1.2, 0.22], bar_puerta: [0.95, 2.35, 0.2], bar_puerta_reja: [0.95, 2.35, 0.2], bar_garaje: [2.7, 2.35, 0.26], bar_tienda: [2.4, 2.5, 1.56], bar_persiana: [2.4, 2.5, 0.22] };
const ANTEPECHO = 0.93;

export type Color = [number, number, number];
export type Muro = { mat: 'panete' | 'ladrillo' | 'bloque' | 'enchape' | 'estuco' | 'concreto' | 'cocido'; tinte: Color | string };
export type Vano = { x: number; z: number; ancho: number; alto: number; hondo: number; pieza: string; reja?: string; /** Solo el hueco: la pieza trae sus propios lados y su fondo. */ hueco?: boolean };
export type Lado = { a: Point; b: Point; largo: number; clase: 'calle' | 'patio' | 'medianera'; vanos: Vano[] };
/** Un piso de la casa: el de la calle es el 0 y los negativos asoman por la parte baja de la loma. */
export type Planta = { nivel: number; z0: number; z1: number; anillo: Ring; lados: Lado[]; muro: Muro };
/** Algo que se apoya en la casa: `x` corre por el lado, `f` sale hacia la calle y `z` sube desde el piso de la casa. */
export type Cosa = { pieza: string; nivel: number; lado: number; x: number; z: number; f: number; giro?: number; escala?: [number, number, number] };
export type Remate = 'antepecho' | 'calado' | 'varillas' | 'lamina' | 'teja';
export type Casa = { id: string; tipo: Tipo; piso: number; h: number; pisos: number; alto: number; vuelo: number; plantas: Planta[]; principal: number; pintura: string; culata: Muro; remate: Remate; cosas: Cosa[]; /** Cuarto de la escalera en la terraza: centro y medio lado. */ cuarto?: { p: Point; r: number }; aviso?: { x: number; z: number; n: number }; tienda?: { x: number; z: number }; /** Muros del patio: lado, fondo, pie y altura sobre el piso de la casa. */ patio?: { lado: number; hondo: number; z0: number; z1: number; /** Cotas del suelo en una malla de tres por tres paños. */ suelo: number[][] }; semilla: number };

export const largo = (a: Point, b: Point) => Math.hypot(b[0] - a[0], b[1] - a[1]);
/** Punto a `x` metros de `a` hacia `b` y `f` metros hacia afuera. */
export const en = (a: Point, b: Point, x: number, f: number): Point => { const l = largo(a, b), ux = (b[0] - a[0]) / l, uy = (b[1] - a[1]) / l; return [a[0] + ux * x + uy * f, a[1] + uy * x - ux * f]; };
/** Corre cada lado de un contorno hacia afuera la distancia que le toque, con las esquinas otra vez cerradas. */
export function desplazar(r: Ring, d: number[]): Ring {
  const n = r.map((a, i) => { const b = r[(i + 1) % r.length], l = largo(a, b); return [(b[1] - a[1]) / l, -(b[0] - a[0]) / l]; });
  return r.map((p, i): Point => { const h = (i + r.length - 1) % r.length, [ax, ay] = n[h], [bx, by] = n[i], det = ax * by - ay * bx; if (Math.abs(det) < 0.3) return [p[0] + (ax * d[h] + bx * d[i]) / 2, p[1] + (ay * d[h] + by * d[i]) / 2]; return [p[0] + (d[h] * by - d[i] * ay) / det, p[1] + (ax * d[i] - bx * d[h]) / det]; });
}

/** Lado por donde se entra y altura del piso: el de la calle más plana, sin enterrar la casa ni dejarla volando. */
export function asiento(anillo: Ring, manzana: Ring, suelo: (x: number, y: number) => number, salto = 3.4): { calles: number[]; principal: number; piso: number; pareja: boolean } {
  let mejor = { principal: 0, piso: 0, nota: Infinity, pareja: true }; const calles: number[] = [];
  const mide = (i: number, castigo: number) => { const a = anillo[i], b = anillo[(i + 1) % anillo.length], l = largo(a, b), z = [0.05, 0.28, 0.5, 0.72, 0.95].map((k) => suelo(...en(a, b, k * l, 0.45))), bajo = Math.min(...z), alto = Math.max(...z), nota = (alto - bajo) * 1.5 - Math.min(l, 9) * 0.12 + (l < 3.2 ? 3 : 0) + castigo; if (nota < mejor.nota) mejor = { principal: i, nota, piso: Math.max(bajo, alto - 0.9) + 0.04, pareja: alto - bajo < 0.3 }; };
  anillo.forEach((a, i) => { const b = anillo[(i + 1) % anillo.length], l = largo(a, b); if (l > 1.2 && !dentro(en(a, b, l / 2, salto), manzana)) { calles.push(i); mide(i, 0); } });
  if (!calles.length) anillo.forEach((_, i) => mide(i, 0)); return { calles, principal: mejor.principal, piso: mejor.piso, pareja: mejor.pareja };
}

export type Vecindario = { manzanas: Manzana[]; casas: Set<number> };
const hechos = new WeakMap<Plan, Vecindario>(), ALZA = 0.14;
/** Entrada con escalón: la llevan algunas casas de calle plana. */
const conEscalon = (b: { tint: number }, pareja: boolean) => pareja && b.tint > 0.74;
/** Hasta dónde hay que asomarse desde el muro para ver la calle: andén más antejardín de cada tipo de casa que se levanta de cerca. */
export const SALTO: Record<string, number> = { popular: 3.4, ladera: 3.4, casa: 3.4, inglesa: 5.7, ladrillo: 5.2, 'ladrillo-ladera': 7.2, comercio: 3.4 };
/** Qué da a la calle, qué pega contra el vecino y qué queda hacia el patio. */
export const clasesDe = (anillo: Ring, otros: Ring[], calles: number[]): Lado['clase'][] => anillo.map((a, i) => { const c = anillo[(i + 1) % anillo.length], l = largo(a, c); let pared = 0; for (let s = 0; s < 7; s++) if (otros.some((r) => dentro(en(a, c, ((s + 0.5) / 7) * l, 0.6), r))) pared++; return pared > 3 ? 'medianera' : calles.includes(i) ? 'calle' : 'patio'; });
/** Si el techo mira de punta a la calle y hay ancho para un ala, ese extremo se recuesta hasta que el hastial se vea. */
const culataDe = (r: Ring, i: number) => { const a = r[i], c = r[(i + 1) % r.length], l = largo(a, c); return [0.8, 0.5, 0.25, 0].find((k) => { const t = cubierta(r, 0.85, k); return t.faldon(i, en(a, c, l / 2, -1)) - t.faldon(i, en(a, c, l / 2, 0)) < (l < 6.4 ? 7 : 1.3); }) ?? 0; };
export const area = (r: Ring) => Math.abs(r.reduce((s, p, i) => { const q = r[(i + 1) % r.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0)) / 2;
/** Lo que se retira de la calle el último piso de un edificio de ladrillo. */
export const RETIRO = 2.1;
/** Contorno del último piso, retirado de la calle. Nada si el edificio es bajo o no da el espacio. */
export function aticoDe(anillo: Ring, calles: number[], alto: number): Ring | undefined {
  if (alto <= 14) return undefined; const r = desplazar(anillo, anillo.map((_, i) => (calles.includes(i) ? -RETIRO : 0))), n = r.length;
  for (let i = 0; i < n; i++) { const a = anillo[i], b = anillo[(i + 1) % n], c = r[i], d = r[(i + 1) % n]; if ((b[0] - a[0]) * (d[0] - c[0]) + (b[1] - a[1]) * (d[1] - c[1]) <= 0 || largo(c, d) < 2.4) return undefined; } return area(r) > area(anillo) * 0.5 && r.every((p) => dentro(p, anillo) || alBorde(p, anillo).d < 0.05) ? r : undefined;
}
/** Manzanas de barrio del plano. La primera vez que se piden, asientan sus casas a nivel de la calle. */
export function vecindario(plan: Plan): Vecindario {
  const ya = hechos.get(plan); if (ya) return ya; const D = plan.districts, t = plan.terrain, suelo = (x: number, y: number) => t.height(x, y) + ALZA, casas = new Set<number>();
  const manzanas = agrupar(plan.blocks.map((b) => ({ ring: b.rings[0], barrio: D[b.district].id, tipologia: D[b.district].tipologia, autor: b.autor })), plan.buildings.map((b) => ({ ...b, barrio: D[b.district].id })), (k) => k in SALTO).filter((m) => m.edificios.length);
  for (const m of manzanas) for (const i of m.edificios) { const b = plan.buildings[i], r = limpiar(b.ring), s = asiento(r, m.ring, suelo, SALTO[m.tipologia]), barrio = esDeBarrio(m.tipologia); casas.add(i); if (m.tipologia === 'inglesa') { b.height = Math.min(b.height, 9.3); b.culata = culataDe(r, s.principal); } if (m.tipologia.startsWith('ladrillo')) b.atico = aticoDe(r, s.calles, b.height); b.pie = Math.min(...r.flatMap((p, k) => { const q = r[(k + 1) % r.length]; return [t.height(...p), t.height((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)]; }), s.piso); b.base = s.piso + (barrio && conEscalon(b, s.pareja) ? 0.3 : 0); if (!barrio) continue; const calles = s.calles.map((k) => r[k]); b.culatas = (p) => !calles.some((c) => c[0] === p[0] && c[1] === p[1]); }
  for (const m of manzanas) if (esDeBarrio(m.tipologia)) repartirPatios(m, plan.buildings, suelo);
  const v = { manzanas, casas }; hechos.set(plan, v); return v;
}
/** Esquinas del patio de una casa, empezando por el muro de la casa. */
export const contornoPatio = (b: Building): Ring | undefined => { if (!b.patio) return undefined; const r = limpiar(b.ring), p = r[b.patio.lado], q = r[(b.patio.lado + 1) % r.length], l = largo(p, q); return [en(p, q, l, 0), en(p, q, 0, 0), en(p, q, 0, b.patio.hondo), en(p, q, l, b.patio.hondo)]; };
/** El corazón de la manzana se reparte: cada casa toma un pedazo detrás, sin pisar el de otra ni salirse al andén. */
function repartirPatios(m: Manzana, edificios: Building[], suelo: (x: number, y: number) => number) {
  const anillos = m.edificios.map((i) => limpiar(edificios[i].ring)), tomados: Ring[] = [];
  m.edificios.forEach((i, n) => {
    const r = anillos[n], [x, y] = r[0], otros = [...anillos.filter((o, k) => k !== n && Math.abs(o[0][0] - x) < 40 && Math.abs(o[0][1] - y) < 40)], libre = (p: Point) => dentro(p, m.ring) && !otros.some((o) => dentro(p, o)) && !tomados.some((o) => dentro(p, o));
    let mejor: { lado: number; hondo: number; area: number } | undefined; r.forEach((a, lado) => {
      const b = r[(lado + 1) % r.length], l = largo(a, b); if (l < 2.6 || !libre(en(a, b, l / 2, 1.9))) return;
      for (const hondo of [5.4, 4.2, 3.1, 2.2]) { if (mejor && mejor.area >= l * hondo) break; let ok = true; for (const v of [0.12, 0.4, 0.7, 1]) for (const u of [0.02, 0.26, 0.5, 0.74, 0.98]) if (ok && !libre(en(a, b, u * l, v * hondo))) ok = false; if (!ok) continue; if ([0, 0.5, 1].some((u) => { const p = en(a, b, u * l, hondo); return alBorde(p, m.ring).d < 2.55 || alBorde(en(a, b, u * l, 0.4), m.ring).d < 2.55; })) continue; const z = [[0, 0.3], [l, 0.3], [0, hondo], [l, hondo]].map(([u, v]) => suelo(...en(a, b, u, v))); if (Math.max(...z) - Math.min(...z) > 1.5) continue; mejor = { lado, hondo, area: l * hondo }; break; }
    });
    if (mejor) { const b = edificios[i]; b.patio = { lado: mejor.lado, hondo: mejor.hondo }; tomados.push(contornoPatio(b)!); }
  });
}

const PINTURAS = ['#286b68', '#863c32', '#253d59', '#2f2f33', '#ddd6c4', '#3f6b3f', '#7a4a2a', '#b98a2f', '#563044', '#3c5f80'], ENCHAPES = ['#bfd9cd', '#e6dcc0', '#d8a98c', '#9fb7c4', '#e9e4d4', '#b5654c', '#8fae94', '#cdbfae'], VIVOS = ['#d98845', '#f2d993', '#aad1dc', '#d9786a', '#9fc09a', '#e6c04f', '#7fa3c4', '#e8d8c4', '#c98fa6'], ARCILLA = ['#fef5eb', '#f3e2d2', '#ffeadb'];
const REJAS = ['bar_reja_rombos', 'bar_reja_volutas', 'bar_reja_sol', 'bar_reja_volada'];
const MEZCLA: Record<Tipo, { vuelo: number; tienda: number; garaje: number; local: number; balcon: number; crudo: number; remates: [Remate, number][] }> = {
  popular: { vuelo: 0.72, tienda: 0.13, garaje: 0.3, local: 0.09, balcon: 0.3, crudo: 0.24, remates: [['varillas', 0.34], ['calado', 0.18], ['antepecho', 0.4], ['lamina', 0.08]] },
  ladera: { vuelo: 0.5, tienda: 0.1, garaje: 0.08, local: 0.04, balcon: 0.18, crudo: 0.3, remates: [['varillas', 0.36], ['lamina', 0.36], ['antepecho', 0.2], ['calado', 0.08]] },
  casa: { vuelo: 0.42, tienda: 0.06, garaje: 0.62, local: 0.05, balcon: 0.42, crudo: 0.05, remates: [['antepecho', 0.72], ['calado', 0.28]] },
};

/** Ladrillo visto: la textura ya trae su color y el tinte solo la acerca al tono que se ve de lejos. */
const alLadrillo = (c: Color): Color => { const base = [0.381, 0.115, 0.06], r = c.map((v, i) => v / base[i]), m = Math.max(...r); return r.map((v) => 0.55 + 0.45 * (v / m)) as Color; };

/** Decide una casa. `otros` son los contornos vecinos y `suelo` el andén en coordenadas del mundo. */
export function casaDe(id: string, b: Building, tipo: Tipo, m: Manzana, otros: Ring[], suelo: (x: number, y: number) => number): Casa | undefined {
  const anillo = limpiar(b.ring); if (anillo.length < 3) return undefined; const k = MEZCLA[tipo], rasgos = traits(b, tipo), azar = dado(`barrio ${id} ${b.tint}`), uno = <T,>(l: readonly T[]) => l[Math.floor(azar() * l.length)], semilla = azar();
  const { calles, principal, pareja } = asiento(anillo, m.ring, suelo), piso = b.base, pisos = Math.max(1, Math.round(b.height / 2.8)), h = b.height / pisos, escalon = conEscalon(b, pareja), n = anillo.length;
  const clases = clasesDe(anillo, otros, calles), esquina = clases.filter((c, i) => c === 'calle' && largo(anillo[i], anillo[(i + 1) % n]) > 3).length > 1;
  const vuelo = pisos > 1 && azar() < k.vuelo ? 0.45 + azar() * 0.17 : 0, abajo = desplazar(anillo, clases.map((c) => (c === 'medianera' ? -0.015 : 0))), arriba = vuelo ? desplazar(anillo, clases.map((c) => (c === 'medianera' ? -0.015 : c === 'calle' ? vuelo : 0))) : abajo;
  const lados = (r: Ring): Lado[] => r.map((a, i) => { const c = r[(i + 1) % n]; return { a, b: c, largo: largo(a, c), clase: clases[i], vanos: [] }; }), altura = (l: Lado, x: number) => suelo(...en(l.a, l.b, x, 0.4)) - piso;
  /** Lo más bajo y lo más alto que queda la calle frente a un hueco. */
  const calle = (l: Lado, x: number, w: number) => { const z = [x - w / 2, x, x + w / 2].map((v) => altura(l, v)); return [Math.min(...z), Math.max(...z)]; };
  const poner = (l: Lado, pieza: string, x: number, z: number, reja?: string) => { const [ancho, alto, hondo] = HUECOS[pieza]; l.vanos.push({ x, z, ancho, alto, hondo, pieza, ...(reja ? { reja } : {}) }); };

  // Materiales: el tono grande sale de los rasgos, que son los que se ven de lejos.
  const crudo = (): Muro => ({ mat: azar() < 0.72 ? 'bloque' : 'ladrillo', tinte: uno(ARCILLA) }), vista: Muro = rasgos.plaster ? { mat: 'panete', tinte: rasgos.wall as Color } : { mat: azar() < (tipo === 'casa' ? 0 : 0.34) ? 'bloque' : 'ladrillo', tinte: alLadrillo(rasgos.wall as Color) }, q0 = azar();
  const primero: Muro = q0 < (tipo === 'ladera' ? 0.16 : 0.34) ? { mat: 'enchape', tinte: uno(ENCHAPES) } : q0 < (rasgos.plaster ? 0.56 : 0.66) ? { mat: 'panete', tinte: uno(VIVOS) } : vista, sinTerminar = pisos > 1 && azar() < k.crudo, ultimo = sinTerminar ? crudo() : vista, culata = crudo(), pintura = uno(PINTURAS), reja = uno(REJAS), cristal = azar() < (tipo === 'casa' ? 0.62 : 0.36) ? 'bar_ventana_corrediza' : 'bar_ventana', modulo = 2.15 + azar() * 1.05;

  // Primer piso del frente: puerta, tienda o garaje y ventanas, en el orden que mejor se acomode a la calle.
  const base = lados(abajo), frente = base[principal], L = frente.largo, cosas: Cosa[] = []; let aviso: Casa['aviso'], tienda: Casa['tienda'];
  { const suerte = azar(), t = k.tienda * (esquina ? 2.3 : 1); let grande = escalon || L < 4.3 ? undefined : suerte < t ? 'bar_tienda' : suerte < t + k.local ? 'bar_persiana' : suerte < t + k.local + k.garaje && L > 4.5 ? 'bar_garaje' : undefined; const puerta = azar() < 0.42 ? 'bar_puerta_reja' : 'bar_puerta', cuantas = azar() < 0.2 ? 1 : 9, ancha = tipo === 'casa' && azar() < 0.6;
    for (let vuelta = 0; vuelta < 2; vuelta++) {
      const items = L > 1.3 ? [puerta] : []; if (grande) items.push(grande); let resto = L - items.reduce((s, p) => s + HUECOS[p][0] + 0.34, 0.34); for (let c = 0; c < cuantas && resto > 1.84; c++) { const p = ancha && resto > 2.74 ? 'bar_ventana_larga' : cristal; items.push(p); resto -= HUECOS[p][0] + 0.34; }
      let mejor: { nota: number; van: [string, number, number, number][] } | undefined;
      for (let intento = 0; intento < 6; intento++) { const orden = [...items]; for (let i = orden.length - 1; i > 0; i--) { const j = Math.floor(azar() * (i + 1)); [orden[i], orden[j]] = [orden[j], orden[i]]; } const aire = (L - orden.reduce((s, p) => s + HUECOS[p][0], 0)) / (orden.length + 1); let x = 0, nota = 0; const van = orden.map((p): [string, number, number, number] => { x += aire + HUECOS[p][0] / 2; const c = x, [lo, hi] = calle(frente, c, HUECOS[p][0]); x += HUECOS[p][0] / 2; nota += p.startsWith('bar_ventana') ? (hi > ANTEPECHO - 0.25 ? 1 : 0) : Math.max(0, hi - 0.12) * 12 + Math.max(0, -lo - (escalon ? 0.45 : 0.2)) * 5; return [p, c, lo, hi]; }); if (!mejor || nota < mejor.nota - 0.01) mejor = { nota, van }; }
      if (grande && mejor!.nota > 1.4) { grande = undefined; continue; }
      for (const [p, x, lo, hi] of mejor!.van) { if (p.startsWith('bar_ventana')) { if (hi < ANTEPECHO - 0.25) poner(frente, p, x, ANTEPECHO, p === 'bar_ventana_larga' ? 'bar_reja_larga' : reja); continue; } const z = Math.min(p === 'bar_tienda' || p === 'bar_persiana' ? h - PLACA - 2.52 : h - PLACA - 2.37, Math.max(0.01, hi + 0.01)); poner(frente, p, x, z); if (p === puerta && lo < z - 0.14 && lo > z - 0.75) cosas.push({ pieza: 'bar_umbral', nivel: 0, lado: principal, x, z: z - 0.307, f: 0 }); if (p === 'bar_tienda') { tienda = { x, z }; cosas.push({ pieza: 'bar_toldo', nivel: 0, lado: principal, x, z: z + 2.52, f: 0 }); } if (p === 'bar_tienda' || (p === 'bar_persiana' && azar() < 0.7)) aviso = { x, z: h + 0.43, n: p === 'bar_tienda' ? Math.floor(azar() * DE_TIENDA) : DE_TIENDA + Math.floor(azar() * (LETREROS - DE_TIENDA)) }; }
      break;
    } }
  /** Ventanas repartidas a lo largo de un lado. `ganas` es qué tan seguido se abre cada una. */
  const ventanas = (l: Lado, j: number, paso: number, ganas: number, rejas: number) => { const c = Math.min(Math.max(1, Math.round((l.largo - 0.5) / paso)), Math.floor((l.largo - 0.3) / 1.84)), z = j * h + ANTEPECHO; for (let i = 0; i < c; i++) { const x = ((i + 0.5) * l.largo) / c; if (azar() > ganas) continue; const larga = tipo === 'casa' && l.largo / c > 3 && semilla < 0.7, p = larga ? 'bar_ventana_larga' : cristal, [, hi] = calle(l, x, HUECOS[p][0]); if (hi < z - 0.25) poner(l, p, x, z, azar() < rejas ? (larga ? 'bar_reja_larga' : reja) : undefined); } };
  base.forEach((l, i) => { if (i !== principal && l.clase !== 'medianera') ventanas(l, 0, 3.1, l.clase === 'calle' ? 0.72 : 0.5, l.clase === 'calle' ? 1 : 0); });

  const plantas: Planta[] = [{ nivel: 0, z0: 0, z1: pisos > 1 ? h - PLACA : h, anillo: abajo, lados: base, muro: primero }];
  // Por la parte baja de la loma asoman pisos de más, en obra gris.
  const fondo = Math.min(...base.filter((l) => l.clase !== 'medianera').flatMap((l) => [0, 0.5, 1].map((u) => altura(l, u * l.largo))), 0), hondos = Math.min(5, Math.max(0, Math.ceil((-fondo - 0.7) / h))), sotano = crudo(); for (let j = 1; j <= hondos; j++) { const ls = lados(abajo); for (const l of ls) if (l.clase !== 'medianera') ventanas(l, -j, 3, 0.62, 0.3); plantas.unshift({ nivel: -j, z0: -j * h, z1: (1 - j) * h, anillo: abajo, lados: ls, muro: j === 1 && azar() < 0.4 ? primero : sotano }); }
  for (let j = 1; j < pisos; j++) {
    const ls = lados(arriba), f = ls[principal], muro = j === pisos - 1 ? ultimo : vista, z = j * h; let puerta: number | undefined;
    if (!(aviso && j === 1) && f.largo > 4.7 && azar() < k.balcon) { const c = Math.max(2, Math.round((f.largo - 0.5) / modulo)); puerta = ((Math.floor(azar() * c) + 0.5) * f.largo) / c; if (puerta < 1.4 || puerta > f.largo - 1.4) puerta = f.largo / 2; if (calle(f, puerta, 2.4)[1] > z - 1.9) puerta = undefined; else { poner(f, 'bar_puerta', puerta, z + 0.02); cosas.push({ pieza: 'bar_balcon', nivel: j, lado: principal, x: puerta, z, f: 0 }); } }
    ls.forEach((l, i) => { if (l.clase === 'medianera') return; const antes = l.vanos.length; ventanas(l, j, i === principal ? modulo : l.clase === 'calle' ? modulo + 0.7 : 3.2, l.clase === 'calle' ? (i === principal ? 1 : 0.82) : 0.6, i === principal && j === 1 ? 0.45 : 0.04); if (antes) l.vanos = l.vanos.filter((v, c) => c < antes || Math.abs(v.x - puerta!) > v.ancho / 2 + 0.7); });
    plantas.push({ nivel: j, z0: z, z1: j === pisos - 1 ? z + h : z + h - PLACA, anillo: arriba, lados: ls, muro });
  }

  // Lo que se le va pegando al frente: contadores, zócalo de baldosa, bajante y acometida.
  const alto = pisos * h, tapados = (alto: number) => { const out: Point[] = []; let x = 0; for (const v of frente.vanos.filter((q) => q.z < alto).sort((p, q) => p.x - q.x)) { if (v.x - v.ancho / 2 - x > 0.2) out.push([x, v.x - v.ancho / 2]); x = v.x + v.ancho / 2; } if (frente.largo - x > 0.2) out.push([x, frente.largo]); return out; }, vacios = tapados(2), pie = (x: number, w: number) => calle(frente, x, w)[0];
  if (primero.mat !== 'enchape' && azar() < 0.42) for (const [p, q] of tapados(0.5)) { const c = Math.max(1, Math.round((q - p) / 1.5)), w = (q - p) / c; for (let i = 0; i < c; i++) cosas.push({ pieza: 'bar_zocalo', nivel: 0, lado: principal, x: p + (i + 0.5) * w, z: pie(p + (i + 0.5) * w, w) - 0.02, f: 0, escala: [w / 1.5, 1, 1] }); }
  { const g = vacios.filter(([p, q]) => q - p > 1).sort((p, q) => q[1] - q[0] - p[1] + p[0])[0]; if (g && azar() < 0.75) { const x = (g[0] + g[1]) / 2; cosas.push({ pieza: 'bar_contadores', nivel: 0, lado: principal, x, z: calle(frente, x, 0.9)[1] + 0.42, f: 0 }); } }
  if (azar() < 0.55) { const alla = azar() < 0.5; for (const p of plantas) { if (p.nivel < 0) continue; const l = p.lados[principal], x = alla ? 0.15 : l.largo - 0.15; if (!l.vanos.some((v) => Math.abs(v.x - x) < v.ancho / 2 + 0.1)) cosas.push({ pieza: 'bar_bajante', nivel: p.nivel, lado: principal, x, z: p.nivel * h, f: 0, escala: [1, h / 2.8, 1] }); } }

  // Remate y terraza.
  let remate: Remate = 'teja'; if (b.roof !== 'teja') { let v = azar(); remate = k.remates[0][0]; for (const [r, peso] of k.remates) { remate = r; v -= peso; if (v < 0) break; } if (remate === 'lamina' && n !== 4) remate = 'antepecho'; }
  const f = lados(arriba)[principal], c: Point = [anillo.reduce((s, p) => s + p[0], 0) / n, anillo.reduce((s, p) => s + p[1], 0) / n]; let cuarto: Casa['cuarto'];
  if (azar() < 0.6) cosas.push({ pieza: 'bar_acometida', nivel: pisos - 1, lado: principal, x: azar() < 0.5 ? 0.5 : f.largo - 0.5, z: remate === 'teja' || remate === 'lamina' ? alto - 1.1 : alto, f: remate === 'teja' || remate === 'lamina' ? 0.04 : -0.26 });
  if (remate !== 'teja' && remate !== 'lamina') {
    const ocupado: { p: Point; r: number }[] = [], cabe = (p: Point, r: number) => dentro(p, arriba) && alBorde(p, arriba).d > r + 0.18 && ocupado.every((o) => Math.hypot(o.p[0] - p[0], o.p[1] - p[1]) > o.r + r), haciaCentro = (p: Point, u: number): Point => [c[0] + (p[0] - c[0]) * u, c[1] + (p[1] - c[1]) * u];
    /** Pasa un punto del mundo a metros por el frente y hacia adentro. */
    const alFrente = (p: Point): [number, number] => { const ux = (f.b[0] - f.a[0]) / f.largo, uy = (f.b[1] - f.a[1]) / f.largo, dx = p[0] - f.a[0], dy = p[1] - f.a[1]; return [dx * ux + dy * uy, dx * uy - dy * ux]; };
    const subir = (pieza: string, r: number, giro = 0, donde?: Point) => { for (let i = 0; i < 9; i++) { const p = i || !donde ? haciaCentro(uno(arriba), azar() * 0.72) : donde; if (!cabe(p, r)) continue; ocupado.push({ p, r }); const [x, z] = alFrente(p); cosas.push({ pieza, nivel: pisos - 1, lado: principal, x, z: alto, f: z, giro }); return p; } return undefined; };
    // El cuarto y el tanque van donde los tiene el volumen lejano.
    const { next } = rasgos; if (next() < 0.6 && b.roof === 'terraza') { const p = haciaCentro(anillo[0], 0.5); if (cabe(p, 1.35)) { cuarto = { p, r: 1.05 }; ocupado.push({ p, r: 1.5 }); } } if (next() < 0.45 || azar() < 0.4) subir('bar_tanque', 0.62, azar() * 6, haciaCentro(anillo[2 % n], 0.5));
    if (azar() < 0.34 && tipo !== 'casa') { const g = azar() < 0.5 ? 0 : Math.PI / 2, p = subir('bar_cubierta', 1.55, g); if (p && azar() < 0.7) { const [x, z] = alFrente(p); cosas.push({ pieza: 'bar_lavadero', nivel: pisos - 1, lado: principal, x, z: alto, f: z, giro: g }); } }
    if (azar() < (tipo === 'casa' ? 0.2 : 0.46)) subir('bar_ropa', 1.35, azar() < 0.5 ? 0 : Math.PI / 2); if (azar() < 0.4) subir('bar_antena', 0.4, azar() * 6);
    if (remate === 'varillas') arriba.forEach((a, i) => { const l = lados(arriba)[i], cada = l.largo > 5.2 ? [0.3, l.largo / 2] : [0.3]; if (l.largo > 1.4 && dentro(en(a, l.b, 0.3, -0.3), arriba)) for (const x of cada) cosas.push({ pieza: 'bar_varillas', nivel: pisos - 1, lado: i, x, z: alto, f: -0.24, giro: (azar() - 0.5) * 0.3 }); });
  }
  // El patio de atrás: muro de bloque, ropa, lavadero y matas.
  let patio: Casa['patio']; if (b.patio) {
    const { lado, hondo } = b.patio, l = base[lado], W = l.largo, z = (x: number, f: number) => suelo(...en(l.a, l.b, x, f)) - piso, cotas = [z(0, 0.2), z(W, 0.2), z(0, hondo), z(W, hondo)]; patio = { lado, hondo, z0: Math.min(...cotas) - 0.3, z1: Math.max(...cotas) + 1.75 + azar() * 0.5, suelo: [0, 1, 2, 3].map((j) => [0, 1, 2, 3].map((i) => z((W * i) / 3, (hondo * j) / 3))) };
    const pon = (pieza: string, x: number, f: number, giro = 0, escala?: [number, number, number]) => cosas.push({ pieza, nivel: 0, lado, x, z: z(x, f), f, giro, escala }); if (W > 3.6 && azar() < 0.55) pon('bar_ropa', W / 2, hondo * 0.62); if (azar() < 0.4) pon('bar_lavadero', W > 2.4 ? 0.95 + azar() * (W - 1.9) : W / 2, 0.62); if (azar() < 0.5) pon('macetas', W * (0.15 + azar() * 0.7), hondo - 0.55, azar() * 6); if (hondo > 3 && azar() < 0.16) { const e = 0.5 + azar() * 0.3; pon('arbol', W * (0.3 + azar() * 0.4), hondo * 0.6, azar() * 6, [e, e, e]); } if (hondo > 3 && W > 3.3 && azar() < 0.22) pon('bar_cubierta', W * 0.5, 1.4);
  }
  return { id, tipo, piso, h, pisos, alto, vuelo, plantas, principal, pintura, culata, remate, cosas, cuarto, aviso, tienda, patio, semilla };
}

/** Todas las casas de una manzana, de a una para poder repartir el trabajo entre cuadros. */
export function* casasDeBarrio(m: Manzana, edificios: Building[], suelo: (x: number, y: number) => number): Generator<Casa> {
  const anillos = m.edificios.map((i) => limpiar(edificios[i].ring)); for (const [n, i] of m.edificios.entries()) { const a = anillos[n], x = a[0][0], y = a[0][1], otros = anillos.filter((r, k) => k !== n && Math.abs(r[0][0] - x) < 45 && Math.abs(r[0][1] - y) < 45), c = casaDe(`${m.id}-${n}`, edificios[i], m.tipologia as Tipo, m, otros, suelo); if (c) yield c; }
}
