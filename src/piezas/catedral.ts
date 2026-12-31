// La Catedral Primada de cerca: el frente de piedra con sus torres, las tres naves que se recorren, el altar, la casa del Cabildo y el Sagrario.
import * as THREE from 'three';
import type { Farol } from '../arte/detalle.ts';
import { CONVERSA, DE_PIE, EN_BANCA, SENTADO, type Quien, type Quieto, type Hacer } from '../arte/gente.ts';
import { ATRIO, BANCAS, catedral, CORO, EJES, MESA, NAVE, pisoEn, RONDAS, VECINOS } from '../mundo/catedral.ts';
import { dado } from '../mundo/lote.ts';
import type { Plan, Ring } from '../mundo/plano.ts';
import { color, Marco, Masa, Tanda, type Kit, type Reparto } from './kit.ts';
import type { Pintura } from './pintura.ts';
import { cilindro, losa, plano, type P3 } from './trazos.ts';

const PIEDRA = color('#cbb78d'), GRADA = color('#bcae92'), MARMOL = color('#fff0d2'), GRIS = color('#b59a78'), VINO = color('#7c2a2a'), HIERRO = color('#3a3733'), ORO = color('#a98645');
/** Reflectores: cuánta luz de noche le llega a cada pieza. */
const BANO: Record<string, number> = { cat_frente: -0.3, cat_segundo: -0.36, cat_torre: -0.4, cat_reloj: 0.35, cat_cuerpo: -0.14, cat_sagrario: -0.26, cat_cabildo: -0.14, cat_santo_a: -0.34, cat_santo_b: -0.34, cat_patrona: -0.4, cat_grupo: -0.4 };
const grande = (cerca: number, lejos: number) => ({ cerca, lejos, sombra: true }), adentro = (cerca: number, lejos = 74) => ({ cerca, lejos, sombra: false });
export const ALCANCES_CATEDRAL = { cat_frente: grande(80, 6000), cat_segundo: grande(85, 6000), cat_torre: grande(85, 9000), cat_cuerpo: grande(80, 9000), cat_sagrario: grande(70, 5000), cat_cabildo: grande(60, 4000), cat_santo_a: grande(60, 420), cat_santo_b: grande(60, 420), cat_patrona: grande(60, 420), cat_grupo: grande(70, 900), cat_reloj: { cerca: 60, lejos: 900, sombra: false }, cat_campana: { cerca: 50, lejos: 420, sombra: false },
  ...Object.fromEntries(['central', 'lateral', 'ciega', 'ciega_b', 'fajon', 'fajon_lat', 'apoyo', 'pilastra', 'entrada'].map((n) => [`cat_${n}`, adentro(30)])), cat_banca: adentro(16, 60), cat_capilla: adentro(22), cat_retablo_a: adentro(26), cat_retablo_b: adentro(26), cat_retablo_c: adentro(26), cat_crucero: adentro(46), cat_coro: adentro(28), cat_mayor: adentro(40, 110) };

export function primada(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto) {
  const grupo = new THREE.Group(), faroles: Farol[] = [], gente: Quieto[] = [], techos: { ring: Ring; z: number; abierto?: boolean }[] = [], fijos: [number, number, number][] = [], rutas: Ring[] = [], q = catedral(plan)!; grupo.name = 'catedral';
  const z = q.z, azar = dado('catedral'), k = new Marco(q.punto(0, 0), q.punto(1, 0), z), obra = new Masa(), pisos = new Masa(), tanda = new Tanda(kit), V = (x: number, h: number, f: number): P3 => k.p(x, h, f);
  const pon = (pieza: string, x: number, f: number, h: number, giro = 0, op: Parameters<Tanda['poner']>[2] = {}, alto = 1) => tanda.poner(pieza, alto === 1 ? k.m(x, h, f, { giro }) : k.m(x, h, f, { giro }).multiply(new THREE.Matrix4().makeScale(1, alto, 1)), { luz: BANO[pieza] ?? 0.06, suerte: 0.25 + azar() * 0.6, ...op });
  const luz = (x: number, f: number, h: number, fuerza: number, dentro = false) => { const p = q.punto(x, f); faroles.push([p[0], z + h, -p[1], fuerza, dentro]); }, M = Math.PI;

  // Por fuera.
  for (const n of ['cat_frente', 'cat_segundo', 'cat_cuerpo']) pon(n, 0, 0, 0); pon('cat_cabildo', VECINOS.cabildo, 0, 0); pon('cat_sagrario', VECINOS.sagrario, 0, 0);
  for (const s of [-1, 1]) { pon('cat_torre', s * 17.05, -3.85, 0); pon('cat_campana', s * 17.05, -3.85, 32.5, 0.4 * s); pon(s < 0 ? 'cat_santo_a' : 'cat_santo_b', s * 12.55, -0.3, 20.05); pon(s < 0 ? 'cat_santo_b' : 'cat_santo_a', s * 9.5, -0.35, 7.42); }
  pon('cat_reloj', -17.05, -0.9, 28.5); pon('cat_patrona', 0, -0.3, 19.17); pon('cat_grupo', 0, -0.6, 31.5);

  // Naves: cada tramo de columnas con su bóveda, sus arcos y su capilla.
  const RETABLOS = ['cat_retablo_a', 'cat_retablo_b', 'cat_retablo_c'];
  EJES.forEach((e, i) => { const coro = i > 4, h = coro ? CORO.alto : 0; pon('cat_fajon', 0, e, 0); for (const s of [1, -1]) { pon('cat_apoyo', s * NAVE.columna, e, h, 0, {}, coro ? (9.82 - h) / 9.82 : 1); if (!coro) { pon('cat_pilastra', 0, e, 0, s > 0 ? 0 : M); pon('cat_fajon_lat', 0, e, 0, s > 0 ? 0 : M); } } });
  EJES.slice(0, 4).forEach((e, i) => { const f = e - 3.1; pon('cat_central', 0, f, 0); for (const s of [1, -1]) { const g = s > 0 ? 0 : M; pon(i ? 'cat_lateral' : s > 0 ? 'cat_ciega' : 'cat_ciega_b', 0, f, 0, g); if (i) { pon('cat_capilla', 0, f, 0, g); pon(RETABLOS[(i + (s > 0 ? 1 : 0)) % 3], s * 20.55, f, 0, s > 0 ? -M / 2 : M / 2); luz(s * 16.6, f, 5.4, 0.26, true); } } });
  for (const e of [-37.5, -43.7]) { pon('cat_central', 0, e - 3.1, 0); pon('cat_coro', 0, e - 3.1, CORO.alto); }
  pon('cat_entrada', 0, NAVE.muro - 0.06, 0); pon('cat_crucero', 0, NAVE.crucero, 0); pon('cat_mayor', 0, NAVE.fin, 0); pon('cat_retablo_a', 8.925, -36.95, 0); pon('cat_retablo_b', -8.925, -36.95, 0);
  for (const s of [-1, 1]) for (let i = 0; i < BANCAS.n; i++) pon('cat_banca', s * BANCAS.x, BANCAS.f - i * BANCAS.paso, 0);
  for (const f of [-5.4, -11.6, -17.8, -24]) { pon('mon_arana', 0, f, 10.4, 0, { luz: 0.35 }); cilindro(obra, k, [0, 10.3, f], 0.012, 4, 'hierro', ORO, 5); } for (const f of [-8.5, -17.8]) luz(0, f, 6.6, 0.4, true);
  for (const s of [-1, 1]) { for (const f of [-11.6, -24]) luz(s * 8.9, f, 5, 0.24, true); luz(s * 8.9, -33.2, 5.2, 0.28, true); } luz(0, NAVE.crucero, 12, 0.42, true); luz(0, -43.4, 6.5, 0.34, true); luz(0, NAVE.fin - 0.6, 6, 0.4, true);

  // Piso de mármol a cuadros, con el pasillo de la mitad en alfombra.
  const cuadros = (x0: number, x1: number, f0: number, f1: number, h: number, l = 0.86) => { const n = Math.max(1, Math.round((x1 - x0) / l)), m = Math.max(1, Math.round((f1 - f0) / l)); for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = (v: number) => x0 + ((x1 - x0) * v) / n, b = (v: number) => f0 + ((f1 - f0) * v) / m, t = 0.95 + ((i * 7 + j * 13) % 9) * 0.012, c = (i + j) % 2 ? GRIS : MARMOL; losa(pisos, k, a(i), a(i + 1), b(j), b(j + 1), h, 'liso', [c[0] * t, c[1] * t, c[2] * t], { ao: 0.92, canto: 0.02, suerte: ((i * 5 + j * 3) % 11) / 11 }); } };
  cuadros(-12.12, 12.12, NAVE.hasta, NAVE.muro, 0); cuadros(-1.88, 1.88, NAVE.muro, 0.02, 0, 0.94); for (const s of [-1, 1]) for (const e of EJES.slice(1, 4)) { const a = Math.min(s * 12.12, s * 20.8), f = e - 3.1; cuadros(a, a + 8.68, f - 2.9, f + 2.9, 0); }
  cuadros(-5.8, 5.8, NAVE.fin - 0.05, CORO.pie - 0.83, CORO.alto); cuadros(-3.4, 3.4, NAVE.fin - 4, NAVE.fin - 0.05, CORO.alto);
  for (const s of [-1, 1]) { losa(pisos, k, Math.min(s * CORO.medio, s * 5.8), Math.max(s * CORO.medio, s * 5.8), CORO.pie - 0.83, CORO.pie, CORO.alto, 'liso', MARMOL); obra.caja(k, [s * (CORO.medio + 0.72), CORO.alto / 2 - 0.02, CORO.pie - 0.25], [1.5, CORO.alto, 0.5], 'canteria', PIEDRA); }
  CORO.gradas.forEach((f, i) => { obra.caja(k, [0, 0.16 * i + 0.08, f - 0.21], [CORO.medio * 2, 0.16, 0.42], 'canteria', color('#d6cbb2'), { canto: 0.4 }); });
  losa(pisos, k, -0.72, 0.72, -36.2, -4.2, 0.012, 'tela', VINO, { ao: 1, canto: 0.02 });

  // Atrio de laja, con sus gradas a todo lo ancho y el muro que lo sostiene del lado de la calle.
  { const A = ATRIO, L = 1.27, n = Math.round((A.x1 - A.x0) / L); for (let i = 0; i < n; i++) for (let j = 0; j < 5; j++) { const a = A.x0 + ((A.x1 - A.x0) * i) / n, b = A.x0 + ((A.x1 - A.x0) * (i + 1)) / n, f = (A.vuelo * j) / 5, t = 0.93 + ((i * 11 + j * 7) % 13) * 0.011; losa(pisos, k, a, b, j ? f : -0.7, f + A.vuelo / 5, 0, 'laja', [GRADA[0] * t, GRADA[1] * t, GRADA[2] * t], { ao: j ? 1 : 0.72, canto: 0.08, suerte: ((i * 3 + j * 5) % 17) / 17 }); }
    for (let i = 0; i < A.n; i++) { const f = A.vuelo + i * A.huella, h = -(i + 1) * A.alza; for (let j = 0; j < 22; j++) { const a = A.x0 + ((A.x1 - A.x0) * j) / 22, b = A.x0 + ((A.x1 - A.x0) * (j + 1)) / 22, t = 0.93 + ((i * 5 + j * 3) % 11) * 0.013, c: [number, number, number] = [GRADA[0] * t, GRADA[1] * t, GRADA[2] * t]; plano(pisos, k, a, b, h, h + A.alza, f, 'canteria', c, { ao: [0.62, 0.62, 1, 1], canto: 0.3 }); losa(pisos, k, a, b, f, f + A.huella, h, 'laja', c, { canto: 0.25, ao: [1, 1, 0.76, 0.76], suerte: ((i * 7 + j) % 13) / 13 }); } }
    for (const [x, s] of [[A.x0, -1], [A.x1, 1]] as const) { const cara = (f0: number, f1: number, h: number) => { const p = [V(x, -5, f0), V(x, -5, f1), V(x, h, f1), V(x, h, f0)]; obra.cara(s > 0 ? [p[1], p[0], p[3], p[2]] : p, 'canteria', PIEDRA, { ao: [0.6, 0.6, 1, 1] }); }; cara(-0.8, A.vuelo, 0); for (let i = 0; i < A.n; i++) cara(A.vuelo + i * A.huella, A.vuelo + (i + 1) * A.huella, -(i + 1) * A.alza); }
    // Baranda del costado sobre la calle.
    const x = A.x1 - 0.04; obra.caja(k, [x, 0.96, A.vuelo / 2 - 0.3], [0.07, 0.05, A.vuelo + 0.5], 'hierro', HIERRO).caja(k, [x, 0.12, A.vuelo / 2 - 0.3], [0.05, 0.04, A.vuelo + 0.5], 'hierro', HIERRO); for (let f = -0.4; f < A.vuelo - 0.35; f += 0.14) obra.caja(k, [x, 0.52, f], [0.022, 0.86, 0.022], 'hierro', HIERRO);
    obra.caja(k, [x - 0.06, 0.55, A.vuelo - 0.08], [0.44, 1.1, 0.44], 'canteria', PIEDRA, { canto: 0.5 }).caja(k, [x - 0.06, 1.14, A.vuelo - 0.08], [0.54, 0.1, 0.54], 'canteria', GRADA, { canto: 0.6 }); }
  // Andén de atrás y de los costados, pegado a la loma.
  for (const x of [-15, 0, 15]) luz(x, 2.6, 4.6, 0.5); luz(VECINOS.sagrario, 2.4, 4.4, 0.5);

  // Gente: en misa, rezando en las capillas y conversando en el atrio.
  const quien: Quien[] = ['senora', 'estudiante', 'abuelo', 'universitaria', 'artista', 'oficinista', 'madre', 'abuela', 'ejecutiva', 'campesino'], alguien = () => quien[Math.floor(azar() * quien.length)];
  const pone = (x: number, f: number, X: number, F: number, que: Quien, pose: number, en = false, hace?: Hacer) => { const p = q.punto(x, f), h = q.punto(X, F); gente.push({ x: p[0], y: p[1], turn: -Math.atan2(h[0] - p[0], h[1] - p[1]), quien: que, pose, z: z + (pisoEn(x, f) ?? 0) + (pose === SENTADO ? EN_BANCA : 0), ...(en ? { adentro: true } : {}), ...(hace ? { hace } : {}) }); };
  const puestos = new Set<string>(); for (let i = 0; i < 26; i++) { const s = azar() < 0.5 ? -1 : 1, fila = 1 + Math.floor(azar() * (BANCAS.n - 1)), silla = Math.floor(azar() * 5); if (puestos.has(`${s}${fila}${silla}`)) continue; puestos.add(`${s}${fila}${silla}`); pone(s * BANCAS.x + (silla - 2) * 0.6, BANCAS.f - fila * BANCAS.paso - 0.02, 0, -60, alguien(), SENTADO, true, 'reza'); }
  for (const [x, f, X, F, a] of [[8.6, -34.4, 8.9, -37, 'abuela'], [-9.3, -34.2, -8.9, -37, 'senora'], [10.9, -17.6, 20, -17.8, 'madre'], [-10.7, -24.2, -20, -24, 'abuelo'], [-10.8, -11.4, -20, -11.6, 'campesino'], [0.8, -34.9, 0, -50, 'ejecutiva'], [2.6, -3, 0, -30, 'universitaria']] as [number, number, number, number, Quien][]) pone(x, f, X, F, a, DE_PIE, true, f < -5 ? 'reza' : 'contempla');
  for (const [x, f, X, F, a, p] of [[-4.4, 5.7, -3.4, 6, 'estudiante', CONVERSA], [-3.3, 6, -4.4, 5.7, 'universitaria', CONVERSA], [14, 5.9, 14, 40, 'artista', DE_PIE], [21, 4.2, 22, 4.6, 'oficinista', CONVERSA], [22.1, 4.7, 21, 4.2, 'ejecutiva', CONVERSA], [-15.4, 5.8, -10, 40, 'abuelo', DE_PIE], [36.9, 3.8, 34.9, 0, 'senora', DE_PIE]] as [number, number, number, number, Quien, number][]) pone(x, f, X, F, a, p);
  for (const r of RONDAS) rutas.push(r.map((p) => q.punto(...p)));

  const techo = (x0: number, x1: number, f0: number, f1: number, h: number) => techos.push({ ring: [q.punto(x0, f0), q.punto(x1, f0), q.punto(x1, f1), q.punto(x0, f1)], z: z + h }); techo(-12.1, 12.1, NAVE.hasta, NAVE.muro, 12.4); techo(-5.8, 5.8, NAVE.fin - 4, NAVE.hasta, 12.4);
  reparto.sumar('catedral', tanda);
  for (const [m, nombre, noche] of [[obra, 'catedral', -0.1], [pisos, 'catedral pisos', 0]] as const) { const g = m.malla(pinta.material).geometry, malla = new THREE.InstancedMesh(g, pinta.material, 1); malla.setMatrixAt(0, new THREE.Matrix4()); malla.name = nombre; malla.castShadow = m === obra; malla.receiveShadow = true; for (const [a, w] of [['tinteA', noche], ['tinteB', 0.4]] as const) g.setAttribute(a, new THREE.InstancedBufferAttribute(new Float32Array([1, 1, 1, w]), 4)); malla.computeBoundingSphere(); grupo.add(malla); }
  return { grupo, faroles, gente, techos, fijos, rutas };
}
