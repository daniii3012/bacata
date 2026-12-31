// Barrios de teja: convierte cada edificio colonial del plano en una casa con ficha propia. No dibuja nada.
import { alBorde, dado, dentro, trazar, type Casa, type Lote, type Point, type Ring } from './lote.ts';

/** Ancho del andén en los barrios de teja; el resto de la ciudad lleva 2,4 m. */
export const ANDEN: Record<string, number> = { colonial: 1.4, pueblo: 1.6 };
export const esDeTeja = (tipologia: string) => tipologia in ANDEN;

type Edificio = { ring: Ring; height: number; tint: number };
/** Una manzana con los edificios que le caen adentro. */
export type Manzana = { id: number; barrio: string; tipologia: string; ring: Ring; edificios: number[]; centro: Point; radio: number };

type Trio = { muro: string; zocalos: string[]; maderas: string[] };
type Estilo = { tonos: Trio[]; /** Cuánto pañete se ha caído. */ gasto: number; comercio: number; mural: number; ventanas: [Lote['ventana'], number][] };
const CAL: Trio = { muro: '#efe6d2', zocalos: ['#4c77a8', '#b9573c', '#58708a', '#8a3d2f', '#3f6b62', '#7d6a4a'], maderas: ['#2f6350', '#345b86', '#5b3b28', '#7a3327', '#33577a'] };
const VIVOS: Trio[] = [
  { muro: '#d9a34a', zocalos: ['#8f3f3c', '#5f2f22', '#694023'], maderas: ['#2f5d50', '#2d5246', '#2f4d63'] },
  { muro: '#cf8f80', zocalos: ['#6d3a35', '#7a3430', '#5f3a3a'], maderas: ['#5a3a26', '#245046', '#33586e'] },
  { muro: '#7fa07a', zocalos: ['#3d5a45', '#31483a', '#3b5140'], maderas: ['#6b4429', '#a5502f', '#7d4a2c'] },
  { muro: '#ead3a0', zocalos: ['#b9573c', '#8f3f3c', '#6d4a2c', '#3f6b62'], maderas: ['#7a3327', '#8a3a2c', '#3f6b62'] },
  { muro: '#4c77a8', zocalos: ['#28425f', '#263b55', '#22384f'], maderas: ['#c89a3c', '#d5b36a', '#e0d3b4'] },
  { muro: '#b9573c', zocalos: ['#5f2a20', '#4d241b'], maderas: ['#2f4f47', '#d8c08a'] },
  { muro: '#5fa3a0', zocalos: ['#2d5557', '#2b4f55'], maderas: ['#7b3a2a', '#8c4a2a'] },
  { muro: '#d08a3a', zocalos: ['#5a3a24', '#5f3522'], maderas: ['#3a6a78', '#3f6350'] },
  { muro: '#a9606e', zocalos: ['#54303c', '#3f2a38'], maderas: ['#e0cfa4', '#3d5a45'] },
  { muro: '#c9d2c4', zocalos: ['#55705f', '#7a4a3a'], maderas: ['#7a3327', '#345b86'] },
];
const NIEVE: Trio[] = [
  { muro: '#f5efe2', zocalos: ['#3f6b52', '#2f5d50'], maderas: ['#2f6350', '#245046'] }, { muro: '#f2ead8', zocalos: ['#8a3d2f', '#7a3327'], maderas: ['#6b3a26', '#7a3327'] },
  { muro: '#f4eddd', zocalos: ['#4c6f96', '#345b86'], maderas: ['#345b86', '#2f5a73'] }, { muro: '#efe5cf', zocalos: ['#6d5a40', '#7d6a4a'], maderas: ['#5b3b28', '#4a3324'] },
  { muro: '#ead9b4', zocalos: ['#8f5a34', '#6d4a2c'], maderas: ['#4f3a2a', '#2f6350'] },
];
/** Cada pueblo tiene su genio: el centro es de colores, Egipto más gastado y los pueblos son de cal. */
const ESTILOS: Record<string, Estilo> = {
  candelaria: { tonos: [CAL, ...VIVOS, CAL], gasto: 0.8, comercio: 0.34, mural: 0.05, ventanas: [['volada', 0.34], ['postigos', 0.3], ['reja', 0.36]] },
  egipto: { tonos: [...VIVOS, CAL], gasto: 1.15, comercio: 0.16, mural: 0.09, ventanas: [['reja', 0.5], ['postigos', 0.36], ['volada', 0.14]] },
  usaquen: { tonos: NIEVE, gasto: 0.35, comercio: 0.4, mural: 0, ventanas: [['volada', 0.45], ['postigos', 0.4], ['reja', 0.15]] },
  'usme-pueblo': { tonos: [NIEVE[2], NIEVE[0], NIEVE[4], NIEVE[1]], gasto: 0.8, comercio: 0.2, mural: 0.03, ventanas: [['postigos', 0.6], ['reja', 0.4]] },
  'la-calera': { tonos: [NIEVE[0], NIEVE[1], NIEVE[3], NIEVE[2]], gasto: 0.55, comercio: 0.28, mural: 0, ventanas: [['postigos', 0.5], ['volada', 0.3], ['reja', 0.2]] },
};
/** Negocios que se repiten lo menos posible. Los avisos se pintan en `piezas/pintadas.ts`. */
export const NEGOCIOS = ['Hospedaje La Casona', 'Restaurante Santafé', 'Panadería San Miguel', 'Joyería La Esmeralda', 'Sastrería El Dedal', 'Relojería La Hora', 'Galería Patio Azul', 'Tienda Doña Elvira', 'Ajiaco y Punto', 'Hostal Luna Fría', 'Taller de Grabado', 'Antigüedades El Baúl', 'Zapatería El Paso Fino', 'Heladería Copo', 'Lutería El Tiple', 'Cerería La Vela', 'Papelería Quevedo', 'Imprenta La Prensa', 'Peluquería Rosita', 'Botica Santa Inés', 'Floristería El Jazmín', 'Escuela de Danza', 'Café Bolero', 'Restaurante El Solar', 'Tamales Los Abuelos', 'Sombrerería El Ala', 'Discos La Aguja', 'Fotocopias El Estudiante', 'Dulcería La Colación', 'Empanadas La Plazuela', 'Artesanías El Telar', 'Lavandería La Nieve', 'Cerrajería La Llave', 'Billares El Taco', 'Miscelánea Toña', 'Casa Cultural La Tinaja'];
const MURALES = ['cerros', 'paramo', 'copeton'];

const area = (r: Ring) => r.reduce((s, p, i) => { const q = r[(i + 1) % r.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) / 2;
const centro = (r: Ring): Point => { const [x, y] = r.reduce((s, p) => [s[0] + p[0], s[1] + p[1]], [0, 0]); return [x / r.length, y / r.length]; };
const cruz = (a: Point, b: Point, c: Point) => (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]);

/** Quita puntas y quiebres que no se notan: dejan muros de centímetros y tejados imposibles. */
export function limpiar(ring: Ring): Ring {
  let r = area(ring) > 0 ? [...ring] : [...ring].reverse();
  for (let hubo = true; hubo && r.length > 3; ) { hubo = false; for (let i = 0; i < r.length && r.length > 3; i++) { const a = r[(i + r.length - 1) % r.length], b = r[i], c = r[(i + 1) % r.length], ab = Math.hypot(b[0] - a[0], b[1] - a[1]), bc = Math.hypot(c[0] - b[0], c[1] - b[1]); if (ab < 0.45 || Math.abs(cruz(a, b, c)) / (Math.hypot(c[0] - a[0], c[1] - a[1]) || 1) < 0.14 || bc < 1e-6) { r.splice(i, 1); hubo = true; break; } } }
  return r;
}
/** Parte un contorno en pedazos convexos por la prolongación de un muro en cada rincón. */
export function enConvexos(ring: Ring, hondo = 0): Ring[] {
  const r = limpiar(ring), n = r.length; if (n < 3) return []; if (n === 3 || hondo > 6) return [r];
  for (let i = 0; i < n; i++) {
    const a = r[(i + n - 1) % n], b = r[i], c = r[(i + 1) % n]; if (cruz(a, b, c) > -1e-6) continue;
    // Prolonga el muro que llega o el que sale: gana el corte más corto.
    let mejor: { d: number; k: number; p: Point } | undefined;
    for (const [dx, dy] of [[b[0] - a[0], b[1] - a[1]], [b[0] - c[0], b[1] - c[1]]]) { const l = Math.hypot(dx, dy), u = [dx / l, dy / l]; for (let k = 0; k < n; k++) { if (k === i || k === (i + n - 1) % n) continue; const p = r[k], q = r[(k + 1) % n], ex = q[0] - p[0], ey = q[1] - p[1], det = u[0] * -ey + u[1] * ex; if (Math.abs(det) < 1e-9) continue; const wx = p[0] - b[0], wy = p[1] - b[1], d = (wx * -ey + wy * ex) / det, t = (u[0] * wy - u[1] * wx) / det; if (d > 1e-3 && t >= -1e-6 && t <= 1 + 1e-6 && (!mejor || d < mejor.d)) mejor = { d, k, p: [b[0] + u[0] * d, b[1] + u[1] * d] }; } }
    if (!mejor) return [r]; const uno: Ring = [mejor.p], otro: Ring = [b]; for (let k = (mejor.k + 1) % n; k !== i; k = (k + 1) % n) uno.push(r[k]); uno.push(b); for (let k = (i + 1) % n; k !== (mejor.k + 1) % n; k = (k + 1) % n) otro.push(r[k]); otro.push(mejor.p);
    return [uno, otro].flatMap((x) => enConvexos(x, hondo + 1));
  }
  return [r];
}
/** Encoge un contorno convexo, un metro de lado a lado. */
export function encoger(r: Ring, d: number): Ring {
  return r.map((p, i) => { const a = r[(i + r.length - 1) % r.length], b = r[(i + 1) % r.length], n = (s: Point, t: Point): Point => { const l = Math.hypot(t[0] - s[0], t[1] - s[1]); return [-(t[1] - s[1]) / l, (t[0] - s[0]) / l]; }, [ux, uy] = n(a, p), [vx, vy] = n(p, b), k = d / Math.max(0.2, 1 + ux * vx + uy * vy); return [p[0] + (ux + vx) * k, p[1] + (uy + vy) * k]; });
}

/** Barrio de la manzana que un punto tiene más cerca: sirve para los lugares, que no están en ninguna. */
export function vecino<T extends { rings: Ring[] }>(p: Point, bloques: T[]): T { let d = Infinity, m = bloques[0]; for (const b of bloques) { const [x, y] = b.rings[0][0]; if (Math.hypot(x - p[0], y - p[1]) > 400) continue; const e = alBorde(p, b.rings[0]).d; if (e < d) { d = e; m = b; } } return m; }

/** Reparte los edificios de una clase, por defecto los de teja, entre sus manzanas. */
export function agrupar(bloques: { ring: Ring; barrio: string; tipologia: string; autor?: boolean }[], edificios: (Edificio & { barrio: string; autor?: unknown })[], cuales = esDeTeja): Manzana[] {
  const lista: Manzana[] = [], celdas = new Map<string, Manzana[]>(), P = 60;
  bloques.forEach((b, id) => { if (b.autor || !cuales(b.tipologia)) return; const c = centro(b.ring), m: Manzana = { id, barrio: b.barrio, tipologia: b.tipologia, ring: limpiar(b.ring), edificios: [], centro: c, radio: Math.max(...b.ring.map((p) => Math.hypot(p[0] - c[0], p[1] - c[1]))) }; lista.push(m); const xs = b.ring.map((p) => p[0]), ys = b.ring.map((p) => p[1]); for (let x = Math.floor(Math.min(...xs) / P); x <= Math.floor(Math.max(...xs) / P); x++) for (let y = Math.floor(Math.min(...ys) / P); y <= Math.floor(Math.max(...ys) / P); y++) { const k = `${x},${y}`; (celdas.get(k) ?? celdas.set(k, []).get(k)!).push(m); } });
  // El centro de una casa en escuadra puede caer en la calle: entonces vale el de cualquiera de sus pedazos.
  const suya = (c: Point, barrio: string) => (celdas.get(`${Math.floor(c[0] / P)},${Math.floor(c[1] / P)}`) ?? []).find((m) => m.barrio === barrio && dentro(c, m.ring));
  edificios.forEach((e, i) => { if (e.autor) return; let m = suya(centro(e.ring), e.barrio); if (!m && e.ring.length > 4) for (const r of enConvexos(e.ring)) if ((m = suya(centro(r), e.barrio))) break; m?.edificios.push(i); });
  return lista;
}

/** Los pedazos de un edificio que alcanzan para una casa. Lo que sobra no se construye, así que tampoco frena. */
export const pedazos = (ring: Ring) => enConvexos(ring).filter((r) => area(r) > 9);
/** Casas de una manzana: contorno convexo, ficha y vanos. `suelo` es el andén en coordenadas del mundo. */
export function casasDe(m: Manzana, edificios: Edificio[], suelo: (x: number, y: number) => number): Casa[] {
  const estilo = ESTILOS[m.barrio] ?? ESTILOS.candelaria, piezas = m.edificios.flatMap((i) => pedazos(edificios[i].ring).map((ring) => ({ ring, e: edificios[i] }))), fichas: Lote[] = [], anden = ANDEN[m.tipologia], salir = anden + 0.9;
  piezas.forEach(({ ring, e }, n) => {
    const id = `m${m.id}-${n}`, azar = dado(`ficha ${m.barrio} ${id} ${e.tint}`), c = centro(ring), pega = fichas.filter((f) => f.contorno.some((p) => alBorde(p, ring).d < 1.2) || ring.some((p) => alBorde(p, f.contorno).d < 1.2)), usados = new Set(pega.map((f) => f.muro));
    // Ninguna casa lleva el color de la de al lado.
    const libres = estilo.tonos.filter((t) => !usados.has(t.muro)), t = (libres.length ? libres : estilo.tonos)[Math.floor(azar() * (libres.length || estilo.tonos.length))], uno = <T,>(l: T[]) => l[Math.floor(azar() * l.length)];
    let v = azar(), ventana = estilo.ventanas[0][0]; for (const [k, peso] of estilo.ventanas) { ventana = k; v -= peso; if (v < 0) break; }
    const pisos = e.height > 5 ? 2 : 1, b = azar(), negocio = azar() < estilo.comercio && area(ring) > 60, lote: Lote = { id, pisos, contorno: ring, muro: t.muro, zocalo: uno(t.zocalos), madera: uno(t.maderas), ventana, gasto: estilo.gasto, balcon: pisos < 2 || b > 0.84 ? undefined : b < 0.46 ? 'corrido' : 'corto' };
    if (negocio) { const cual = (Math.abs(Math.round(c[0] * 3 + c[1] * 7)) + n * 5) % NEGOCIOS.length; let k = cual; while (fichas.some((f) => f.aviso === NEGOCIOS[k]) && (k = (k + 1) % NEGOCIOS.length) !== cual); lote.aviso = NEGOCIOS[k]; }
    else if (azar() < estilo.mural && Math.max(...ring.map((p, i) => { const q = ring[(i + 1) % ring.length]; return Math.hypot(q[0] - p[0], q[1] - p[1]); })) > 9) lote.mural = MURALES[Math.floor(azar() * 3)];
    fichas.push(lote);
  });
  return fichas.map((lote) => {
    const otros = fichas.filter((f) => f !== lote).map((f) => f.contorno);
    const casa = trazar(`casa ${lote.id} ${lote.muro}`, lote, suelo, (p, largo) => { let pared = 0, calle = 0; const n = 9; for (let k = 0; k < n; k++) { const d = ((k + 0.5) / n) * largo; if (otros.some((r) => dentro(p(d, 0.4), r))) pared++; else if (!dentro(p(d, salir), m.ring)) calle++; } return pared > n * 0.6 ? 'medianera' : calle > n * 0.5 ? 'calle' : 'patio'; });
    patio(casa); return casa;
  });
}
/** Las casas hondas se abren en un patio con cuatro crujías alrededor. */
function patio(casa: Casa) {
  const { lote } = casa; if (lote.contorno.length !== 4) return;
  const dentroDe = encoger(lote.contorno, 5.2), ok = dentroDe.every((p, i) => { const q = dentroDe[(i + 1) % 4], a = lote.contorno[i], b = lote.contorno[(i + 1) % 4], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return ((q[0] - p[0]) * (b[0] - a[0]) + (q[1] - p[1]) * (b[1] - a[1])) / l > 3; }); if (ok) casa.patio = dentroDe;
}

/** Casona suelta, con calle por los cuatro costados: así se levantan los museos coloniales. */
export function casona(lote: Lote, suelo: (x: number, y: number) => number): Casa { const casa = trazar(`casona ${lote.id}`, lote, suelo, () => 'calle'); patio(casa); return casa; }
/** Fichas de los lugares del catálogo que son casas de teja. */
export const CASONAS: Record<string, Omit<Lote, 'id' | 'contorno'>> = { 'museo-botero': { pisos: 2, muro: '#f3ecdc', zocalo: '#6d7f6a', madera: '#2f6350', ventana: 'volada', balcon: 'corrido', aviso: 'Museo Botero', gasto: 0.2 } };
