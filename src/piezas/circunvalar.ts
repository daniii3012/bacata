// La Circunvalar de cerca: muro de piedra con contrafuertes, antepecho con baranda y los miradores con su piso, sus bancas y su gente.
import * as THREE from 'three';
import { CONVERSA, DE_PIE, SENTADO, type Quien, type Quieto } from '../arte/gente.ts';
import type { Farol } from '../arte/detalle.ts';
import { adentro, ANDEN, BROCAL, CARA, corteEn, lado, laderas, LOMO, PASAMANO, pisoMirador, ZOCALO, type Corte, type Ladero, type Mirador } from '../mundo/laderas.ts';
import { seeded, type Plan, type Point } from '../mundo/plano.ts';
import { tender, type Taller } from './cuadra.ts';
import { color, Marco, Masa, Tanda, type Color, type Kit, type Reparto } from './kit.ts';
import type { Pintura } from './pintura.ts';

type P3 = [number, number, number];
const PIEDRA = color('#d9cdb8'), VETA = [color('#c9b99f'), color('#e4d9c5'), color('#b9ad9a'), color('#d3bfa0'), color('#c4b8a8')], LOSA = color('#eee3cf'), HIERRO = color('#4a5b55'), LATON = color('#c79a4b'), LAJA = color('#e2d6c2'), LADRILLO = color('#cf8262');
const en = (p: Point, z: number): P3 => [p[0], z, -p[1]];

/** Tubo de ocho caras entre dos puntos, en espacio de three. */
function tubo(masa: Masa, a: P3, b: P3, r: number, c: Color, caras = 6) {
  const eje = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize(), u = (Math.abs(eje.y) > 0.9 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0)).cross(eje).normalize(), v = eje.clone().cross(u), largo = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
  const q = (p: P3, k: number): P3 => { const g = (k / caras) * Math.PI * 2, x = Math.cos(g) * r, y = Math.sin(g) * r; return [p[0] + u.x * x + v.x * y, p[1] + u.y * x + v.y * y, p[2] + u.z * x + v.z * y]; };
  for (let k = 0; k < caras; k++) masa.cara([q(a, k), q(a, k + 1), q(b, k + 1), q(b, k)], 'hierro', c, { uv: [[k * 0.1, 0], [k * 0.1 + 0.1, 0], [k * 0.1 + 0.1, largo], [k * 0.1, largo]], canto: 0.25, ao: 0.95 });
}
/** Reja: paral en `a`, pasamanos y tres rieles hasta `b`. */
function reja(masa: Masa, a: P3, b: P3, alto: number, gruesa = false) {
  tubo(masa, a, [a[0], a[1] + alto, a[2]], 0.036, HIERRO); masa.cara([[a[0] - 0.08, a[1] + 0.012, a[2] + 0.08], [a[0] + 0.08, a[1] + 0.012, a[2] + 0.08], [a[0] + 0.08, a[1] + 0.012, a[2] - 0.08], [a[0] - 0.08, a[1] + 0.012, a[2] - 0.08]], 'hierro', HIERRO, { ao: 0.7 });
  for (const k of [0.3, 0.62, 1]) tubo(masa, [a[0], a[1] + alto * k, a[2]], [b[0], b[1] + alto * k, b[2]], k === 1 ? (gruesa ? 0.05 : 0.042) : 0.018, k === 1 ? LATON : HIERRO, k === 1 ? 8 : 5);
}
/** Bloque de piedra que sobresale de un paño, con los cantos rebajados. */
function sillar(masa: Masa, k: Marco, x: number, z: number, w: number, h: number, sale: number, c: Color, suerte: number, f0 = 0) {
  const b = Math.min(0.05, sale), X = w / 2, Z = h / 2, fuera = ([[-X, -Z], [X, -Z], [X, Z], [-X, Z]] as Point[]).map(([a, d]) => k.p(x + a, z + d, f0 - 0.02)), cara = ([[-X + b, -Z + b], [X - b, -Z + b], [X - b, Z - b], [-X + b, Z - b]] as Point[]).map(([a, d]) => k.p(x + a, z + d, f0 + sale)), uv = ([[-X, -Z], [X, -Z], [X, Z], [-X, Z]] as Point[]).map(([a, d]) => [x + a + suerte * 5, z + d + suerte * 3]);
  masa.cara(cara, 'piedra', c, { uv, ao: [0.9, 0.9, 1, 1], suerte, canto: 0.35 }); for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; masa.cara([fuera[i], fuera[j], cara[j], cara[i]], 'piedra', c, { uv: [uv[i], uv[j], uv[j], uv[i]], ao: [0.5, 0.5, 0.9, 0.9], suerte, canto: 0.8 }); }
}

/** Piedra por piedra: hiladas paralelas al remate, cada pieza con su tamaño, su tono y lo que sobresale. */
function hiladas(masa: Masa, v: Ladero, m: Corte[], azar: () => number) {
  const d0 = m[0].d, d1 = m[m.length - 1].d, hondo = Math.max(...m.map((c) => c.cima - c.pie)), J = 0.011;
  for (let baja = 0.02; baja < hondo; ) {
    const h = 0.24 + azar() * 0.2; let d = d0 + 0.01;
    while (d < d1 - 0.05) {
      let e = Math.min(d1, d + 0.36 + azar() * 0.62); if (d1 - e < 0.3) e = d1; const c = corteEn(v, (d + e) / 2)!, z1 = c.cima - baja, z0 = Math.max(z1 - h, c.pie - 0.12);
      if (z1 - z0 > 0.1) {
        const sale = 0.028 + azar() * 0.05, b = 0.022 + azar() * 0.02, tono = VETA[Math.floor(azar() * VETA.length)].map((x) => x * (0.8 + azar() * 0.3)) as Color, suerte = azar(), a = d, P = (x: number, z: number, f: number): P3 => { const q = corteEn(v, Math.max(d0, Math.min(d1, x)))!, y = z + (q.cima - c.cima); return en(lado(v.path, x, CARA + 0.045 * (y - q.pie) - f), y); };
        const borde = [[e - J, z0 + J], [a + J, z0 + J], [a + J, z1 - J], [e - J, z1 - J]], r = () => (azar() - 0.5) * 0.018, cara = [[e - J - b, z0 + J + b], [a + J + b, z0 + J + b], [a + J + b, z1 - J - b], [e - J - b, z1 - J - b]].map(([x, z]) => [x + r(), z + r()]), pie = z0 - c.pie < 0.3 ? 0.62 : 1, uv = (q: number[][]) => q.map(([x, z]) => [-x + suerte * 7, z + suerte * 5]);
        const A = borde.map(([x, z]) => P(x, z, 0.004)), B = cara.map(([x, z]) => P(x, z, sale + r())), ub = uv(borde), uc = uv(cara);
        masa.cara(B, 'piedra', tono, { uv: uc, ao: [0.88 * pie, 0.88 * pie, 1, 1], suerte, canto: 0.3 }); for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; masa.cara([A[i], A[j], B[j], B[i]], 'piedra', tono, { uv: [ub[i], ub[j], uc[j], uc[i]], ao: [0.36 * pie, 0.36 * pie, 0.9 * pie, 0.9 * pie], suerte, canto: 0.75 }); }
      }
      d = e;
    }
    baja += h;
  }
}

function muro(masa: Masa, tanda: Tanda, v: Ladero, m: Corte[], azar: () => number) {
  const inclina = (h: number) => 0.045 * h, frente = (c: Corte, z: number): Point => lado(v.path, c.d, CARA + inclina(z - c.pie));
  for (let i = 1; i < m.length; i++) {
    const a = m[i - 1], b = m[i], suerte = azar(), niveles = [-0.4, 0, 0.5, 1].map((k) => (c: Corte) => (k < 0 ? c.pie + k : c.pie + (c.cima - c.pie) * k));
    // El paño mira a la vía: se recorre al revés para que quede de frente.
    for (let n = 1; n < niveles.length; n++) { const [s, t] = [niveles[n - 1], niveles[n]], ao = [0.3, 0.34, 0.4, 0.34]; masa.cara([en(frente(b, s(b)), s(b)), en(frente(a, s(a)), s(a)), en(frente(a, t(a)), t(a)), en(frente(b, t(b)), t(b))], 'piedra', PIEDRA, { uv: [[-b.d, s(b)], [-a.d, s(a)], [-a.d, t(a)], [-b.d, t(b)]], ao: [ao[n - 1], ao[n - 1], ao[n], ao[n]], suerte: 0.4, canto: n === 1 ? 0.6 : 0.2 }); }
    const base = Math.min(a.pie, b.pie), alto = Math.min(a.cima, b.cima) - Math.max(a.pie, b.pie), k = new Marco(lado(v.path, b.d, CARA + inclina(alto * 0.5)), lado(v.path, a.d, CARA + inclina(alto * 0.5)), Math.max(a.pie, b.pie));
    // Lloradero con su chorreado.
    if (i % 3 === 1 && alto > 1.1) { const x = k.largo * 0.5, z = 0.42; sillar(masa, k, x, z, 0.24, 0.24, 0.05, color('#6b6a62'), 0.2, 0.06); masa.cara([k.p(x - 0.07, z - 0.07, 0.115), k.p(x + 0.07, z - 0.07, 0.115), k.p(x + 0.07, z + 0.07, 0.115), k.p(x - 0.07, z + 0.07, 0.115)], 'hierro', color('#1c1d1b'), { ao: 0.3 }); }
    // Losas del remate, una por paso, con junta.
    const f = 0.07, g = LOMO + 0.08, j = 0.012, T = 0.15, e = (c: Corte, o: number, l: number, z: number): P3 => en(lado(v.path, c.d + o, CARA + inclina(c.cima - c.pie) + l), c.cima + z), ls = LOSA.map((x) => x * (0.86 + suerte * 0.2)) as Color, op = { suerte, canto: 0.7 }, r = 0.035;
    masa.cara([e(b, -j, -f, 0), e(a, j, -f, 0), e(a, j, -f, T - r), e(b, -j, -f, T - r)], 'piedra', ls, op).cara([e(b, -j, -f, T - r), e(a, j, -f, T - r), e(a, j, -f + r, T), e(b, -j, -f + r, T)], 'piedra', ls, { ...op, canto: 1 }).cara([e(b, -j, -f + r, T), e(a, j, -f + r, T), e(a, j, g, T), e(b, -j, g, T)], 'piedra', ls, { ...op, uv: [[b.d, 0], [a.d, 0], [a.d, g], [b.d, g]] }).cara([e(a, j, -f, 0), e(b, -j, -f, 0), e(b, -j, 0.02, 0), e(a, j, 0.02, 0)], 'piedra', ls, { ...op, ao: 0.4 }).cara([e(a, j, g, -0.3), e(b, -j, g, -0.3), e(b, -j, g, T), e(a, j, g, T)], 'piedra', ls, { ...op, ao: [0.4, 0.4, 0.9, 0.9] });
    // Hiedra que se descuelga del relleno.
    if (alto > 1.3 && azar() < 0.3) { tanda.poner('hiedra', k.m(k.largo * azar(), alto + 0.05, 0.1, { ladeo: Math.PI, escala: [0.55 + azar() * 0.45, Math.min(1, (alto / 2.4) * (0.5 + azar() * 0.45)), 0.9] }), { suerte: azar() }); }
  }
  hiladas(masa, v, m, azar);
  // Contrafuertes cada nueve metros, con el lomo en rampa.
  for (let i = 4; i < m.length - 3; i += 5) {
    const c = m[i], h = c.cima - c.pie; if (h < 1.2) continue; const k = new Marco([...lado(v.path, c.d + 0.45, CARA)], [...lado(v.path, c.d - 0.45, CARA)], c.pie), z = h - 0.22, W = 0.9, f = 0.34, g = 0.1;
    masa.cara([k.p(0, -0.4, f), k.p(W, -0.4, f), k.p(W, z - 0.4, g + 0.08), k.p(0, z - 0.4, g + 0.08)], 'piedra', VETA[1], { ao: [0.5, 0.5, 1, 1], canto: 0.6, suerte: azar() }).cara([k.p(0, z - 0.4, g + 0.08), k.p(W, z - 0.4, g + 0.08), k.p(W, z, -0.12), k.p(0, z, -0.12)], 'piedra', LOSA, { canto: 1, suerte: azar() }).cara([k.p(W, -0.4, f), k.p(W, -0.4, -0.3), k.p(W, z, -0.3), k.p(W, z - 0.4, g + 0.08)], 'piedra', PIEDRA, { ao: 0.7 }).cara([k.p(0, -0.4, -0.3), k.p(0, -0.4, f), k.p(0, z - 0.4, g + 0.08), k.p(0, z, -0.3)], 'piedra', PIEDRA, { ao: 0.7 });
  }
  // Tapas en las puntas.
  for (const [c, w] of [[m[0], 1], [m[m.length - 1], -1]] as const) { const p = (l: number, z: number) => en(lado(v.path, c.d, l), z), q = [p(CARA, c.pie - 0.4), p(CARA + LOMO, c.pie - 0.4), p(CARA + LOMO, c.cima + 0.1), p(CARA, c.cima + 0.1)]; masa.cara(w > 0 ? [q[1], q[0], q[3], q[2]] : q, 'piedra', PIEDRA, { ao: [0.5, 0.5, 0.9, 0.9] }); }
}

/** Zócalo macizo con losa encima y reja; `a`→`b` deja el vacío a la izquierda. `hondo` baja la cara de afuera. */
function antepecho(masa: Masa, a: Point, b: Point, za: number, zb: number, suerte: number, hondo = 0.5, ancho = 0.32) {
  const [ia, ib] = adentro(a, b, ancho), op = { suerte, canto: 0.45 }, q = (p: Point, z: number) => en(p, z), T = 0.09, s = 0.05, [oa, ob] = adentro(a, b, -s), [ja, jb] = adentro(a, b, ancho + s), l = Math.hypot(b[0] - a[0], b[1] - a[1]), ls = LOSA.map((x) => x * (0.88 + suerte * 0.18)) as Color;
  const u = [[0, 0], [l, 0], [l, ZOCALO], [0, ZOCALO]].map(([x, y]) => [x + suerte * 7, y]);
  masa.cara([q(ia, za - 0.2), q(ib, zb - 0.2), q(ib, zb + ZOCALO), q(ia, za + ZOCALO)], 'piedra', PIEDRA, { ...op, uv: u, ao: [0.5, 0.5, 0.95, 0.95] }).cara([q(b, zb - hondo), q(a, za - hondo), q(a, za + ZOCALO), q(b, zb + ZOCALO)], 'piedra', PIEDRA, { ...op, uv: u, ao: [0.6, 0.6, 0.95, 0.95] });
  masa.cara([q(ja, za + ZOCALO + T), q(jb, zb + ZOCALO + T), q(ob, zb + ZOCALO + T), q(oa, za + ZOCALO + T)], 'piedra', ls, { ...op, canto: 0.8 }).cara([q(ja, za + ZOCALO), q(jb, zb + ZOCALO), q(jb, zb + ZOCALO + T), q(ja, za + ZOCALO + T)], 'piedra', ls, { ...op, canto: 1 }).cara([q(ob, zb + ZOCALO), q(oa, za + ZOCALO), q(oa, za + ZOCALO + T), q(ob, zb + ZOCALO + T)], 'piedra', ls, { ...op, canto: 1 });
  const [ma, mb] = adentro(a, b, ancho / 2); reja(masa, q(ma, za + ZOCALO + T), q(mb, zb + ZOCALO + T), PASAMANO - ZOCALO - T);
}

/** Catalejo de monedas: pedestal, horquilla y tubo que apunta a la ciudad. */
function catalejo(masa: Masa, [x, y]: Point, z: number, rumbo: number) {
  const P = (a: number, h: number, l = 0): P3 => en([x + Math.sin(rumbo) * a + Math.cos(rumbo) * l, y + Math.cos(rumbo) * a - Math.sin(rumbo) * l], z + h), verde = color('#2f6a5a');
  tubo(masa, P(0, 0), P(0, 0.06), 0.2, HIERRO, 12); tubo(masa, P(0, 0.06), P(0, 1.12), 0.055, verde, 10); tubo(masa, P(0, 0.72), P(0, 0.96), 0.1, verde, 10); tubo(masa, P(0.1, 0.84), P(0.112, 0.84), 0.035, LATON, 8);
  for (const l of [-0.13, 0.13]) tubo(masa, P(0, 1.1, 0), P(0, 1.3, l), 0.024, HIERRO); tubo(masa, P(-0.3, 1.36), P(0.3, 1.28), 0.095, verde, 12); tubo(masa, P(0.3, 1.28), P(0.36, 1.272), 0.112, LATON, 12); for (const l of [-0.036, 0.036]) tubo(masa, P(-0.4, 1.375, l), P(-0.3, 1.36, l), 0.03, LATON, 8);
  for (const [a, h, g] of [[0.355, 1.2725, 0.1], [-0.301, 1.36, 0.094]] as P3[]) { const n = 12, c = Array.from({ length: n }, (_, i): P3 => P(a, h + Math.sin((i / n) * Math.PI * 2) * g, Math.cos((i / n) * Math.PI * 2) * g * (a > 0 ? 1 : -1))); masa.cara(c, a > 0 ? 'vidrio' : 'hierro', a > 0 ? color('#8fb6c2') : verde, { ao: 0.6 }); }
}

type Salida = { fijos: [number, number, number][]; faroles: Farol[]; gente: Quieto[] };
function mirador(masa: Masa, tanda: Tanda, m: Mirador, t: Plan['terrain'], salida: Salida, azar: () => number) {
  const piso = (x: number, y: number) => { const n = m.path.nearest(x, y); return pisoMirador(m, t, n.where, n.distance); }, at = (s: number, l: number) => lado(m.path, m.d + s, -(ANDEN + l)), taller: Pick<Taller, 'masa' | 'suelo'> = { masa, suelo: piso }, c = at(0, 0), p0 = m.path.sample(m.d);
  // Piso de laja con anillos de ladrillo que siguen el óvalo.
  const ovalo = (k: number, de = 0, a = 36) => m.filo.slice(de, a + 1).map((p): Point => [c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k]), uv = ([x, y]: Point) => [(x - c[0]) * p0.dx + (y - c[1]) * p0.dy, (x - c[0]) * p0.dy - (y - c[1]) * p0.dx];
  const cerca = (x: number, y: number) => { const n = m.path.nearest(x, y); let d = 9; for (const q of m.filo) d = Math.min(d, Math.hypot(q[0] - x, q[1] - y)); return n.distance < ANDEN + 0.6 ? 0.9 : 0.55 + 0.45 * Math.min(1, d / 1.3); };
  tender(taller, [m.anillo], 'laja', LAJA, { paso: 1, uv, ao: cerca, suerte: 0.55 });
  for (const [k, w] of [[0.36, 0.05], [0.64, 0.035], [0.9, 0.03]]) { const a = ovalo(k), b = ovalo(k + w); for (let i = 1; i < a.length; i++) { const q = (p: Point) => en(p, piso(...p) + 0.014); const d = [a[i - 1], b[i - 1], b[i], a[i]].map((p) => (m.path.nearest(...p).distance < ANDEN + 0.1 ? undefined : p)); if (d.some((p) => !p)) continue; masa.cara((d as Point[]).map(q).reverse(), 'adobe', LADRILLO, { uv: [[0, i], [0.5, i], [0.5, i + 1], [0, i + 1]], suerte: azar(), normal: [0, 1, 0] }); } }
  // Muro de contención hacia abajo, con machones, y encima el antepecho.
  for (let i = 1; i < m.filo.length; i++) {
    const a = m.filo[i - 1], b = m.filo[i], [oa, ob] = adentro(a, b, -0.02), hondo = (p: Point) => t.height(...p) - 0.7, fa = hondo(a), fb = hondo(b), za = piso(...a), zb = piso(...b), n = Math.max(1, Math.ceil((za - Math.min(fa, fb)) / 2.2)), l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const cae = (p: Point, k: number): Point => { const r = Math.hypot(p[0] - c[0], p[1] - c[1]) || 1, e = 0.09 * k; return [p[0] + ((p[0] - c[0]) / r) * e, p[1] + ((p[1] - c[1]) / r) * e]; };
    for (let k = 0; k < n; k++) { const ha = (j: number) => za - 0.06 - ((za - 0.06 - fa) * j) / n, hb = (j: number) => zb - 0.06 - ((zb - 0.06 - fb) * j) / n, q = (p: Point, z: number, top: number) => en(cae(p, top - z), z), s = i * 1.13; masa.cara([q(ob, hb(k + 1), zb), q(oa, ha(k + 1), za), q(oa, ha(k), za), q(ob, hb(k), zb)], 'piedra', PIEDRA, { uv: [[s + l, hb(k + 1)], [s, ha(k + 1)], [s, ha(k)], [s + l, hb(k)]], ao: [k === n - 1 ? 0.45 : 0.85, k === n - 1 ? 0.45 : 0.85, k ? 0.85 : 0.6, k ? 0.85 : 0.6], suerte: 0.4 }); }
    // Imposta volada bajo el antepecho.
    const [ca, cb] = adentro(a, b, -0.16); masa.cara([en(cb, zb - 0.26), en(ca, za - 0.26), en(ca, za - 0.02), en(cb, zb - 0.02)], 'piedra', LOSA, { canto: 0.9, suerte: azar() }).cara([en(ca, za - 0.02), en(a, za - 0.02), en(b, zb - 0.02), en(cb, zb - 0.02)].reverse() as P3[], 'piedra', LOSA, { canto: 0.9 }).cara([en(ca, za - 0.26), en(cb, zb - 0.26), en(b, zb - 0.38), en(a, za - 0.38)], 'piedra', LOSA, { ao: 0.45 });
    antepecho(masa, a, b, za, zb, azar(), 0.05, 0.36);
    if (i % 4 === 2 && za - fa > 2) { const k = new Marco(b, a, 0), x = l / 2, W = 0.8, top = Math.min(za, zb) - 0.38, pie = Math.min(fa, fb), f = 0.16 + (top - pie) * 0.13; masa.cara([k.p(x - W / 2, pie, f + 0.3), k.p(x + W / 2, pie, f + 0.3), k.p(x + W / 2, top, 0.14), k.p(x - W / 2, top, 0.14)], 'piedra', VETA[1], { ao: [0.5, 0.5, 0.8, 0.8], canto: 0.5, suerte: azar() }).cara([k.p(x + W / 2, pie, f + 0.3), k.p(x + W / 2, pie, -0.3), k.p(x + W / 2, top, -0.3), k.p(x + W / 2, top, 0.14)], 'piedra', PIEDRA, { ao: 0.65 }).cara([k.p(x - W / 2, pie, -0.3), k.p(x - W / 2, pie, f + 0.3), k.p(x - W / 2, top, 0.14), k.p(x - W / 2, top, -0.3)], 'piedra', PIEDRA, { ao: 0.65 }); }
  }
  // Lo que hay encima: bancas de cara a la ciudad, faroles, catalejos y el carrito de obleas.
  const rumbo = Math.atan2(-p0.dy, p0.dx), pon = (pieza: string, p: Point, mira: Point, radio: number, op: { a?: Color; suerte?: number } = {}) => { const g = Math.atan2(mira[1] - p[1], mira[0] - p[0]) + Math.PI / 2; tanda.poner(pieza, new Marco(p, [p[0] + Math.cos(g), p[1] + Math.sin(g)], piso(...p)).m(0, 0), { suerte: azar(), ...op }); if (radio) salida.fijos.push([...p, radio]); return g; };
  for (const [s, l] of [[-6.6, 6], [0, 7], [6.6, 6]]) { const p = at(s, l), g = pon('banca', p, at(s * 1.15, l + 10), 0, { a: color('#3b5f52') }); for (const d of [-0.55, 0, 0.55]) salida.fijos.push([p[0] + Math.cos(g) * d, p[1] + Math.sin(g) * d, 0.34]); }
  for (const s of [-m.medio + 3.6, m.medio - 3.6]) { const p = at(s, 1.5); pon('farol_piso', p, at(0, 5), 0.2); salida.faroles.push([p[0], piso(...p) + 2.85, -p[1], 0.95, false]); } { const p = at(0, m.vuelo - 1.1); pon('farol_piso', p, at(0, 0), 0.2); salida.faroles.push([p[0], piso(...p) + 2.85, -p[1], 0.95, false]); }
  pon('caneca', at(-m.medio + 4.8, 2.1), at(0, 5), 0.27); pon('carrito_obleas', at(m.medio - 6.2, 2.3), at(2, 6), 0.85, { a: color(m.id === 'mirador-luna' ? '#3f8f9b' : '#d8574a') }); for (const s of [-10, -8.4, -6.8, 6.8, 8.4, 10]) if (Math.abs(s) < m.medio - 1) pon('bolardo', at(s, 0.25), at(s, 5), 0.18);
  for (const s of [-4.2, 4.2]) { const p = at(s, m.vuelo * Math.pow(1 - Math.pow(Math.abs(s) / m.medio, 2.6), 1 / 2.6) - 0.95); catalejo(masa, p, piso(...p), rumbo + Math.PI + s * 0.03); salida.fijos.push([...p, 0.24]); }
  const quien = (q: Quien, p: Point, mira: Point, pose: number) => salida.gente.push({ x: p[0], y: p[1], z: piso(...p), turn: -Math.atan2(mira[0] - p[0], mira[1] - p[1]), quien: q, pose }), borde = (s: number, atras = 0.75) => at(s, m.vuelo * Math.pow(1 - Math.pow(Math.abs(s) / m.medio, 2.6), 1 / 2.6) - atras);
  quien('universitaria', borde(-1.7), at(-3, 60), DE_PIE); quien('estudiante', borde(-2.6), at(-3, 60), DE_PIE); quien('senora', borde(6.4), at(9, 60), DE_PIE); quien('universitaria', borde(-8.4, 0.9), at(-6, 6), CONVERSA); quien('oficinista', borde(-7.5, 1.3), at(-9, 9), CONVERSA); quien('abuelo', at(-6.35, 6.12), at(-7.2, 16), SENTADO); quien('artista', at(m.medio - 6.6, 3.9), at(m.medio - 6.2, 2.3), DE_PIE);
}

export type Circunvalar = Salida & { grupo: THREE.Group };
/** Levanta muros, antepechos y miradores de todas las vías de ladera. */
export function circunvalar(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto): Circunvalar {
  const grupo = new THREE.Group(), salida: Salida = { fijos: [], faroles: [], gente: [] }, azar = seeded(1961), t = plan.terrain; grupo.name = 'circunvalar';
  const cierra = (masa: Masa, nombre: string) => { if (masa.vacia) return; const o = masa.malla(pinta.material); o.name = nombre; grupo.add(o); };
  for (const v of laderas(plan).vias) {
    const tanda = new Tanda(kit);
    // Por pedazos de unos cincuenta metros, para no dibujar lo que queda detrás.
    for (const m of v.muros) for (let i = 0; i < m.length - 1; i += 25) { const masa = new Masa(), pedazo = m.slice(i, Math.min(m.length, i + 26)); if (pedazo.length < 2) continue; muro(masa, tanda, v, pedazo, azar); cierra(masa, 'muro del cerro'); }
    for (const b of v.brocales) for (let i = 0; i < b.length - 1; i += 25) { const masa = new Masa(); for (let k = i + 1; k < Math.min(b.length, i + 26); k++) antepecho(masa, lado(v.path, b[k - 1].d, -BROCAL[1]), lado(v.path, b[k].d, -BROCAL[1]), b[k - 1].z, b[k].z, azar()); cierra(masa, 'antepecho'); }
    for (const m of v.miradores) { const masa = new Masa(); mirador(masa, tanda, m, t, salida, azar); cierra(masa, m.id); }
    reparto.sumar(`ladera-${v.via.id}`, tanda);
  }
  return { ...salida, grupo };
}
