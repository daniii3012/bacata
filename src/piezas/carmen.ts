// El Santuario del Carmen de cerca: el frente a franjas con su torre, la plazoleta y las tres naves con sus altares.
import { CONVERSA, DE_PIE, EN_BANCA, SENTADO, type Quien } from '../arte/gente.ts';
import { ALTAR, ARBOLES, BALCON, BANCAS, BANCOS, BRAZO, CARMEN, CRUCE, EJES, FAROLAS, GRADAS, NAVE, presbiterio, PUERTAS, PULPITO, RELLANO, TRAMOS } from '../mundo/carmen.ts';
import type { Plan } from '../mundo/plano.ts';
import { adentro, Armado, grande } from './hito.ts';
import { color, type Kit, type Reparto } from './kit.ts';
import type { Pintura } from './pintura.ts';
import { cilindro } from './trazos.ts';

const LAJA = [color('#d9cfb8'), color('#cabfa6')], VERDE = [color('#8fa58b'), color('#e2d6b2')], CREMA = [color('#e6dcc0'), color('#d9cba8')], PIEDRA = color('#ddd2ba'), ORO = color('#a98645');
/** Reflectores: cuánta luz de noche le llega a cada pieza. */
const BANO: Record<string, number> = { car_frente: -0.3, car_torre: -0.42, car_costado: -0.14, car_brazo: -0.16, car_alta: -0.14, car_cupula: -0.34, car_abside: -0.12, car_pinaculo: -0.26, car_gradas: -0.12, car_pedestal: -0.12 };
export const ALCANCES_CARMEN = { car_frente: grande(75, 6000), car_torre: grande(85, 9000), car_costado: grande(48, 5000), car_brazo: grande(60, 6000), car_alta: grande(55, 6000), car_cupula: grande(70, 8000), car_abside: grande(60, 6000), car_pinaculo: grande(48, 1200), car_gradas: grande(45, 900), car_pedestal: { cerca: 30, lejos: 300, sombra: true }, car_puerta: { cerca: 26, lejos: 220, sombra: false },
  ...Object.fromEntries(['nave', 'fajon', 'pilar', 'pilar_c', 'entrada', 'coro'].map((n) => [`car_${n}`, adentro(30)])), car_capilla: adentro(24), car_lateral: adentro(24), car_cruce: adentro(42, 90), car_presbiterio: adentro(42, 110), car_mayor: adentro(40, 110), car_mesa: adentro(26), car_altar_a: adentro(26), car_altar_b: adentro(26), car_cap_a: adentro(18), car_cap_b: adentro(18), car_cap_c: adentro(18), car_pulpito: adentro(24), car_confesionario: adentro(20), car_banca: adentro(15, 60), car_tapete: adentro(18, 60) };

export function carmen(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto) {
  const a = new Armado(plan, kit, CARMEN, BANO), M = Math.PI;
  // Por fuera.
  for (const n of ['car_frente', 'car_torre', 'car_alta', 'car_abside', 'car_gradas']) a.pon(n, 0, 0); a.pon('car_cupula', 0, CRUCE); a.pon('car_brazo', 0, 0); a.pon('car_brazo', 0, 2 * CRUCE, 0, M);
  for (const s of [1, -1]) {
    const g = s > 0 ? 0 : M; for (const c of TRAMOS) a.pon('car_costado', 0, c, 0, g); a.pon('car_pinaculo', s * 12.65, -0.8, 13.8); for (const f of EJES.slice(0, 3)) a.pon('car_pinaculo', s * 12.35, f, 13.55); for (const q of [-1, 1]) a.pon('car_pinaculo', s * 12.95, CRUCE + q * 4.75, 16.5);
    a.pon('car_pedestal', s * 13.46, 2.3, 0.3); a.pon('car_pedestal', s * 13.46, 9.7, -3.05);
  }
  for (const [x, m] of PUERTAS) { const e = m / 1.35, escala: [number, number, number] = [e, e, e]; a.pon('car_puerta', x - m, -1.2, 0, 1.78, { escala }); a.pon('car_puerta', x + m, -1.2, 0, M - 1.78, { escala }); }

  // Naves.
  a.pon('car_entrada', 0, 0); a.pon('car_coro', 0, 0); a.pon('car_cruce', 0, CRUCE); a.pon('car_presbiterio', 0, 0); a.pon('car_mayor', 0, -49.9, ALTAR.z); a.pon('car_mesa', 0, -43.6, ALTAR.z); a.pon('car_pulpito', ...PULPITO); a.pon('car_altar_a', 12.62, CRUCE, 0, -M / 2); a.pon('car_altar_b', -12.62, CRUCE, 0, M / 2);
  EJES.forEach((f, i) => { if (i < 3) a.pon('car_fajon', 0, f); for (const s of [1, -1]) { const g = s > 0 ? 0 : M; a.pon(i < 3 ? 'car_pilar' : 'car_pilar_c', s * NAVE.pilar, f, 0, g); if (i < 3) a.pon('car_lateral', 0, f, 0, g); } });
  const SANTOS = ['car_cap_a', 'car_cap_b', 'car_cap_c'];
  TRAMOS.forEach((c, i) => { a.pon('car_nave', 0, c); for (const s of [1, -1]) { a.pon('car_capilla', 0, c, 0, s > 0 ? 0 : M); if (i) a.pon(SANTOS[(i + (s > 0 ? 0 : 1)) % 3], s * 13, c, 0, s > 0 ? 0 : M); else a.pon('car_confesionario', s * 12.95, c, 0, (-s * M) / 2); } });
  for (const s of [-1, 1]) for (let i = 0; i < BANCAS.n; i++) a.pon('car_banca', s * BANCAS.x, BANCAS.f - i * BANCAS.paso);
  const lampara = (x: number, f: number, z: number, cable: number, e = 1) => { a.pon('mon_arana', x, f, z, 0, { luz: 0.35, escala: [e, e, e] }); cilindro(a.obra, a.k, [x, z - 0.1, f], 0.012, cable, 'hierro', ORO, 5); };
  for (const f of TRAMOS.slice(1)) { lampara(0, f, 9, 8.1); for (const s of [-1, 1]) lampara(s * 8.2, f, 5.2, 5.4, 0.62); } lampara(0, CRUCE, 12.4, 15.6, 1.35); lampara(0, -42.5, 9.4, 7.6);
  a.luz(0, -12.1, 7.4, 0.4, true); a.luz(0, -24, 7.4, 0.4, true); a.luz(0, -5.2, 3.9, 0.24, true); for (const s of [-1, 1]) { for (const f of TRAMOS.slice(1)) a.luz(s * 8.4, f, 4.6, 0.24, true); a.luz(s * 9, CRUCE, 6.4, 0.32, true); } a.luz(0, CRUCE, 11.4, 0.42, true); a.luz(0, -42.6, 7.4, 0.34, true); a.luz(0, -47.2, 6.4, 0.36, true);

  // Pisos: laja afuera; adentro, baldosa verde y crema con su tapete en los pasillos.
  a.baldosas(-RELLANO.x, RELLANO.x, NAVE.pies, RELLANO.f, 0, 0.9, 'laja', LAJA); a.baldosas(-BALCON.x + 0.1, BALCON.x - 0.1, RELLANO.f, BALCON.f - 0.1, 0, 0.9, 'laja', LAJA);
  for (const [x0, x1] of [[-NAVE.muro, -9.05], [-7.05, -1], [1, 7.05], [9.05, NAVE.muro]]) a.baldosas(x0, x1, BRAZO.f0, NAVE.pies, 0, 0.42, 'liso', VERDE);
  for (const s of [-1, 1]) { for (const c of TRAMOS) a.baldosas(Math.min(s * NAVE.muro, s * 13.05), Math.max(s * NAVE.muro, s * 13.05), c - 2.2, c + 2.2, 0, 0.46, 'liso', CREMA); a.baldosas(Math.min(s, s * BRAZO.x), Math.max(s, s * BRAZO.x), BRAZO.f1 - 0.3, BRAZO.f0, 0, 0.42, 'liso', VERDE); }
  for (let f = NAVE.pies - 1; f > -37; f -= 2) a.pon('car_tapete', 0, f, -0.006); for (const s of [-1, 1]) for (let f = NAVE.pies - 1; f > BRAZO.f0; f -= 2) a.pon('car_tapete', s * 8.05, f, -0.006);
  ALTAR.gradas.forEach((f, i) => a.obra.caja(a.k, [0, 0.16 * i + 0.08, (f + ALTAR.pie - 0.1) / 2], [ALTAR.ancho[i] * 2, 0.16, f - ALTAR.pie + 0.1], 'canteria', PIEDRA, { canto: 0.4 }));
  a.baldosas(-ALTAR.medio, ALTAR.medio, ALTAR.centro, ALTAR.pie, ALTAR.z, 0.42, 'liso', CREMA); for (let f = ALTAR.centro; f > -50.3; f -= 0.42) { const w = presbiterio(f - 0.2) + 0.25; a.baldosas(-w, w, f - 0.42, f, ALTAR.z, 0.42, 'liso', CREMA); }
  // Escalinata: una a cada lado del balcón, y completa por delante.
  for (let i = 1; i <= GRADAS.n; i++) { const f = RELLANO.f + (i - 0.5) * GRADAS.huella, z = -i * GRADAS.alza, t = 0.95 + ((i * 7) % 5) * 0.014, c: [number, number, number] = [PIEDRA[0] * t, PIEDRA[1] * t, PIEDRA[2] * t], tramo = (x0: number, x1: number) => a.obra.caja(a.k, [(x0 + x1) / 2, z - 0.35, f], [x1 - x0, 0.7, GRADAS.huella + 0.02], 'canteria', c, { canto: 0.35 }); if (f < BALCON.f) { tramo(-RELLANO.x, -BALCON.x); tramo(BALCON.x, RELLANO.x); } else tramo(-RELLANO.x, RELLANO.x); }

  // Plazoleta.
  const suelo = (x: number, f: number) => plan.terrain.crudo(...a.s.punto(x, f)) + 0.24 - a.s.z;
  for (const [x, f] of ARBOLES) { a.pon('arbol', x, f, suelo(x, f) - 0.05, a.azar() * 6, { luz: 0 }); a.obra.caja(a.k, [x, suelo(x, f) + 0.02, f], [1.5, 0.12, 1.5], 'canteria', LAJA[1], { canto: 0.5 }); } for (const [x, f, s] of BANCOS) a.pon('banca', x, f, suelo(x, f), (s * M) / 2, { luz: 0 });
  for (const [x, f] of FAROLAS) { const z = suelo(x, f); a.pon('mon_farola', x, f, z - 0.03); a.luz(x, f, z + 3.3, 0.7); } for (const [x, z] of [[-9.6, 4.4], [0, 5.6], [9.6, 4.4]]) a.luz(x, 1.4, z, 0.5);

  // Gente: en misa, rezando en las capillas y conversando afuera.
  const quien: Quien[] = ['senora', 'estudiante', 'abuelo', 'universitaria', 'artista', 'oficinista', 'madre', 'abuela', 'ejecutiva', 'campesino'], puestos = new Set<string>();
  for (let i = 0; i < 20; i++) { const s = a.azar() < 0.5 ? -1 : 1, fila = Math.floor(a.azar() * BANCAS.n), silla = Math.floor(a.azar() * 4), k = `${s}${fila}${silla}`; if (puestos.has(k)) continue; puestos.add(k); a.quieto(s * BANCAS.x + (silla - 1.5) * 0.66, BANCAS.f - fila * BANCAS.paso - 0.02, 0, -60, quien[Math.floor(a.azar() * quien.length)], SENTADO, EN_BANCA, true, 'reza'); }
  for (const [x, f, X, F, q] of [[9.9, -12.4, 13, -12.1, 'madre'], [-9.8, -19, -13, -19.1, 'abuelo'], [10, -25.6, 13, -26.1, 'senora'], [9.6, CRUCE + 0.5, 13, CRUCE, 'abuela'], [-9.5, CRUCE - 0.6, -13, CRUCE, 'campesino'], [1, -37, 0, -50, 'ejecutiva']] as [number, number, number, number, Quien][]) a.quieto(x, f, X, F, q, DE_PIE, undefined, true, 'reza');
  for (const [x, f, X, F, q, p] of [[-2.2, 4.8, -2.6, 30, 'abuelo', DE_PIE], [1.4, 3.4, 2.4, 3.9, 'universitaria', CONVERSA], [2.4, 3.9, 1.4, 3.4, 'estudiante', CONVERSA]] as [number, number, number, number, Quien, number][]) a.quieto(x, f, X, F, q, p);
  for (const [x, f, X, F, q, p] of [[4.4, 17.6, 5.4, 18, 'senora', CONVERSA], [5.4, 18, 4.4, 17.6, 'oficinista', CONVERSA], [-4, 21.4, 0, 0, 'artista', DE_PIE]] as [number, number, number, number, Quien, number][]) a.quieto(x, f, X, F, q, p, suelo(x, f));
  a.techo(-NAVE.muro, NAVE.muro, BRAZO.f0, NAVE.pies, 10.2); a.techo(-BRAZO.x, BRAZO.x, ALTAR.pie, BRAZO.f0, 16); a.techo(-ALTAR.medio, ALTAR.medio, -50.4, ALTAR.pie, 16);
  return a.cerrar(pinta, reparto);
}
