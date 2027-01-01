// San Victorino de cerca: losas rosadas con ondas que salen de la mariposa, el agua, la jardinera, las calles de toldos y el gentío que compra, vende y se sienta a esperar.
import { CONVERSA, DE_PIE, EN_BANCA, SENTADO, type Hacer, type Quien } from '../arte/gente.ts';
import { situar } from '../mundo/hito.ts';
import type { Plan, Point, Ring } from '../mundo/plano.ts';
import { AGUA, ALCORQUE, ALZA, ante, ARBOLES, BAFLES, BANCOS, BORDE, CARGA, JARDINERA, lejos, LOTE, MAIZ_VICTORINO, MARIPOSA, MURO, ocho, POSTES, PUESTOS, TALLA, TOLDOS, VICTORINO, type Puesto } from '../mundo/victorino.ts';
import type { Foco } from '../sonido/ambiente.ts';
import { Armado, type Montado } from './hito.ts';
import { color, type Color, type Kit, type Masa, type Reparto } from './kit.ts';
import type { Material, Pintura } from './pintura.ts';

const CADERA = 0.9, RAD = Math.PI / 180;
const ROSADA: Color[] = ['#cba893', '#c09a85', '#d4b3a0', '#b98f7a'].map(color), ONDA: Color[] = ['#e7dcc4', '#dccfb4', '#efe5d0'].map(color), GRIS = color('#a9a69c'), CLARA = color('#c9c4b6'), NEGRA = color('#4a4d52'), TIERRA = color('#a2825c'), HONDA = color('#5f7f88');
const LONAS = ['#2f6fb0', '#c2452f', '#dba334', '#3d8a5a', '#e4dcc8', '#7a4488', '#d2702f'].map(color);
const cerca = (c: number, lejosDe: number) => ({ cerca: c, lejos: lejosDe, sombra: true });
export const ALCANCES_VICTORINO = { vic_mariposa: cerca(70, 620), vic_toldo: cerca(15, 260), vic_toldo_tenis: cerca(15, 260), vic_toldo_hogar: cerca(15, 260), vic_perchero: cerca(13, 120), vic_ropa: cerca(13, 120), vic_maniquies: cerca(13, 130), vic_gorras: cerca(12, 120), vic_zorra: cerca(12, 110), vic_poste: cerca(26, 380), vic_juguetes: cerca(13, 130), vic_maletas: cerca(13, 120), vic_bafle: cerca(12, 90) };
/** Lo que la plaza le presta al resto: dónde bajan las palomas y qué se oye. */
export function deVictorino(plan: Plan): { maiz: Point; focos: Foco[] } {
  const s = situar(plan, VICTORINO)!, en = (tipo: Foco['tipo'], x: number, f: number, z: number, alcance: number, fuerza: number): Foco => { const p = s.punto(x, f); return { tipo, x: p[0], y: p[1], z: s.z + z, alcance, fuerza }; };
  return { maiz: s.punto(...MAIZ_VICTORINO), focos: [en('agua', 0, 0, 0.4, 20, 0.25), en('voces', -31, -8, 1.6, 34, 0.75), en('voces', 2, 18, 1.6, 34, 0.7), en('parlante', BAFLES[0][1], BAFLES[0][2], 0.7, 46, 0.7)] };
}

/** Anillo entre dos octágonos: cara de afuera, lomo y cara de adentro, sin esquinas encimadas. */
function anillo(m: Masa, p: (x: number, z: number, f: number) => [number, number, number], r1: number, r0: number, z0: number, z1: number, mat: Material, tono: Color, tramo = 1.5, adentro = z0) {
  const A = ocho(r1), B = ocho(r0); A.forEach((a, i) => {
    const a2 = A[(i + 1) % 8], b = B[i], b2 = B[(i + 1) % 8], n = Math.max(1, Math.round(Math.hypot(a2[0] - a[0], a2[1] - a[1]) / tramo)), E = (q: Point, r: Point, t: number): Point => [q[0] + (r[0] - q[0]) * t, q[1] + (r[1] - q[1]) * t];
    for (let j = 0; j < n; j++) {
      const [u, v, w, y] = [E(a, a2, j / n), E(a, a2, (j + 1) / n), E(b, b2, j / n), E(b, b2, (j + 1) / n)], t = 0.95 + ((i * 3 + j * 5) % 7) * 0.016, c: Color = [tono[0] * t, tono[1] * t, tono[2] * t], op = { canto: 0.35, suerte: ((i * 5 + j * 3) % 11) / 11 }, l = Math.hypot(v[0] - u[0], v[1] - u[1]), g = Math.abs(r1 - r0), uv = [[0, 0], [l, 0], [l, g], [0, g]];
      if (z1 > z0) m.cara([p(u[0], z0, u[1]), p(v[0], z0, v[1]), p(v[0], z1, v[1]), p(u[0], z1, u[1])], mat, c, { ...op, ao: [0.7, 0.7, 0.98, 0.98] });
      m.cara([p(u[0], z1, u[1]), p(v[0], z1, v[1]), p(y[0], z1, y[1]), p(w[0], z1, w[1])], mat, c, { ...op, uv });
      if (z1 > adentro) m.cara([p(y[0], adentro, y[1]), p(w[0], adentro, w[1]), p(w[0], z1, w[1]), p(y[0], z1, y[1])], mat, c, { ...op, ao: [0.7, 0.7, 0.98, 0.98] });
    }
  });
}

export function sanVictorino(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto): Montado {
  const a = new Armado(plan, kit, VICTORINO, { vic_mariposa: -0.34, vic_poste: 0.03, vic_toldo: 0.22, vic_toldo_tenis: 0.22, vic_toldo_hogar: 0.22 }), { k, obra, pisos } = a, p = (x: number, z: number, f: number) => k.p(x, z, f);
  const suelo = (x: number, f: number) => plan.terrain.crudo(...a.s.punto(x, f)) + ALZA - a.s.z;

  // Losas de metro y medio; encima, las ondas claras que se abren desde la mariposa hasta los bordes.
  const nx = 52, nf = 40, X = (i: number) => -LOTE.x + (2 * LOTE.x * i) / nx, F = (j: number) => -LOTE.f + (2 * LOTE.f * j) / nf;
  for (let i = 0; i < nx; i++) for (let j = 0; j < nf; j++) {
    if (Math.max(lejos(X(i), F(j)), lejos(X(i + 1), F(j)), lejos(X(i), F(j + 1)), lejos(X(i + 1), F(j + 1))) < BORDE - 0.1) continue;
    const borde = i === 0 || i === nx - 1 || j === 0 || j === nf - 1, c = borde ? ONDA[(i + j) % 3] : ROSADA[(i * 3 + j * 5 + ((i * j) % 3)) % 4], t = 0.93 + ((i * 7 + j * 11) % 9) * 0.016, v = ([[i, j + 1], [i + 1, j + 1], [i + 1, j], [i, j]] as const).map(([q, r]) => p(X(q), suelo(X(q), F(r)), F(r)));
    pisos.cara(v, 'canteria', [c[0] * t, c[1] * t, c[2] * t], { ao: 0.95, canto: 0.05, suerte: ((i * 5 + j * 3) % 17) / 17 });
  }
  const canto = (q: Point, r: Point) => { const [h, g] = [suelo(...q), suelo(...r)]; pisos.cara([p(q[0], h - 0.4, q[1]), p(r[0], g - 0.4, r[1]), p(r[0], g, r[1]), p(q[0], h, q[1])], 'canteria', GRIS, { ao: 0.9 }); };
  for (let i = 0; i < nx; i++) { canto([X(i), LOTE.f], [X(i + 1), LOTE.f]); canto([X(i + 1), -LOTE.f], [X(i), -LOTE.f]); } for (let j = 0; j < nf; j++) { canto([LOTE.x, F(j + 1)], [LOTE.x, F(j)]); canto([-LOTE.x, F(j)], [-LOTE.x, F(j + 1)]); }
  [BORDE + 1.1, 7.2, 12, 17, 22.4, 28].forEach((r, n) => { const ancho = 0.62 - n * 0.06, A = ocho(r + ancho), B = ocho(r); A.forEach((u, i) => { const u2 = A[(i + 1) % 8], w = B[i], w2 = B[(i + 1) % 8], m = Math.round(Math.hypot(u2[0] - u[0], u2[1] - u[1]) / 0.75), E = (q: Point, s: Point, t: number): Point => [q[0] + (s[0] - q[0]) * t, q[1] + (s[1] - q[1]) * t]; for (let j = 0; j < m; j++) { const v = [E(u, u2, j / m), E(u, u2, (j + 1) / m), E(w, w2, (j + 1) / m), E(w, w2, j / m)]; if (v.some(([x, f]) => Math.abs(x) > LOTE.x - 1.4 || Math.abs(f) > LOTE.f - 1.4)) continue; const c = ONDA[(i + j) % 3]; pisos.cara(v.map(([x, f]) => p(x, suelo(x, f) + 0.012, f)), 'canteria', c, { ao: 0.97, suerte: ((i * 7 + j * 3) % 13) / 13 }); } }); });

  // La isla: muro donde se sienta la gente, tierra con matas, bordillo negro y el espejo de agua.
  anillo(obra, p, BORDE, JARDINERA, -0.3, MURO.alto - 0.07, 'concreto', GRIS, 1.5, 0.3); anillo(obra, p, BORDE + 0.04, JARDINERA - 0.03, MURO.alto - 0.07, MURO.alto, 'canteria', CLARA);
  anillo(pisos, p, JARDINERA, 0.3, 0.36, 0.36, 'tierra', TIERRA, 1.2); anillo(obra, p, 0.3, 0, 0.3, 0.46, 'canteria', NEGRA, 1.5, -0.2);
  const lamina = (z: number, mat: Material, c: Color) => { const r: Ring = ocho(0); pisos.cara(r.map(([x, f]) => p(x, z, f)), mat, c, { ao: 0.95, normal: [0, 1, 0] }); }; lamina(0.02, 'canteria', NEGRA); lamina(0.27, 'agua', HONDA);
  a.pon('vic_mariposa', ...MARIPOSA, 0.02, 0, { escala: [TALLA, TALLA, TALLA] });

  // Puestos, cargas, postes y árboles.
  const z = (x: number, f: number) => suelo(x, f); TOLDOS.forEach((t, i) => { a.pon(t[0], t[1], t[2], z(t[1], t[2]), t[3] * RAD, { a: LONAS[(i * 5 + (i % 3)) % LONAS.length] }); if (i % 2 === 0) { const [x, f] = ante(t, 0, 0.6); a.luz(x, f, z(x, f) + 2, 0.42); } });
  for (const [n, x, f, g] of [...PUESTOS, ...CARGA, ...BAFLES]) a.pon(n, x, f, z(x, f), g * RAD + (n === 'vic_perchero' ? a.azar() * 6 : 0));
  for (const [x, f] of POSTES) { a.pon('vic_poste', x, f, z(x, f)); for (const [i, j] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) a.luz(x + i * 1.6, f + j * 1.6, 5.6, 0.95); } for (const x of [-5, 0, 5]) a.luz(x, AGUA.f - 1, 0.9, 0.5);
  for (const [x, f] of ARBOLES) { const r = ALCORQUE, h = z(x, f); for (const s of [-1, 1]) { obra.caja(k, [x, h + 0.1, f + s * (r - 0.14)], [2 * r, 0.5, 0.28], 'concreto', GRIS, { canto: 0.35 }); obra.caja(k, [x + s * (r - 0.14), h + 0.1, f], [0.28, 0.5, 2 * r - 0.56], 'concreto', GRIS, { canto: 0.35 }); } pisos.cara([p(x - r, h + 0.28, f + r), p(x + r, h + 0.28, f + r), p(x + r, h + 0.28, f - r), p(x - r, h + 0.28, f - r)], 'tierra', TIERRA, { ao: 0.85 }); }
  for (const [x, f, g] of BANCOS) a.pon('lou_banco', x, f, z(x, f), g * RAD, { luz: 0 });

  // Quién vende: detrás de su mesa o al lado de lo que cuelga. Quién compra: al frente, mirando la mercancía.
  const todos: Quien[] = ['senora', 'estudiante', 'universitaria', 'madre', 'abuela', 'oficinista', 'campesino', 'colegiala', 'hincha', 'rapera', 'viajera', 'abuelo', 'ejecutiva'], venden: Quien[] = ['vendedora', 'rapera', 'estudiante', 'vendedora', 'hincha', 'senora', 'obrero', 'vendedora', 'universitaria'], uno = () => todos[Math.floor(a.azar() * todos.length)];
  const pie = ([x, f]: Point, [A, B]: Point, quien: Quien, hace?: Hacer, pose = DE_PIE) => a.quieto(x, f, A, B, quien, pose, z(x, f), false, hace);
  TOLDOS.forEach((t, i) => { const s = (a.azar() - 0.5) * 1.2; pie(ante(t, s, 0.1), ante(t, s * 0.6, 6), venden[(i * 2 + 1) % venden.length], i % 3 === 0 ? 'atiende' : 'vende'); if (a.azar() < 0.62) { const b = (a.azar() - 0.5) * 1.6; pie(ante(t, b, 1.84), ante(t, b * 0.7, 0.8), uno(), a.azar() < 0.5 ? 'contempla' : 'espera'); if (a.azar() < 0.3) pie(ante(t, b + (b > 0 ? -0.75 : 0.75), 1.9), ante(t, b, 1.5), uno(), 'charla'); } });
  /** Dónde se para quien vende, según el puesto. */
  const DETRAS: Record<string, Point> = { vic_perchero: [1.3, 0.5], vic_ropa: [0.2, -0.95], vic_maniquies: [1.55, 0.2], vic_gorras: [1.05, 0], vic_juguetes: [0.25, -0.88], vic_maletas: [1.6, 0.1], ofi_plastico: [0, -0.98] };
  const ofrece = (q: Puesto, i: number) => { const [u, v] = DETRAS[q[0]] ?? [0, -0.9]; pie(ante(q, u, v), ante(q, u * 0.4, 5), q[0].startsWith('ofi_') && q[0] !== 'ofi_plastico' ? (['vendedora', 'campesino', 'senora', 'abuela', 'abuelo', 'vendedora'] as Quien[])[i % 6] : venden[i % venden.length], 'vende'); };
  PUESTOS.forEach((q, i) => { ofrece(q, i); if (a.azar() < 0.58) { const b = (a.azar() - 0.5) * 0.9; pie(ante(q, b, q[0] === 'vic_perchero' ? 1.25 : 1.2), ante(q, b * 0.5, 0), uno(), q[0] === 'ofi_plastico' ? 'agachado' : a.azar() < 0.6 ? 'contempla' : 'espera'); } });
  CARGA.forEach((q, i) => { if (q[0] === 'vic_zorra') pie(ante(q, 0.1, -0.72), ante(q, 0, 4), i % 2 ? 'obrero' : 'campesino', i % 2 ? 'charla' : 'espera'); }); pie(ante(BAFLES[0], 0.7, 0.3), ante(BAFLES[0], 0.4, 6), 'rapera', 'vende'); pie(ante(BAFLES[1], -0.7, 0.3), ante(BAFLES[1], 0, 6), 'hincha', 'vende');

  // Sentados en el muro, de espaldas a las matas: solos, en parejas y en corrillo.
  const r = ocho(BORDE - 0.2); r.forEach((q, i) => { const s = r[(i + 1) % 8], dx = s[0] - q[0], df = s[1] - q[1], largo = Math.hypot(dx, df), nx_ = -df / largo, nf_ = dx / largo; for (let d = 0.8 + a.azar(); d < largo - 0.7; d += 0.75 + (a.azar() < 0.42 ? 0 : 0.9 + a.azar() * 1.6)) { const x = q[0] + (dx * d) / largo, f = q[1] + (df * d) / largo; a.quieto(x, f, x + nx_ * 5, f + nf_ * 5, uno(), SENTADO, MURO.alto - CADERA, false, a.azar() < 0.4 ? 'charla' : undefined); } });
  for (const [x, f, g] of BANCOS) for (const d of a.azar() < 0.5 ? [-0.42, 0.42] : [0.1]) { const s = Math.sin(g * RAD), c = Math.cos(g * RAD); a.quieto(x + c * d, f - s * d, x + s * 5 + c * d, f + c * 5 - s * d, uno(), SENTADO, z(x, f) + EN_BANCA, false, 'charla'); }
  // La foto con la mariposa, el maíz, quien vigila y quien descansa de cargar.
  pie([1.2, 12.9], [0.4, 8], 'viajera', 'foto'); pie([0.6, 9.6], [1.2, 12.9], 'viajera', 'saluda'); pie([-0.3, 9.7], [1.2, 12.9], 'colegial', 'saluda');
  { const [x, f] = MAIZ_VICTORINO; for (const [i, j, q, h] of [[-1.2, 0.8, 'colegiala', 'palomas'], [1.3, 0.6, 'abuelo', 'palomas'], [0.2, 1.9, 'madre', 'contempla']] as [number, number, Quien, Hacer][]) pie([x + i, f + j], [x, f], q, h); }
  pie([-16, -14.2], [-30, -14], 'celador', 'vigila'); pie([29.4, 22.4], [20, 18], 'celador', 'vigila'); pie([-13.6, 11.3], [-20, 12], 'obrero', 'barre');
  for (const [u, v, q, s] of [[[16.2, 1.2], [16.9, 0.6], 'estudiante', 'universitaria'], [[-15.8, -2], [-16.3, -2.7], 'senora', 'abuela'], [[30.4, 20.6], [31.1, 20], 'obrero', 'campesino'], [[-1.9, -12.9], [-1.2, -13.5], 'ejecutiva', 'oficinista'], [[-35.4, 17.2], [-34.7, 17.8], 'hincha', 'rapera']] as [Point, Point, Quien, Quien][]) { pie(u, v, q, undefined, CONVERSA); pie(v, u, s, undefined, CONVERSA); }
  return a.cerrar(pinta, reparto);
}
