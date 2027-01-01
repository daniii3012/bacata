// La plaza de Usaquén de cerca: laja y ladrillo que suben con la loma, carpas blancas, la fuente, los jardines y el gentío del domingo.
import { CONVERSA, DE_PIE, EN_BANCA, SENTADO, type Hacer, type Quien } from '../arte/gente.ts';
import { situar } from '../mundo/hito.ts';
import { inside, type Plan, type Point, type Ring } from '../mundo/plano.ts';
import { ALZA, ARBOLES, ARCOS, ASIENTO, ATRIO, BANCOS, CARPAS, CARRITOS, CRUCE, DEL_ATRIO, ESCALERAS, FAROLAS, HUELLA, JARDIN, JARDINES, LETRAS, lomo, LOTE, MAIZ_USAQUEN, MERCADO, MUROS, piso, POSTES, RUEDO, SUBIDA, subida, USAQUEN } from '../mundo/usaquen.ts';
import type { Foco } from '../sonido/ambiente.ts';
import { Armado, grande, type Montado } from './hito.ts';
import { color, type Color, type Kit, type Marco, type Masa, type Reparto } from './kit.ts';
import type { Material, Pintura } from './pintura.ts';
import { recortar } from './trazos.ts';

const CADERA = 0.9, RAD = Math.PI / 180, LAJA: Color[] = ['#d8cbb2', '#cbbc9f', '#e2d7c0', '#c2b295'].map(color), LADRILLO: Color[] = ['#cf8c6a', '#c07b5b', '#d99a78', '#b87153'].map(color), CLARA = color('#e8dcc2'), PIEDRA = color('#d2c3a2'), HONDA = color('#9d8c6c'), MURO = color('#bd7654'), SETO_ = color('#6b5240'), PRADO: Color[] = ['#a9d870', '#96c862'].map(color), CEMENTO = color('#c9c4b8');
const LONAS = ['#fbf6ea', '#f4ecd8', '#fdfaf2', '#efe3c6', '#f8efe0'].map(color);
const puesto = { cerca: 19, lejos: 240, sombra: true };
export const ALCANCES_USAQUEN = { pul_tejidos: puesto, pul_cuadros: puesto, pul_ceramica: puesto, pul_viejeras: puesto, pul_joyas: puesto, pul_fuente: grande(28, 320), pul_letras: grande(46, 460), pul_guirnalda: { cerca: 20, lejos: 190, sombra: false }, pul_poste: grande(20, 260) };
/** Lo que la plaza le presta al resto: dónde bajan las palomas y qué se oye. */
export function deUsaquen(plan: Plan): { maiz: Point; focos: Foco[] } {
  const s = situar(plan, USAQUEN)!, en = (tipo: Foco['tipo'], x: number, f: number, z: number, alcance: number, fuerza: number): Foco => { const p = s.punto(x, f); return { tipo, x: p[0], y: p[1], z: s.z + z, alcance, fuerza }; };
  return { maiz: s.punto(...MAIZ_USAQUEN), focos: [en('agua', 0, 0, 1.2, 28, 0.55), en('voces', -19, -11, MERCADO.z + 1.6, 30, 0.6), en('voces', -19, 11, MERCADO.z + 1.6, 30, 0.6)] };
}

/** Prisma entre dos puntos: `w` es su ancho hacia la izquierda de quien va de `p` a `q`; el lomo va de `zp` a `zq` y baja `alto`. */
export function cinta(m: Masa, k: Marco, p: Point, q: Point, w: number, zp: number, zq: number, alto: number, mat: Material, c: Color, op: Parameters<Masa['cara']>[3] = {}) {
  const l = Math.hypot(q[0] - p[0], q[1] - p[1]), n: Point = [((q[1] - p[1]) / l) * w, (-(q[0] - p[0]) / l) * w], P = ([x, f]: Point, z: number, b = 0) => k.p(x + n[0] * b, z, f + n[1] * b), lado = { ...op, ao: [0.74, 0.74, 0.97, 0.97], uv: [[0, 0], [l, 0], [l, alto], [0, alto]] }, punta = { ...op, ao: [0.74, 0.74, 0.97, 0.97], uv: [[0, 0], [w, 0], [w, alto], [0, alto]] };
  m.cara([P(p, zp), P(q, zq), P(q, zq, 1), P(p, zp, 1)], mat, c, { canto: 0.35, ...op, uv: [[0, 0], [l, 0], [l, w], [0, w]] });
  m.cara([P(p, zp - alto), P(q, zq - alto), P(q, zq), P(p, zp)], mat, c, lado); m.cara([P(q, zq - alto, 1), P(p, zp - alto, 1), P(p, zp, 1), P(q, zq, 1)], mat, c, lado);
  m.cara([P(q, zq - alto), P(q, zq - alto, 1), P(q, zq, 1), P(q, zq)], mat, c, punta); m.cara([P(p, zp - alto, 1), P(p, zp - alto), P(p, zp), P(p, zp, 1)], mat, c, punta);
}

export function plazaDeUsaquen(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto): Montado {
  const a = new Armado(plan, kit, USAQUEN, { pul_letras: -0.3, pul_fuente: -0.2, pul_guirnalda: 0.5, pul_tejidos: 0.2, pul_cuadros: 0.2, pul_ceramica: 0.2, pul_viejeras: 0.2, pul_joyas: 0.2 }), { k, obra, pisos } = a, M = MERCADO, A = ATRIO, S = SUBIDA, R = RUEDO;
  const crudo = (x: number, f: number) => plan.terrain.crudo(...a.s.punto(x, f)) - a.s.z, suelo = (x: number, f: number) => crudo(x, f) + 0.24, z = (x: number, f: number) => piso(x, f, crudo) ?? suelo(x, f);
  const tono = (c: Color, t: number): Color => [c[0] * t, c[1] * t, c[2] * t], suerte = (i: number, j: number) => ((((i * 5 + j * 3) % 17) + 17) % 17) / 17;

  // La loma: losas entre las líneas que trazan terrazas, escaleras y jardines. Lo que va a otro nivel se salta.
  const lineas = (v: number[], paso: number) => { const o = [...new Set(v.map((n) => Math.round(n * 1000) / 1000))].sort((p, q) => p - q), out = [o[0]]; for (let i = 1; i < o.length; i++) { const n = Math.max(1, Math.round((o[i] - o[i - 1]) / paso)); for (let j = 1; j <= n; j++) out.push(o[i - 1] + ((o[i] - o[i - 1]) * j) / n); } return out; };
  const LARGO = 10 * HUELLA, tramos = ESCALERAS.map((e) => { const u = [e.en, e.en + e.hacia * LARGO].sort((p, q) => p - q) as Point; return e.eje === 'x' ? { x0: u[0], x1: u[1], f0: e.a, f1: e.b } : { x0: e.a, x1: e.b, f0: u[0], f1: u[1] }; });
  const J = JARDIN, nucleo = 8, X = lineas([-LOTE, LOTE, M.x0, M.x1, A.x0, -J.x1, J.alto, -J.x0, J.x0, -nucleo, nucleo, 0, ...tramos.flatMap((t) => [t.x0, t.x1])], 1.35), F = lineas([-LOTE, LOTE, -M.f, M.f, -A.f, A.f, -J.f1, J.f1, -S.f, S.f, -nucleo, nucleo, 0, ...tramos.flatMap((t) => [t.f0, t.f1])], 1.35);
  const salta = (x: number, f: number) => (x > M.x0 && x < M.x1 && Math.abs(f) < M.f) || (x > A.x0 && Math.abs(f) < A.f) || (x > S.x && x < A.x0 && Math.abs(f) < S.f) || (Math.abs(x) < nucleo && Math.abs(f) < nucleo) || tramos.some((t) => x > t.x0 && x < t.x1 && f > t.f0 && f < t.f1) || JARDINES.some((r) => inside([x, f], r));
  const losaDe = (v: Point[], i: number, j: number, mat: Material, c: Color, sube = 0) => pisos.cara(v.map(([x, f]) => k.p(x, suelo(x, f) + sube, f)), mat, c, { ao: 0.95, canto: 0.05, suerte: suerte(i, j), uv: v.map(([x, f]) => [x, f]) });
  for (let i = 0; i + 1 < X.length; i++) for (let j = 0; j + 1 < F.length; j++) {
    const [x0, x1, f0, f1] = [X[i], X[i + 1], F[j], F[j + 1]], cx = (x0 + x1) / 2, cf = (f0 + f1) / 2; if (salta(cx, cf)) continue;
    const eje = Math.abs(cx) < J.x0, barro = eje ? Math.abs(cx) < 1.4 && (i + j) % 2 === 0 : (i + j) % 5 === 0, c = barro ? LADRILLO[(i * 3 + j) % 4] : LAJA[(i * 3 + j * 5) % 4]; losaDe([[x0, f1], [x1, f1], [x1, f0], [x0, f0]], i, j, barro ? 'ladrillo' : 'laja', tono(c, 0.93 + ((i * 7 + j * 11) % 9) * 0.016));
  }
  // Lo que queda entre el redondel y las losas: cuatro cuñas al lado de las escaleras.
  const borde = R.r + R.muro - 0.06, circulo = (v: number) => Math.sqrt(Math.max(0, borde * borde - v * v));
  for (const s of [-1, 1]) {
    for (const t of [-1, 1]) { const f0 = S.f, f1 = t > 0 ? J.f0 : J.f0 - 0.4, x0 = circulo(f1), v: Point[] = [[t * x0, s * f0], [t * nucleo, s * f0], [t * nucleo, s * f1], [t * x0, s * f1]]; losaDe(s * t > 0 ? [v[3], v[2], v[1], v[0]] : v, 1, 2, 'laja', LAJA[1]); }
  }
  // Canto del borde, para que no se vea por debajo.
  const filo = (p: Point, q: Point) => { const [h, g] = [suelo(...p), suelo(...q)]; pisos.cara([k.p(p[0], h - 0.6, p[1]), k.p(q[0], g - 0.6, q[1]), k.p(q[0], g, q[1]), k.p(p[0], h, p[1])], 'canteria', PIEDRA, { ao: 0.9 }); };
  for (let i = 0; i + 1 < X.length; i++) { filo([X[i], LOTE], [X[i + 1], LOTE]); filo([X[i + 1], -LOTE], [X[i], -LOTE]); } for (let j = 0; j + 1 < F.length; j++) { filo([LOTE, F[j + 1]], [LOTE, F[j]]); filo([-LOTE, F[j]], [-LOTE, F[j + 1]]); }

  // Terraza del mercado en ladrillo con cintas de laja; atrio de laja grande con su guarda.
  { const [f0, f1] = [-M.f, M.f]; a.baldosas(M.x0, M.x1, f0, f1, M.z, 0.92, 'ladrillo', LADRILLO); for (const x of [-20.75, -16.95]) a.baldosas(x - 0.16, x + 0.16, f0, f1, M.z + 0.008, 0.9, 'laja', LAJA); }
  a.baldosas(A.x0, A.x1, -A.f, A.f, A.z, 1.25, 'laja', LAJA); for (const f of [-5.4, 5.4, -A.f + 1, A.f - 1]) a.baldosas(A.x0 + 0.5, A.x1, f - 0.2, f + 0.2, A.z + 0.008, 0.8, 'ladrillo', LADRILLO); for (const s of [-1, 1]) for (let i = 0; i < 6; i++) { const x = A.x1 - 2 * i; cinta(pisos, k, s > 0 ? [x - 2, s * A.f] : [x, s * A.f], s > 0 ? [x, s * A.f] : [x - 2, s * A.f], 0.3, A.z + 0.002, A.z + 0.002, 1.1, 'canteria', PIEDRA, { suerte: suerte(i, s) }); }
  // El redondel: anillos de piedra alrededor de la fuente, y las dos puntas donde nacen las escaleras.
  const radios = [1.6, 2.5, 3.5, 4.4, 5.4, R.r + 0.1], P = (r: number, g: number): Point => [r * Math.cos(g), r * Math.sin(g)];
  // Cama bajo los anillos: cada uno tiene sus propias cuñas y entre arcos quedaba un hilo de luz.
  for (let j = 0; j < 12; j++) { const g = (j * Math.PI) / 6, v = [P(6.7, g + Math.PI / 6), P(6.7, g), P(0.6, g), P(0.6, g + Math.PI / 6)]; pisos.cara(v.map(([x, f]) => k.p(x, -0.006, f)), 'laja', tono(LAJA[0], 0.7), { ao: 0.8, uv: v }); }
  for (let i = 0; i + 1 < radios.length; i++) { const n = 18 + i * 8; for (let j = 0; j < n; j++) { const g = (2 * Math.PI * j) / n, h = (2 * Math.PI * (j + 1)) / n, c = i % 2 ? LADRILLO[(j * 3 + i) % 4] : LAJA[(j * 3 + i) % 4], v = [P(radios[i + 1], h), P(radios[i + 1], g), P(radios[i], g), P(radios[i], h)]; pisos.cara(v.map(([x, f]) => k.p(x, 0.006, f)), i % 2 ? 'ladrillo' : 'laja', tono(c, 0.94 + ((j * 7 + i * 5) % 9) * 0.014), { ao: 0.95, canto: 0.05, suerte: suerte(i, j), uv: v }); } }
  for (const s of [-1, 1]) { a.baldosas(s > 0 ? 4.9 : -S.x, s > 0 ? S.x : -4.9, -S.f, S.f, 0.002, 1, 'laja', LAJA); a.baldosas(-R.boca, R.boca, s > 0 ? 5.5 : -R.r, s > 0 ? R.r : -5.5, 0.002, 0.9, 'laja', LAJA); }

  // Gradas: cada una en varias losas; la contrahuella va más oscura para que se lean de lejos.
  const peldano = (x0: number, x1: number, f0: number, f1: number, h: number, i: number, frente: 'x' | 'f', hacia: number) => { const porX = frente === 'f', largo = porX ? x1 - x0 : f1 - f0, n = Math.max(1, Math.round(largo / 1.6)), w = largo / n; for (let j = 0; j < n; j++) obra.caja(k, porX ? [x0 + (j + 0.5) * w, h - 0.35, (f0 + f1) / 2] : [(x0 + x1) / 2, h - 0.35, f0 + (j + 0.5) * w], porX ? [w - 0.008, 0.7, f1 - f0 + 0.02] : [x1 - x0 + 0.02, 0.7, w - 0.008], 'canteria', tono(CLARA, 0.94 + ((i * 5 + j * 3) % 7) * 0.016), { canto: 0.55, suerte: suerte(i, j) }); if (hacia) obra.caja(k, porX ? [(x0 + x1) / 2, h - 0.1, hacia > 0 ? f1 + 0.012 : f0 - 0.012] : [hacia > 0 ? x1 + 0.012 : x0 - 0.012, h - 0.1, (f0 + f1) / 2], porX ? [largo - 0.02, 0.118, 0.012] : [0.012, 0.118, largo - 0.02], 'canteria', HONDA, { ao: 0.8, suerte: suerte(i, 2) }); };
  for (let i = 0; i < 2 * S.n + 1; i++) { const x0 = S.x + i * HUELLA + (i > S.n ? S.descanso - HUELLA : 0), x1 = x0 + (i === S.n ? S.descanso : HUELLA); peldano(x0, x1, -S.f, S.f, subida((x0 + x1) / 2), i, 'x', i === S.n ? 0 : -1); }
  // Las del eje corto cruzan la loma de lado: van por tramos, porque en una punta suben y en la otra bajan.
  for (const e of ESCALERAS) { const tr = e.eje === 'x' ? 1 : Math.max(1, Math.round((e.b - e.a) / 0.7)), W = (e.b - e.a) / tr, q = HUELLA / 2, punto = (c: number, m: number): Point => (e.eje === 'x' ? [c, m] : [m, c]); for (let t = 0; t < tr; t++) { const a0 = e.a + t * W, b0 = a0 + W, m = (a0 + b0) / 2, bajo = (u: number, h: number, l = 0.12) => obra.caja(k, [punto(u, m)[0], h - 0.3, punto(u, m)[1]], e.eje === 'x' ? [l, 0.594, W] : [W, 0.594, l], 'canteria', HONDA, { ao: 0.85, suerte: 0.4 }); let plano = false;
    for (let i = 0; i < 10; i++) { const c = e.en + e.hacia * (i + 0.5) * HUELLA, p = punto(c, m), h = z(...p), baja = h < z(...punto(c - e.hacia * HUELLA, m));
      // La tabla de donde se baja es una lámina: la contrahuella de arriba la cierra un bordillo por debajo.
      if (!i && baja) bajo(e.en - e.hacia * 0.06, e.z);
      // Donde ya alcanzó la loma sigue la laja.
      if (Math.abs(h - suelo(...p)) < 1e-3) { const n = Math.max(1, Math.round(W / 1.3)), w = W / n; if (!plano) { const u = c - e.hacia * q, H = (m: number) => suelo(...punto(u, m)) - 0.006; if (e.eje === 'x') cinta(obra, k, [e.hacia > 0 ? u : u - 0.12, a0], [e.hacia > 0 ? u : u - 0.12, b0], 0.12, H(a0), H(b0), 0.6, 'canteria', HONDA); else cinta(obra, k, [a0, e.hacia > 0 ? u + 0.12 : u], [b0, e.hacia > 0 ? u + 0.12 : u], 0.12, H(a0), H(b0), 0.6, 'canteria', HONDA); }; plano = true; for (let j = 0; j < n; j++) { const [u, v] = [a0 + j * w, a0 + (j + 1) * w], r: Point[] = e.eje === 'x' ? [[c - q, v], [c + q, v], [c + q, u], [c - q, u]] : [[u, c + q], [v, c + q], [v, c - q], [u, c - q]]; losaDe(r, i, j + t, 'laja', LAJA[((j + t) * 3 + (i >> 1)) % 4]); } }
      else if (e.eje === 'x') peldano(c - q, c + q, a0, b0, h, i, 'x', baja ? e.hacia : -e.hacia); else peldano(a0, b0, c - q, c + q, h, i + t, 'f', baja ? e.hacia : -e.hacia); }
    const fin = e.en + e.hacia * 10 * HUELLA; bajo(fin, Math.min(suelo(...punto(fin - 0.2, a0)), suelo(...punto(fin + 0.2, b0)), suelo(...punto(fin - 0.2, b0)), suelo(...punto(fin + 0.2, a0))), 0.4); } }
  // Costados: donde la loma pasa más alta que la grada, un sardinel tapa el corte.
  for (const e of ESCALERAS) for (let i = 0; i < 10; i++) for (const [v, s] of [[e.a, -1], [e.b, 1]]) { const c = e.en + e.hacia * (i + 0.5) * HUELLA, w = v + s * 0.07, [x, f] = e.eje === 'x' ? [c, w] : [w, c], t = suelo(x, f); if (t < z(...(e.eje === 'x' ? [c, v - s * 0.3] : [v - s * 0.3, c]) as Point) + (e.z > 1 ? 0.07 : 0.02)) continue; obra.caja(k, [x, t - 0.44, f], e.eje === 'x' ? [HUELLA, 0.96, 0.14] : [0.14, 0.96, HUELLA], 'canteria', PIEDRA, { suerte: suerte(i, 3) }); }
  // Alfajías que suben con la escalinata y bordes de las otras.
  for (const s of [-1, 1]) { const trozos: [number, number][] = [[S.x - 0.2, S.x + S.n * HUELLA], [S.x + S.n * HUELLA + S.descanso, A.x0]]; for (const [x0, x1] of trozos) { const h = (x: number) => Math.max(subida(x + 0.01), suelo(x, s * 4.6)) + 0.42; for (let i = 0; i < 3; i++) { const u = x0 + ((x1 - x0) * i) / 3, v = x0 + ((x1 - x0) * (i + 1)) / 3, [zu, zv] = [h(u), h(v)]; cinta(obra, k, s > 0 ? [u, S.f + 0.4] : [u, -S.f], s > 0 ? [v, S.f + 0.4] : [v, -S.f], 0.4, zu, zv, 2, 'canteria', PIEDRA, { suerte: suerte(i, s) }); } } for (const [x, h] of [[S.x - 0.2, 0.95], [CRUCE[0] - 0.3, subida(CRUCE[0]) + 0.85], [CRUCE[1] + 0.3, subida(CRUCE[1]) + 0.95], [A.x0 + 0.2, A.z + 0.72]]) { obra.caja(k, [x, h - 0.85, s * (S.f + 0.2)], [0.62, 1.7, 0.62], 'canteria', PIEDRA, { canto: 0.4 }); obra.caja(k, [x, h + 0.05, s * (S.f + 0.2)], [0.74, 0.1, 0.74], 'canteria', CLARA, { canto: 0.4 }); } }

  // Muros de las terrazas, con su alfajía.
  MUROS.forEach(([x0, x1, f0, f1, tope], i) => { const porX = x1 - x0 > f1 - f0, largo = Math.max(x1 - x0, f1 - f0), n = Math.max(1, Math.round(largo / 1.6)), w = largo / n, grueso = porX ? f1 - f0 : x1 - x0, alto = x0 >= A.x0 ? 3.4 : 2.1; for (let j = 0; j < n; j++) { const [x, f] = porX ? [x0 + (j + 0.5) * w, (f0 + f1) / 2] : [(x0 + x1) / 2, f0 + (j + 0.5) * w]; obra.caja(k, [x, tope - 0.09 - alto / 2, f], porX ? [w, alto, grueso] : [grueso, alto, w], 'ladrillo', tono(MURO, 0.96 + ((j * 3 + i) % 5) * 0.02), { canto: 0.25, ao: 0.92, suerte: suerte(i, j) }); obra.caja(k, [x, tope - 0.045, f], porX ? [w - 0.008, 0.09, grueso + 0.1] : [grueso + 0.1, 0.09, w - 0.008], 'canteria', CLARA, { canto: 0.3, suerte: suerte(j, i) }); } });
  // Muro redondo: lomo de piedra donde se sienta la gente.
  for (const [g0, g1] of ARCOS) { const n = 9, h = lomo(g0), h1 = lomo(g1); for (let i = 0; i < n; i++) { const [g, q] = [g0 + ((g1 - g0) * i) / n, g0 + ((g1 - g0) * (i + 1)) / n], [u, v] = [h + ((h1 - h) * i) / n, h + ((h1 - h) * (i + 1)) / n], r = R.r + R.muro; /* De afuera hacia adentro. */ cinta(obra, k, P(r, q * RAD), P(r, g * RAD), R.muro, v - 0.08, u - 0.08, 1.6, 'ladrillo', tono(MURO, 0.96 + (i % 4) * 0.02), { suerte: suerte(i, 3) }); cinta(obra, k, P(r + 0.05, q * RAD), P(r + 0.05, g * RAD), R.muro + 0.1, v, u, 0.085, 'canteria', CLARA, { suerte: suerte(i, 7) }); } }

  // Jardines: pasto que sigue la loma y sardinel de piedra.
  for (const r of JARDINES) {
    const xs = r.map((p) => p[0]), x0 = Math.min(...xs), n = Math.ceil((Math.max(...xs) - x0) / 1.7); for (let i = 0; i < n; i++) for (let j = -15; j < 15; j++) { const [l, h, b, t] = [x0 + 1.7 * i, x0 + 1.7 * (i + 1), j * 1.7, (j + 1) * 1.7], v = recortar(r, [[l, b], [h, b], [h, t], [l, t]] as Ring); if (v.length > 2) { const w = [...v].reverse(); pisos.cara(w.map(([x, f]) => k.p(x, suelo(x, f) + 0.05, f)), 'tierra', PRADO[(i + j + 30) % 2], { normal: [0, 1, 0], uv: w, ao: 1, suerte: 0.5 }); } }
    r.forEach((p, i) => { const q = r[(i + 1) % r.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]), m = Math.max(1, Math.round(l / 1.1)); for (let j = 0; j < m; j++) { const E = (t: number): Point => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t], [u, v] = [E(j / m), E((j + 1) / m)]; cinta(obra, k, v, u, -0.17, suelo(...v) + 0.2, suelo(...u) + 0.2, 0.5, 'canteria', PIEDRA, { suerte: suerte(i, j) }); } });
  }
  // Alcorques altos del atrio, con banca corrida alrededor.
  for (const [x, f] of DEL_ATRIO) { const r = 0.95, h = A.z; for (const s of [-1, 1]) { obra.caja(k, [x, h + 0.22, f + s * (r - 0.14)], [2 * r, 0.44, 0.28], 'canteria', CLARA, { canto: 0.4 }); obra.caja(k, [x + s * (r - 0.14), h + 0.22, f], [0.28, 0.44, 2 * r - 0.56], 'canteria', CLARA, { canto: 0.4 }); } pisos.cara([[-1, 1], [1, 1], [1, -1], [-1, -1]].map(([i, j]) => k.p(x + i * (r - 0.1), h + 0.36, f + j * (r - 0.1))), 'tierra', SETO_, { ao: 0.85 }); }

  // Fuente, letras con su asiento de concreto, carpas, guirnaldas y carritos.
  a.pon('pul_fuente', 0, 0, 0); a.pon('pul_letras', ...LETRAS, M.z + 0.55, -90 * RAD); { const B = ASIENTO, x = (B.x0 + B.x1) / 2, n = 6, w = (2 * B.f) / n; for (let i = 0; i < n; i++) { const f = -B.f + (i + 0.5) * w; obra.caja(k, [x, suelo(x, f) + B.alto - 0.5, f], [B.x1 - B.x0, 1, w - 0.01], 'concreto', CEMENTO, { canto: 0.4, suerte: suerte(i, 1) }); } }
  CARPAS.forEach(([n, x, f, g], i) => { a.pon(n, x, f, M.z, g * RAD, { a: LONAS[i % LONAS.length] }); if (i % 2 === 0) a.luz(x, f, M.z + 1.9, 0.4); });
  POSTES.forEach(([x, f], i) => { a.pon('pul_poste', x, f, M.z); if (i) { a.pon('pul_guirnalda', x, f - 3, M.z + 4.2, 90 * RAD); a.luz(x, f - 3, M.z + 3.4, 0.5); } });
  for (const [n, x, f, g] of CARRITOS) a.pon(n, x, f, z(x, f), g * RAD); for (const [x, f, g] of BANCOS) a.pon('lou_banco', x, f, z(x, f), g * RAD, { luz: 0 }); for (const [x, f] of FAROLAS) { const h = z(x, f); a.pon('lou_farola', x, f, h - 0.03, a.azar() * 0.1); a.luz(x, f, h + 3.7, 0.7); }
  a.luz(0, 0, 1.3, 0.4); for (const f of [-3, 0, 3]) a.luz(LETRAS[0] - 1.1, f, M.z + 0.4, 0.34);

  // Gente: quien vende y quien regatea, músicos, fotos, palomas y los que se sientan a ver pasar la tarde.
  const todos: Quien[] = ['senora', 'estudiante', 'viajera', 'universitaria', 'artista', 'madre', 'abuelo', 'ejecutiva', 'viajera', 'oficinista', 'abuela', 'roquero', 'colegiala'], venden: Quien[] = ['artista', 'vendedora', 'campesino', 'abuelo', 'universitaria', 'senora', 'roquero', 'abuela'], uno = () => todos[Math.floor(a.azar() * todos.length)];
  const pie = ([x, f]: Point, [X_, F_]: Point, quien: Quien, hace?: Hacer, pose = DE_PIE) => a.quieto(x, f, X_, F_, quien, pose, z(x, f), false, hace);
  CARPAS.forEach(([n, x, f], i) => { const s = x < -19 ? 1 : -1, d = (i % 2 ? 1 : -1) * 0.5; pie([x - s * 0.35, f + d], [x + s * 5, f + d * 0.4], venden[(i * 3) % 8], i % 3 === 0 ? 'atiende' : 'vende'); if (a.azar() < 0.72) { const b = (a.azar() - 0.5) * 1.5; pie([x + s * 1.72, f + b], [x, f + b * 0.6], uno(), n === 'pul_cuadros' || a.azar() < 0.5 ? 'contempla' : 'espera'); if (a.azar() < 0.34) pie([x + s * 1.85, f + b + (b > 0 ? -0.72 : 0.72)], [x + s * 1.6, f + b], uno(), 'charla'); } });
  CARRITOS.forEach(([, x, f, g], i) => { const s = Math.sin(g * RAD), c = Math.cos(g * RAD); pie([x - s * 0.9, f - c * 0.9], [x + s * 4, f + c * 4], (['vendedora', 'campesino', 'senora', 'abuela', 'abuelo', 'vendedora'] as Quien[])[i], 'vende'); if (i % 2 === 0) pie([x + s * 1.2, f + c * 1.2], [x, f], uno(), 'espera'); });
  // Ronda de músicos frente a las escaleras de la fuente, y su público.
  for (const [x, f, q] of [[-16.9, -0.5, 'campesino'], [-16.7, 0.6, 'abuelo']] as [number, number, Quien][]) pie([x - 3.4, f], [x - 8, f], q, 'musica'); for (const [x, f, q] of [[-22.1, -1.3, 'viajera'], [-22.5, -0.3, 'madre'], [-22.3, 0.8, 'colegial'], [-21.7, 1.8, 'estudiante']] as [number, number, Quien][]) pie([x, f], [-20.2, 0], q, 'publico');
  pie([-27.4, -2.4], [-24.4, -1.5], 'viajera', 'foto'); for (const [f, q, h] of [[-1.6, 'viajera', 'saluda'], [-0.8, 'hincha', 'saluda']] as [number, Quien, Hacer][]) pie([-26, f], [-27.4, -2.4], q, h); for (const f of [1.1, 1.9, 3.8]) a.quieto(ASIENTO.x0 + 0.22, f, -40, f, uno(), SENTADO, suelo(ASIENTO.x0, f) + ASIENTO.alto - CADERA, false, f < 3 ? 'charla' : undefined);
  pie([3.9, 2.6], [20, 0], 'viajera', 'foto'); pie([-3.6, 1.4], [0, 0], 'colegiala', 'contempla'); pie([24.4, -1.6], [32, -1], 'artista', 'foto'); pie([27.4, 3], [22, -2], 'universitaria', 'guia'); for (const [x, f, q] of [[25.6, 4.4, 'viajera'], [25, 3.2, 'abuelo'], [25.4, 2.1, 'senora']] as [number, number, Quien][]) pie([x, f], [27.4, 3], q, 'publico');
  { const [x, f] = MAIZ_USAQUEN; for (const [i, j, q, h] of [[-1.3, 0.8, 'colegiala', 'palomas'], [1.2, 1, 'abuela', 'palomas'], [-0.2, 1.9, 'madre', 'contempla']] as [number, number, Quien, Hacer][]) pie([x + i, f + j], [x, f], q, h); }
  for (const [u, v, q, s] of [[[14.1, -9.5], [14.1, -8.6], 'ejecutiva', 'oficinista'], [[0.9, 15.6], [0.2, 16.2], 'estudiante', 'universitaria'], [[27, -14.6], [26.3, -14], 'senora', 'abuelo'], [[-27, 15.2], [-27, 16.1], 'roquero', 'rapera']] as [Point, Point, Quien, Quien][]) { pie(u, v, q, undefined, CONVERSA); pie(v, u, s, undefined, CONVERSA); }
  pie([-12.6, -24.6], [-30, -20], 'celador', 'vigila'); pie([26.6, 17.6], [20, 14], 'obrero', 'barre');
  for (const [x, f, g] of BANCOS) if (a.azar() < 0.7) { const s = Math.sin(g * RAD), c = Math.cos(g * RAD), h = z(x, f), van = a.azar() < 0.5 ? [-0.42, 0.42] : [(a.azar() - 0.5) * 1.1]; for (const d of van) a.quieto(x + s * 0.02 + c * d, f + c * 0.02 - s * d, x + s * 5 + c * d, f + c * 5 - s * d, uno(), SENTADO, h + EN_BANCA, false, van.length > 1 ? 'charla' : undefined); }
  // En el muro redondo, del lado bajo, y en las gradas de la escalinata.
  for (const g of [134, 141, 168, 196, 203, 222]) { const [x, f] = P(R.r + 0.18, g * RAD); if (Math.abs(f) > R.paso) a.quieto(x, f, 0, 0, uno(), SENTADO, 0.45 - CADERA, false, g % 2 ? 'charla' : undefined); }
  for (const [f, i, q] of [[3.3, 4, 'estudiante'], [2.6, 4, 'universitaria'], [-3.2, 7, 'roquero'], [-3.4, 15, 'viajera'], [3.2, 18, 'artista'], [2.5, 18, 'viajera']] as [number, number, Quien][]) { const x = S.x + i * HUELLA + (i >= S.n ? S.descanso : 0) + 0.06; a.quieto(x, f, x - 9, f, q, SENTADO, subida(x) - CADERA + 0.02); a.gente[a.gente.length - 1].pies = ALZA; }
  return a.cerrar(pinta, reparto);
}
