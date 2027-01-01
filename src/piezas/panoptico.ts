// El Museo Nacional de cerca: la cruz de piedra armada por tramos, sus tres pisos, lo que se exhibe en cada uno, los patios y la explanada.
import { CONVERSA, CUENTA, DE_PIE, EN_BANCA, SENTADO, type Hacer, type Quien } from '../arte/gente.ts';
import { situar } from '../mundo/hito.ts';
import { AFUERA, ADENTRO, afuera, ANCHO, ASIENTOS, BANCOS, BRAZOS, CAFE, CANTEROS, CEIBA, CELDAS, COSAS, CUADROS, en, esquinas, EXPLANADA, FAROLAS, FRENTE, FUENTE, GARITAS, GIRO_JAGUAR, GRADAS, JAGUAR, MATERAS, medio, NACE, OJOS, PANOPTICO, PATIO, PISOS, PUESTOS, RECINTO, REJAS, sillas, TALLER, TERRAZA, TRAMOS, VACIO, type Brazo } from '../mundo/panoptico.ts';
import type { Plan, Point, Ring } from '../mundo/plano.ts';
import type { Foco } from '../sonido/ambiente.ts';
import { adentro, Armado, grande, type Montado } from './hito.ts';
import { color, Marco, type Color, type Kit, type Reparto } from './kit.ts';
import type { Pintura } from './pintura.ts';
import { cilindro, losa, recortar } from './trazos.ts';

const RAD = Math.PI / 180, LOSA: Color[] = ['#d9cdb4', '#cdbfa3', '#e3d8c1', '#c5b698'].map(color), BARRO: Color[] = ['#f6c9a8', '#e9b593', '#ffd9bc', '#dda482'].map(color), GRAVA: Color[] = ['#e6d3ac', '#dcc79d', '#eedcb8'].map(color), PRADO: Color[] = ['#a9e070', '#94cb60'].map(color), TIERRA = color('#6b5240'), CANTO = color('#e0d3b8'), PIEDRA = color('#bfae8e'), HONDA = color('#94835f'), VERDE = color('#2f5a4a'), ROJO = color('#8f3b2e');
/** Reflectores: cuánta luz de noche le llega a cada pieza. */
const BANO: Record<string, number> = { mun_fachada: -0.4, mun_crujia: -0.12, mun_testero: -0.16, mun_tambor: -0.24, mun_garita: -0.2, mun_cerca: -0.05, mun_rotonda: 0, mun_nave0: 0, mun_nave1: 0, mun_nave2: 0, mun_escalera: 0 };
export const ALCANCES_PANOPTICO = {
  mun_fachada: grande(85, 9000), mun_crujia: grande(62, 9000), mun_testero: grande(60, 9000), mun_tambor: grande(75, 9000), mun_rotonda: adentro(38, 130), mun_nave0: adentro(24, 110), mun_nave1: { cerca: 20, lejos: 80, sombra: true }, mun_nave2: adentro(22, 80), mun_escalera: adentro(30, 110), mun_cerca: grande(44, 2600), mun_garita: grande(44, 5000), mun_reja: grande(38, 1500),
  ace_meteorito: adentro(20, 80), ...Object.fromEntries(['busto_a', 'busto_b', 'busto_c', 'atril'].map((n) => [`ace_${n}`, adentro(9, 50)])), ace_felino: { cerca: 18, lejos: 160, sombra: true }, ...Object.fromEntries(['guardian', 'urnas', 'vasijas', 'telar', 'bici', 'chiva', 'radio', 'mascaras', 'musica'].map((n) => [`ace_${n}`, adentro(13, 62)])), ...Object.fromEntries(['presa', 'hojas', 'mapa', 'hilos'].map((n) => [`ace_celda_${n}`, adentro(9, 34)])), ...Object.fromEntries(CUADROS.map((c) => [c.pieza, adentro(11, 54)])),
};
/** El surtidor del patio, para que se oiga al acercarse. */
export function aguaDelMuseo(plan: Plan): Foco { const s = situar(plan, PANOPTICO)!, p = s.punto(...FUENTE); return { tipo: 'agua', x: p[0], y: p[1], z: s.z + 1.2, alcance: 24, fuerza: 0.5 }; }

export function museoNacional(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto): Montado {
  const a = new Armado(plan, kit, PANOPTICO, BANO), { k, obra, pisos } = a, [, N1, N2] = PISOS, mod = (v: number, n: number) => ((v % n) + n) % n, tono = (c: Color, t: number): Color => [c[0] * t, c[1] * t, c[2] * t];

  // El edificio, tramo por tramo.
  const brazos = Object.keys(BRAZOS) as Brazo[];
  for (const b of brazos) {
    const { giro, tramos, fin } = BRAZOS[b], g = giro * RAD, n0 = b === 'atras' ? 3 : 0;
    for (let i = 0; i < tramos; i++) { const [x, f] = en(b, 0, medio(i)); a.pon('mun_crujia', x, f, 0, g); if (i >= n0) { a.pon('mun_nave0', x, f, 0, g); a.pon('mun_nave1', x, f, N1, g); a.pon('mun_nave2', x, f, N2, g); } }
    if (b === 'frente') a.pon('mun_fachada', ...en(b, 0, FRENTE.f), 0, g); else a.pon('mun_testero', ...en(b, 0, fin + 0.9), 0, g);
  }
  a.pon('mun_escalera', ...en('atras', 0, NACE + 6.3), 0, Math.PI); a.pon('mun_rotonda', 0, 0); a.pon('mun_tambor', 0, 0);
  for (const [x, f, g] of TRAMOS) a.pon('mun_cerca', x, f, afuera(x, f), g * RAD); for (const [x, f] of GARITAS) a.pon('mun_garita', x, f, afuera(x, f)); for (const [x, f] of REJAS) { a.pon('mun_reja', x, f); obra.caja(k, [x, -0.7, f], [4.2, 0.9, 0.5], 'canteria', PIEDRA, { ao: 0.85 }); }

  // Piso de adentro: losa clara por el centro, tablón cocido en las naves bajas.
  const suelo = (b: Brazo, u0: number, u1: number, r0: number, r1: number, lado: number, mat: 'laja' | 'ladrillo' | 'canteria', tonos: Color[]) => { const [p, q] = [en(b, u0, r0), en(b, u1, r1)]; a.baldosas(Math.min(p[0], q[0]), Math.max(p[0], q[0]), Math.min(p[1], q[1]), Math.max(p[1], q[1]), 0.005, lado, mat, tonos, 0.92); };
  for (const b of brazos) { const fin = BRAZOS[b].fin + 0.9; suelo(b, -2.8, 2.8, NACE, fin, 1.4, 'canteria', LOSA); for (const s of [-1, 1]) { suelo(b, s * 2.8, s * ADENTRO, NACE, fin, 1.5, 'ladrillo', BARRO); } suelo(b, -ADENTRO, ADENTRO, ADENTRO, NACE, 1.6, 'canteria', LOSA); }
  a.baldosas(-2.06, 2.06, 45, FRENTE.f + 0.1, 0.006, 1.3, 'canteria', LOSA); a.baldosas(-ADENTRO, ADENTRO, -ADENTRO, ADENTRO, 0.005, 1.46, 'canteria', LOSA, 0.95);
  for (const sx of [-1, 1]) for (const sf of [-1, 1]) { const v = [[ADENTRO, ADENTRO], [NACE, ADENTRO], [ADENTRO, NACE]].map(([x, f]) => k.p(sx * x, 0.005, sf * f)); pisos.cara(sx * sf > 0 ? [v[0], v[2], v[1]] : v, 'canteria', LOSA[1], { normal: [0, 1, 0], ao: 0.8 }); }

  // Patios de grava alrededor de la cruz.
  const cortes = (v0: number, v1: number) => { const c = [v0, -36.7, -AFUERA, AFUERA, 36.7, v1].filter((v) => v >= v0 && v <= v1), out: number[] = []; c.slice(1).forEach((q, i) => { const n = Math.max(1, Math.round((q - c[i]) / 4)); for (let j = 0; j < n; j++) out.push(c[i] + ((q - c[i]) * j) / n); }); return [...out, v1]; };
  { const xs = cortes(-RECINTO.x, RECINTO.x), fs = cortes(RECINTO.f0, RECINTO.f1); for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < fs.length - 1; j++) { const x = (xs[i] + xs[i + 1]) / 2, f = (fs[j] + fs[j + 1]) / 2; if ((Math.abs(x) < AFUERA && f < 46.6 && f > -40.8) || (Math.abs(f) < AFUERA && Math.abs(x) < 36.7)) continue; losa(pisos, k, xs[i], xs[i + 1], fs[j], fs[j + 1], 0, 'arena', tono(GRAVA[mod(i * 2 + j, 3)], 0.95 + mod(i * 5 + j * 3, 5) * 0.02), { ao: 0.95 }); } }
  // Canteros: prado cortado a franjas dentro de un bordillo de piedra.
  const area = (r: Ring) => r.reduce((s, p, i) => { const q = r[(i + 1) % r.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0);
  CANTEROS.forEach((c, n) => {
    const r = area(c) > 0 ? [...c].reverse() : c, x0 = Math.min(...r.map((p) => p[0])), x1 = Math.max(...r.map((p) => p[0])), m = Math.ceil((x1 - x0) / 1.9);
    for (let i = 0; i < m; i++) { const l = x0 + 1.9 * i, h = l + 1.9, t = recortar(r, [[l, -60], [h, -60], [h, 60], [l, 60]]); if (t.length > 2) pisos.cara(t.map(([x, f]) => k.p(x, 0.03, f)), 'tierra', PRADO[i % 2], { normal: [0, 1, 0], uv: t.map(([x, f]) => [x, f]), ao: 1, suerte: 0.5 }); }
    r.forEach((p, i) => { const q = r[(i + 1) % r.length], w = new Marco(a.s.punto(...p), a.s.punto(...q), a.s.z), l = Math.max(1, Math.round(w.largo / 1.3)); for (let j = 0; j < l; j++) obra.caja(w, [(w.largo * (j + 0.5)) / l, 0.02, 0], [w.largo / l - 0.012, 0.22, 0.17], 'canteria', CANTO, { canto: 0.4, suerte: mod(n * 3 + i * 5 + j, 9) / 9 }); });
  });

  // Explanada de losa con gradas a todo lo ancho, antepechos y materas con palma.
  { const E = EXPLANADA, G = GRADAS; a.baldosas(-E.x, E.x, E.f0 - 0.2, E.f1 - 0.36, 0.003, 1.45, 'canteria', LOSA); const n = 24, l = (2 * E.x) / n; for (let i = 0; i <= G.n; i++) for (let j = 0; j < n; j++) { const f = G.f + (i - 0.5) * G.huella, t = 0.95 + mod(i * 5 + j * 3, 7) * 0.014; obra.caja(k, [-E.x + (j + 0.5) * l, -i * G.alza - 0.35, f], [l - 0.006, 0.7, G.huella + 0.01], 'canteria', tono(CANTO, t), { canto: 0.4, suerte: mod(i * 5 + j * 3, 11) / 11 }); }
    for (let i = 0; i < G.n; i++) obra.caja(k, [0, -i * G.alza - 0.1, G.f + i * G.huella + 0.012], [2 * E.x - 0.02, 0.13, 0.012], 'canteria', HONDA, { ao: 0.8 });
    const f1 = G.f + G.n * G.huella; for (const s of [-1, 1]) for (let i = 0; i < 9; i++) { const w = (f1 - E.f0) / 9, f = E.f0 + (i + 0.5) * w; obra.caja(k, [s * (E.x + 0.18), -0.65, f], [0.35, 2.7, w - 0.005], 'canteria', PIEDRA, { canto: 0.25, ao: 0.92, suerte: i / 9 }); obra.caja(k, [s * (E.x + 0.18), 0.74, f], [0.45, 0.09, w - 0.004], 'canteria', CANTO, { canto: 0.35 }); } }
  for (const [x, f, w, d] of MATERAS) { obra.caja(k, [x, 0.27, f], [w, 0.62, d], 'canteria', CANTO, { canto: 0.35 }); obra.caja(k, [x, 0.6, f], [w + 0.1, 0.08, d + 0.1], 'canteria', CANTO, { canto: 0.4 }); losa(obra, k, x - w / 2 + 0.2, x + w / 2 - 0.2, f - d / 2 + 0.2, f + d / 2 - 0.2, 0.645, 'tierra', TIERRA); }
  // Banca redonda de piedra al pie del caucho.
  cilindro(obra, k, [CEIBA[0], -0.05, CEIBA[1]], 1.92, 0.44, 'canteria', PIEDRA, 24); cilindro(obra, k, [CEIBA[0], 0.38, CEIBA[1]], 2, 0.08, 'canteria', CANTO, 24); { const n = 24, q = (i: number, r: number, z: number) => k.p(CEIBA[0] + r * Math.cos((i * 2 * Math.PI) / n), z, CEIBA[1] + r * Math.sin((i * 2 * Math.PI) / n)); for (let i = 0; i < n; i++) { obra.cara([q(i + 1, 2, 0.46), q(i, 2, 0.46), q(i, 1.45, 0.46), q(i + 1, 1.45, 0.46)], 'canteria', CANTO, { normal: [0, 1, 0], suerte: mod(i, 5) / 5 }); obra.cara([q(i + 1, 1.46, 0.45), q(i, 1.46, 0.45), k.p(CEIBA[0], 0.5, CEIBA[1])], 'tierra', TIERRA, { normal: [0, 1, 0] }); } }

  // Lo que se exhibe.
  a.pon('ace_meteorito', 0, 0); for (const c of COSAS) a.pon(c.pieza, c.x, c.f, PISOS[c.piso], c.giro * RAD, c.escala ? { escala: [c.escala, c.escala, c.escala] } : {});
  for (const c of CELDAS) a.pon(c.pieza, c.x, c.f, N1, c.giro * RAD); for (const c of CUADROS) a.pon(c.pieza, c.x, c.f, N2 + 1.72, c.giro * RAD);
  a.pon('qui_fuente', ...FUENTE); a.pon('ace_felino', ...JAGUAR, 0, GIRO_JAGUAR * RAD); for (const [x, f, g] of BANCOS) a.pon('lou_banco', x, f, 0, g * RAD, { luz: 0 }); for (const [x, f, g] of ASIENTOS) a.pon('oro_banca', x, f, 0, g * RAD); for (const [n, x, f, g] of PUESTOS) a.pon(n, x, f, 0, g * RAD);

  // Luces: faroles en los patios, y adentro lámparas por piso.
  for (const [x, f] of FAROLAS) { a.pon('lou_farola', x, f, -0.03, a.azar() * 0.1); a.luz(x, f, 3.7, 0.7); } for (const x of [-6.6, 6.6]) a.luz(x, 49.6, 1.1, 0.8); a.luz(0, 49, 4.2, 0.7); a.luz(0, 46, 4, 0.5); a.luz(FUENTE[0], FUENTE[1], 1.3, 0.35);
  for (const b of brazos) for (let i = b === 'atras' ? 3 : 0; i < BRAZOS[b].tramos; i++) { const l = (u: number, z: number, w: number) => a.luz(...en(b, u, medio(i)), z, w, true); l(0, 4.5, 0.36); for (const s of [-1, 1]) { if ((i + (s > 0 ? 1 : 0)) % 2) l(s * 5.5, 4.2, 0.3); l(s * 4.9, N1 + 3, 0.2); } l(0, N1 + 3.2, 0.24); if (i % 2 === 0) for (const s of [-1, 1]) l(s * 4.4, N2 + 3.2, 0.34); else l(0, N2 + 3.4, 0.4); }
  for (let i = 0; i < 4; i++) { const g = (i * Math.PI) / 2 + Math.PI / 4; a.luz(3.6 * Math.sin(g), 3.6 * Math.cos(g), 3.4, 0.34, true); for (const z of [N1 + 3.4, N2 + 3.4]) a.luz(8.4 * Math.sin(g - Math.PI / 4), 8.4 * Math.cos(g - Math.PI / 4), z, 0.34, true); } for (const [r, z] of [[13.5, 4], [18, 8.6], [13.5, 9.4], [19, 13.6]]) a.luz(...en('atras', 0, r), z, 0.45, true);

  // Gente. Abajo: la taquilla, la tienda, el corro del aerolito y quienes miran; arriba, baranda, celdas y cuadros.
  const todos: Quien[] = ['estudiante', 'universitaria', 'viajera', 'abuelo', 'senora', 'oficinista', 'madre', 'colegial', 'colegiala', 'artista', 'ejecutiva', 'abuela', 'campesino', 'roquero', 'deportista'], uno = () => todos[Math.floor(a.azar() * todos.length)];
  const pie = (p: Point, hacia: Point, quien: Quien, nivel = 0, hace?: Hacer, pose = DE_PIE, dentro = true) => a.quieto(...p, ...hacia, quien, pose, PISOS[nivel], dentro, hace), ante = (c: { x: number; f: number; giro: number }, d: number, corre: number): [Point, Point] => { const s = Math.sin(c.giro * RAD), q = Math.cos(c.giro * RAD); return [[c.x + s * d + q * corre, c.f + q * d - s * corre], [c.x + q * corre, c.f - s * corre]]; };
  const sentado = (x: number, f: number, g: number, corre: number, nivel = 0, dentro = true) => { const s = Math.sin(g * RAD), c = Math.cos(g * RAD), X = x + c * corre, F = f - s * corre; a.quieto(X, F, X + s * 5, F + c * 5, uno(), SENTADO, PISOS[nivel] + EN_BANCA, dentro); };
  for (const r of [40.2, 42.4]) pie(en('frente', 6.75, r), en('frente', 0, r), r < 41 ? 'vendedora' : 'oficinista', 0, 'atiende'); [[4.7, 40.3], [3.95, 40.9], [4.7, 42.5]].forEach(([u, r], i) => pie(en('frente', u, r), en('frente', 7, r - (i === 1 ? 0.6 : 0)), (['universitaria', 'madre', 'abuelo'] as const)[i])); pie([-6.75, 41.4], [0, 41.4], 'vendedora', 0, 'atiende'); pie([-4.5, 42.5], [-6, 42.7], 'viajera', 0, 'contempla'); pie([1.35, 44.6], [0, 50], 'celador', 0, 'vigila'); pie([-5, 26.5], [0, 26.5], 'celador', 0, 'vigila');
  { const corro: [number, Quien, Hacer][] = [[150, 'colegiala', 'contempla'], [172, 'colegial', 'contempla'], [194, 'colegiala', 'foto'], [216, 'colegial', 'contempla'], [300, 'abuelo', 'contempla'], [62, 'viajera', 'foto']]; for (const [g, q, h] of corro) pie([3.05 * Math.sin(g * RAD), 3.05 * Math.cos(g * RAD)], [0, 0], q, 0, h); a.quieto(2.95 * Math.sin(110 * RAD), 2.95 * Math.cos(110 * RAD), 0, -3, 'cuentero', CUENTA, 0, true, 'guia'); }
  const MIRADOS = new Set(['ace_urnas', 'ace_vasijas', 'ace_guardian', 'ace_felino', 'ace_telar', 'ace_bici', 'ace_chiva', 'ace_radio', 'ace_mascaras', 'ace_musica']);
  COSAS.forEach((c, i) => { if (c.pieza === 'oro_banca') { if (a.azar() < 0.75) sentado(c.x, c.f, c.giro, (a.azar() - 0.5) * 1, c.piso); return; } if (!MIRADOS.has(c.pieza) || i % 3 === 2) return; const d = c.talla[1] + 0.95, pares = i % 4 === 0 ? [-0.45, 0.4] : [(a.azar() - 0.5) * 0.8]; for (const u of pares) { const [p, q] = ante(c, d, u); pie(p, q, uno(), c.piso, u > 0 && pares.length > 1 && a.azar() < 0.4 ? 'foto' : 'contempla'); } });
  CELDAS.forEach((c, i) => { if (i % 4 !== 1) return; const [p, q] = ante(c, 1.5, c.pieza === 'ace_celda_hilos' ? 0 : (a.azar() - 0.5) * 0.4); pie(p, [q[0] * 2 - p[0], q[1] * 2 - p[1]], uno(), 1, 'contempla'); });
  CUADROS.forEach((c, i) => { if (i % 5 === 3) return; const pares = i % 4 === 1 ? [-0.5, 0.35] : [(a.azar() - 0.5) * 0.7]; for (const u of pares) { const [p, q] = ante(c, 1.9 + a.azar() * 0.4, u); pie(p, q, uno(), 2, 'contempla', pares.length > 1 && u > 0 ? CONVERSA : DE_PIE); } });
  for (const [g, n, q] of [[0, 1, 'viajera'], [45, 1, 'estudiante'], [135, 1, 'abuela'], [225, 2, 'artista'], [270, 1, 'madre'], [315, 2, 'colegial'], [90, 2, 'roquero'], [180, 2, 'universitaria']] as [number, number, Quien][]) { const r = VACIO + 0.5; pie([r * Math.sin(g * RAD), r * Math.cos(g * RAD)], [0, 0], q, n, 'baranda'); } pie(en('frente', -1.2, 20), en('frente', 0, 30), 'celador', 1, 'vigila'); pie(en('sur', 5.8, 12), en('sur', 0, 24), 'celador', 2, 'vigila');
  // Mesas: el café de adentro, el taller de dibujo del último piso y la terraza del patio.
  const mesa = ([x, f]: Point, i: number, nivel: number, llena: number, tinta: Color, hace: Hacer, dentro: boolean) => { a.pon('oro_mesita', x, f, PISOS[nivel], i); for (const [X, F] of sillas([x, f], i, dentro)) { a.pon('ofi_silla', X, F, PISOS[nivel], Math.atan2(x - X, f - F), { a: tinta }); if (a.azar() < llena) a.quieto(X, F, x, f, uno(), SENTADO, PISOS[nivel] + EN_BANCA, dentro, hace); } };
  CAFE.forEach((p, i) => mesa(p, i, 0, 0.55, ROJO, 'mesa', true)); TALLER.forEach((p, i) => mesa(p, i, 2, 0.6, VERDE, 'lee', true)); TERRAZA.forEach((p, i) => { mesa(p, i, 0, 0.62, VERDE, 'mesa', false); a.pon('ofi_sombrilla', ...p, 0, a.azar() * 6, { a: i % 2 ? ROJO : CANTO }); });
  pie(en('atras', 6.7, 31.2), en('atras', 0, 31.2), 'vendedora', 0, 'atiende'); pie(en('atras', 4.6, 32.9), en('atras', 7, 32.9), 'oficinista');
  // Patios y explanada.
  const fuera = (p: Point, hacia: Point, quien: Quien, hace?: Hacer, pose = DE_PIE) => a.quieto(...p, ...hacia, quien, pose, 0, false, hace); for (const [i, [x, f, g]] of BANCOS.entries()) if (i % 3 !== 1) sentado(x, f, g, (a.azar() - 0.5) * 0.9, 0, false); for (const [x, f, g] of ASIENTOS) sentado(x, f, g, 0.4, 0, false);
  fuera([JAGUAR[0] + 1.2, JAGUAR[1] + 1.9], JAGUAR, 'artista', 'contempla'); fuera([FUENTE[0] + 2.8, FUENTE[1] + 0.6], FUENTE, 'colegiala', 'contempla'); fuera([-13, -11], [-20, -14], 'obrero', 'barre'); fuera([PATIO.x - 4, PATIO.f + 1.2], [PATIO.x, PATIO.f], 'vendedora', 'atiende');
  fuera([4.6, 54.4], [0, 47], 'viajera', 'foto'); fuera([1.9, 49.6], [4.6, 54.4], 'viajera', 'saluda'); fuera([2.9, 49.5], [4.6, 54.4], 'roquero', 'saluda'); fuera([-4.4, 51.6], [-3.4, 51.1], 'estudiante', undefined, CONVERSA); fuera([-3.3, 51], [-4.4, 51.6], 'universitaria'); fuera([-2.9, 48.4], [0, 60], 'celador', 'vigila'); fuera([-9, 54], [-14, 60], 'ejecutiva', 'espera'); for (const [n, x, f, g] of PUESTOS) fuera([x - Math.sin(g * RAD) * 0.95, f - Math.cos(g * RAD) * 0.95], [x, f], n === 'ofi_obleas' ? 'vendedora' : 'abuelo', 'vende');
  for (const x of [-18, -12.6, -6.4, 7.2, 12.2, 17.4]) a.quieto(x, GRADAS.f + 0.12, x + (a.azar() - 0.5) * 6, 90, uno(), SENTADO, -0.17 - 0.44, false);

  // Cielos rasos, uno por piso, con los ojos de la escalera y el vacío de la rotonda abiertos.
  const techo = (r: Ring, z: number) => a.techos.push({ ring: r.map((p) => a.s.punto(...p)), z: a.s.z + z }), pano = (b: Brazo, u0: number, u1: number, r0: number, r1: number, z: number) => techo([en(b, u0, r0), en(b, u1, r0), en(b, u1, r1), en(b, u0, r1)], z);
  ([[5.6, OJOS[0]], [N2 - 0.35, OJOS[1]], [15, undefined]] as [number, number[] | undefined][]).forEach(([z, ojo]) => {
    for (const b of brazos) { const fin = BRAZOS[b].fin + 0.1; if (b === 'atras' && ojo) { for (const s of [-1, 1]) pano(b, s * ANCHO, s * ADENTRO, VACIO, fin, z); pano(b, -ANCHO, ANCHO, VACIO, ojo[0], z); pano(b, -ANCHO, ANCHO, ojo[1], fin, z); } else pano(b, -ADENTRO, ADENTRO, VACIO, fin, z); }
    for (const sx of [-1, 1]) for (const sf of [-1, 1]) { techo([[sx * ADENTRO, sf * ADENTRO], [sx * NACE, sf * ADENTRO], [sx * ADENTRO, sf * NACE]], z); techo([[sx * VACIO, sf * 2.74], [sx * VACIO, sf * VACIO], [sx * 2.74, sf * VACIO]], z); }
  });
  techo(esquinas(VACIO), 24); pano('frente', -1.95, 1.95, 44.1, FRENTE.f - 0.3, 5.3);
  return a.cerrar(pinta, reparto);
}
