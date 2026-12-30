// Casa: levanta una casa colonial con muros de verdad (huecos, jambas, zócalo), piezas y tejado teja por teja.
import { PISO, VANOS, dado, dentro, type Casa, type Lado, type Point, type Ring, type Vano } from '../mundo/lote.ts';
import { encoger } from '../mundo/colonial.ts';
import { color, Marco, Masa, type Color, type Tanda } from './kit.ts';

export const PENDIENTE = 0.42; const ANG = Math.atan(PENDIENTE), LARGA = Math.hypot(1, PENDIENTE), VUELO = 0.78, TEJA = 0.26, CURSO = 0.36;
export type Suelo = (u: number, v: number) => number;
type Agua = { a: Point; n: Point; vuelo: number; lado: number };

/** Corta un polígono convexo dejando el lado donde f ≥ 0; `f` es afín. */
export function cortar(ring: Ring, f: (p: Point) => number): Ring { const out: Ring = []; ring.forEach((p, i) => { const q = ring[(i + 1) % ring.length], a = f(p), b = f(q); if (a >= -1e-6) out.push(p); if ((a < -1e-6 && b > 1e-6) || (a > 1e-6 && b < -1e-6)) { const t = a / (a - b); out.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]); } }); return out; }
const oscuro = (c: Color, k: number): Color => [c[0] * k, c[1] * k, c[2] * k];

/** Muro con huecos. Devuelve nada: pinta en `masa`. */
export function muro(masa: Masa, k: Marco, z0: number, z1: number, vanos: Pick<Vano, 'x' | 'z' | 'ancho' | 'alto'>[], suelo: (x: number) => number, op: { c: Color; pelado: number; suerte: number; zocalo?: Color; alero?: boolean; hondo?: number; mat?: 'panete' | 'adobe' | 'piedra' }) {
  const { c, pelado, suerte, zocalo, hondo = 0.4, mat = 'panete' } = op, orden = (v: number[]) => [...new Set(v.map((x) => Math.round(x * 1000) / 1000))].sort((a, b) => a - b).filter((x, i, l) => !i || x - l[i - 1] > 0.004), huecos = vanos.map((v) => [v.x - v.ancho / 2, v.x + v.ancho / 2, v.z, v.z + v.alto]);
  const xs = orden([0, k.largo, ...huecos.flatMap((h) => [h[0], h[1]]), ...Array.from({ length: Math.max(0, Math.ceil(k.largo / 1.7) - 1) }, (_, i) => ((i + 1) * k.largo) / Math.ceil(k.largo / 1.7))]).filter((x) => x >= 0 && x <= k.largo), zs = orden([z0, z1, 0, 0.55, z1 - 0.75, z1 - 0.3, ...huecos.flatMap((h) => [h[2], h[3]])].filter((z) => z >= z0 && z <= z1));
  const ao = (x: number, z: number) => { const pie = Math.min(1, 0.5 + Math.max(0, z - suelo(x)) * 0.9), alero = op.alero === false ? 1 : 1 - 0.5 * Math.max(0, Math.min(1, (z - z1 + 0.85) / 0.85)); return pie * alero; };
  for (let i = 1; i < xs.length; i++) for (let j = 1; j < zs.length; j++) {
    const [a, b, s, t] = [xs[i - 1], xs[i], zs[j - 1], zs[j]], cx = (a + b) / 2, cz = (s + t) / 2; if (huecos.some((h) => cx > h[0] && cx < h[1] && cz > h[2] && cz < h[3])) continue;
    masa.cara([k.p(a, s), k.p(b, s), k.p(b, t), k.p(a, t)], mat, c, { uv: [[a, s], [b, s], [b, t], [a, t]].map(([x, z]) => [x + suerte * 9, z]), ao: [ao(a, s), ao(b, s), ao(b, t), ao(a, t)], canto: Math.min(1, pelado + Math.max(0, 0.34 - (cz - suelo(cx)) * 0.3)), suerte });
  }
  const adentro = oscuro(c, 0.86);
  for (const [a, b, s, t] of huecos) { const o = { ao: [0.75, 0.4, 0.4, 0.75], suerte, canto: 0 }; masa.cara([k.p(a, s, 0), k.p(a, s, -hondo), k.p(a, t, -hondo), k.p(a, t, 0)], 'panete', adentro, o).cara([k.p(b, s, -hondo), k.p(b, s, 0), k.p(b, t, 0), k.p(b, t, -hondo)], 'panete', adentro, { ...o, ao: [0.4, 0.75, 0.75, 0.4] }).cara([k.p(a, t, 0), k.p(a, t, -hondo), k.p(b, t, -hondo), k.p(b, t, 0)], 'panete', adentro, { ...o, ao: 0.4 }).cara([k.p(a, s, -hondo), k.p(a, s, 0), k.p(b, s, 0), k.p(b, s, -hondo)], 'panete', adentro, { ...o, ao: 0.6 }); }
  if (!zocalo) return;
  // Zócalo pintado: sobresale tres centímetros y se interrumpe en las puertas.
  // Donde la calle baja, baja con ella.
  const alto = 0.84, top = (x: number) => Math.min(alto, suelo(x) + 1.06), puertas = huecos.filter((h) => h[2] < 0.3 && h[2] - suelo((h[0] + h[1]) / 2) < 0.8).sort((a, b) => a[0] - b[0]); let desde = 0; const tramos: [number, number][] = []; for (const h of puertas) { if (h[0] - desde > 0.08) tramos.push([desde, h[0]]); desde = h[1]; } if (k.largo - desde > 0.08) tramos.push([desde, k.largo]);
  for (const [a, b] of tramos) { const n = Math.max(1, Math.round((b - a) / 1.4)); for (let i = 0; i < n; i++) { const x = a + ((b - a) * i) / n, y = a + ((b - a) * (i + 1)) / n, f = 0.032, base = (q: number) => Math.min(suelo(q) - 0.25, alto - 0.1), s = top(x), t = top(y); masa.cara([k.p(x, base(x), f), k.p(y, base(y), f), k.p(y, t, f), k.p(x, s, f)], 'panete', zocalo, { uv: [[x, base(x)], [y, base(y)], [y, t], [x, s]].map(([p, q]) => [p + suerte * 5, q]), ao: [0.42, 0.42, 1, 1], canto: 0.42 + pelado * 0.4, suerte }).cara([k.p(x, s, f), k.p(y, t, f), k.p(y, t + 0.03, 0), k.p(x, s + 0.03, 0)], 'panete', zocalo, { ao: 1, suerte }); } }
}

/** Tejado a dos o cuatro aguas sobre un lote convexo. */
export function tejado(masa: Masa, reparto: Tanda, anillo: Ring, aguas: Agua[], z: number, palabra: string, op: { alero?: boolean } = {}) {
  const azar = dado(`teja ${palabra}`), d = (g: Agua, p: Point) => (p[0] - g.a[0]) * g.n[0] + (p[1] - g.a[1]) * g.n[1], alto = (p: Point) => z + 0.13 + PENDIENTE * Math.min(...aguas.map((g) => d(g, p)));
  const largo = 40, c = anillo.reduce((s, p) => [s[0] + p[0] / anillo.length, s[1] + p[1] / anillo.length] as Point, [0, 0] as Point); let planta: Ring = [[c[0] - largo, c[1] - largo], [c[0] + largo, c[1] - largo], [c[0] + largo, c[1] + largo], [c[0] - largo, c[1] + largo]];
  anillo.forEach((a, i) => { const b = anillo[(i + 1) % anillo.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n: Point = [-(b[1] - a[1]) / l, (b[0] - a[0]) / l], v = aguas.find((g) => g.lado === i)?.vuelo ?? 0.06; planta = cortar(planta, (p) => (p[0] - a[0]) * n[0] + (p[1] - a[1]) * n[1] + v); });
  const vistos = new Set<string>();
  aguas.forEach((g, i) => {
    let r = planta; aguas.forEach((h, j) => { if (j !== i) r = cortar(r, (p) => d(h, p) - d(g, p)); }); if (r.length < 3) return;
    const t: Point = [g.n[1], -g.n[0]], along = (p: Point) => (p[0] - g.a[0]) * t[0] + (p[1] - g.a[1]) * t[1], T = r.map(along), t0 = Math.min(...T), t1 = Math.max(...T), n = Math.max(1, Math.round((t1 - t0) / TEJA)), paso = (t1 - t0) / n;
    masa.cara(r.map((p) => [p[0], alto(p) - 0.05, -p[1]]), 'teja', oscuro(TEJADO, 0.95), { ao: 0.95, suerte: 0.45, normal: [-g.n[0] * PENDIENTE / LARGA, 1 / LARGA, g.n[1] * PENDIENTE / LARGA] });
    // Marco del agua: x a lo largo del alero, f baja hacia la calle.
    const m = new Marco([g.a[0], g.a[1]], [g.a[0] + t[0], g.a[1] + t[1]]);
    for (let k = 0; k < n; k++) {
      const s = t0 + (k + 0.5) * paso; let d0 = Infinity, d1 = -Infinity; r.forEach((p, q) => { const w = r[(q + 1) % r.length], a = along(p) - s, b = along(w) - s; if ((a < 0) === (b < 0)) return; const u = a / (a - b), e = d(g, p) * (1 - u) + d(g, w) * u; d0 = Math.min(d0, e); d1 = Math.max(d1, e); }); if (!(d1 - d0 > 0.1)) continue;
      const baja = d0 + (azar() - 0.5) * 0.035, total = (d1 - baja) * LARGA, tono = azar(); let hecho = 0;
      const pon = (pieza: string, mide: number) => { const e = baja + hecho / LARGA; reparto.poner(pieza, m.m(s, z + 0.13 + PENDIENTE * e, -e, { giro: (azar() - 0.5) * 0.016, cabeceo: ANG, escala: [paso / TEJA, 1, 1] }), { suerte: 0.12 + 0.86 * Math.min(1, Math.max(0.02, tono * 0.45 + azar() * 0.55)) }); hecho += mide; };
      if (total > CURSO * 1.4) pon('tejas_filo', CURSO * 2); while (total - hecho > CURSO * 4.5) pon('tejas', CURSO * 5); while (total - hecho > 0.16) pon('teja_una', CURSO);
    }
    // Alero de canecillos bajo el agua, y uno más afuera cuando hay balcón.
    if (g.vuelo > 0.3 && op.alero !== false) { const l = Math.hypot(anillo[(g.lado + 1) % anillo.length][0] - g.a[0], anillo[(g.lado + 1) % anillo.length][1] - g.a[1]), q = Math.max(1, Math.round((l + 0.1) / 1.2)), k = new Marco(anillo[g.lado], anillo[(g.lado + 1) % anillo.length], z), e = (l + 0.1) / q / 1.2; for (const f of g.vuelo > 1 ? [0, g.vuelo - VUELO] : [0]) for (let x = 0; x < q; x++) reparto.poner('alero', k.m(-0.05 + (x + 0.5) * e * 1.2, -PENDIENTE * f, f, { escala: [e, 1, 1] }), { a: MADERA }); }
    // Caballetes en cumbrera y limatesas.
    r.forEach((p, q) => { const w = r[(q + 1) % r.length], j = aguas.findIndex((h, o) => o !== i && Math.abs(d(h, p) - d(g, p)) < 0.02 && Math.abs(d(h, w) - d(g, w)) < 0.02), l = Math.hypot(w[0] - p[0], w[1] - p[1]); if (l < 0.2) return; if (j >= 0) { const llave = `${Math.min(i, j)}-${Math.max(i, j)}`; if (vistos.has(llave)) return; vistos.add(llave); } else if (d(g, p) < -0.02 && Math.abs(d(g, p) - d(g, w)) < 0.02) return; const [x, y] = alto(p) <= alto(w) ? [p, w] : [w, p], sube = Math.atan2(alto(y) - alto(x), l), eje = new Marco(x, y), nq = Math.max(1, Math.round(l / 0.37)); for (let s = 0; s < nq; s++) { const at = ((s + 0.5) * l) / nq; reparto.poner('caballete', eje.m(at, alto(x) + (alto(y) - alto(x)) * (at / l) + (j >= 0 ? 0.05 : 0.02), 0, { giro: -Math.PI / 2, cabeceo: sube, escala: j >= 0 ? [1, 1, 1] : [0.75, 0.8, 1] }), { suerte: 0.2 + azar() * 0.7 }); } });
  });
  return { alto, planta };
}
const MADERA = color('#6b4a30');
/** Capa de abajo del tejado: es lo único que se ve de lejos, así que lleva el tono promedio de las tejas. */
const TEJADO = color('#ffe2bd');

/** Qué lados botan agua: los que dan a la calle o al patio, y siempre al menos dos enfrentados. */
export function aguasDe(casa: Casa): Agua[] {
  const { lados, anillo } = casa, si = lados.map((l) => l.clase !== 'medianera'); if (anillo.length === 4) { const pares = [[0, 2], [1, 3]], con = pares.filter(([a, b]) => si[a] || si[b]); for (const [a, b] of con.length ? con : [pares[0]]) if (con.length < 2 || (si[a] && si[b]) || lados[a].largo > 4) si[a] = si[b] = true; }
  return lados.flatMap((l, i) => { if (!si[i]) return []; const n: Point = [-(l.b[1] - l.a[1]) / l.largo, (l.b[0] - l.a[0]) / l.largo]; return [{ a: l.a, n, lado: i, vuelo: l.clase === 'medianera' ? 0.02 : l.balcon ? 1.12 : l.clase === 'calle' ? VUELO : 0.45 }]; });
}

export function levantar(casa: Casa, q: { id: string }, suelo: Suelo, masa: Masa, reparto: Tanda) {
  const { lote, lados, piso, alto, semilla, patio } = casa, azar = dado(`casa ${q.id} ${lote.id}`), paredes = color(lote.muro), pinta = color(lote.madera), zocalo = color(lote.zocalo), gasto = lote.gasto ?? 1, pelado = azar() * 0.42 * gasto, op = { a: pinta, b: paredes }, aguas = aguasDe(casa), techo = casa.patio ? claustro(casa, casa.patio, `${q.id} ${lote.id}`, paredes, pinta, suelo, masa, reparto) : tejado(masa, reparto, casa.anillo, aguas, piso + alto, `${q.id} ${lote.id}`);
  lados.forEach((l, i) => {
    // Las medianeras se meten un centímetro para que dos casas pegadas no compartan el mismo plano.
    const mete = l.clase === 'medianera' ? 0.015 / l.largo : 0, nx = -(l.b[1] - l.a[1]) * mete, ny = (l.b[0] - l.a[0]) * mete, k = new Marco([l.a[0] + nx, l.a[1] + ny], [l.b[0] + nx, l.b[1] + ny], piso), bajo = (x: number) => { const p = k.planta(x, 0.3); return suelo(...p) - piso; }, hondo = Math.min(...[0, 0.25, 0.5, 0.75, 1].map((t) => bajo(t * l.largo))) - 0.35, conAgua = patio !== undefined || aguas.some((g) => g.lado === i);
    muro(masa, k, hondo, alto, l.vanos, bajo, { c: paredes, pelado: l.clase === 'calle' ? pelado : 0.45 * gasto, suerte: semilla, zocalo: l.clase === 'calle' ? zocalo : undefined, alero: conAgua });
    // Hastial: el muro sigue hasta tocar el tejado.
    if (!conAgua) { const n = Math.ceil(l.largo / 0.6), h = (t: number) => { const p = k.planta(t * l.largo, -0.02); return techo.alto(p) - piso - 0.04; }; for (let s = 0; s < n; s++) { const a = s / n, b = (s + 1) / n; if (h(a) > alto || h(b) > alto) masa.cara([k.p(a * l.largo, alto), k.p(b * l.largo, alto), k.p(b * l.largo, Math.max(alto, h(b))), k.p(a * l.largo, Math.max(alto, h(a)))], 'panete', paredes, { uv: [[a, 0], [b, 0], [b, h(b) - alto], [a, h(a) - alto]].map(([x, y]) => [x * l.largo, y + alto]), canto: 0.45, suerte: semilla }); } }
    for (const v of l.vanos) reparto.poner(v.pieza, k.m(v.x, v.z), { ...op, suerte: azar() });
    if (l.balcon) balcon(k, l, masa, reparto, op, azar); for (const v of l.vanos) if (v.pieza === 'puerta_balcon' && !l.balcon) reparto.poner('balcon_corto', k.m(v.x, PISO), { ...op, suerte: azar() });
  });
  return { techo };
}

/** Casa de patio: cuatro crujías a dos aguas, corredor de columnas adentro y un jardín en la mitad. */
function claustro(casa: Casa, patio: Ring, palabra: string, paredes: Color, pinta: Color, suelo: Suelo, masa: Masa, reparto: Tanda) {
  const { anillo, lados, piso, alto } = casa, bajo = Math.max(piso, ...patio.map((p) => suelo(...p) + 0.06)), azar = dado(`patio ${palabra}`), techos: { anillo: Ring; alto: (p: Point) => number }[] = [], corredor = encoger(patio, -1.5);
  lados.forEach((l, i) => {
    const j = (i + 1) % 4, cruj: Ring = [anillo[i], anillo[j], patio[j], patio[i]], n: Point = [-(l.b[1] - l.a[1]) / l.largo, (l.b[0] - l.a[0]) / l.largo], t = tejado(masa, reparto, cruj, [{ a: l.a, n, lado: 0, vuelo: l.clase === 'medianera' ? 0.02 : l.balcon ? 1.12 : l.clase === 'calle' ? VUELO : 0.45 }, { a: patio[j], n: [-n[0], -n[1]], lado: 2, vuelo: 0.4 }], piso + alto, `${palabra} ${i}`); techos.push({ anillo: cruj, alto: t.alto });
    // Muro del fondo del corredor y sus columnas de madera sobre basa de piedra.
    const k = new Marco(corredor[j], corredor[i], piso), c = new Marco(patio[j], patio[i], piso), puertas: Pick<Vano, 'x' | 'z' | 'ancho' | 'alto' | 'pieza'>[] = [], q = Math.max(1, Math.floor((k.largo - 1) / 3)); for (let x = 0; x < q; x++) for (let z = 0; z < casa.lote.pisos; z++) { const pieza = z ? 'puerta_balcon' : (x + i) % 3 === 1 ? 'ventana_reja' : 'puerta_tablero', [ancho, alto] = VANOS[pieza]; puertas.push({ x: ((x + 0.5) * k.largo) / q, z: z * PISO + (z ? 0.12 : pieza === 'ventana_reja' ? 1 : 0), ancho, alto, pieza }); } for (const v of puertas) reparto.poner(v.pieza, k.m(v.x, v.z), { a: pinta, b: paredes, suerte: azar() }); muro(masa, k, -0.4, alto, puertas, () => 0, { c: paredes, pelado: 0.3 * (casa.lote.gasto ?? 1), suerte: azar(), alero: true, zocalo: pinta });
    const m = Math.max(1, Math.round(c.largo / 2.3)); for (let x = 0; x < m; x++) for (const z of casa.lote.pisos > 1 ? [0, PISO] : [0]) { const h = (z ? alto : casa.lote.pisos > 1 ? PISO : alto) - z; masa.caja(c, [(x * c.largo) / m + 0.1, z + h / 2, -0.12], [0.17, h, 0.17], 'pintada', pinta, { ao: 0.75, canto: 0.4 }); } if (casa.lote.pisos > 1) masa.caja(c, [c.largo / 2, PISO, -0.75], [c.largo + 1.4, 0.2, 1.5], 'madera', MADERA, { ao: 0.6 }).caja(c, [c.largo / 2, PISO + 0.95, -0.12], [c.largo, 0.09, 0.09], 'pintada', pinta, { ao: 0.8 });
  });
  masa.cara(corredor.map((p) => [p[0], bajo, -p[1]]), 'tablon', color('#e2c4a8'), { ao: 0.8, uv: corredor }); const c = patio.reduce((s, p) => [s[0] + p[0] / 4, s[1] + p[1] / 4] as Point, [0, 0] as Point), pon = (pieza: string, p: Point, e: number, a = azar() * 6) => reparto.poner(pieza, new Marco(p, [p[0] + Math.cos(a), p[1] + Math.sin(a)], bajo).m(0, 0.02, 0, { escala: [e, e, e] }), { suerte: azar() });
  // En los patios grandes hay fuente de piedra y cuatro jardineras en cruz; en los chicos, un árbol.
  if (Math.hypot(patio[0][0] - patio[2][0], patio[0][1] - patio[2][1]) > 22) { pon('fuente', c, 0.8, 0); for (let i = 0; i < 4; i++) { const p = patio[i], a: Point = [p[0] + (c[0] - p[0]) * 0.45, p[1] + (c[1] - p[1]) * 0.45], l = casa.lados[0], m = new Marco(a, [a[0] + (l.b[0] - l.a[0]) / l.largo, a[1] + (l.b[1] - l.a[1]) / l.largo], bajo); masa.caja(m, [0, 0.2, 0], [5.2, 0.4, 5.2], 'piedra', color('#d8cfbf'), { ao: 0.8, canto: 0.6 }).caja(m, [0, 0.415, 0], [4.7, 0.05, 4.7], 'tierra', color('#7d6a4c'), { ao: 0.7 }); pon('arbol', a, 0.6 + azar() * 0.25); for (let j = 0; j < 4; j++) pon('macetas', m.planta(j < 2 ? -1.6 : 1.6, j % 2 ? -1.6 : 1.6), 1.3); } }
  else if (azar() < 0.62) pon('arbol', c, 0.62 + azar() * 0.4); for (const p of patio) pon('macetas', [p[0] + (c[0] - p[0]) * 0.22, p[1] + (c[1] - p[1]) * 0.22], 0.9 + azar() * 0.4);
  return { alto: (p: Point) => { let h = -Infinity; for (const t of techos) if (dentro(p, t.anillo)) h = Math.max(h, t.alto(p)); return h > -Infinity ? h : piso + alto; } };
}

function balcon(k: Marco, l: Lado, masa: Masa, reparto: Tanda, op: { a: Color; b: Color }, azar: () => number) {
  const { x0, x1 } = l.balcon!, n = Math.max(1, Math.round((x1 - x0) / 1.2)), w = (x1 - x0) / n, e: [number, number, number] = [w / 1.2, 1, 1]; for (let i = 0; i < n; i++) reparto.poner('balcon_tramo', k.m(x0 + (i + 0.5) * w, PISO, 0, { escala: e }), { ...op, suerte: azar() });
  for (const x of [x0 + 0.04, x1 - 0.04]) reparto.poner('balcon_lado', k.m(x, PISO), op); const pies = Math.max(1, Math.round((x1 - x0) / 2.4)); for (let i = 0; i <= pies; i++) reparto.poner('balcon_pie', k.m(x0 + 0.06 + ((x1 - x0 - 0.12) * i) / pies, PISO), op);
  masa.caja(k, [(x0 + x1) / 2, PISO + 2.49, 0.82], [x1 - x0 + 0.3, 0.17, 0.14], 'pintada', op.a, { ao: 0.75, canto: 0.2 });
}
