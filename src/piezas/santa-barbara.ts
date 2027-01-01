// Santa Bárbara de cerca: la torre del reloj, la nave blanca de piso de barro, el retablo dorado y las casas de los lados.
import { DE_PIE, EN_BANCA, SENTADO, type Quien } from '../arte/gente.ts';
import type { Plan } from '../mundo/plano.ts';
import { ALTAR, BANCAS, CABECERA, CASAS, FONDO, HUERTOS, NAVE, PIES, PRESBITERIO, RETABLO, SANTA_BARBARA, TORRE, TRAMO, TRAMOS, UMBRAL } from '../mundo/santa-barbara.ts';
import { adentro, Armado, grande, type Montado } from './hito.ts';
import { color, type Color, type Kit, type Reparto } from './kit.ts';
import type { Pintura } from './pintura.ts';
import { cilindro } from './trazos.ts';
import { cinta } from './usaquen.ts';

const BARRO: Color[] = ['#e2a27c', '#d4916b', '#eab18c', '#c9855f'].map(color), LAJA: Color[] = ['#e0cfa8', '#d2bf96', '#eadcb8'].map(color), PIEDRA = color('#d2c3a2'), CLARA = color('#e8dcc2'), HONDA = color('#9d8c6c'), ORO = color('#a98645'), PRADO: Color[] = ['#a9d870', '#96c862'].map(color);
export const ALCANCES_BARBARA = { sba_torre: grande(75, 9000), sba_pies: grande(48, 4000), sba_tramo: grande(44, 4000), sba_testero: grande(46, 4000), sba_convento: grande(48, 2600), sba_casa: grande(46, 2600), sba_retablo: adentro(36, 90), sba_altar: adentro(18), sba_oleo_a: adentro(20, 60), sba_oleo_b: adentro(20, 60), sba_estacion: adentro(13, 50) };

export function santaBarbara(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto): Montado {
  const a = new Armado(plan, kit, SANTA_BARBARA, { sba_torre: -0.4, sba_convento: -0.14, sba_casa: -0.14, sba_retablo: 0.3, sba_altar: 0.2 }), { k, obra } = a, M = Math.PI, N = NAVE, U = UMBRAL, z = PRESBITERIO.z;
  a.pon('sba_torre', 0, 0); a.pon('sba_pies', 0, 0); for (const f of TRAMOS) a.pon('sba_tramo', 0, f); a.pon('sba_testero', 0, CABECERA); a.pon('sba_convento', -N.fuera, 0); a.pon('sba_casa', N.fuera, 0);
  a.pon('sba_retablo', 0, RETABLO, z); a.pon('sba_altar', ...ALTAR, z); a.pon('lou_ambon', -4.3, CABECERA - 1.3, z);
  // Viacrucis bajo las ventanas y óleos en los machones.
  TRAMOS.forEach((f, i) => { for (const s of [-1, 1]) { a.pon('sba_estacion', s * (N.dentro - 0.02), f, 2.35, (-s * M) / 2); if (i && i % 2 === (s > 0 ? 1 : 0)) a.pon(i % 3 ? 'sba_oleo_a' : 'sba_oleo_b', s * (N.dentro - 0.02), f + TRAMO / 2, 3.1, (-s * M) / 2); } });
  for (let i = 0; i < BANCAS.n; i++) for (const s of [-1, 1]) a.pon('lou_banca', s * BANCAS.x, BANCAS.f - i * BANCAS.paso); for (const s of [-1, 1]) a.pon('lou_pila', s * 2.4, -7.6);
  for (const i of [1, 3, 5]) { const f = PIES - TRAMO * i; a.pon('lou_lampara', 0, f, 5.6, 0, { luz: 0.4 }); cilindro(obra, k, [0, 5.6, f], 0.012, 0.75, 'hierro', ORO, 5); }

  // Pisos: barro en damero con una cinta de piedra al centro, y losa en el umbral.
  a.baldosas(-N.dentro, -0.85, CABECERA + 0.72, -0.9, 0, 0.75, 'tablon', BARRO); a.baldosas(0.85, N.dentro, CABECERA + 0.72, -0.9, 0, 0.75, 'tablon', BARRO); a.baldosas(-0.85, 0.85, CABECERA + 0.72, -0.9, 0, 0.57, 'laja', LAJA); a.baldosas(-U.x, U.x, -0.92, U.f, 0, 0.9, 'laja', LAJA);
  const B = U.n * U.alza; obra.caja(k, [0, -B / 2 - 0.16, 0.28], [2 * U.x, B + 0.3, 2 * U.f - 0.56], 'canteria', PIEDRA, { canto: 0.4 });
  for (let i = 1; i < U.n; i++) { const f = U.f + (i - 0.5) * U.huella, h = -i * U.alza; for (let j = 0; j < 9; j++) { const w = (2 * U.x) / 9, t = 0.94 + ((i * 5 + j * 3) % 7) * 0.016; obra.caja(k, [-U.x + (j + 0.5) * w, h - 0.3, f], [w - 0.008, 0.6, U.huella + 0.02], 'canteria', [CLARA[0] * t, CLARA[1] * t, CLARA[2] * t], { canto: 0.55, suerte: ((i * 5 + j) % 11) / 11 }); } }
  for (let i = 0; i < U.n; i++) obra.caja(k, [0, -i * U.alza - 0.09, U.f + i * U.huella + 0.012], [2 * U.x - 0.02, 0.11, 0.012], 'canteria', HONDA, { ao: 0.8 });
  // Sobrecimiento: la iglesia va más alta que su lote.
  for (const s of [-1, 1]) { obra.caja(k, [s * (N.fuera - 0.42), -0.85, (FONDO - 0.9) / 2], [0.98, 1.5, -FONDO + 0.9], 'canteria', PIEDRA, { canto: 0.3 }); obra.caja(k, [s * (N.fuera + CASAS.ancho / 2), -1, -CASAS.hondo / 2], [CASAS.ancho + 0.1, 1.5, CASAS.hondo + 0.1], 'canteria', PIEDRA, { canto: 0.3 }); } obra.caja(k, [0, -0.85, FONDO - 0.45], [2 * N.fuera - 2, 1.5, 0.96], 'canteria', PIEDRA, { canto: 0.3 });
  for (const x of CASAS.puertas) for (let i = 0; i < U.n; i++) obra.caja(k, [x, -i * 0.15 - 0.3, 0.16 + i * 0.16], [1.9 + i * 0.1, 0.6, 0.32 * (i + 1)], 'canteria', CLARA, { canto: 0.5, suerte: i / 5 });

  // Huertos de atrás: pasto y sardinel sobre el suelo del lote.
  const lote = (x: number, f: number) => plan.terrain.crudo(...a.s.punto(x, f)) + 0.24 - a.s.z;
  for (const r of HUERTOS) { const [x0, f0] = r[0], [x1, f1] = r[2], n = 5, m = 14; for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const X = (v: number) => x0 + ((x1 - x0) * v) / n, F = (v: number) => f0 + ((f1 - f0) * v) / m, v: [number, number][] = [[X(i), F(j + 1)], [X(i + 1), F(j + 1)], [X(i + 1), F(j)], [X(i), F(j)]]; a.pisos.cara(v.map(([x, f]) => k.p(x, lote(x, f) + 0.11, f)), 'tierra', PRADO[(i + j) % 2], { normal: [0, 1, 0], uv: v, ao: 1, suerte: 0.5 }); } r.forEach((p, i) => { const q = r[(i + 1) % 4], l = Math.hypot(q[0] - p[0], q[1] - p[1]), t = Math.ceil(l / 1.6); for (let j = 0; j < t; j++) { const E = (s: number): [number, number] => [p[0] + ((q[0] - p[0]) * s) / t, p[1] + ((q[1] - p[1]) * s) / t], [u, v] = [E(j), E(j + 1)]; cinta(obra, k, v, u, -0.17, lote(...v) + 0.18, lote(...u) + 0.18, 0.5, 'canteria', PIEDRA, { suerte: (j % 7) / 7 }); } }); }

  // Luces: el retablo manda.
  for (const f of TRAMOS.filter((_, i) => i % 2 === 0)) a.luz(0, f, 4.6, 0.34, true); a.luz(0, FONDO + 2.4, 3.4, 0.55, true); for (const s of [-1, 1]) a.luz(s * 3.7, FONDO + 1.9, 2.6, 0.35, true); a.luz(0, -3, 3, 0.3, true); for (const [x, f, h] of [[-3.4, 3, 3], [3.4, 3, 3], [-13, 2, 2.4], [13, 2, 2.4]]) a.luz(x, f, h, 0.45);

  // Quien reza, quien llega y quien mira los óleos.
  const quien: Quien[] = ['senora', 'abuelo', 'universitaria', 'oficinista', 'madre', 'abuela', 'ejecutiva', 'campesino', 'viajera'], uno = () => quien[Math.floor(a.azar() * quien.length)], ocupado = new Set<string>();
  for (let i = 0; i < 18; i++) { const s = a.azar() < 0.5 ? -1 : 1, fila = Math.floor(a.azar() * BANCAS.n), silla = Math.floor(a.azar() * 5), c = `${s}${fila}${silla}`; if (ocupado.has(c)) continue; ocupado.add(c); a.quieto(s * BANCAS.x + (silla - 2) * 0.64, BANCAS.f - fila * BANCAS.paso - 0.02, 0, -60, uno(), SENTADO, EN_BANCA, true, 'reza'); }
  a.quieto(-0.6, CABECERA + 1.5, 0, FONDO, 'abuela', DE_PIE, 0, true, 'reza'); a.quieto(5.8, TRAMOS[3], N.dentro, TRAMOS[3], 'senora', DE_PIE, 0, true, 'reza'); a.quieto(-5.6, TRAMOS[1] - 1.9, -N.dentro, TRAMOS[1] - 1.9, 'viajera', DE_PIE, 0, true, 'contempla'); a.quieto(-6.8, 0.8, -3, 12, 'campesino', DE_PIE, 0, false, 'espera'); a.quieto(6.9, 0.7, 4, 12, 'vendedora', DE_PIE, 0, false, 'vende');
  a.techo(-N.dentro, N.dentro, FONDO, -0.9, 10); a.techo(-TORRE.medio, TORRE.medio, TORRE.atras, TORRE.f, 9.2);
  return a.cerrar(pinta, reparto);
}
