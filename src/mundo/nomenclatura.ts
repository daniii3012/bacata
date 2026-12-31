// Nomenclatura: cómo se llama cada calle. Las avenidas traen su número real y las demás lo sacan de ellas,
// así que entre la 45 y la 53 caen la 47 y la 49; cuando no alcanzan los números aparecen la 11A y la 11B, y al sur de la 1 sigue «Sur».
import { inside, Path, type Avenue, type District, type Point, type Ring, type Trama } from './plano.ts';
import { noise } from './ruido.ts';

type Ancla = { n: number; line: Ring };
/** Número de cada avenida. En las calles crece hacia el norte y en las carreras hacia el occidente; cero o menos es Sur o Este. */
const CALLES: Record<string, number> = { villavicencio: -59, 'primero-mayo': -21, hortua: 1, comuneros: 6, jimenez: 13, 'calle-13': 13, centenario: 13, diecinueve: 19, 'el-dorado': 26, 'cuarenta-y-cinco': 45, 'cincuenta-y-tres': 53, 'sesenta-y-tres': 63, chile: 72, ochenta: 80, 'ochenta-y-cinco': 85, cien: 100, 'ciento-dieciseis': 116, 'ciento-veintisiete': 127, 'ciento-treinta-y-ocho': 138, 'ciento-setenta': 170 };
const CARRERAS: Record<string, number> = { circunvalar: 1, quinta: 5, 'septima-peatonal': 7, septima: 7, novena: 9, decima: 10, trece: 13, caracas: 14, quince: 15, 'diecinueve-norte': 19, veinticuatro: 24, nqs: 30, autonorte: 45, 'sesenta-y-ocho': 68, boyaca: 72, 'ochenta-kennedy': 80, cali: 86 };
/** Lo que no tiene avenida que lo numere: la Plaza de Bolívar queda entre la 10 y la 11, y Las Cruces termina en la 1. */
const CENTRO: Ancla[] = [{ n: 10.5, line: [[-90, 0], [420, 0]] }, { n: 1, line: [[-60, -330], [420, -330]] }];
const CERCA = 60;

/** Dónde corta una línea la vertical (o la horizontal) de un punto y qué tan lejos queda su punta. */
function corte(line: Ring, en: number, eje: 0 | 1): [donde: number, falta: number] {
  let mejor: [number, number] = [0, Infinity];
  for (let i = 1; i < line.length; i++) {
    const a = line[i - 1], b = line[i], lo = Math.min(a[eje], b[eje]), hi = Math.max(a[eje], b[eje]), q = Math.max(lo, Math.min(hi, en)), falta = Math.abs(en - q);
    if (falta < mejor[1]) { const k = b[eje] === a[eje] ? 0 : (q - a[eje]) / (b[eje] - a[eje]), o = (1 - eje) as 0 | 1; mejor = [a[o] + (b[o] - a[o]) * k, falta]; }
  }
  return mejor;
}
/** Número, con decimales, que le toca a un punto entre las avenidas que tiene a lado y lado. `sentido`: hacia dónde crece. */
function numero(anclas: Ancla[], [x, y]: Point, eje: 0 | 1, sentido: 1 | -1) {
  const en = eje === 0 ? x : y, aqui = (eje === 0 ? y : x) * sentido, cortes = anclas.map((a) => { const [d, falta] = corte(a.line, en, eje); return { n: a.n, d: d * sentido, falta: Math.max(0, falta - CERCA) }; }).sort((a, b) => a.falta - b.falta || a.n - b.n);
  // Primero mandan las avenidas que pasan por aquí; las que terminan lejos solo ayudan si no contradicen el orden.
  const fila: { n: number; d: number }[] = [];
  for (const c of cortes) { const i = fila.findIndex((f) => f.n > c.n), k = i < 0 ? fila.length : i, antes = fila[k - 1], luego = fila[k]; if ((antes && (antes.n === c.n || antes.d >= c.d - 4)) || (luego && luego.d <= c.d + 4)) continue; fila.splice(k, 0, c); }
  let i = fila.findIndex((f) => f.d > aqui); const fuera = i <= 0; if (i < 0) i = fila.length; const a = fila[Math.max(0, Math.min(fila.length - 2, i - 1))], b = fila[Math.max(1, Math.min(fila.length - 1, i))], paso = (b.n - a.n) / (b.d - a.d);
  if (!fuera) return a.n + (aqui - a.d) * paso; const borde = i === 0 ? fila[0] : fila[fila.length - 1]; return borde.n + (aqui - borde.d) * Math.min(paso, 0.045);
}

const LETRAS = 'ABCDEFGHIJKLM';
/** Números enteros para una fila de calles seguidas: la que repite lleva letra y la que choca con una avenida también. */
export function rotular(valores: number[], tomados: Set<number>, final: string) {
  const orden = valores.map((v, i) => [v, i] as const).sort((a, b) => a[0] - b[0]), salida: string[] = []; let previo: number | undefined, letra = -1;
  for (const [v, i] of orden) {
    let n = Math.round(v); if (previo !== undefined && n < previo) n = previo;
    if (n === previo) letra++; else letra = tomados.has(n) ? 0 : -1; previo = n;
    salida[i] = `${n > 0 ? n : 1 - n}${letra < 0 ? '' : LETRAS[Math.min(letra, LETRAS.length - 1)]}${n > 0 ? '' : ` ${final}`}`;
  }
  return salida;
}

/** Deja una fila de números sin retrocesos: los que se contradicen se promedian. */
export function enOrden(valores: number[]) {
  const grupos: { suma: number; n: number }[] = []; for (const v of valores) { grupos.push({ suma: v, n: 1 }); while (grupos.length > 1 && grupos[grupos.length - 2].suma / grupos[grupos.length - 2].n > grupos[grupos.length - 1].suma / grupos[grupos.length - 1].n) { const g = grupos.pop()!, p = grupos[grupos.length - 1]; p.suma += g.suma; p.n += g.n; } }
  return grupos.flatMap((g) => Array<number>(g.n).fill(g.suma / g.n));
}

type Fila = { en: number; nombre: string }[];
type Cuadricula = { local: (p: Point) => Point; este: Point; norte: Point; /** Las que corren a lo largo del este del barrio y las que corren a lo largo de su norte. */ aLoLargo: Fila; aTraves: Fila; medio: number };
type Via = { nombre: string; path: Path; medio: number; caja: [number, number, number, number] };

export class Nomenclatura {
  private calles: Ancla[]; private carreras: Ancla[]; private vias: Via[]; private hechas = new Map<Trama, Cuadricula>(); private porBarrio = new Map<number, { trama: Trama; bordes: Path[] }[]>();
  private barrios: District[]; private pueblos: Ring[];
  constructor(avenidas: Avenue[], barrios: District[], pueblos: Ring[], tramas: Trama[]) {
    const anclas = (tabla: Record<string, number>) => avenidas.filter((a) => a.id in tabla).map((a): Ancla => ({ n: tabla[a.id], line: a.line }));
    this.calles = [...anclas(CALLES), ...CENTRO]; this.carreras = anclas(CARRERAS); this.barrios = barrios; this.pueblos = pueblos;
    for (const trama of tramas) (this.porBarrio.get(trama.b) ?? this.porBarrio.set(trama.b, []).get(trama.b)!).push({ trama, bordes: trama.contornos.map((r) => new Path([...r, r[0]])) });
    this.vias = avenidas.filter((a) => a.tipo !== 'sendero').map((a) => { const medio = a.ancho / 2 + (a.jardin ?? 0), m = medio + 14, xs = a.line.map((p) => p[0]), ys = a.line.map((p) => p[1]); return { nombre: a.nombre, path: new Path(a.line), medio, caja: [Math.min(...xs) - m, Math.min(...ys) - m, Math.max(...xs) + m, Math.max(...ys) + m] }; });
  }
  calle(p: Point) { return numero(this.calles, p, 0, 1); }
  carrera(p: Point) { return numero(this.carreras, p, 1, -1); }

  /** Avenida que pasa por un punto. Con rumbo, solo la que va para el mismo lado o, si `cruza`, solo la que lo atraviesa. */
  avenida(x: number, y: number, holgura: number, rumbo?: Point, cruza = false) {
    let mejor: { nombre: string; d: number; rumbo: Point } | undefined;
    for (const v of this.vias) {
      if (x < v.caja[0] || y < v.caja[1] || x > v.caja[2] || y > v.caja[3]) continue; const { distance, where } = v.path.nearest(x, y); if (distance > v.medio + holgura || (mejor && distance >= mejor.d)) continue;
      const s = v.path.sample(where); if (rumbo && Math.abs(s.dx * rumbo[0] + s.dy * rumbo[1]) < 0.72 !== cruza) continue; mejor = { nombre: v.nombre, d: distance, rumbo: [s.dx, s.dy] };
    }
    return mejor;
  }

  /** Pedazo del barrio al que pertenece un punto, o el más cercano. */
  private pedazo(barrio: number, x: number, y: number) {
    const lista = this.porBarrio.get(barrio); if (!lista) return undefined; if (lista.length === 1) return lista[0].trama;
    let mejor = lista[0].trama, d = Infinity; for (const { trama, bordes } of lista) for (const b of bordes) { const e = inside([x, y], b.line) ? 0 : b.nearest(x, y).distance; if (e < d) { d = e; mejor = trama; } } return mejor;
  }
  cuadricula(trama: Trama): Cuadricula {
    const hecha = this.hechas.get(trama); if (hecha) return hecha;
    const b = this.barrios[trama.b], [mx, my] = b.semillas[0], g = (b.giro * Math.PI) / 180, este: Point = [Math.cos(g), -Math.sin(g)], norte: Point = [Math.sin(g), Math.cos(g)], derecho = Math.abs(este[0]) >= Math.SQRT1_2, pueblo = this.pueblos.some((r) => inside([mx, my], r)), curva = b.curva ?? 0;
    // Muy torcidas ya no son calles ni carreras: son diagonales y transversales.
    const torcido = Math.abs((((b.giro % 90) + 135) % 90) - 45) > 28, CALLE = torcido ? 'Diagonal' : 'Calle', CARRERA = torcido ? 'Transversal' : 'Carrera', medio = (f: number[]) => (f.length ? (f[0] + f[f.length - 1]) / 2 : 0), um = medio(trama.u), vm = medio(trama.v);
    const fila = (en: number[], punto: (k: number) => Point, esCalle: boolean): Fila => {
      const eje = punto(1), cero = punto(0), crece = esCalle ? eje[1] > cero[1] : eje[0] < cero[0], orden = [...en].sort((a, c) => (crece ? a - c : c - a)), numeros = pueblo ? orden.map((_, k) => k + 1) : enOrden(orden.map((k) => (esCalle ? this.calle(punto(k)) : this.carrera(punto(k)))));
      // Un pueblo cuenta desde su propia esquina.
      const nombres = rotular(numeros, new Set(pueblo ? [] : (esCalle ? this.calles : this.carreras).filter((a) => !CENTRO.includes(a)).map((a) => a.n)), esCalle ? 'Sur' : 'Este'); return orden.map((k, i) => ({ en: k, nombre: `${esCalle ? CALLE : CARRERA} ${nombres[i]}` })).sort((a, c) => a.en - c.en);
    };
    const local = ([x, y]: Point): Point => {
      const U = (x - mx) * este[0] + (y - my) * este[1], V = (x - mx) * norte[0] + (y - my) * norte[1]; let u = U, v = V;
      // Las calles de un barrio torcido se corrieron con ruido: se deshace para saber cuál es cuál.
      if (curva) for (let k = 0; k < 4; k++) [u, v] = [U - curva * noise(u / 170, v / 120, trama.b), V - curva * noise(u / 120, v / 170, trama.b + 50)]; return [u, v];
    };
    const t: Cuadricula = { este, norte, local, aTraves: fila(trama.u, (k) => [mx + este[0] * k + norte[0] * vm, my + este[1] * k + norte[1] * vm], !derecho), aLoLargo: fila(trama.v, (k) => [mx + este[0] * um + norte[0] * k, my + este[1] * um + norte[1] * k], derecho), medio: (b.calle ?? 8) / 2 };
    this.hechas.set(trama, t); return t;
  }

  /** Nombre de la vía que bordea un andén: `x, y` cae en la calzada y `rumbo` va a lo largo. */
  de(barrio: number, x: number, y: number, rumbo: Point): string | undefined {
    const a = this.avenida(x, y, 7, rumbo); if (a) return a.nombre; const p = this.pedazo(barrio, x, y); if (!p) return undefined; const t = this.cuadricula(p), [u, v] = t.local([x, y]), largo = Math.abs(rumbo[0] * t.este[0] + rumbo[1] * t.este[1]) > Math.SQRT1_2, [fila, en] = largo ? [t.aLoLargo, v] : [t.aTraves, u];
    const s = cercana(fila, en); return s && s.d < 16 ? s.nombre : undefined;
  }

  /** Cómo le diría alguien por teléfono dónde está: «Carrera 7 con Calle 11». */
  donde(barrio: number, x: number, y: number): string | undefined {
    const a = this.avenida(x, y, 2); const p = this.pedazo(barrio, x, y); if (!p) return a?.nombre; const t = this.cuadricula(p), [u, v] = t.local([x, y]), l = cercana(t.aLoLargo, v), c = cercana(t.aTraves, u);
    const b = a && this.avenida(x, y, 24, a.rumbo, true); if (a && b && b.nombre !== a.nombre) return `${a.nombre} con ${b.nombre}`;
    if (a) { const otra = Math.abs(a.rumbo[0] * t.este[0] + a.rumbo[1] * t.este[1]) > Math.SQRT1_2 ? c : l; return otra && otra.d < 70 ? `${a.nombre} con ${otra.nombre}` : a.nombre; }
    const [una, otra] = l && c ? (l.d < c.d ? [l, c] : [c, l]) : [l ?? c, undefined]; return una && una.d < t.medio + 9 ? (otra && otra.d < 90 ? `${una.nombre} con ${otra.nombre}` : una.nombre) : undefined;
  }
}
function cercana(fila: Fila, en: number) { let mejor: { nombre: string; d: number } | undefined; for (const f of fila) { const d = Math.abs(f.en - en); if (!mejor || d < mejor.d) mejor = { nombre: f.nombre, d }; } return mejor; }
