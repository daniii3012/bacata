// Cuadras de autor: medidas de una casa a partir de su lote. Lo usan el generador y el armador de casas.
export type Point = [number, number];
export type Ring = Point[];
export type Lote = { id: string; pisos: number; contorno: Ring; muro: string; zocalo: string; madera: string; ventana?: string; balcon?: 'corrido' | 'corto'; aviso?: string; mural?: string; entrar?: boolean; puertaEn?: number; uso?: string; /** Cuánto se le ha caído el pañete: 1 es lo normal. */ gasto?: number };
export type Cuadra = {
  id: string; nombre: string; barrio: string; origen: Point; giro: number; region: Ring; manzanas: Ring[];
  plaza: { contorno: Ring; nivel: number; cae: number; fuente: Point; gradas: { centro: Point; desde: number; huella: number; contrahuella: number; escalones: number; angulos: Point } };
  callejon: Ring; escalera: { eje: Ring; ancho: number }; ermita: { pos: Point; ancho: number; largo: number }; lotes: Lote[];
};
/** `z` es el piso de abajo del vano sobre el nivel de la casa. */
export type Vano = { x: number; z: number; ancho: number; alto: number; pieza: string; clase: 'puerta' | 'ventana'; piso: number };
export type Lado = { a: Point; b: Point; largo: number; clase: 'calle' | 'patio' | 'medianera'; vanos: Vano[]; balcon?: { x0: number; x1: number } };
/** `patio` es el hueco central de las casas hondas. */
export type Casa = { lote: Lote; anillo: Ring; piso: number; alto: number; lados: Lado[]; principal: number; semilla: number; patio?: Ring };

/** Hueco que deja cada pieza en el muro. */
export const VANOS: Record<string, Point> = { ventana_volada: [1.16, 1.86], ventana_postigos: [1.12, 1.62], ventana_reja: [1.2, 1.56], ventana_chica: [0.84, 1.12], puerta_balcon: [1.14, 2.26], porton: [1.86, 2.72], puerta_tablero: [1.06, 2.62], puerta_abierta: [1.4, 2.4], puerta_arco: [1.5, 2.65] };
export const PISO = 3.45;

export const local = ({ origen, giro }: Pick<Cuadra, 'origen' | 'giro'>, [x, y]: Point): Point => { const a = (giro * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a), dx = x - origen[0], dy = y - origen[1]; return [dx * c - dy * s, dx * s + dy * c]; };
export const mundo = ({ origen, giro }: Pick<Cuadra, 'origen' | 'giro'>, [u, v]: Point): Point => { const a = (giro * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a); return [origen[0] + u * c + v * s, origen[1] - u * s + v * c]; };
export const dentro = ([x, y]: Point, ring: Ring) => { let hit = false; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) { const [xi, yi] = ring[i], [xj, yj] = ring[j]; if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) hit = !hit; } return hit; };
export function alBorde([x, y]: Point, ring: Ring, cerrado = true): { d: number; en: Point; a: number } {
  let d = Infinity, en: Point = ring[0], at = 0, run = 0;
  for (let i = cerrado ? 0 : 1; i < ring.length; i++) {
    const a = ring[(i + ring.length - 1) % ring.length], b = ring[i], dx = b[0] - a[0], dy = b[1] - a[1], size = Math.hypot(dx, dy), k = Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (size * size || 1))), q: Point = [a[0] + dx * k, a[1] + dy * k], e = Math.hypot(x - q[0], y - q[1]);
    if (e < d) { d = e; en = q; at = run + size * k; } run += size;
  }
  return { d, en, a: at };
}
export const suave = (v: number) => { const k = Math.max(0, Math.min(1, v)); return k * k * (3 - 2 * k); };
/** Azar que siempre da lo mismo para la misma palabra. */
export function dado(palabra: string) { let h = 2166136261; for (let i = 0; i < palabra.length; i++) h = Math.imul(h ^ palabra.charCodeAt(i), 16777619); return () => { h = (h + 0x6d2b79f5) | 0; let t = Math.imul(h ^ (h >>> 15), 1 | h); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

/** Planta de la ermita y nivel de su piso, a ras del umbral. */
export const capilla = ({ ermita: e }: Pick<Cuadra, 'ermita'>): Ring => [[e.pos[0] - e.ancho / 2, e.pos[1]], [e.pos[0] + e.ancho / 2, e.pos[1]], [e.pos[0] + e.ancho / 2, e.pos[1] + e.largo], [e.pos[0] - e.ancho / 2, e.pos[1] + e.largo]];
export const pisoErmita = (q: Cuadra, suelo: (u: number, v: number) => number) => suelo(q.ermita.pos[0], q.ermita.pos[1] - 0.6) + 0.14;

type Clase = Lado['clase'];
export function trazarCasa(q: Cuadra, lote: Lote, suelo: (u: number, v: number) => number): Casa {
  const otros = q.lotes.filter((l) => l !== lote).map((l) => l.contorno); otros.push(capilla(q));
  return trazar(`${q.id} ${lote.id}`, lote, suelo, (p, largo) => { let pared = 0, calle = 0; const n = 9; for (let k = 0; k < n; k++) { const d = ((k + 0.5) / n) * largo; if (otros.some((r) => dentro(p(d, 0.35), r))) pared++; else if (!q.manzanas.some((r) => dentro(p(d, 0.6), r))) calle++; } return pared > n * 0.6 ? 'medianera' : calle > n * 0.4 ? 'calle' : 'patio'; });
}
/** Trozo más largo de una fachada donde se pasa de pie bajo el balcón: en las cuestas el balcón se corta antes de que la calle lo alcance. */
function despejado(l: Lado, luz: (x: number) => number) {
  const a = 0.18, b = l.largo - 0.18, n = Math.max(2, Math.round((b - a) / 0.3)); let mejor = [0, 0], desde = -1;
  for (let i = 0; i <= n + 1; i++) { const ok = i <= n && luz(a + ((b - a) * i) / n) > 2.3; if (ok && desde < 0) desde = i; else if (!ok && desde >= 0) { if (i - 1 - desde > mejor[1] - mejor[0]) mejor = [desde, i - 1]; desde = -1; } }
  const [x0, x1] = mejor.map((i) => a + ((b - a) * i) / n); return x1 - x0 > 2.6 ? { x0, x1 } : undefined;
}
/** Decide pisos, puertas, ventanas y balcones de una casa. `suelo` da la altura de la calle; `clasificar` recibe un punto por (metros a lo largo, metros hacia afuera). */
export function trazar(palabra: string, lote: Lote, suelo: (u: number, v: number) => number, clasificar: (p: (d: number, o: number) => Point, largo: number) => Clase): Casa {
  const azar = dado(palabra), semilla = azar(), anillo = lote.contorno;
  const lados: Lado[] = anillo.map((a, i) => { const b = anillo[(i + 1) % anillo.length], largo = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / largo, uy = (b[1] - a[1]) / largo; return { a, b, largo, clase: clasificar((d, o) => [a[0] + ux * d + uy * o, a[1] + uy * d - ux * o], largo), vanos: [] }; });
  const alturaEn = (l: Lado, d: number) => { const ux = (l.b[0] - l.a[0]) / l.largo, uy = (l.b[1] - l.a[1]) / l.largo; return suelo(l.a[0] + ux * d + uy * 0.4, l.a[1] + uy * d - ux * 0.4); };
  const calles = lados.map((_, i) => i).filter((i) => lados[i].clase === 'calle'); const principal = lote.puertaEn !== undefined ? lote.puertaEn - 1 : calles.length ? calles.reduce((m, i) => (lados[i].largo > lados[m].largo ? i : m)) : lados.reduce((m, l, i) => (l.largo > lados[m].largo ? i : m), 0);
  const modulos = (l: Lado) => { const n = Math.max(1, Math.round((l.largo - 0.9) / 2.75)), paso = (l.largo - 0.7) / n; return Array.from({ length: n }, (_, k) => 0.35 + (k + 0.5) * paso); };
  const frente = lados[principal], xs = modulos(frente), alta = xs.reduce((m, x, i) => (alturaEn(frente, x) > alturaEn(frente, xs[m]) + 0.06 ? i : m), 0);
  const puertaI = lote.entrar && xs.length > 2 && Math.abs(alturaEn(frente, xs[0]) - alturaEn(frente, xs.at(-1)!)) < 0.35 ? xs.length >> 1 : alta;
  const piso = alturaEn(frente, xs[puertaI]) + 0.1, alto = (lote.pisos > 1 ? PISO + 3.12 : 3.82) + (azar() - 0.5) * 0.24;
  lados.forEach((l, i) => {
    if (l.clase !== 'calle' || l.largo < 1.7) return;
    const esFrente = i === principal, tramo = lote.balcon === 'corrido' && lote.pisos > 1 && (esFrente || l.largo > 6) ? despejado(l, (x) => PISO - alturaEn(l, x) + piso) : undefined, en = modulos(l), centro = en.length >> 1;
    en.forEach((x, k) => {
      const poner = (pieza: string, z: number, p: number, clase: Vano['clase'] = 'ventana') => l.vanos.push({ x, z, ancho: VANOS[pieza][0], alto: VANOS[pieza][1], pieza, clase, piso: p });
      const calleZ = alturaEn(l, x) - piso; if (lote.mural && esFrente && k !== puertaI) return;
      if (esFrente && k === puertaI) poner(lote.entrar ? 'puerta_abierta' : l.largo > 9.4 && !lote.aviso ? 'porton' : 'puerta_tablero', 0, 1, 'puerta');
      else if (lote.aviso && esFrente && Math.abs(k - puertaI) === 1 && !lote.entrar && Math.abs(calleZ) < 0.32 && k < 3) poner('puerta_tablero', 0, 1, 'puerta');
      else { const tipo = `ventana_${lote.ventana ?? 'reja'}`, z = 1.02 + Math.max(0, Math.min(0.5, calleZ * 0.5)); if (z - (tipo === 'ventana_volada' ? 0.72 : 0) > calleZ + 0.06 && x - 0.95 > 0 && x + 0.95 < l.largo) poner(tipo, z, 1); else if (z + 0.8 > calleZ + 0.5) poner('ventana_chica', z + 0.75, 1); }
      // En las cuestas la casa gana un semisótano por el lado de abajo.
      if (calleZ < -2.1 && x - 0.95 > 0 && x + 0.95 < l.largo) poner('ventana_chica', calleZ + 1.16, 1);
      if (lote.pisos < 2) return;
      if (tramo && x - 0.62 > tramo.x0 && x + 0.62 < tramo.x1) poner('puerta_balcon', PISO + 0.02, 2); else if (lote.balcon === 'corto' && k === centro && esFrente) poner('puerta_balcon', PISO + 0.06, 2); else poner(azar() < 0.6 ? 'ventana_chica' : 'ventana_postigos', PISO + 0.86, 2);
    });
    if (tramo) l.balcon = tramo;
  });
  return { lote, anillo, piso, alto, lados, principal, semilla };
}
