// Emblemas: replanteo, piso que se camina y bultos del Liévano, el Capitolio y el Colón. Todo en metros del mundo; no dibuja nada.
import type { Place, Plan, Point, Ring } from './plano.ts';

/** Una pieza en una cara: eje a lo largo, altura, salida hacia la calle, giro en grados y cuánto se estira a lo ancho. */
export type Puesto = [pieza: string, x: number, z: number, sale: number, giro?: number, ancho?: number];
/** Volumen liso detrás de las piezas: centro y ancho sobre el frente, dónde empieza y acaba hacia adentro, base y tope. */
export type Cuerpo = { x: number; ancho: number; desde: number; hasta: number; z0: number; z1: number; color: string; techo?: string; aguas?: number };
/** Lo que no deja pasar: rectángulo en planta y alturas. `base` lo deja libre por debajo. */
export type Bulto = [x0: number, x1: number, f0: number, f1: number, tope: number, base?: number];
type Ficha = {
  /** Hacia dónde mira el frente antes de girar el lugar, y qué tan lejos del centro queda. */ mira: 'norte' | 'oriente'; avance: number; ancho: number; fondo: number;
  /** Frente, costado derecho, espalda y costado izquierdo, vistos desde la calle. */ caras: Puesto[][]; cuerpos: Cuerpo[]; bultos: Bulto[];
  /** Piso sobre la cota cero, donde se puede caminar. */ piso(x: number, f: number): number | undefined;
  /** Cota cero a partir del andén del frente. */ cota(anden: number[]): number;
};

const serie = (n: number, paso: number) => Array.from({ length: n }, (_, i) => (i - (n - 1) / 2) * paso);
const entre = (v: number, a: number, b: number) => v >= a && v <= b;

/** Palacio Liévano: veinticinco arcos de 5,36 m sobre una galería que se camina, y arcos ciegos en los otros tres lados. */
const EJE = 5.36, ORO = '#e2aa67', ZINC = '#859ba5', PIEDRA = '#ead8b5';
function lievano(): Ficha {
  const ancho = EJE * 25, fondo = 32, frente: Puesto[] = [], costado = (n: number, largo: number): Puesto[] => serie(n, largo / n).flatMap((x, i): Puesto[] => {
    const k = largo / n / EJE; return [['cen_lievano_galeria', x, 0, 0, 0, k], ['cen_lievano_cuerpo', x, 6.48, 0, 0, k], ...(n === 6 && !i ? [] : [['rep_ventana_arco', x, 1.05, -0.9] as Puesto])];
  });
  for (let i = -12; i <= 12; i++) { const x = EJE * i, j = Math.abs(i); frente.push(['cen_lievano_galeria', x, 0, 0], ['cen_lievano_fondo', x, 0, 0], ['cen_lievano_cuerpo', x, 6.48, 0]); if (j === 0 || j === 11) frente.push(['cen_lievano_pabellon', x, 16.5, 0]); else if (j > 1 && j < 10) frente.push(['cen_lievano_mansarda', x, 16.5, 0]); }
  // La primera ventana del costado cae en el testero de la galería: ese arco queda abierto. La mansarda da la vuelta detrás del pabellón.
  const der = costado(6, fondo), izq = der.map((p): Puesto => [p[0], -p[1], ...(p.slice(2) as [number, number])]), vuelta = (s: number): Puesto[] => serie(4, 5.4).map((x) => ['cen_lievano_mansarda', x + s * 5.2, 16.5, 0, 0, 5.4 / EJE]), espalda = costado(25, ancho); for (const x of serie(25, EJE)) espalda.push(['cen_lievano_mansarda', x, 16.5, 0]);
  const W = ancho / 2, bultos: Bulto[] = [[-W + 0.9, W - 0.9, -fondo + 0.9, -3.75, 19], [-W, W, -4.4, 0.3, 16.5, 6]]; for (let i = -13; i <= 12; i++) { const x = EJE * (i + 0.5); bultos.push([Math.max(-W, x - 0.6), Math.min(W, x + 0.6), -1.04, 0.3, 6]); }
  for (const s of [-1, 1]) bultos.push([Math.min(s * W, s * (W - 1)), Math.max(s * W, s * (W - 1)), -fondo, -4.75, 16.5]); bultos.push([-W, W, -fondo, -fondo + 1, 16.5]);
  return {
    mira: 'oriente', avance: 16, ancho, fondo, caras: [frente, [...der, ...vuelta(1)], espalda, [...izq, ...vuelta(-1)]], bultos,
    cuerpos: [{ x: 0, ancho: ancho - 2.9, desde: -4.38, hasta: -fondo + 1.45, z0: 0, z1: 16.42, color: ORO }, { x: 0, ancho: ancho - 1.86, desde: -0.5, hasta: -4.38, z0: 6.7, z1: 16.42, color: ORO }, { x: 0, ancho: ancho - 6.9, desde: -3.44, hasta: -fondo + 3.44, z0: 16.4, z1: 19.6, color: ZINC, techo: '#9aa6a8' }],
    piso: (x, f) => (Math.abs(x) < W + 0.9 && entre(f, -fondo - 0.9, 0.9) ? 0 : undefined), cota: (anden) => Math.max(...anden) + 0.03,
  };
}

/** Capitolio: pórtico de tres filas, patio abierto al cielo y alas que dan la vuelta con el mismo orden. */
function capitolio(): Ficha {
  const ancho = 129, fondo = 67, W = ancho / 2, frente: Puesto[] = [], bultos: Bulto[] = [[-24, 24, -17, 0, 23.5, 18.4], [-28.2, 28.2, -fondo, -44.5, 23.5]];
  for (const x of serie(6, 8)) {
    frente.push(['cen_capitolio_gradas', x, 0, 0], ['cen_capitolio_entablamento', x, 18.4, 0], ['cen_capitolio_patio', x, 1.44, -41]);
    for (const f of [-2, -8, -14]) { frente.push(['cen_capitolio_columna', x, 1.44, f]); bultos.push([x - 1.8, x + 1.8, f - 1.8, f + 1.8, 18.4]); } for (const f of [-21, -29, -37]) frente.push(['cen_capitolio_piso', x, 1.44, f]);
  }
  for (const s of [-1, 1]) { for (let i = 0; i < 5; i++) frente.push(['cen_capitolio_ala', s * (28.05 + i * 8.1), 0, 0]); for (const f of [-21, -29, -37]) frente.push(['cen_capitolio_patio', s * 24, 1.44, f, -s * 90]); bultos.push([Math.min(s * 28.1, s * W), Math.max(s * 28.1, s * W), -fondo, 0.3, 23.5], [Math.min(s * 24, s * 28.2), Math.max(s * 24, s * 28.2), -17, 0.3, 23.5]); }
  // Machones del patio y los muros que separan cada tramo de la galería.
  for (const x of serie(7, 8)) bultos.push([x - 1.35, x + 1.35, -42, -40.6, 23.5], [x - 0.35, x + 0.35, -44.6, -42, 23.5]); for (const s of [-1, 1]) for (const f of [-17, -25, -33, -41]) bultos.push([Math.min(s * 23.6, s * 25), Math.max(s * 23.6, s * 25), f - 1.35, f + 1.35, 23.5], [Math.min(s * 25, s * 27.8), Math.max(s * 25, s * 27.8), f - 0.35, f + 0.35, 23.5]);
  frente.push(['cen_capitolio_salon', 0, 23.5, -41]);
  const ala = (n: number, largo: number): Puesto[] => serie(n, largo / n).map((x) => ['cen_capitolio_ala', x, 0, 0, 0, largo / n / 8.1]), color = PIEDRA, techo = '#a9a596', adentro = 0.95;
  return {
    mira: 'norte', avance: 33.5, ancho, fondo, caras: [frente, ala(8, fondo), ala(16, ancho), ala(8, fondo)], bultos,
    cuerpos: [
      ...[-1, 1].flatMap((s): Cuerpo[] => [{ x: s * (28.15 + W - adentro) / 2, ancho: W - adentro - 28.15, desde: -adentro, hasta: -fondo + adentro, z0: 0, z1: 22.46, color, techo }, { x: s * 26.08, ancho: 4.12, desde: -adentro, hasta: -17, z0: 0, z1: 22.46, color, techo }, { x: s * 46, ancho: 11, desde: -22, hasta: -56, z0: 22.46, z1: 24.1, color: '#c9c2ae', techo: '#8fa3a3', aguas: 0.35 }]),
      { x: 0, ancho: 56.3, desde: -45.2, hasta: -fondo + adentro, z0: 0, z1: 22.46, color, techo }, { x: 0, ancho: 22.52, desde: -44.7, hasta: -64, z0: 22.4, z1: 24.4, color, techo: '#8f9a94', aguas: 0.3 },
    ],
    piso: (x, f) => (Math.abs(x) < 24 && entre(f, 0, 3.6) ? 1.44 * (1 - f / 3.6) + 0.06 : Math.abs(x) < 28.2 && entre(f, -45, 0) ? 1.44 : undefined), cota: (anden) => { const o = [...anden].sort((a, b) => a - b); return o[Math.floor(o.length / 2)] + 0.02; },
  };
}

/** Teatro Colón: portada de tres arcos sobre diez peldaños que la calle va cortando. */
function colon(): Ficha {
  const ancho = 38, fondo = 52.5, frente: Puesto[] = [['cen_colon_escalinata', 0, -1.8, 0], ['cen_colon_remate', 0, 16.2, 0]], bultos: Bulto[] = [[-19, 19, -fondo, -0.5, 16.2], [-19, -9.6, -0.6, 0.5, 16.2], [9.6, 19, -0.6, 0.5, 16.2]];
  for (const x of serie(3, 6.4)) { frente.push(['cen_colon_portada', x, 0, 0], ['cen_colon_balcon', x, 7.35, 0], ['cen_colon_salon', x, 7.35, 0]); for (const s of [-1, 1]) bultos.push([Math.min(x + s * 1.95, x + s * 3.2), Math.max(x + s * 1.95, x + s * 3.2), -0.6, 0.4, 16.2]); } for (const x of [-14.3, 14.3]) frente.push(['cen_colon_lateral', x, 0, 0]);
  const color = '#ecd3a4';
  return {
    mira: 'norte', avance: 25.5, ancho, fondo, caras: [frente, [], [], []], bultos,
    cuerpos: [{ x: 0, ancho: ancho - 0.9, desde: -0.9, hasta: -fondo + 0.45, z0: 0, z1: 16.1, color, techo: '#a8604a' }, { x: 0, ancho: 34, desde: -3.4, hasta: -32, z0: 16.2, z1: 16.9, color, techo: '#a9553a', aguas: 0.3 }, { x: 0, ancho: 26, desde: -33, hasta: -50, z0: 16.2, z1: 22.5, color: '#e0c493', techo: '#a9553a', aguas: 0.24 }],
    piso: (x, f) => (Math.abs(x) < 9.6 && entre(f, -1, 3.82) ? Math.min(0, -((f - 1.21) / 0.29) * 0.18 + 0.06) : undefined), cota: (anden) => anden.reduce((s, z) => s + z, 0) / anden.length + 0.86 - 0.17,
  };
}
const FICHAS: Record<string, () => Ficha> = { 'palacio-lievano': lievano, capitolio, 'teatro-colon': colon };
export const esEmblema = (id: string) => id in FICHAS;

export type Emblema = Ficha & { id: string; /** Cota cero en el mundo. */ z: number; /** Esquinas del frente, de izquierda a derecha para quien lo mira. */ a: Point; b: Point; /** Punto del mundo a `x` del eje y `f` hacia la calle. */ punto(x: number, f: number): Point; /** Al revés: del mundo al frente. */ local(x: number, y: number): Point; anillo(x0: number, x1: number, f0: number, f1: number): Ring };
/** Pone la ficha en su sitio: quien mira el frente tiene la `x` creciendo hacia su derecha. */
export function replantear(place: Place, suelo: (x: number, y: number) => number): Emblema | undefined {
  const ficha = FICHAS[place.id]?.(); if (!ficha) return undefined; const g = (place.giro * Math.PI) / 180, c = Math.cos(g), s = Math.sin(g), [ox, oy] = ficha.mira === 'norte' ? [s, c] : [c, -s], [ux, uy] = [-oy, ox], [cx, cy] = [place.pos[0] + ox * ficha.avance, place.pos[1] + oy * ficha.avance];
  const punto = (x: number, f: number): Point => [cx + ux * x + ox * f, cy + uy * x + oy * f], local = (x: number, y: number): Point => [(x - cx) * ux + (y - cy) * uy, (x - cx) * ox + (y - cy) * oy];
  // El andén se mide a lo largo del frente, justo donde termina el edificio.
  const largo = place.id === 'capitolio' ? 24 : place.id === 'teatro-colon' ? 0.5 : ficha.ancho / 2, anden = Array.from({ length: 13 }, (_, i) => suelo(...punto((i / 6 - 1) * largo, 1.2)) + 0.17);
  return { ...ficha, id: place.id, z: ficha.cota(anden), a: punto(-ficha.ancho / 2, 0), b: punto(ficha.ancho / 2, 0), punto, local, anillo: (x0, x1, f0, f1) => [punto(x0, f1), punto(x1, f1), punto(x1, f0), punto(x0, f0)] };
}
/** Piso hecho a mano que manda sobre el terreno. */
export const pisoDe = (e: Emblema, crudo: (x: number, y: number) => number) => { const r = Math.hypot(e.ancho / 2, e.fondo) + 6; return { alza: 0, en(x: number, y: number) { if (Math.abs(x - e.a[0]) > 2 * r || Math.abs(y - e.a[1]) > 2 * r) return undefined; const h = e.piso(...e.local(x, y)); return h !== undefined && e.z + h > crudo(x, y) ? e.z + h : undefined; } }; };
export const emblemasDe = (plan: Pick<Plan, 'places' | 'terrain'>) => plan.places.flatMap((p) => replantear(p, (x, y) => plan.terrain.crudo(x, y)) ?? []);
