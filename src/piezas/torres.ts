// Torres del centro: las cinco que hacen el perfil de la ciudad, con su plazoleta, y los edificios de oficinas que las rodean, armados por módulos de tres metros.
import * as THREE from 'three';
import type { Farol } from '../arte/detalle.ts';
import { CONVERSA, DE_PIE, type Quien, type Quieto } from '../arte/gente.ts';
import type { Lado } from '../mundo/barrio.ts';
import { alBorde, dado, dentro, type Point, type Ring } from '../mundo/lote.ts';
import type { Plan } from '../mundo/plano.ts';
import { conjuntosDe, planta, torresDe, type Estilo, type Sitio, type Torre } from '../mundo/torres.ts';
import type { Taller } from './cuadra.ts';
import { color, Marco, Masa, Tanda, type Color, type Kit, type Reparto } from './kit.ts';
import { cara } from './muros.ts';
import type { Pintura } from './pintura.ts';
import { losa, plano } from './trazos.ts';

type Fila = [pieza: string, x: number, f: number, z: number, giro: number];
/** Punto a `u` metros del centro de cada cara de un cuerpo de `w` por `d`: frente, derecha, fondo e izquierda. */
const linea = (i: number, u: number, w: number, d: number): Point => ([[u, 0], [w / 2, -d / 2 - u], [-u, -d], [-w / 2, -d / 2 + u]] as Point[])[i];
function* vuelta(pieza: string, nx: number, nd: number, w: number, d: number, z: number, x = 0, f = 0, { entrada = false, cual }: { entrada?: boolean; cual?: (i: number, j: number) => string } = {}): Generator<Fila> { for (const [i, n] of [nx, nd, nx, nd].entries()) for (let j = 0; j < n; j++) { const [a, b] = linea(i, ((j + 0.5) / n - 0.5) * (i % 2 ? d : w), w, d); yield [entrada && !i && 2 * j + 1 === n ? 'entrada' : cual ? cual(i, j) : pieza, x + a, f + b, z, i]; } }
/** Replanteo de cada torre, tal como la entregó quien la modeló. El giro va en cuartos de vuelta. */
const PLANES: Record<string, { sigla: string; filas: () => Generator<Fila> }> = {
  colpatria: { sigla: 'col', *filas() { yield* vuelta('zocalo', 7, 7, 42, 42, 0, 0, -0.5, { entrada: true }); yield ['terraza', 0, 0, 6.37, 0]; for (let k = 0; k < 45; k++) yield* vuelta('fuste', 6, 6, 36, 36, 6.8 + 3.4 * k, 0, -3.5); for (let i = 0; i < 4; i++) { const [x, f] = linea(i, 17.8, 36, 36); yield ['retorno', x, f - 3.5, 6.8, i]; } yield* vuelta('mirador', 6, 6, 36, 36, 159.8, 0, -3.5); yield ['cubierta', 0, -3.5, 162.71, 0]; } },
  avianca: { sigla: 'avi', *filas() { yield* vuelta('fondo', 3, 3, 18, 18, 0, 0, -10, { entrada: true }); yield ['transferencia', 0, 0, 6.163, 0]; for (let i = 0; i < 4; i++) { const [x, f] = linea(i, 17, 38, 38); yield ['pie', x, f, 0, i]; yield ['columna', x, f, 6.8, i]; } for (let k = 0; k < 37; k++) for (let i = 0; i < 4; i++) for (let u = -12; u < 13; u += 6) { const [x, f] = linea(i, u, 38, 38); yield ['pantalla', x, f, 6.8 + k * 3.4, i]; } yield ['corona', 0, 0, 132.6, 0]; } },
  bacata: { sigla: 'bac', *filas() {
    for (let i = 0; i < 4; i++) { const n = i % 2 ? 6 : 7; for (let j = 0; j < n; j++) { const [x, f] = linea(i, 6 * (j - (n - 1) / 2), 51, 46); yield [!i && j === 3 ? 'entrada' : 'local', x, f, 0, i]; yield ['galeria', x, f, 6.8, i]; } }
    for (const x of [-23.25, 23.25]) for (const f of [0, -41]) yield ['nucleo', x, f, 0, 0]; yield ['placa', 0, 0, 9.984, 0];
    for (const [x, f, n, a, b] of [[-11.4, -3, 4, 0, 42], [-14.4, -3, 3, 42, 49], [13.2, -19, 3, 0, 34]]) { for (let k = a; k < b; k++) yield* vuelta('vidrio', n, 4, n * 6, 24, 10.4 + k * 3.4, x, f, { cual: (i, j) => (i % 2 || (!j && i === 2) || k % 11 === 8 ? 'vidrio' : [3, 4].includes((k * 7 + j * 3 + i) % 9) ? 'habitado' : 'balcon') }); yield [n === 4 ? 'techo_alto' : 'techo_bajo', x, f, 10.4 + b * 3.4 - 0.215, 0]; }
  } },
  // El conjunto sube 2,40 m para entrar a nivel: sobran las gradas y el patio hundido.
  atrio: { sigla: 'atr', *filas() { for (const x of [-15.5, 15.5]) yield ['jardin', x, 0, -4.3, 0]; yield* vuelta('pasaje', 5, 5, 30, 30, -2.4, 0, -16, { entrada: true }); for (let i = 0; i < 4; i++) { const [x, f] = linea(i, 14.72, 30, 30); yield ['nudo', x, f - 16, -2.4, i]; for (let j = 0; j < 6; j++) { const [a, b] = linea(i, 0, 30, 30); yield ['cruz', a, b - 16, 27.2 * j, i]; } } for (let k = 0; k < 47; k++) yield* vuelta('piel', 5, 5, 30, 30, 4.4 + 3.4 * k, 0, -16); yield ['remate', 0, -16, 163.2, 0]; } },
  'avenida-chile': { sigla: 'chi', *filas() {
    yield* vuelta('vitrina', 9, 9, 54, 54, 0, 0, 0, { entrada: true }); yield ['losa', 0, 0, 6.414, 0];
    for (const [u, v, n] of [[-13, -4, 19], [13, -25, 16]]) { for (let k = 0; k < n; k++) for (let i = 0; i < 4; i++) { const z = 6.8 + k * 3.4, c = i % 2 ? 3 : 2; for (let j = 0; j < c; j++) { const [x, f] = linea(i, 6 * (j - (c - 1) / 2), 18, 24); yield [j ? 'cinta' : 'machon', u + x, v + f, z, i]; } const [x, f] = linea(i, i % 2 ? 9 : 6, 18, 24), [dx, df] = [[1.5, -1.5], [-1.5, -1.5], [-1.5, 1.5], [1.5, 1.5]][i]; yield ['ochava', u + x + dx, v + f + df, z, i + 0.5]; } const h = 6.8 + n * 3.4; yield ['corona', u, v, h, 0]; yield ['cuarto', u, v - 6, h + 0.4, 0]; }
  } },
};
const ALTO = 27, CLARO = color('#e8e4da'), CONCRETO = color('#b9b6ad'), AZOTEA = color('#a9a59b'), GENTE: Quien[] = ['oficinista', 'ejecutiva', 'oficinista', 'universitaria', 'estudiante', 'abuelo', 'senora', 'domiciliario', 'ejecutiva', 'roquero', 'artista'];
/** De cierta altura para arriba el detalle fino no se alcanza a ver desde la calle: va siempre la pieza sencilla. */
export function conAltura(kit: Kit, nombres: Iterable<string>) { for (const n of nombres) { const f = kit.formas.get(n); if (f && !kit.formas.has(`${n}_alto`)) kit.formas.set(`${n}_alto`, { a: f.b, b: f.b }); } }
const MODULOS = ['franja', 'reticula', 'cortina', 'parasol', 'ladrillo', 'esquina_cortina', 'esquina_franja', 'esquina_reticula'].map((n) => `per_${n}`), alcance = (nombres: string[], cerca: number, lejos: number, sombra = true) => Object.fromEntries(nombres.flatMap((n) => [n, `${n}_alto`].map((k) => [k, { cerca, lejos, sombra }])));
export const ALCANCES_TORRES = {
  ...alcance(MODULOS, 17, 260), ...alcance(['per_vestibulo', 'per_marquesina'], 20, 240), ...alcance(['per_antepecho', 'per_plazoleta'], 16, 200), ...alcance(['per_maquinas', 'per_enfriador', 'per_antena', 'per_gondola'], 24, 300),
  ...alcance(['col_zocalo', 'bac_local', 'chi_vitrina'], 22, 420), ...alcance(['col_entrada', 'avi_entrada', 'bac_entrada', 'atr_entrada', 'chi_entrada'], 24, 420),
  ...alcance(['col_fuste', 'col_mirador', 'col_retorno', 'avi_pantalla', 'bac_vidrio', 'atr_piel', 'chi_cinta', 'chi_machon', 'chi_ochava', 'avi_fondo', 'atr_pasaje', 'bac_galeria', 'bac_nucleo'], 30, 1500, false), ...alcance(['bac_balcon', 'bac_habitado', 'atr_cruz', 'atr_nudo', 'avi_columna', 'avi_pie', 'atr_jardin'], 30, 1500),
  ...alcance(['col_terraza', 'col_cubierta', 'avi_transferencia', 'avi_corona', 'bac_placa', 'bac_techo_alto', 'bac_techo_bajo', 'atr_remate', 'chi_losa', 'chi_corona', 'chi_cuarto'], 60, 2600),
};

export type Emblemas = { grupo: THREE.Group; faroles: Farol[]; gente: Quieto[]; rutas: Ring[]; techos: { ring: Ring; z: number }[] };
export function emblemasAltos(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto): Emblemas {
  const o: Emblemas = { grupo: new THREE.Group(), faroles: [], gente: [], rutas: [], techos: [] }, tanda = new Tanda(kit), piso = new Masa(); o.grupo.name = 'torres'; conAltura(kit, [...kit.formas.keys()].filter((n) => /^(per|col|avi|bac|atr|chi)_/.test(n)));
  for (const s of torresDe(plan)) {
    const { sigla, filas } = PLANES[s.id], azar = dado(`emblema ${s.id}`), k = marcoDe(s), z0 = s.ficha.sube;
    for (const [pieza, x, f, z, giro] of filas()) tanda.poner(`${sigla}_${pieza}${z > ALTO ? '_alto' : ''}`, k.m(x, z + z0, f, { giro: (giro * Math.PI) / 2 }), { a: CLARO, b: CLARO, suerte: azar() });
    solar(piso, s, k, 2.4); const quien = () => GENTE[Math.floor(azar() * GENTE.length)], puesto = s.id === 'avianca' ? -10 : s.id === 'atrio' ? -16 : 0;
    // Quien cuida la puerta, quien espera a alguien y la luz del vestíbulo.
    { const p = planta(s, 2.3, puesto + 0.7), q = planta(s, 2.3, puesto + 9); o.gente.push({ x: p[0], y: p[1], turn: -Math.atan2(q[0] - p[0], q[1] - p[1]), quien: 'celador', pose: DE_PIE }); } for (const x of [-9, 0, 9]) { const p = k.p(x, 3.4, puesto + 1.6); o.faroles.push([p[0], p[1], p[2], x ? 0.55 : 0.95, false]); }
    const abierto = s.id === 'avianca' ? [[-14, -6, -34, -3], [6, 14, -34, -3]] : s.id === 'atrio' ? [[-6, 6, -14, -2]] : [[-s.ancho / 2 + 4, s.ancho / 2 - 4, 0.6, 2.2]]; for (const [x0, x1, f0, f1] of abierto) for (let i = 0; i < 4; i++) { const x = x0 + azar() * (x1 - x0), f = f0 + azar() * (f1 - f0), a = planta(s, x, f), b = planta(s, x + 0.75, f + 0.1), dos = azar() < 0.5; if (s.id === 'avianca' && f < -9 && f > -29 && Math.abs(x) < 10) continue; const mira = (p: Point, q: Point) => -Math.atan2(q[0] - p[0], q[1] - p[1]); o.gente.push({ x: a[0], y: a[1], turn: dos ? mira(a, b) : azar() * 6, quien: quien(), pose: dos ? CONVERSA : DE_PIE }); if (dos) o.gente.push({ x: b[0], y: b[1], turn: mira(b, a), quien: quien(), pose: DE_PIE }); }
    if (s.ficha.cubre) { const [x0, x1, f0, f1, z] = s.ficha.cubre; o.techos.push({ ring: [planta(s, x0, f0), planta(s, x1, f0), planta(s, x1, f1), planta(s, x0, f1)], z: s.z + z }); for (const x of [-13, 13]) for (const f of [-6, -19, -32]) { const p = k.p(x, 5.9, f); o.faroles.push([p[0], p[1], p[2], 0.8, false]); } o.rutas.push([planta(s, -13, -5), planta(s, 13, -5), planta(s, 13, -33), planta(s, -13, -33)]); }
  }
  // Las torres corrientes que tienen lote propio se arman igual que las de la cuadra.
  const obra = new Masa(); for (const s of conjuntosDe(plan)) { solar(piso, s, marcoDe(s), 2.4); const t: Taller = { casas: [], masa: obra, reparto: tanda, suelo: () => s.z, fijos: [], faroles: [], laminas: new Map(), gente: [] }; for (const q of s.torres) for (const _ of levantarTorre(t, q, q.anillo)); o.faroles.push(...t.faroles.map(([a, z, b, f, d]): Farol => [a, z, -b, f, d])); o.gente.push(...t.gente.map((g): Quieto => ({ x: g.p[0], y: g.p[1], turn: -Math.atan2(g.mira[0] - g.p[0], g.mira[1] - g.p[1]), quien: g.quien, pose: g.pose }))); }
  { const x = obra.malla(pinta.material); x.name = 'torres'; o.grupo.add(x); }
  reparto.sumar('torres', tanda); const m = piso.malla(pinta.suelo); m.castShadow = false; m.name = 'plazoletas'; o.grupo.add(m); return o;
}
const marcoDe = (s: Sitio) => new Marco(s.origen, planta(s, 1, 0), s.z);
/** Piso de losas grandes con el borde a la vista donde el terreno cae. */
export function solar(m: Masa, s: Sitio, k: Marco, margen: number, tono: Color = color('#cfcabd'), /** Lo que ya trae piso propio: lados, fondo y frente. */ hueco?: [number, number, number, number]) {
  const x0 = -s.ancho / 2 - margen, x1 = -x0, f0 = -s.fondo - margen, f1 = margen, nx = Math.round((x1 - x0) / 3), nf = Math.round((f1 - f0) / 3), w = (x1 - x0) / nx, h = (f1 - f0) / nf;
  for (let i = 0; i < nx; i++) for (let j = 0; j < nf; j++) { if (hueco && x0 + i * w > hueco[0] && x0 + (i + 1) * w < hueco[1] && f0 + j * h > hueco[2] && f0 + (j + 1) * h < hueco[3]) continue; const g = 0.93 + (((i * 0.618 + j * 0.382) * 7.3) % 1) * 0.12; losa(m, k, x0 + i * w, x0 + (i + 1) * w, f0 + j * h, f0 + (j + 1) * h, 0, 'laja', [tono[0] * g, tono[1] * g, tono[2] * g], { ao: 0.97, suerte: (i * 0.37 + j * 0.61) % 1 }); }
  for (const [a, b, l] of [[k.planta(x0, f1), k.planta(x1, f1), x1 - x0], [k.planta(x1, f1), k.planta(x1, f0), f1 - f0], [k.planta(x1, f0), k.planta(x0, f0), x1 - x0], [k.planta(x0, f0), k.planta(x0, f1), f1 - f0]] as [Point, Point, number][]) plano(m, new Marco(a, b, s.z), 0, l, -2.2, 0, 0, 'concreto', CONCRETO, { ao: [0.6, 0.6, 1, 1] });
}

const ESQUINA: Record<Estilo, string> = { franja: 'per_esquina_franja', ladrillo: 'per_esquina_franja', reticula: 'per_esquina_reticula', cortina: 'per_esquina_cortina', parasol: 'per_esquina_cortina' }, MACHON = 0.6;
/** Un edificio de oficinas: vestíbulo, locales y pisos hasta la azotea. */
export function* levantarTorre(o: Taller, q: Torre, manzana: Ring): Generator<void> {
  const { masa: m } = o, azar = dado(`obra ${q.id}`), marco = (l: Lado) => new Marco(l.a, l.b, q.piso), tono = { a: color(q.hierro), b: q.tinte }, n = q.lados.length, h = (q.alto - q.base) / q.pisos, bajo = (l: Lado, x: number) => o.suelo(...marco(l).planta(x, 0.4)) - q.piso, muro = q.estilos[q.principal] === 'ladrillo' ? 'cocido' : 'estuco';
  const pon = (pieza: string, l: Lado, x: number, z: number, escala: [number, number, number] = [1, 1, 1], f = 0, luz = 0) => o.reparto.poner(z > ALTO ? `${pieza}_alto` : pieza, marco(l).m(x, z, f, { escala }), { ...tono, luz, suerte: azar() });
  for (const [i, l] of q.lados.entries()) {
    const k = marco(l), pie = Math.min(...[0, 0.25, 0.5, 0.75, 1].map((u) => bajo(l, u * l.largo))) - 0.4; if (l.largo < 0.3) continue;
    if (l.clase === 'medianera' || l.largo < 2.4) { plano(m, k, 0, l.largo, Math.min(pie, 0), q.alto, 0, muro, q.tinte, { ao: [0.7, 0.7, 1, 1], suerte: q.semilla }); if (q.esquinas[i]) for (let z = 0; z < q.pisos; z++) pon(ESQUINA[q.estilos[i]], l, MACHON / 2, q.base + z * h, [1, h / 3.4, 1]); continue; }
    if (pie < 0) plano(m, k, 0, l.largo, pie, 0.02, 0, 'concreto', CONCRETO, { ao: [0.55, 0.55, 0.95, 0.95] });
    const x0 = q.esquinas[i] ? MACHON : 0, x1 = l.largo - (q.esquinas[(i + 1) % n] ? MACHON : 0), W = x1 - x0, c = Math.max(1, Math.round(W / 3)), w = W / c, estilo = q.estilos[i];
    // La base: vestíbulo en la entrada, vitrinas a la calle y pisos corrientes hacia el patio.
    if (l.clase === 'calle' && W > 4.2 && q.base > 5) { const b = Math.max(1, Math.round(W / 6)), a = W / b, medio = i === q.principal ? b >> 1 : -1; for (let j = 0; j < b; j++) { const x = x0 + (j + 0.5) * a; if (j === medio) { pon('per_vestibulo', l, x, 0, [a / 6, 1, 1], 0, 0.03); pon('per_marquesina', l, x, 3.4, [a / 6, 1, 1], 0.09); const p = k.planta(x, 1.7); o.faroles.push([p[0], q.piso + 3.1, p[1], 0.85, false]); if (azar() < 0.6) o.gente.push({ p: k.planta(x + 2.2, 0.6), mira: k.planta(x + 2.2, 6), quien: 'celador', pose: DE_PIE }); } else pon(q.bajos, l, x, 0, [a / 6, 1, 1], 0, 0.02); } }
    else for (let z = 0; z < q.base - 1; z += 3.4) for (let j = 0; j < c; j++) pon(`per_${estilo}`, l, x0 + (j + 0.5) * w, z, [w / 3, 1, 1]);
    yield; for (let z = 0; z < q.pisos; z++) for (let j = 0; j < c; j++) pon(`per_${estilo}`, l, x0 + (j + 0.5) * w, q.base + z * h, [w / 3, h / 3.4, 1]);
    if (q.esquinas[i]) { for (let z = 0; z < q.base - 1; z += 3.4) pon(ESQUINA[estilo], l, MACHON / 2, z); for (let z = 0; z < q.pisos; z++) pon(ESQUINA[estilo], l, MACHON / 2, q.base + z * h, [1, h / 3.4, 1]); }
    { const b = Math.max(1, Math.round(l.largo / 3)), a = l.largo / b; for (let j = 0; j < b; j++) pon('per_antepecho', l, (j + 0.5) * a, q.alto, [a / 3, 1, 1]); }
    // Banca y jardinera donde el andén se ensancha.
    if (l.clase === 'calle' && W > 13) for (const u of [0.22, 0.8]) { const x = l.largo * u, lejos = k.planta(x, 4.4); if (azar() < 0.5 && dentro(lejos, manzana) && alBorde(lejos, manzana).d > 1.4) { const z = o.suelo(...k.planta(x, 2.6)); if (Math.abs(z - o.suelo(...k.planta(x - 3, 2.6))) + Math.abs(z - o.suelo(...k.planta(x + 3, 2.6))) > 0.3) continue; o.reparto.poner('per_plazoleta', k.m(x, z - q.piso, 3.62, { giro: Math.PI }), { ...tono, suerte: azar() }); for (let d = -2.5; d <= 2.5; d += 1) o.fijos.push([...k.planta(x + d, 1.6), 0.55]); } }
    if (l.clase === 'calle' && azar() < 0.5) { const x = 1 + azar() * (l.largo - 2), p = k.planta(x, 1), s = k.planta(x + 0.8, 1.05); o.gente.push({ p, mira: s, quien: GENTE[Math.floor(azar() * GENTE.length)], pose: CONVERSA }, { p: s, mira: p, quien: GENTE[Math.floor(azar() * GENTE.length)], pose: DE_PIE }); }
    yield;
  }
  cara(m, q.anillo, q.piso + q.alto, 'concreto', AZOTEA, 0.9, 1); const [ux, uy] = q.hacia;
  for (const { pieza, p } of q.azotea) o.reparto.poner(q.alto > ALTO ? `${pieza}_alto` : pieza, new Marco(p, [p[0] + ux, p[1] + uy], q.piso).m(0, q.alto, 0), { ...tono, suerte: azar() });
  if (q.gondola !== undefined) { const l = q.lados[q.gondola]; o.reparto.poner('per_gondola', marco(l).m(l.largo * (0.25 + azar() * 0.5), q.alto - 3.4 * Math.floor(azar() * Math.max(1, q.pisos - 3)) + 0.1, 0.4), { ...tono, suerte: azar() }); }
  yield;
}
