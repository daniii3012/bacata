// La cima de Monserrate: dónde queda la iglesia, qué se pisa, qué estorba y por dónde llegan el sendero, el funicular y el teleférico. No dibuja nada.
import { ALTO, CABLE, ESTACION, RUEDA, VIA } from './estacion-baja.ts';
import { situar } from './hito.ts';
import { inside, Path, type Plan, type Point, type Ring } from './plano.ts';

export const ID = 'monserrate';
/** La iglesia mira al sur, con la torre del lado de la ciudad. Rumbo del frente en grados desde el norte. */
const RAD = Math.PI / 180, RUMBO = 160, ORIGEN: Point = [1190, 465];
/** Cota cero: el piso de la iglesia. La plaza queda más abajo, al pie de la escalinata. */
export const PLAZA = -3.06, ESCALINATA = { n: 18, alza: 0.17, huella: 0.36, medio: 9.6 };
/** Nave: medio ancho del cuerpo central, borde de los pasillos, pie del frente y arranque del ábside. */
export const NAVE = { medio: 4.5, grueso: 0.84, pasillo: 9.4, frente: -6.5, desde: -7, fin: -43.8, vano: 4.6, torre: -13.3 };
/** Lo empedrado, en metros de la iglesia: `x` hacia el oriente y `f` hacia el frente. */
export const TERRAZA: Ring = [[-30, -40], [-9.4, -40], [-9.4, 6.5], [-30, 6.5]];
export const EXPLANADA: Ring = [[-30, 0], [40, 0], [40, 19], [35, 23], [-12, 23], [-19, 21], [-24.4, 15.8], [-24, 11], [-26.5, 7.5], [-30, 4]];
export const PATIO: Ring = [[9.4, -41], [34, -41], [34, -13], [40, -10], [40, 0], [9.4, 0]];
/** Esquina izquierda del frente de la casa cural. */
export const CASA = { x: 15.6, f: -3, ancho: 21, fondo: 9.2 };
/** Escalera de piedra que remata el sendero: eje, medio ancho y peldaño, con un descanso cada dieciséis. */
export const SUBIDA = { eje: [[-24, 13.4], [-33.4, 16.5], [-46.4, 21.2], [-58.8, 24.1], [-69.9, 22.4]] as Ring, medio: 2.2, alza: 0.17, /** Abajo, donde la ladera se para más, los pasos se acortan. */ huella: [0.324, 0.27], quiebre: 37, descanso: 0.88, cada: 16, largo: 47.6 };
/** Estaciones: esquina de arriba, cota del andén y tamaño. */
export const ALTA = { x: -44.6, f: 27, z: -15.1, largo: 16.5, ancho: 11, via: 7, baja: 3.5, alza: 0.15, huella: 0.338, n: 37, anden: 4.86 };
export const TELE = { x: -47, f: 4, z: -12.6, largo: 13, ancho: 10, eje: 5 };

export type Tope = { ring: Ring; top: number; base?: number };
export type Grada = { z: number; /** Principio y fin sobre el eje. */ a: number; b: number; ring: Ring };
const caja = (x0: number, x1: number, f0: number, f1: number): Ring => [[x0, f0], [x1, f0], [x1, f1], [x0, f1]];
/** Pasos de la subida, de arriba hacia abajo. */
export const GRADAS: Grada[] = (() => {
  const { alza, huella, quiebre, descanso, cada, largo, medio } = SUBIDA, eje = new Path(SUBIDA.eje), out: Grada[] = []; let d = 0;
  // En las curvas el peldaño gira de a poco: se mira un tramo del eje a cada lado.
  const canto = (q: number): [Point, Point] => { const a = eje.sample(Math.max(0, q - 1.6)), b = eje.sample(Math.min(eje.length, q + 1.6)), p = eje.sample(q), l = Math.hypot(b.x - a.x, b.y - a.y), n: Point = [(b.y - a.y) / l, -(b.x - a.x) / l]; return [[p.x + n[0] * medio, p.y + n[1] * medio], [p.x - n[0] * medio, p.y - n[1] * medio]]; };
  for (let i = 1; d < largo; i++) { const w = i % cada ? huella[d < quiebre ? 0 : 1] : descanso, [p, q] = canto(d), [r, s] = canto(d + w); out.push({ z: PLAZA - i * alza, a: d, b: d + w, ring: [p, q, s, r] }); d += w; }
  return out;
})();
/** Caminos planos de la subida a las puertas de las estaciones. */
const nivel = (z: number) => GRADAS.reduce((m, g) => (Math.abs(g.z - z) < Math.abs(m.z - z) ? g : m));
const paso = (z: number, puerta: Ring): { z: number; ring: Ring } => { const g = nivel(z), lado = puerta[0][1] > g.ring[0][1] ? 0 : 1, k = GRADAS.indexOf(g), a = GRADAS[Math.max(0, k - 3)].ring, b = GRADAS[Math.min(GRADAS.length - 1, k + 3)].ring, orilla = [a[lado], b[lado]].sort((p, q) => p[0] - q[0]); return { z: g.z, ring: [puerta[0], puerta[1], orilla[1], orilla[0]] }; };
export const PASOS = [paso(ALTA.z, [[ALTA.x - 3.4, ALTA.f + 0.4], [ALTA.x - 1, ALTA.f + 0.4]]), paso(TELE.z, [[TELE.x - 3, TELE.f + TELE.ancho - 0.4], [TELE.x - 0.5, TELE.f + TELE.ancho - 0.4]])];
const enRing = (r: Ring) => { const xs = r.map((p) => p[0]), fs = r.map((p) => p[1]), c = [Math.min(...xs), Math.max(...xs), Math.min(...fs), Math.max(...fs)]; return (x: number, f: number) => x >= c[0] && x <= c[1] && f >= c[2] && f <= c[3] && inside([x, f], r); };
const pasoEn = PASOS.map((p) => enRing(p.ring)), gradaEn = GRADAS.map((g) => enRing(g.ring)), plazas = [TERRAZA, EXPLANADA, PATIO].map(enRing);

/** Piso hecho a mano sobre la cota cero, o nada si ahí manda la ladera. */
export function pisoEn(x: number, f: number): number | undefined {
  const w = Math.abs(x);
  if (f <= 0 && f > NAVE.fin - 4.6) {
    if (f > NAVE.frente - 0.02 && x > -14.2 && x < 11.7) return 0;
    if (f > NAVE.fin ? (w < NAVE.pasillo && f <= NAVE.desde + 0.6) : Math.hypot(x, f - NAVE.fin) < NAVE.medio) { // Tres gradas del presbiterio.
      for (let i = 2; i >= 0; i--) { const c = NAVE.fin - 0.05 - 0.38 * i, h = 2.3 - 0.2 * i; if (w < NAVE.medio - 0.05 && f > c - h && f < c + h) return 0.17 * (i + 1); } return 0; }
  }
  const e = ESCALINATA; if (f > 0 && w < e.medio && f < e.n * e.huella) return -e.alza * Math.min(e.n, Math.ceil(f / e.huella));
  if (x < -20) {
    for (let i = 0; i < 2; i++) if (pasoEn[i](x, f)) return PASOS[i].z;
    if (x < -23) for (let i = 0; i < GRADAS.length; i++) if (gradaEn[i](x, f)) return GRADAS[i].z;
    const a = ALTA, u = a.x - x, v = f - a.f; if (u >= 0 && u <= a.largo && v >= 0 && v <= a.ancho) { if (v > a.anden && v < 9 && u > a.baja) return a.z - 1.6 - 0.44 * (u - a.baja); return a.z - a.alza * Math.max(0, Math.min(a.n, Math.ceil((u - a.baja) / a.huella))); }
    const t = TELE; if (x <= t.x && x >= t.x - t.largo && f >= t.f && f <= t.f + t.ancho) return t.z;
  }
  for (const p of plazas) if (p(x, f)) return PLAZA; return undefined;
}

/** Muros, columnas, bancas y barandas, con su altura sobre la cota cero. */
export function topesLocales(): Tope[] {
  const out: Tope[] = [], pon = (x0: number, x1: number, f0: number, f1: number, top: number, base?: number) => out.push({ ring: caja(Math.min(x0, x1), Math.max(x0, x1), Math.min(f0, f1), Math.max(f0, f1)), top, ...(base === undefined ? {} : { base }) });
  const muro = (a: Point, b: Point, g: number, top: number, base?: number) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n: Point = [((b[1] - a[1]) / l) * g, (-(b[0] - a[0]) / l) * g]; out.push({ ring: [[a[0] + n[0], a[1] + n[1]], [b[0] + n[0], b[1] + n[1]], [b[0] - n[0], b[1] - n[1]], [a[0] - n[0], a[1] - n[1]]], top, ...(base === undefined ? {} : { base }) }); };
  const { medio, grueso, pasillo, frente, desde, fin, vano, torre } = NAVE;
  // Pórtico: pilares, paños de los lados y muro de la entrada con su puerta abierta.
  for (const s of [-1, 1]) { pon(s * 2.7, s * 4.3, -1.75, -0.15, 7); pon(s * 1.45, s * 10, frente, desde - 0.2, 12); pon(s * 1.45, s * 1.62, desde - 1.55, desde, 4); }
  pon(-14.2, -9.6, -0.45, 0, 7); pon(9.6, 11.7, frente, 0, 7); pon(-14.2, -13.75, frente, 0, 7); pon(-12.6, -9.3, -13.4, frente, 40); for (const [a, b] of [[frente, -5.3], [-3.9, 0]]) pon(-9.6, -9.3, a, b, 7);
  // Cuerpo de la iglesia.
  pon(-10.4, -pasillo, fin - 1.5, torre, 15); pon(pasillo, 10.4, fin - 1.5, desde, 15); pon(-10.4, -medio - grueso, torre - 0.2, torre + 0.2, 6); pon(-medio - grueso - 0.2, -medio - grueso, torre, desde, 6);
  for (const s of [-1, 1]) { pon(s * medio, s * 10.4, fin - 0.3, fin, 15); for (let i = 0; i < 9; i++) { const c = desde - vano * i; if (s > 0 || c < torre + 4.8 || i < 2) pon(s * (medio - 0.1), s * (medio + grueso + 0.1), c - 0.54, c + 0.54, 6); } }
  for (let i = 0; i < 9; i++) { const a = (90 + 20 * i) * RAD, b = a + 20 * RAD, P = (r: number, g: number): Point => [r * Math.sin(g), fin + r * Math.cos(g)]; out.push({ ring: [P(medio - 0.1, a), P(medio - 0.1, b), P(10.6, b), P(10.6, a)], top: 15 }); }
  // Comulgatorio, mesa, retablo y sillas.
  for (const s of [-1, 1]) pon(s * 1.05, s * 4.4, fin + 2.33, fin + 2.57, 1); pon(-1.45, 1.45, fin - 0.5, fin + 0.6, 2); pon(-2.4, 2.4, fin - 4.6, fin - 2.6, 6); pon(2.7, 3.5, fin, fin + 0.7, 2); pon(-3.6, -2.6, fin - 0.8, fin, 2);
  for (const s of [-1, 1]) for (let i = 0; i < BANCAS.n; i++) pon(s * BANCAS.x - 1.65, s * BANCAS.x + 1.65, BANCAS.f - i * BANCAS.paso - 0.22, BANCAS.f - i * BANCAS.paso + 0.3, 0.95);
  // Casa cural y lo que rodea la plaza.
  const c = CASA; pon(c.x, c.x + c.ancho, c.f - c.fondo, c.f, PLAZA + 8.4);
  for (const l of PRETILES) for (let i = 1; i < l.length; i++) muro(l[i - 1], l[i], 0.22, PLAZA + 1.05);
  for (const s of [-1, 1]) pon(s * 9.6, s * 10.15, 0, 6.6, 0.85); for (const s of [-1, 1]) pon(s * 9.4, s * 10.36, 6.5, 7.5, PLAZA + 1.9);
  // Orillas de la subida, abiertas donde salen los pasos a las estaciones.
  for (const [a, b, z] of barandas()) muro(a, b, 0.06, z + 1.1, z - 1.2);
  { const a = ALTA, X = (u: number) => a.x - u, F = (v: number) => a.f + v, P = (u0: number, u1: number, v0: number, v1: number, top: number, base?: number) => pon(X(u0), X(u1), F(v0), F(v1), a.z + top, base === undefined ? undefined : a.z + base);
    P(0, 1.25, 0, 0.4, 5); P(3.15, a.largo, 0, 0.4, 5); P(0, a.largo, 10.6, 11, 5); P(0, 0.4, 0, a.ancho, 5); P(a.largo - 0.5, a.largo, 0, a.ancho, 5); P(3.35, a.largo, a.anden - 0.04, a.anden + 0.1, 1); P(3.4, 3.6, a.anden, 9.1, 1); P(1.2, 2.6, 5.9, 8.1, 1.8); P(0.4, 1.1, 8.4, 10.2, 1.2); P(3.4, a.largo, 9, 9.06, 1); }
  { const t = TELE, X = (u: number) => t.x - u, F = (v: number) => t.f + v, P = (u0: number, u1: number, v0: number, v1: number, top: number) => pon(X(u0), X(u1), F(v0), F(v1), t.z + top);
    P(0, t.largo, 0, 0.4, 7); P(0, 0.8, t.ancho - 0.4, t.ancho, 7); P(2.7, t.largo, t.ancho - 0.4, t.ancho, 7); P(0, 0.4, 0, t.ancho, 7); P(t.largo - 0.5, t.largo, 0, t.ancho, 7); for (const [a, b] of [[1.25, 4.25], [5.75, 8.75]]) P(4.75, t.largo, a, b, 1.05); P(0.5, 1.1, 1, 3, 1.1); }
  return out;
}
/** Bancas de la nave: dos filas a los lados del pasillo del medio. */
export const BANCAS = { x: 2.55, f: -12.4, paso: 1.32, n: 20 };
/** Pretiles bajos de cal: siguen el borde de lo empedrado y dejan libre la llegada del sendero. */
export const PRETILES: Ring[] = [[[-10.6, -40], [-30, -40], [-30, 4], [-26.5, 7.5], [-24.2, 11]], [[-24.6, 15.7], [-19, 21], [-12, 23], [35, 23], [40, 19], [40, -10], [34, -13], [34, -41], [10.6, -41]]];
/** Tramos de baranda a los dos lados de la subida: puntas en planta y cota del peldaño más bajo. */
export function barandas(): [Point, Point, number, number][] {
  const out: [Point, Point, number, number][] = [], corta = (p: Point) => PASOS.some((q) => { const [a, b] = [q.ring[2], q.ring[3]], l = Math.hypot(b[0] - a[0], b[1] - a[1]), t = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / l; return t > -0.15 && t < l + 0.15 && Math.abs((p[0] - a[0]) * (b[1] - a[1]) - (p[1] - a[1]) * (b[0] - a[0])) / l < 0.5; });
  for (const lado of [0, 1]) for (let i = 1; i + 4 < GRADAS.length; i += 4) { const g = GRADAS[i], h = GRADAS[i + 4], a = g.ring[lado], b = h.ring[lado], c: Point = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; if (!corta(c) && !corta(a) && !corta(b)) out.push([a, b, h.z, g.z]); }
  return out;
}

export type Cima = { z: number; punto(x: number, f: number): Point; local(p: Point): [x: number, f: number]; F: Point; U: Point };
const cimas = new WeakMap<object, Cima>();
export function cima(plan: Plan): Cima | undefined {
  if (!plan.places.some((p) => p.id === ID)) return undefined; const ya = cimas.get(plan); if (ya) return ya; const [cx, cy] = ORIGEN, F: Point = [Math.sin(RUMBO * RAD), Math.cos(RUMBO * RAD)], U: Point = [-F[1], F[0]];
  const punto = (x: number, f: number): Point => [cx + U[0] * x + F[0] * f, cy + U[1] * x + F[1] * f], c: Cima = { z: plan.terrain.crudo(...punto(0, 14)) + 0.5 - PLAZA, punto, F, U, local: ([x, y]) => [(x - cx) * U[0] + (y - cy) * U[1], (x - cx) * F[0] + (y - cy) * F[1]] }; cimas.set(plan, c); return c;
}
export const topes = (c: Cima): Tope[] => topesLocales().map((t) => ({ ring: t.ring.map((p) => c.punto(...p)), top: c.z + t.top, ...(t.base === undefined ? {} : { base: c.z + t.base }) }));
/** Donde no se siembra nada: lo construido y las vías. */
export function libreEnCima(plan: Plan) {
  const c = cima(plan); if (!c) return () => true; const via = funicular(plan), tele = teleferico(plan);
  return (x: number, y: number, m = 1.5) => { if (x < 670 || x > 1260 || y < 220 || y > 560) return true; if (via.path.nearest(x, y).distance < 3.2 + m || tele.path.nearest(x, y).distance < 3.4 + m) return false; const [u, f] = c.local([x, y]); if (u < -72 || u > 48 || f < -64 || f > 48) return true; if (u > -43 && u < -28 && f > -44 && f < 3) return false; for (const [a, b] of [[0, 0], [m, 0], [-m, 0], [0, m], [0, -m]]) if (pisoEn(u + a, f + b) !== undefined) return false; return !(Math.abs(u) < 11 + m && f > -56 - m && f < 0); };
}

export type Via = { path: Path; altura(d: number): number };
const vias = new WeakMap<object, { f?: Via; t?: Aire }>(), hechas = (plan: Plan) => vias.get(plan) ?? vias.set(plan, {}).get(plan)!;
/** Riel del funicular: sigue la ladera suavizada y entra derecho a la estación de arriba. `altura` es el lomo del riel. */
export function funicular(plan: Plan): Via {
  const h = hechas(plan); if (h.f) return h.f; const c = cima(plan)!, A = ALTA, fin = c.punto(A.x - A.baja - 0.3, A.f + A.via), entra = c.punto(A.x - A.largo - 40, A.f + A.via), b = situar(plan, ESTACION)!, sale = b.punto(...VIA.en);
  // Una curva suave: sale de la estación baja y se acomoda al eje de la alta.
  const n = 60, L = Math.hypot(entra[0] - sale[0], entra[1] - sale[1]), d0: Point = [-b.F[0], -b.F[1]], d1 = c.U, line: Ring = Array.from({ length: n + 1 }, (_, i): Point => { const t = i / n, p: Point = [sale[0] + (d0[0] * L) / 3, sale[1] + (d0[1] * L) / 3], q: Point = [entra[0] - (d1[0] * L) / 3, entra[1] - (d1[1] * L) / 3], s = 1 - t, k = [s * s * s, 3 * s * s * t, 3 * s * t * t, t * t * t]; return [k[0] * sale[0] + k[1] * p[0] + k[2] * q[0] + k[3] * entra[0], k[0] * sale[1] + k[1] * p[1] + k[2] * q[1] + k[3] * entra[1]]; }); line.push(fin);
  const path = new Path(line), E = 3, m = Math.ceil(path.length / E), suelo = Array.from({ length: m + 1 }, (_, i) => { const p = path.sample(i * E); return Math.max(...[-1.7, 0, 1.7].map((s) => plan.terrain.crudo(p.x + p.dy * s, p.y - p.dx * s))) + 0.45; });
  const dentro = (d: number) => c.z + A.z - 1 - 0.44 * Math.max(0, path.length - d - 0.3), z = [...suelo], libre = (i: number) => path.length - i * E >= A.largo && i * E > VIA.hasta; for (let i = 0; i <= m; i++) if (!libre(i)) z[i] = i * E > VIA.hasta ? dentro(i * E) : b.z + VIA.riel(i * E);
  for (let v = 0; v < 260; v++) for (let i = 1; i < m; i++) if (libre(i)) z[i] = Math.max(suelo[i], z[i] * 0.4 + (z[i - 1] + z[i + 1]) * 0.3);
  // Ningún tramo más parado que un funicular de verdad: donde la ladera pega un brinco, el viaducto empieza antes.
  for (let i = m - 1; i >= 0; i--) z[i] = Math.max(z[i], z[i + 1] - 0.88 * E);
  for (let v = 0; v < 30; v++) for (let i = 1; i < m; i++) if (libre(i)) z[i] = Math.max(suelo[i], z[i] * 0.4 + (z[i - 1] + z[i + 1]) * 0.3);
  return (h.f = { path, altura: (d) => { const k = Math.max(0, Math.min(m - 1e-6, d / E)), i = Math.floor(k), u = k - i, a = z[Math.max(0, i - 1)], b = z[i], e = z[i + 1], f = z[Math.min(m, i + 2)]; return b + 0.5 * u * (e - a + u * (2 * a - 5 * b + 4 * e - f + u * (3 * (b - e) + f - a))); } });
}
export type Aire = Via & { torres: { d: number; z: number }[] };
/** Cable del teleférico: `altura` es el cable, del que cuelga la cabina. */
export function teleferico(plan: Plan): Aire {
  const h = hechas(plan); if (h.t) return h.t; const c = cima(plan)!, b = situar(plan, ESTACION)!, T = TELE, fin = c.punto(T.x - 4.4, T.f + T.eje), path = new Path([b.punto(...RUEDA), fin]), L = path.length, suelo = (d: number) => { const p = path.sample(d); return Math.max(...[-3.4, 0, 3.4].map((s) => plan.terrain.crudo(p.x + p.dy * s, p.y - p.dx * s))); };
  const ds = [0, 0.27, 0.5, 0.74, 1].map((k) => k * L), zs = ds.map((d, i) => (i === 0 ? b.z + ALTO + CABLE.alto : i === 4 ? c.z + T.z + 4.25 : suelo(d) + 15)), alt = (d: number) => { let i = 0; while (i < 3 && d > ds[i + 1]) i++; const u = (d - ds[i]) / (ds[i + 1] - ds[i]), w = ds[i + 1] - ds[i]; /* El cable cuelga un poco entre torre y torre. */ return zs[i] * (1 - u) + zs[i + 1] * u - w * 0.05 * 4 * u * (1 - u) * 0.6; };
  // Sube las torres hasta que ninguna cabina roce la montaña.
  for (let v = 0; v < 80; v++) for (let d = 14; d < L - 20; d += 4) { const falta = suelo(d) + 8.5 - alt(d); if (falta <= 0) continue; let i = 0; while (i < 3 && d > ds[i + 1]) i++; const u = (d - ds[i]) / (ds[i + 1] - ds[i]); if (i + 1 < 4 && (u > 0.5 || i === 0)) zs[i + 1] += falta * 0.6; else if (i > 0) zs[i] += falta * 0.6; else zs[i + 1] += falta * 0.6; }
  return (h.t = { path, altura: alt, torres: ds.slice(1, 4).map((d, i) => ({ d, z: zs[i + 1] })) });
}

/** Materas de piedra de la plaza: centro, medio ancho y medio fondo. */
export const JARDINERAS: [number, number, number, number][] = [[-12.4, 3.2, 1.7, 0.8], [12.6, 3.2, 1.7, 0.8], [-17, 13, 1.6, 1.6], [26, 9, 2.4, 1.1], [33, 9, 2.4, 1.1], [-20.5, -8, 0.8, 3.2], [-20.5, -22, 0.8, 3.2], [-20.5, -36, 0.8, 2.4]];
/** Pasos del viacrucis a los lados de la subida: distancia sobre el eje, lado y separación. */
export const VIACRUCIS = [[6.5, 1], [12.5, -1], [29, 1], [35.5, 1], [42.5, -1]].map(([d, s]) => { const p = new Path(SUBIDA.eje).sample(d), o = s * -4.4; return { x: p.x + p.dy * o, f: p.y - p.dx * o, haciaX: p.x, haciaF: p.y }; });
export type Planta = { x: number; y: number; size: number; kind: 'flores' | 'mata' | 'cipres' | 'yuca' | 'sietecueros' | 'chicala' | 'frailejon'; z?: number };
/** Jardín de la cima: flores en las materas y a los lados del sendero, setos bajos y unos cipreses detrás de la iglesia. */
export function jardinDeLaCima(plan: Plan): Planta[] {
  const c = cima(plan); if (!c) return []; const libre = libreEnCima(plan), out: Planta[] = [], azar = (i: number, j: number) => Math.abs(Math.sin(i * 12.9898 + j * 78.233) * 43758.5453) % 1, eje = new Path(SUBIDA.eje);
  JARDINERAS.forEach(([x, f, a, b], n) => { for (let i = 0; i < a * b * 13; i++) { const p = c.punto(x + (azar(i, n) - 0.5) * (a * 2 - 0.5), f + (azar(n + 7, i) - 0.5) * (b * 2 - 0.5)); out.push({ x: p[0], y: p[1], size: 0.75 + azar(i, n + 3) * 0.5, kind: azar(i + 1, n) < 0.72 ? 'flores' : 'mata', z: c.z + PLAZA + 0.42 }); } });
  const cerca = (x: number, f: number, m: number) => VIACRUCIS.some((v) => Math.hypot(v.x - x, v.f - f) < m);
  for (const s of [-1, 1]) for (let d = 1.5, i = 0; d < 52; d += 0.62, i++) for (let j = 0; j < 4; j++) { const p = eje.sample(d), o = s * (3 + j * 0.95 + azar(i, j + s * 5) * 0.6), x = p.x + p.dy * o, f = p.y - p.dx * o, w = c.punto(x, f); if (cerca(x, f, 1.7) || !libre(...w, 0.35) || azar(i + 9, j) < 0.16) continue; out.push({ x: w[0], y: w[1], size: 0.7 + azar(j, i) * 0.6, kind: Math.sin(d * 0.55 + s) > -0.25 && j < 3 ? 'flores' : 'mata' }); }
  for (const [x, f, kind, size] of [[-14, -46, 'cipres', 0.8], [-19, -47, 'cipres', 0.95], [-24, -46.5, 'cipres', 0.75], [14, -47, 'cipres', 0.9], [19, -46, 'cipres', 0.75], [24, -47.5, 'cipres', 1], [38, -20, 'cipres', 0.85], [38, -28, 'cipres', 0.7], [-34, 30, 'yuca', 1], [-30, 26, 'sietecueros', 0.8], [-36, 9, 'sietecueros', 0.9], [-39, 25, 'chicala', 0.8], [-41, 5, 'chicala', 0.75], [-35, 1, 'yuca', 0.9], [-64, 30, 'sietecueros', 0.9], [-66, 14, 'chicala', 0.8]] as [number, number, Planta['kind'], number][]) { const p = c.punto(x, f); if (libre(...p, 1.2)) out.push({ x: p[0], y: p[1], size, kind }); }
  return out;
}
/** Vuelta de los visitantes por la plaza y el mirador. */
export const RONDAS: Ring[] = [[[-26, 1], [-22.4, 9], [-21, 14.4], [-16, 18.2], [2, 18.5], [18, 17], [37, 14], [36.9, 3], [20, 1], [13, 8.8], [6, 9.5], [-8, 9.5]], [[-27.4, 0], [-27.4, -18], [-27.2, -38], [-24, -37], [-24, -18], [-24, 0]], [[18, -15], [18.6, -38.6], [17.2, -38.6], [16.8, -15]]];

/** Desde la ciudad la iglesia tiene que verse blanca en el filo: los árboles de adelante no pueden pasar de la plaza. */
export function vistaALaCima(plan: Plan) {
  const c = cima(plan); if (!c) return () => true;
  return (x: number, y: number, talla: number) => { if (x < 990 || x > 1290 || y < 340 || y > 600) return true; const [u, f] = c.local([x, y]), tope = plan.terrain.crudo(x, y) - c.z + 15 * talla; return u < -14 && u > -190 && f > -100 && f < 80 ? tope < PLAZA + 4 + (u + 12) * 0.4 : f > 10 && f < 90 && u > -40 && u < 45 ? tope < PLAZA + 5 : true; };
}
