// El Parque Santander de cerca: ladrillo y laja que bajan con la loma, terraza con fuente y estatua, letras, ajedrez y la gente que lo vive.
import * as THREE from 'three';
import { CONVERSA, DE_PIE, EN_BANCA, People, SENTADO, type Hacer, type Quien } from '../arte/gente.ts';
import { situar } from '../mundo/hito.ts';
import type { Plan, Point } from '../mundo/plano.ts';
import { AJEDREZ, ARBOLES, BANCOS, ESCALINATA, ESTATUA, FAROLAS, FUENTE, JARDIN, LETRAS, LOTE, MAIZ_PARQUE, MATERA, MATERAS, PEDESTAL, PUESTOS, SANTANDER, TERRAZA } from '../mundo/santander.ts';
import type { Foco } from '../sonido/ambiente.ts';
import { Armado, type Montado } from './hito.ts';
import { color, type Color, type Kit, type Reparto } from './kit.ts';
import type { Pintura } from './pintura.ts';
import { losa, viga } from './trazos.ts';

/** De los pies a la cadera: alguien sentado queda esto por debajo de su asiento. */
const CADERA = 0.9;
const RAD = Math.PI / 180, LADRILLO: Color[] = ['#cf8f70', '#c28264', '#d99c7d', '#b97a5c'].map(color), LAJA: Color[] = ['#d9cbb0', '#cdbd9f', '#e2d6be'].map(color), CLARA = color('#e6dbc4'), PIEDRA = color('#d3c5a8'), HONDA = color('#a08f72'), MURO = color('#c07f62'), TIERRA = color('#a2825c');
export const ALCANCES_SANTANDER = { san_pedestal: { cerca: 34, lejos: 420, sombra: true }, san_fuente: { cerca: 30, lejos: 300, sombra: true }, san_letras: { cerca: 46, lejos: 420, sombra: true }, san_ajedrez: { cerca: 11, lejos: 110, sombra: true }, san_capa: { cerca: 40, lejos: 420, sombra: true } };
/** Lo que el parque le presta al resto: dónde llegan las palomas y dónde suena el agua. */
export function delParque(plan: Plan): { maiz: Point; agua: Foco } { const s = situar(plan, SANTANDER)!, p = s.punto(...FUENTE); return { maiz: s.punto(...MAIZ_PARQUE), agua: { tipo: 'agua', x: p[0], y: p[1], z: s.z + 1.2, alcance: 30, fuerza: 0.55 } }; }

export function parqueSantander(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto): Montado {
  const a = new Armado(plan, kit, SANTANDER, { san_pedestal: -0.3, san_letras: -0.22, san_fuente: -0.12, san_capa: -0.2 }), { k, obra, pisos } = a, T = TERRAZA, E = ESCALINATA, J = JARDIN;
  const suelo = (x: number, f: number) => plan.terrain.crudo(...a.s.punto(x, f)) + 0.24 - a.s.z, dentro = (x: number, f: number) => Math.abs(x) < T.x && f > T.f0 && f < T.f1, z = (x: number, f: number) => (dentro(x, f) ? 0 : suelo(x, f));

  // Piso de ladrillo con cintas de laja, que sigue la loma. Debajo de la terraza no hace falta.
  const nx = 40, nf = 36, X = (i: number) => -LOTE.x + (2 * LOTE.x * i) / nx, F = (j: number) => -LOTE.f + (2 * LOTE.f * j) / nf;
  for (let i = 0; i < nx; i++) for (let j = 0; j < nf; j++) {
    if (Math.max(Math.abs(X(i)), Math.abs(X(i + 1))) < T.x - 0.5 && F(j) > T.f0 + 0.5 && F(j + 1) < T.f1 - 0.2) continue;
    const m = Math.abs(i - 19.5), eje = m < 4 && (F(j) > T.f1 || F(j) < T.f0 - 1), cinta = i === 0 || i === nx - 1 || j === 0 || j === nf - 1 || m === 10.5 || (j % 8 === 3 && !eje) || m === 4.5, v = ([[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]] as const).map(([p, q]) => k.p(X(p), suelo(X(p), F(q)), F(q)));
    const t = 0.92 + ((i * 7 + j * 11) % 9) * 0.018, piedra = cinta || (eje && (i + j) % 2 === 0), c = piedra ? LAJA[(i + 2 * j) % 3] : LADRILLO[(i * 3 + j * 5) % 4]; pisos.cara([v[3], v[2], v[1], v[0]], piedra ? 'laja' : 'ladrillo', [c[0] * t, c[1] * t, c[2] * t], { ao: 0.95, canto: 0.05, suerte: ((i * 5 + j * 3) % 17) / 17 });
  }
  // El canto del borde, para que no se vea por debajo.
  const canto = (p: Point, q: Point) => { const [h, g] = [suelo(...p), suelo(...q)]; pisos.cara([k.p(p[0], h - 0.5, p[1]), k.p(q[0], g - 0.5, q[1]), k.p(q[0], g, q[1]), k.p(p[0], h, p[1])], 'canteria', PIEDRA, { ao: 0.9 }); };
  for (let i = 0; i < nx; i++) { canto([X(i), LOTE.f], [X(i + 1), LOTE.f]); canto([X(i + 1), -LOTE.f], [X(i), -LOTE.f]); } for (let j = 0; j < nf; j++) { canto([LOTE.x, F(j + 1)], [LOTE.x, F(j)]); canto([-LOTE.x, F(j)], [-LOTE.x, F(j + 1)]); }
  // La terraza: laja en damero con marco de ladrillo.
  a.baldosas(-T.x + 1.5, T.x - 1.5, T.f0 + 1.5, T.f1 - 1.5, 0.004, 1.5, 'laja', LAJA); for (const [x0, x1, f0, f1] of [[-T.x, T.x, T.f0, T.f0 + 1.5], [-T.x, T.x, T.f1 - 1.5, T.f1], [-T.x, -T.x + 1.5, T.f0 + 1.5, T.f1 - 1.5], [T.x - 1.5, T.x, T.f0 + 1.5, T.f1 - 1.5]]) a.baldosas(x0, x1, f0, f1, 0.004, 0.75, 'ladrillo', LADRILLO);
  // Sardinel de arriba y muros de contención con su alfajía, que sirven de asiento y de baranda.
  const muro = (x0: number, x1: number, f0: number, f1: number, tope: number) => { const largo = Math.max(x1 - x0, f1 - f0), n = Math.max(1, Math.round(largo / 1.6)), porX = x1 - x0 > f1 - f0; for (let i = 0; i < n; i++) { const p = (v: number) => (porX ? [x0 + ((x1 - x0) * v) / n, f0] : [x0, f0 + ((f1 - f0) * v) / n]), q0 = p(i), w = porX ? (x1 - x0) / n : x1 - x0, d = porX ? f1 - f0 : (f1 - f0) / n, cx = q0[0] + w / 2, cf = q0[1] + d / 2, pie = Math.min(suelo(cx, cf + d), suelo(cx, cf)) - 0.4, alto = tope - 0.09 - pie; obra.caja(k, [cx, pie + alto / 2, cf], [w, alto, d], 'ladrillo', MURO, { canto: 0.25, ao: 0.92, suerte: (i % 5) / 5 }); obra.caja(k, [cx, tope - 0.045, cf], [w + (porX ? -0.008 : 0.1), 0.09, d + (porX ? 0.1 : -0.008)], 'canteria', CLARA, { canto: 0.3, suerte: ((i * 3) % 7) / 7 }); } };
  muro(-T.x, -E.x, T.f1 - T.muro, T.f1, T.pretil); muro(E.x, T.x, T.f1 - T.muro, T.f1, T.pretil); for (const s of [-1, 1]) muro(s > 0 ? T.x - T.muro : -T.x, s > 0 ? T.x : -T.x + T.muro, T.f0, T.f1 - T.muro, T.pretil);
  { const n = 20, l = (2 * T.x) / n; for (let i = 0; i < n; i++) obra.caja(k, [-T.x + (i + 0.5) * l, -0.24, T.f0 + 0.15], [l - 0.006, 0.5, 0.3], 'canteria', PIEDRA, { canto: 0.25, suerte: ((i * 3) % 7) / 7 }); }
  // Escalinata: cada huella en cinco losas, hasta donde la loma la alcanza, entre dos alfajías que bajan con ella.
  for (let i = 1; i <= E.n; i++) { const f = T.f1 + (i - 0.5) * E.huella, h = -i * E.alza; if (h < suelo(0, f) - 0.03) break; for (let j = 0; j < 5; j++) { const w = (2 * E.x) / 5, t = 0.94 + ((i * 5 + j * 3) % 7) * 0.016; obra.caja(k, [-E.x + (j + 0.5) * w, h - 0.3, f], [w - 0.008, 0.6, E.huella + 0.02], 'canteria', [CLARA[0] * t, CLARA[1] * t, CLARA[2] * t], { canto: 0.55, suerte: ((i * 5 + j) % 11) / 11 }); } /* La contrahuella va más oscura, para que se lean las gradas de lejos. */ obra.caja(k, [0, h - 0.1, f + E.huella / 2 + 0.01], [2 * E.x - 0.02, 0.118, 0.012], 'canteria', HONDA, { ao: 0.8, canto: 0.2, suerte: ((i * 3) % 7) / 7 }); }
  for (const s of [-1, 1]) { const x = s * (E.x + 0.2), f1 = T.f1 + 4.4, z1 = T.pretil - (4.4 * E.alza) / E.huella; viga(obra, k, x, [T.pretil, T.f1], [z1, f1], 0.4, 2.6, 'canteria', PIEDRA); obra.caja(k, [x, z1 - 0.52, f1 + 0.2], [0.56, 1.3, 0.56], 'canteria', CLARA, { canto: 0.4 }); }

  // Materas con árbol en la terraza, alcorques en la loma y jardín al pie del muro.
  const cajon = (x: number, f: number, w: number, d: number, pie: number, tope: number, g: number) => { for (const s of [-1, 1]) { obra.caja(k, [x, (pie + tope) / 2, f + s * (d / 2 - g / 2)], [w, tope - pie, g], 'ladrillo', MURO, { canto: 0.35 }); obra.caja(k, [x + s * (w / 2 - g / 2), (pie + tope) / 2, f], [g, tope - pie, d - 2 * g], 'ladrillo', MURO, { canto: 0.35 }); obra.caja(k, [x, tope + 0.03, f + s * (d / 2 - g / 2)], [w + 0.06, 0.06, g + 0.06], 'canteria', CLARA, { canto: 0.3 }); obra.caja(k, [x + s * (w / 2 - g / 2), tope + 0.03, f], [g + 0.06, 0.06, d - 2 * g - 0.06], 'canteria', CLARA, { canto: 0.3 }); } };
  for (const [x, f] of MATERAS) { cajon(x, f, 2 * MATERA, 2 * MATERA, -0.05, 0.46, 0.26); losa(pisos, k, x - MATERA + 0.2, x + MATERA - 0.2, f - MATERA + 0.2, f + MATERA - 0.2, 0.4, 'tierra', TIERRA, { ao: 0.85 }); }
  for (const [x, f] of ARBOLES) { const h = suelo(x, f), ang = 1.1; for (const s of [-1, 1]) { const q = suelo(x, f + s * ang); obra.caja(k, [x, q - 0.08, f + s * ang], [2 * ang + 0.28, 0.42, 0.28], 'canteria', PIEDRA, { canto: 0.35 }); viga(obra, k, x + s * ang, [suelo(x, f - ang) + 0.13, f - ang + 0.14], [suelo(x, f + ang) + 0.13, f + ang - 0.14], 0.28, 0.42, 'canteria', PIEDRA); } const v = ([[-1, 1], [1, 1], [1, -1], [-1, -1]] as Point[]).map(([i, j]) => k.p(x + i * ang, suelo(x, f + j * ang) + 0.05, f + j * ang)); pisos.cara(v, 'tierra', TIERRA, { ao: 0.85, suerte: (h * 7) % 1 }); }
  for (const s of [-1, 1]) { const x = (s * (J.x0 + J.x1)) / 2, f = (J.f0 + J.f1) / 2, h = suelo(x, J.f0) + 0.45; cajon(x, f, J.x1 - J.x0, J.f1 - J.f0, suelo(x, J.f1) - 0.3, h + 0.08, 0.24); losa(pisos, k, x - (J.x1 - J.x0) / 2 + 0.2, x + (J.x1 - J.x0) / 2 - 0.2, J.f0 + 0.2, J.f1 - 0.2, h, 'tierra', TIERRA, { ao: 0.85 }); }

  // Estatua, fuente, letras y mesas.
  a.pon('san_pedestal', ...ESTATUA); a.pon('san_fuente', ...FUENTE); a.pon('san_letras', ...LETRAS, suelo(...LETRAS)); for (const [x, f] of AJEDREZ) a.pon('san_ajedrez', x, f);
  const heroe = new People('oficinista', 1, { bronce: '#3f4a3f' }), p = a.s.punto(...ESTATUA); heroe.mesh.frustumCulled = true; heroe.mesh.scale.setScalar(1.75); heroe.mesh.position.set(p[0], a.s.z + PEDESTAL.alto, -p[1]); heroe.mesh.rotation.y = -Math.atan2(a.s.F[0], a.s.F[1]); heroe.step(0, 0.7, 0.35); a.grupo.add(heroe.mesh); a.pon('san_capa', ...ESTATUA, PEDESTAL.alto, 0, { escala: [1.75, 1.75, 1.75] });
  for (const [x, f, g] of BANCOS) a.pon('lou_banco', x, f, z(x, f), g * RAD, { luz: 0 }); for (const [x, f] of FAROLAS) { const h = z(x, f); a.pon('lou_farola', x, f, h - 0.03, a.azar() * 0.1); a.luz(x, f, h + 3.7, 0.7); }
  for (const [x, w] of [[-2.4, 0.4], [2.4, 0.4]]) a.luz(ESTATUA[0] + x, ESTATUA[1] + 2.6, 1.1, w); a.luz(FUENTE[0], FUENTE[1], 1.3, 0.35); for (const x of [-2.6, 0, 2.6]) a.luz(x, LETRAS[1] + 1.2, suelo(x, LETRAS[1]) + 0.6, 0.32);
  for (const [n, x, f, g] of PUESTOS) a.pon(n, x, f, z(x, f), g * RAD);

  // Gente: partidas, lustrada, foto en las letras, tiple, maíz para las palomas y quien se sienta a ver pasar.
  const todos: Quien[] = ['senora', 'estudiante', 'abuelo', 'universitaria', 'artista', 'oficinista', 'madre', 'abuela', 'ejecutiva', 'campesino', 'viajera', 'roquero'], uno = () => todos[Math.floor(a.azar() * todos.length)];
  const pie = (x: number, f: number, A: number, B: number, quien: Quien, hace?: Hacer, pose = DE_PIE) => a.quieto(x, f, A, B, quien, pose, z(x, f), false, hace);
  const rivales: [Quien, Quien][] = [['abuelo', 'campesino'], ['obrero', 'abuelo'], ['estudiante', 'oficinista']]; AJEDREZ.forEach(([x, f], i) => { a.quieto(x, f + 0.82, x, f, rivales[i][0], SENTADO, EN_BANCA + 0.01, false, 'mesa'); if (i !== 1) a.quieto(x, f - 0.82, x, f, rivales[i][1], SENTADO, EN_BANCA + 0.01, false, 'mesa'); });
  for (const [x, f, q, h] of [[-8.8, -6.9, 'senora', 'contempla'], [-8.7, -5.9, 'viajera', 'contempla'], [-11.3, -6.1, 'obrero', 'espera'], [-8.8, 1.6, 'universitaria', 'espera']] as [number, number, Quien, Hacer][]) pie(x, f, -10, f < 0 ? -6.4 : 1.2, q, h);
  // Quien vende, detrás de su puesto, y quien compra.
  PUESTOS.forEach(([n, x, f, g], i) => { const s = Math.sin(g * RAD), c = Math.cos(g * RAD), lustra = n === 'ofi_lustrabotas'; if (lustra) { pie(x + s * 1.02, f + c * 1.02, x, f, i ? 'campesino' : 'abuelo', 'agachado'); if (!i) { a.quieto(x - s * 0.13, f - c * 0.13, x + s * 4, f + c * 4, 'oficinista', SENTADO, 0.842 - CADERA); a.gente[a.gente.length - 1].pies = 0.065; } return; } pie(x - s * 0.86, f - c * 0.86, x + s * 4, f + c * 4, (['abuelo', 'campesino', 'vendedora', 'senora', 'artista', 'abuela'] as Quien[])[i], 'vende'); if (i % 2 === 0) pie(x + s * 1.15, f + c * 1.15, x, f, uno(), 'espera'); });
  { const [x, f] = LETRAS; pie(x - 3, f + 3.9, x - 3.8, f + 1, 'universitaria', 'foto'); for (const [d, q, h] of [[-4.5, 'viajera', 'saluda'], [-3.75, 'hincha', 'agachado'], [-3, 'colegial', 'saluda']] as [number, Quien, Hacer][]) pie(x + d, f + 0.95, x - 3, f + 3.9, q, h); }
  { const [x, f] = MAIZ_PARQUE; for (const [i, j, q, h] of [[-1.3, 0.7, 'colegiala', 'palomas'], [1.2, 0.9, 'abuelo', 'palomas'], [0.4, -1.9, 'madre', 'contempla']] as [number, number, Quien, Hacer][]) pie(x + i, f + j, x, f, q, h); }
  pie(-14.4, 13.4, -12.4, 15.6, 'roquero', 'musica'); for (const [x, f, q] of [[-12.4, 15.4, 'rapera'], [-13.4, 15.9, 'estudiante'], [-11.9, 14.2, 'senora'], [-14.6, 16.2, 'oficinista']] as [number, number, Quien][]) pie(x, f, -14.4, 13.4, q, 'publico');
  for (const [x, f, X_, F_, q] of [[6.2, -4.6, 7, -4, 'ejecutiva'], [7, -4, 6.2, -4.6, 'oficinista'], [-3.2, -14.4, -3.9, -13.7, 'estudiante'], [-3.9, -13.7, -3.2, -14.4, 'universitaria']] as [number, number, number, number, Quien][]) pie(x, f, X_, F_, q, undefined, CONVERSA);
  pie(1.4, -1.4, 0, -4.6, 'viajera', 'foto'); pie(-15.6, 2, -30, 6, 'celador', 'vigila'); pie(17.6, -21.6, 30, -21.6, 'obrero', 'barre');
  for (const [x, f, g] of BANCOS) if (a.azar() < 0.62) { const s = Math.sin(g * RAD), c = Math.cos(g * RAD), h = z(x, f), van = a.azar() < 0.45 ? [-0.42, 0.42] : [(a.azar() - 0.5) * 1.1]; for (const d of van) a.quieto(x + s * 0.02 + c * d, f + c * 0.02 - s * d, x + s * 5 + c * d, f + c * 5 - s * d, uno(), SENTADO, h + EN_BANCA, false, van.length > 1 ? 'charla' : undefined); }
  // En el borde de la fuente y en las gradas.
  for (const g of [-62, 58, 82, 201]) { const s = Math.sin(g * RAD), c = Math.cos(g * RAD), r = 2.74; a.quieto(FUENTE[0] + s * r, FUENTE[1] + c * r, FUENTE[0] + s * 8, FUENTE[1] + c * 8, uno(), SENTADO, 0.48 - CADERA); }
  for (const [x, i, q] of [[-5.5, 3, 'estudiante'], [-4.8, 3, 'universitaria'], [5.5, 5, 'roquero'], [3, 2, 'viajera']] as [number, number, Quien][]) { const f = T.f1 + (i - 0.08) * E.huella; a.quieto(x, f, x, f + 9, q, SENTADO, -i * E.alza - CADERA + 0.02); a.gente[a.gente.length - 1].pies = 0.15; }
  return a.cerrar(pinta, reparto);
}
