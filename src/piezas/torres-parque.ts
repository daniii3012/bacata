// Las Torres del Parque de cerca: los gajos piso por piso, sus balcones y terrazas, y la plaza de tablón que une los tres patios.
import earcut from 'earcut';
import { CONVERSA, DE_PIE, EN_BANCA, SENTADO, type Quien } from '../arte/gente.ts';
import { pisoDe } from '../mundo/hito.ts';
import type { Plan, Point, Ring } from '../mundo/plano.ts';
import { alturaDe, ALTA, angulo, ANTEPLAZA, BANCAS, DISCO, enSalida, FAROLAS, FUENTES, GAJO, MATERAS, MATEROS, MESAS, MUROS, NORTE, PASOS, PATIO, PIE, PISO, PLAZA, polar, PUESTOS, RI, RO, ROTONDA, SALIDAS, SUBIDA, SUELO, SUR, TEATRO, TORRES, TORRES_PARQUE, DIENTE, type Torre } from '../mundo/torres-parque.ts';
import { Armado, grande } from './hito.ts';
import { color, Marco, type Color, type Kit, type Reparto } from './kit.ts';
import type { Material, Pintura } from './pintura.ts';
import { conAltura } from './torres.ts';
import { viga, type P3 } from './trazos.ts';

const RAD = Math.PI / 180, FONDO = (RI + RO) / 2, ALTO = 24;
const PISO_: Color[] = ['#ffe9d4', '#f6dcc4', '#fff3e2'].map(color), CINTA: Color[] = ['#d2a68c', '#c89a7f'].map(color), LADRILLO = color('#f2dcc6'), REMATE = color('#b57150'), TIERRA = color('#6a5438');
const PANOS = ['dentro', 'dentro_mata', 'dentro_flor', 'dentro_logia', 'fuera', 'fuera_ciega'], BALCONES = ['balcon', 'balcon_mata', 'balcon_estar'], CULATAS = ['lado', 'lado_ciego', 'lado_puerta', 'aleta'], REMATES = ['terraza', 'terraza_verde', 'pretil', 'cubierta', 'aleta_tapa'];
const alcance = (nombres: string[], cerca: number, lejos: number) => Object.fromEntries(nombres.flatMap((n) => [`tor_${n}`, `tor_${n}_alto`].map((k) => [k, grande(cerca, lejos)])));
export const ALCANCES_TORRES_PARQUE = { ...alcance(PANOS, 30, 1500), ...alcance(BALCONES, 32, 1300), ...alcance(CULATAS, 34, 1500), ...alcance(REMATES, 42, 1500), ...alcance(['corona'], 60, 2600), ...alcance(['pie_muro', 'pie_local', 'pie_portal', 'pie_fuera', 'pie_paso', 'pie_lado', 'aleta_pie'], 30, 700), ...alcance(['farola', 'hiedra'], 26, 300), ...alcance(['fuente'], 40, 500), ...alcance(['banca', 'matera', 'mesa'], 24, 240), ...alcance(['letra_a', 'letra_b', 'letra_c'], 24, 160) };

/** Recorta un polígono convexo por una recta: queda lo que cumple `a·x + b·f ≤ c`. */
function corta(p: Point[], a: number, b: number, c: number) { const out: Point[] = []; p.forEach((q, i) => { const r = p[(i + 1) % p.length], d = a * q[0] + b * q[1] - c, e = a * r[0] + b * r[1] - c; if (d <= 0) out.push(q); if ((d < 0 && e > 0) || (d > 0 && e < 0)) { const t = d / (d - e); out.push([q[0] + (r[0] - q[0]) * t, q[1] + (r[1] - q[1]) * t]); } }); return out; }

export function torresDelParque(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto) {
  const a = new Armado(plan, kit, TORRES_PARQUE, { tor_letra_a: -0.6, tor_letra_b: -0.6, tor_letra_c: -0.6, tor_fuente: -0.12 }), crudo = (x: number, f: number) => plan.terrain.crudo(...a.s.punto(x, f)) - a.s.z, h = (x: number, f: number) => pisoDe(TORRES_PARQUE, x, f, undefined, crudo) ?? crudo(x, f) + 0.2;
  conAltura(kit, [...kit.formas.keys()].filter((n) => n.startsWith('tor_')));
  /** Una pieza de torre en polares: de cierta altura para arriba va siempre la sencilla. */
  const pieza = (t: Torre, n: string, r: number, g: number, z: number, giro: number, op = {}) => { const [x, f] = polar(t.c, r, g); a.pon(`tor_${n}${z > ALTO ? '_alto' : ''}`, x, f, t.z + z, giro * RAD, op); };
  const uno = <T,>(l: readonly T[]) => l[Math.floor(a.azar() * l.length)];

  for (const t of TORRES) {
    const n = t.pisos.length, junta = t.desde + t.va * t.aleta * GAJO, techo = alturaDe(t.pisos[0]), piso = (k: number) => PIE + k * PISO;
    t.pisos.forEach((pisos, i) => {
      // Vecinos por ángulo: el balcón sale del lado menor y la puerta queda del mayor.
      const g = angulo(t, i), menor = t.pisos[i - t.va] ?? 0, mayor = t.pisos[i + t.va] ?? 0, sigue = t.pisos[i + 1] ?? 0, baja = g + (t.va * GAJO) / 2, culata = t.va > 0 ? -baja : 180 - baja, bajo = t.bajos[i];
      const aletaMenor = Math.abs(g - GAJO / 2 - junta) < 0.1, aletaMayor = Math.abs(g + GAJO / 2 - junta) < 0.1;
      if (bajo === 'paso') pieza(t, 'pie_paso', FONDO, g, 0, 90 - g); else { pieza(t, `pie_${bajo}`, RI, g, 0, 270 - g, bajo === 'local' ? { a: color(uno(['#2f5d57', '#7a2f2b', '#c98f2f', '#31486b', '#4d5a2c'])) } : {}); pieza(t, 'pie_fuera', RO, g, 0, 90 - g); }
      for (let k = 0; k < pisos; k++) {
        const s = a.azar(), cara = s < 0.62 ? 'dentro' : s < 0.76 ? 'dentro_mata' : s < 0.88 ? 'dentro_flor' : 'dentro_logia'; pieza(t, cara, RI, g, piso(k), 270 - g);
        pieza(t, k < mayor && !aletaMayor ? 'fuera' : 'fuera_ciega', RO, g, piso(k), 90 - g);
        if (k < menor && !aletaMenor) { const q = a.azar(); pieza(t, q < 0.5 ? 'balcon' : q < 0.8 ? 'balcon_mata' : 'balcon_estar', RO, g, piso(k), 90 - g); }
        if (k >= sigue) pieza(t, k === sigue && i + 1 < n ? 'lado_puerta' : 'lado', FONDO, baja, piso(k), culata);
        // La punta alta de la torre es una culata entera.
        if (!i) pieza(t, 'lado', FONDO, t.desde, piso(k), t.va > 0 ? 180 - t.desde : -t.desde);
      }
      const z = piso(pisos); pieza(t, pisos === t.pisos[0] ? 'cubierta' : i % 2 ? 'terraza' : 'terraza_verde', FONDO, g, z, 90 - g); if (sigue < pisos) pieza(t, 'pretil', FONDO, baja, z, culata); if (!i) pieza(t, 'pretil', FONDO, t.desde, z, t.va > 0 ? 180 - t.desde : -t.desde);
      if (i === n - 1) pieza(t, 'pie_lado', FONDO, baja, 0, culata); if (!i) pieza(t, 'pie_lado', FONDO, t.desde, 0, t.va > 0 ? 180 - t.desde : -t.desde);
      if (bajo === 'portal') { const [x, f] = polar(t.c, RI - 0.12, g); a.pon(`tor_letra_${t.id.toLowerCase()}`, x, f, t.z + 3.78, (270 - g) * RAD, { escala: [0.9, 0.9, 0.9] }); const p = polar(t.c, RI - 1.6, g); a.luz(p[0], p[1], t.z + 2.6, 0.7); }
      if (bajo === 'local') { const p = polar(t.c, RI - 1.5, g); a.luz(p[0], p[1], t.z + 2.4, 0.55); }
    });
    { const g = angulo(t, 1), [x, f] = polar(t.c, FONDO, g); a.pon('tor_corona', x, f, t.z + techo, (90 - g) * RAD); } pieza(t, 'aleta_pie', RO, junta, 0, 90 - junta); for (let k = 0; k < t.pisos[0] + 2; k++) pieza(t, 'aleta', RO, junta, piso(k), 90 - junta); pieza(t, 'aleta_tapa', RO, junta, piso(t.pisos[0] + 2), 90 - junta);
    // Enredaderas al pie, por fuera.
    const [m0, m1] = [Math.min(t.desde, t.desde + t.va * n * GAJO), Math.max(t.desde, t.desde + t.va * n * GAJO)]; t.pisos.forEach((_, i) => { const g = angulo(t, i); if (t.bajos[i] !== 'paso' && a.azar() < 0.6 && g > m0 && g < m1) { const [x, f] = polar(t.c, RO + 0.72, g + (a.azar() - 0.5) * 4); a.pon('tor_hiedra', x, f, Math.max(t.z - 0.3, crudo(x, f)), (90 - g - 12.8) * RAD); } });
  }
  for (const { t, a: g } of PASOS) { for (const r of [17.6, 21.4, 25.2]) { const [x, f] = polar(t.c, r, g); a.luz(x, f, t.z + 2.5, 0.42); } a.techos.push({ ring: [[RI, -2], [RO + 1, -3], [RO + 1, 3], [RI, 2]].map(([r, w]) => { const u = Math.cos(g * RAD), v = Math.sin(g * RAD); return a.s.punto(t.c[0] + u * r - v * w, t.c[1] + v * r + u * w); }), z: a.s.z + t.z + 2.95, abierto: true }); }

  // Pisos. Cada cara va en sentido contrario al reloj vista desde arriba.
  const P = ([x, f]: Point, z: number): P3 => a.k.p(x, z, f), tono = (c: Color, i: number): Color => { const q = 0.93 + ((((i * 7) % 11) + 11) % 11) * 0.013; return [c[0] * q, c[1] * q, c[2] * q]; };
  const suela = (pts: Point[], z: number | ((p: Point) => number), mat: Material, c: Color, uv?: number[][], ao = 0.96) => { let s = 0; pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length]; s += p[0] * q[1] - q[0] * p[1]; }); const o = s > 0 ? [...pts].reverse() : pts, w = uv && (s > 0 ? [...uv].reverse() : uv); a.pisos.cara(o.map((p) => P(p, typeof z === 'number' ? z : z(p))), mat, c, { uv: w ?? o, ao, canto: 0.05, suerte: Math.abs((pts[0][0] * 0.37 + pts[0][1] * 0.61) % 1) }); };
  /** Corona de baldosas entre dos radios: el ladrillo corre alrededor. */
  const corona = (c: Point, r0: number, r1: number, z: number, g0: number, g1: number, mat: Material, t: Color[], paso = 7.5) => { const n = Math.max(1, Math.round((g1 - g0) / paso)), m = (r0 + r1) / 2; for (let i = 0; i < n; i++) { const p = g0 + ((g1 - g0) * i) / n, q = g0 + ((g1 - g0) * (i + 1)) / n; suela([polar(c, r0, p), polar(c, r1, p), polar(c, r1, q), polar(c, r0, q)], z, mat, tono(t[i % t.length], i * 3 + Math.round(r0 * 5)), [[p * RAD * m, r0], [p * RAD * m, r1], [q * RAD * m, r1], [q * RAD * m, r0]]); } };
  const anillos = (c: Point, r0: number, r1: number, z: number, g0 = 0, g1 = 360) => { let r = r0, i = 0; while (r < r1 - 0.02) { const cinta = i % 3 === 0, w = Math.min(cinta ? 0.5 : 1.35, r1 - r); corona(c, r, r + w, z, g0, g1, 'ladrillo', cinta ? CINTA : i % 3 === 1 ? [PISO_[0], PISO_[1]] : [PISO_[2], PISO_[0]]); r += w; i++; } };
  /** Contrahuella curva que mira hacia el centro (o hacia afuera). */
  const contra = (c: Point, r: number, z0: number, z1: number, g0: number, g1: number, adentro: boolean) => { const n = Math.round((g1 - g0) / 5); for (let i = 0; i < n; i++) { const p = polar(c, r, g0 + ((g1 - g0) * i) / n), q = polar(c, r, g0 + ((g1 - g0) * (i + 1)) / n), [u, v] = adentro ? [p, q] : [q, p], l = Math.hypot(u[0] - v[0], u[1] - v[1]); a.pisos.cara([P(u, z0), P(v, z0), P(v, z1), P(u, z1)], 'ladrillo', tono(LADRILLO, i), { uv: [[i * l, 0], [i * l + l, 0], [i * l + l, z1 - z0], [i * l, z1 - z0]], ao: [0.72, 0.72, 0.95, 0.95], canto: 0.2 }); } };
  // Patio de la torre A, hundido, con sus gradas en redondo.
  anillos(TORRES[0].c, 4.2, RI + 0.1, PATIO); for (let k = 1; k <= DISCO.n; k++) { const r = RI + (k - 1) * DISCO.huella, z = PATIO + k * DISCO.alza; contra(TORRES[0].c, r, z - DISCO.alza - 0.02, z, DISCO.a0, DISCO.a1, true); corona(TORRES[0].c, r, r + DISCO.huella + 0.02, z, DISCO.a0, DISCO.a1, 'ladrillo', [LADRILLO, CINTA[0]], 5); }
  // Teatrino de la torre B.
  const cB = TORRES[1].c; anillos(cB, 2.9, TEATRO.r, PLAZA + 0.004); for (let k = 0; k < TEATRO.n; k++) { const r = TEATRO.r + k * TEATRO.huella, z = PLAZA + (k + 1) * TEATRO.alza; contra(cB, r, z - TEATRO.alza - 0.02, z, TEATRO.a0, TEATRO.a1, true); corona(cB, r, r + TEATRO.huella + 0.02, z, TEATRO.a0, TEATRO.a1, 'ladrillo', [LADRILLO, CINTA[k % 2]], 5); } anillos(cB, TEATRO.alto, RI + 0.1, ALTA + 0.004, TEATRO.a0, TEATRO.a1);
  // La plaza grande: tablón a escuadra con cintas de ladrillo, recortada contra los patios.
  const plano = SUELO.flat(), ind = earcut(plano), L = 1.5;
  for (let i = 0; i < ind.length; i += 3) { const tri = [0, 1, 2].map((k): Point => [plano[ind[i + k] * 2], plano[ind[i + k] * 2 + 1]]), xs = tri.map((p) => p[0]), fs = tri.map((p) => p[1]); for (let x = Math.floor(Math.min(...xs) / L); x * L < Math.max(...xs); x++) for (let f = Math.floor(Math.min(...fs) / L); f * L < Math.max(...fs); f++) { let q = tri; for (const [u, v, w] of [[-1, 0, -x * L], [1, 0, (x + 1) * L], [0, -1, -f * L], [0, 1, (f + 1) * L]]) if (q.length > 2) q = corta(q, u, v, w); if (q.length < 3) continue; const cinta = ((x % 5) + 5) % 5 === 0 || ((f % 5) + 5) % 5 === 0; suela(q, PLAZA, 'ladrillo', tono(cinta ? CINTA[(x + f) & 1] : PISO_[(((x * 2 + f) % 3) + 3) % 3], x * 5 + f * 3)); } }
  anillos(TORRES[2].c, ROTONDA.r - 0.1, RI + 0.1, PLAZA + 0.006);
  /** Tapa del extremo de una viga. */
  const punta = (k: Marco, w: number, z: number, f: number, alto: number, c: Color) => a.obra.cara([k.p(-w / 2, z - alto, f), k.p(w / 2, z - alto, f), k.p(w / 2, z, f), k.p(-w / 2, z, f)], 'ladrillo', c, { uv: [[0, 0], [w, 0], [w, alto], [0, alto]], ao: [0.7, 0.7, 0.95, 0.95], canto: 0.2 });
  /** Bordillo de ladrillo que cose el piso con el pasto; sube y baja con él. */
  const orilla = (p: Point, q: Point, z0: number, z1: number) => { const l = Math.hypot(q[0] - p[0], q[1] - p[1]), u: Point = [(q[1] - p[1]) / l, -(q[0] - p[0]) / l], k = new Marco(a.s.punto(...p), a.s.punto(p[0] + u[0], p[1] + u[1]), a.s.z); viga(a.obra, k, 0, [z0, 0], [z1, l], 0.26, 1.5, 'ladrillo', CINTA[0]); punta(k, 0.26, z1, l, 1.5, CINTA[0]); };
  const bordillo = (p: Point, q: Point, en: (x: number, f: number) => number, sube = 0.12) => { const n = Math.max(1, Math.round(Math.hypot(q[0] - p[0], q[1] - p[1]) / 1.5)), P_ = (i: number): Point => [p[0] + ((q[0] - p[0]) * i) / n, p[1] + ((q[1] - p[1]) * i) / n]; for (let i = 0; i < n; i++) orilla(P_(i), P_(i + 1), en(...P_(i)) + sube, en(...P_(i + 1)) + sube); };
  // Pasajes y salidas al jardín.
  for (const [i, s] of SALIDAS.entries()) {
    const t = s.t, g0 = PASOS[i].a, w = (r: number) => (r < RO ? r * Math.tan((GAJO / 2) * RAD) : s.w), q = (r: number, e: number) => enSalida({ ...s, a: g0 }, r, e), SALE = RO + DIENTE;
    for (let r = RI - 0.1; r < SALE + 0.5; r += 0.85) for (let k = 0; k < 4; k++) { const b = Math.min(SALE + 0.5, r + 0.85), e = (v: number, rr: number) => -w(rr) + (2 * w(rr) * v) / 4; suela([q(r, e(k, r)), q(b, e(k, b)), q(b, e(k + 1, b)), q(r, e(k + 1, r))], t.z + 0.002, 'ladrillo', tono(PISO_[(k + Math.round(r)) % 3], k * 3 + Math.round(r * 7)), undefined, 0.9); }
    for (let k = 1; k <= s.n; k++) { const r = SALE + 0.5 + (k - 1) * 0.4, z = t.z - k * 0.15, [p, u] = [q(r, s.w), q(r, -s.w)]; a.pisos.cara([P(p, z - 0.02), P(u, z - 0.02), P(u, z + 0.15), P(p, z + 0.15)], 'ladrillo', LADRILLO, { uv: [[0, 0], [4.8, 0], [4.8, 0.17], [0, 0.17]], ao: [0.72, 0.72, 0.95, 0.95], canto: 0.2 }); suela([q(r, -s.w), q(r + 0.42, -s.w), q(r + 0.42, s.w), q(r, s.w)], z, 'ladrillo', tono(LADRILLO, k)); }
    const r0 = SALE + 0.5 + s.n * 0.4, r1 = SALE + s.largo, m = Math.max(1, Math.round((r1 - r0) / 0.8)); for (let j = 0; j < m; j++) for (let k = 0; k < 4; k++) { const b = (v: number) => r0 + ((r1 - r0) * v) / m, e = (v: number) => -s.w + (2 * s.w * v) / 4; suela([q(b(j), e(k)), q(b(j + 1), e(k)), q(b(j + 1), e(k + 1)), q(b(j), e(k + 1))], ([x, f]) => { const c = q((r0 + r1) / 2, 0), e = 0.006; return h(x + (c[0] - x) * e, f + (c[1] - f) * e); }, 'ladrillo', tono(PISO_[(j + k) % 3], j * 3 + k)); }
    { const f = (w: number) => q(SALE + s.largo - 0.13, w * (s.w - 0.05)), z = Math.max(h(...f(-1)), h(...f(1)), h(...f(0))); orilla(f(-1), f(1), Math.min(z, h(...f(-1)) + 0.01), Math.min(z, h(...f(1)) + 0.01)); }
    if (!s.n) for (const w of [-1, 1]) for (let j = 0; j < 9; j++) { const l = (v: number) => SALE - 0.2 + ((s.largo + 0.2) * v) / 9, z = (v: number) => h(...q(l(v) - 0.02, w * (s.w - 0.05))) + 0.14; orilla(q(l(j), w * s.w), q(l(j + 1), w * s.w), z(j), z(j + 1)); }
  }
  /** Piso en pendiente que sigue la altura del suelo. */
  const manto = ({ x0, x1, f0, f1 }: { x0: number; x1: number; f0: number; f1: number }, l: number) => { const n = Math.max(1, Math.round((x1 - x0) / l)), m = Math.max(1, Math.round((f1 - f0) / l)), X = (i: number) => x0 + ((x1 - x0) * i) / n, F = (j: number) => f0 + ((f1 - f0) * j) / m, z = ([x, f]: Point) => h(Math.max(x0 + 0.01, Math.min(x1 - 0.01, x)), Math.max(f0 + 0.01, Math.min(f1 - 0.01, f))); for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const cinta = i === 0 || i === n - 1 || j % 5 === 0; suela([[X(i), F(j)], [X(i + 1), F(j)], [X(i + 1), F(j + 1)], [X(i), F(j + 1)]], z, 'ladrillo', tono(cinta ? CINTA[(i + j) & 1] : PISO_[(i * 2 + j) % 3], i * 5 + j * 3)); } };
  manto(ANTEPLAZA, 1.4); manto(NORTE, 1.2); manto(SUR, 1.2);
  { const en = (r: { x0: number; x1: number; f0: number; f1: number }) => (x: number, f: number) => h(Math.max(r.x0 + 0.02, Math.min(r.x1 - 0.02, x)), Math.max(r.f0 + 0.02, Math.min(r.f1 - 0.02, f))), A = ANTEPLAZA; for (const r of [NORTE, SUR]) for (const x of [r.x0, r.x1]) bordillo([x, r.f0], [x, r.f1], en(r)); for (const f of [A.f0, A.f1]) bordillo([A.x0, f], [A.x1, f], en(A)); bordillo([A.x1, A.f0], [A.x1, SUBIDA.f0], en(A)); bordillo([A.x1, SUBIDA.f1], [A.x1, A.f1], en(A));
    // Contra la calle y al pie de las gradas el canto va a ras.
    bordillo([A.x1, SUBIDA.f0], [A.x1, SUBIDA.f1], en(A), 0.01); bordillo([A.x0 + 0.13, A.f0], [A.x0 + 0.13, A.f1], en(A), 0.01); for (const [r, f] of [[NORTE, NORTE.f0 + 0.13], [SUR, SUR.f1 - 0.13]] as const) bordillo([r.x0, f], [r.x1, f], en(r), 0.01); }
  // La escalinata: dos tramos anchos de ladrillo entre alfajías inclinadas.
  const { x: XS, f0: S0, f1: S1, n: N, alza, huella, descanso } = SUBIDA; let d = 0;
  for (let k = 0; k <= N; k++) { const z = PLAZA - k * alza, largo = k === N / 2 ? huella + descanso : huella; if (k) { suela([[XS - d, S0], [XS - d, S1], [XS - d - largo - 0.02, S1], [XS - d - largo - 0.02, S0]], z, 'ladrillo', tono(k === N / 2 ? CINTA[0] : LADRILLO, k)); d += largo; } if (k < N) a.pisos.cara([P([XS - d, S0], z - alza - 0.02), P([XS - d, S1], z - alza - 0.02), P([XS - d, S1], z), P([XS - d, S0], z)], 'ladrillo', tono(LADRILLO, k + 4), { uv: [[0, 0], [16, 0], [16, alza], [0, alza]], ao: [0.7, 0.7, 0.95, 0.95], canto: 0.25 }); }
  const cuesta = (o: Point, u: Point, tramos: [number, number, number, number][], ancho: number) => { const k = new Marco(a.s.punto(...o), a.s.punto(o[0] + u[0], o[1] + u[1]), a.s.z); for (const [z0, f0, z1, f1] of tramos) { viga(a.obra, k, 0, [z0, f0], [z1, f1], ancho, 3.8, 'ladrillo', LADRILLO); viga(a.obra, k, 0, [z0 + 0.08, f0], [z1 + 0.08, f1], ancho + 0.08, 0.08, 'canteria', REMATE); } const [, , z, f] = tramos[tramos.length - 1]; punta(k, ancho, z, f, 3.8, LADRILLO); punta(k, ancho + 0.08, z + 0.08, f, 0.08, REMATE); };
  { const m = (N / 2) * huella, b = PLAZA - (N / 2) * alza, c = PLAZA - N * alza, e = 0.95; for (const f of [S0, S1]) cuesta([XS, f], [0, 1], [[PLAZA + e, -0.2, PLAZA + e, 0.3], [PLAZA + e, 0.3, b + e, m + 0.2], [b + e, m + 0.2, b + e, m + descanso], [b + e, m + descanso, c + 0.7, d + 0.2], [c + 0.7, d + 0.2, c + 0.7, d + 0.8]], 0.44); }
  for (const g of [TEATRO.a0, TEATRO.a1]) { const u: Point = [Math.sin(g * RAD), -Math.cos(g * RAD)]; cuesta([...cB] as Point, u, [[PLAZA + 0.72, TEATRO.r - 0.5, PLAZA + 0.72, TEATRO.r + 0.1], [PLAZA + 0.72, TEATRO.r + 0.1, ALTA + 0.95, TEATRO.alto]], 0.4); }

  // Muros de ladrillo con remate de sardinel: contienen la plaza y dan la espalda al jardín.
  for (const { a: p, b: q, alto, z } of MUROS) { const k = new Marco(a.s.punto(...p), a.s.punto(...q), a.s.z), l = k.largo, bajo = Math.min(crudo(...p), crudo(...q), z) - 0.9, sube = z + alto; a.obra.caja(k, [l / 2, (bajo + sube) / 2, 0], [l + 0.3, sube - bajo, 0.36], 'ladrillo', LADRILLO, { canto: 0.2 }); a.obra.caja(k, [l / 2, sube + 0.04, 0], [l + 0.38, 0.08, 0.46], 'canteria', REMATE, { canto: 0.5 }); }
  for (const s of SALIDAS) if (s.n) for (const w of [-1, 1]) { const [p, q] = [enSalida(s, RO + 1.1, w * s.w), enSalida(s, RO + DIENTE + s.largo, w * s.w)], k = new Marco(a.s.punto(...p), a.s.punto(...q), a.s.z), sube = s.t.z + 0.62; a.obra.caja(k, [k.largo / 2, sube - 1.6, 0], [k.largo, 3.2, 0.36], 'ladrillo', LADRILLO, { canto: 0.2 }).caja(k, [k.largo / 2, sube + 0.04, 0], [k.largo + 0.1, 0.08, 0.46], 'canteria', REMATE, { canto: 0.5 }); }
  // Jardineras: la redonda de la torre C y las tres de la plaza.
  const brocal = (r: Ring, z: number, alto: number) => r.forEach((p, i) => { const q = r[(i + 1) % r.length], k = new Marco(a.s.punto(...p), a.s.punto(...q), a.s.z); a.obra.caja(k, [k.largo / 2, z + alto / 2 - 0.1, 0], [k.largo + 0.06, alto + 0.2, 0.34], 'ladrillo', LADRILLO, { canto: 0.25 }).caja(k, [k.largo / 2, z + alto + 0.035, 0], [k.largo + 0.1, 0.07, 0.42], 'canteria', REMATE, { canto: 0.5 }); });
  { const { c, r, alto } = ROTONDA, aro = Array.from({ length: 28 }, (_, i) => polar(c, r - 0.18, (i * 360) / 28)); brocal(aro, PLAZA, alto); for (let i = 0; i < 28; i++) suela([c, aro[i], aro[(i + 1) % 28]], PLAZA + 0.36, 'tierra', TIERRA); }
  for (const [x, f, w, l] of MATEROS) { const e = 0.17; brocal([[x - w + e, f - l + e], [x + w - e, f - l + e], [x + w - e, f + l - e], [x - w + e, f + l - e]], PLAZA, 0.46); suela([[x - w + e, f - l + e], [x + w - e, f - l + e], [x + w - e, f + l - e], [x - w + e, f + l - e]], PLAZA + 0.36, 'tierra', TIERRA); }

  // Fuentes, faroles, bancas, mesas, materas y vendedores.
  for (const { c, r, z } of FUENTES) { const e = r / 4.3; a.pon('tor_fuente', c[0], c[1], z, 0, { escala: [e, 1, e] }); a.luz(c[0], c[1], z + 1.4, 0.35); }
  for (const [x, f] of FAROLAS) { const z = h(x, f); a.pon('tor_farola', x, f, z - 0.02, a.azar() * 6, { luz: 1 }); a.luz(x, f, z + 3, 0.75); } for (const [x, f, g] of BANCAS) a.pon('tor_banca', x, f, h(x, f), g * RAD); for (const [x, f] of MATERAS) a.pon('tor_matera', x, f, h(x, f), a.azar() * 6); for (const [x, f] of MESAS) a.pon('tor_mesa', x, f, h(x, f), a.azar() * 6); for (const [n, x, f, g] of PUESTOS) a.pon(n, x, f, h(x, f), g * RAD);

  // Gente: vecinos, visitas y el que lee al sol.
  const quien: Quien[] = ['senora', 'estudiante', 'abuelo', 'universitaria', 'artista', 'oficinista', 'madre', 'abuela', 'ejecutiva', 'roquero'], alguien = () => uno(quien);
  for (const [x, f, g] of BANCAS) if (a.azar() < 0.62) { const e = (a.azar() - 0.5) * 1.1, u: Point = [Math.cos(g * RAD), -Math.sin(g * RAD)], m: Point = [Math.sin(g * RAD), Math.cos(g * RAD)], p: Point = [x + u[0] * e, f + u[1] * e]; a.quieto(p[0], p[1], p[0] + m[0] * 4, p[1] + m[1] * 4, alguien(), SENTADO, h(x, f) + EN_BANCA); }
  // En las gradas del teatrino siempre hay alguien.
  for (const [k, g] of [[3, -52], [3, -49], [5, -20], [7, 12], [7, 16], [9, 34], [4, 55], [11, -34], [6, 62]]) { const p = polar(cB, TEATRO.r + (k + 0.45) * TEATRO.huella, g); a.quieto(p[0], p[1], cB[0], cB[1], alguien(), SENTADO, PLAZA + (k + 1) * TEATRO.alza - 0.78); }
  const par = (x: number, f: number, q: Quien, r: Quien) => { a.quieto(x, f, x + 0.8, f + 0.3, q, CONVERSA, h(x, f)); a.quieto(x + 0.8, f + 0.3, x, f, r, DE_PIE, h(x + 0.8, f + 0.3)); };
  par(-49, 12, 'oficinista', 'universitaria'); par(-21, -8, 'senora', 'abuelo'); par(3, -8, 'artista', 'estudiante'); par(14.6, 6.8, 'madre', 'senora'); par(10, -39, 'ejecutiva', 'oficinista'); for (const t of TORRES) { const g = angulo(t, t.bajos.indexOf('portal')), p = polar(t.c, RI - 1.1, g + 5), m = polar(t.c, 4, g); a.quieto(p[0], p[1], m[0], m[1], 'celador', DE_PIE, t.z); }
  return a.cerrar(pinta, reparto);
}
