// La basílica de Lourdes de cerca: la torre de agujas sobre su plaza, las naves blancas y doradas, la girola y la capilla azul.
import { CONVERSA, DE_PIE, EN_BANCA, SENTADO, type Quien } from '../arte/gente.ts';
import { ALTAR, ancho, ANTE, ARBOLES, BANCAS, BANCOS, CAPILLA, EJES, FAROLAS, G0, GRADAS, JARDINES, LOURDES, NAVE, PLAZA, PUERTAS, PUESTOS, REJAS, TRAMOS, VIRGEN } from '../mundo/lourdes.ts';
import type { Plan } from '../mundo/plano.ts';
import { adentro, Armado, grande } from './hito.ts';
import { color, type Color, type Kit, type Reparto } from './kit.ts';
import type { Pintura } from './pintura.ts';
import { cilindro, losa } from './trazos.ts';

const LAJA = [color('#dccba6'), color('#cfbd98')], GRIS = [color('#b9a78a'), color('#ecdfc2')], MARMOL = [color('#e6dcc6'), color('#d3c7ad')], PIEDRA = color('#d3c5a3'), ORO = color('#a98645'), LADRILLO: Color[] = [color('#dba284'), color('#cf9576'), color('#e3af90')], TIERRA = color('#6d5a3f'), RAD = Math.PI / 180;
/** Reflectores: cuánta luz de noche le llega a cada pieza. */
const BANO: Record<string, number> = { lou_torre: -0.36, lou_campanario: -0.46, lou_pinaculo: -0.34, lou_pedestal: -0.3, lou_ala: -0.26, lou_esquina: -0.24, lou_tramo: -0.12, lou_tramo_capilla: -0.12, lou_arranque: -0.12, lou_contrafuerte: -0.12, lou_contra_alto: -0.12, lou_cabecera: -0.12, lou_caballete: -0.06, lou_gradas: -0.12 };
export const ALCANCES_LOURDES = { lou_torre: grande(80, 9000), lou_campanario: grande(85, 9000), lou_ala: grande(65, 6000), lou_esquina: grande(50, 5000), lou_pinaculo: grande(52, 5000), lou_pedestal: grande(40, 3000), lou_tramo: grande(48, 5000), lou_tramo_capilla: grande(50, 5000), lou_arranque: grande(48, 5000), lou_contrafuerte: grande(40, 2500), lou_contra_alto: grande(50, 2500), lou_cabecera: grande(58, 6000), lou_caballete: grande(60, 6000), lou_gradas: grande(45, 900),
  lou_puerta: { cerca: 26, lejos: 220, sombra: false }, lou_reja: { cerca: 24, lejos: 260, sombra: true }, lou_banco: { cerca: 20, lejos: 200, sombra: true }, lou_farola: { cerca: 30, lejos: 320, sombra: true },
  ...Object.fromEntries(['nave', 'pies', 'fajon', 'pilar', 'abside', 'nartex'].map((n) => [`lou_${n}`, adentro(32, 90)])), ...Object.fromEntries(['lateral_a', 'lateral_b', 'lateral_c', 'lateral_t', 'lateral_boca', 'lateral_arco', 'media', 'capilla', 'arana', 'presbiterio', 'comulgatorio'].map((n) => [`lou_${n}`, adentro(25)])), lou_girola: adentro(34), lou_virgen: adentro(30), lou_cristo: adentro(28, 90),
  ...Object.fromEntries(['altar', 'ambon', 'sede', 'conopeo', 'ramo', 'confesionario', 'lampara', 'pila'].map((n) => [`lou_${n}`, adentro(20, 60)])), ...Object.fromEntries(['estacion_a', 'estacion_b', 'estacion_c', 'banca'].map((n) => [`lou_${n}`, adentro(15, 55)])) };

/** Las piezas del fondo nacen donde están (ORIGEN en piezas/hitos/lourdes.py), para que el detalle salga al llegar a ellas. */
const ORIGEN: [pieza: string, f: number][] = [['lou_cabecera', G0 - 6], ['lou_caballete', (G0 - 10.2) / 2], ['lou_pies', EJES[0]], ['lou_nartex', -6], ['lou_abside', G0], ['lou_girola', G0 - 4.5], ['lou_virgen', G0 - 12.5], ['lou_presbiterio', G0 + 3], ['lou_comulgatorio', G0 + 5]];

export function lourdes(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto) {
  const a = new Armado(plan, kit, LOURDES, BANO), M = Math.PI, TC = -5.3, e3 = (e: number): [number, number, number] => [e, e, e];
  // Por fuera.
  for (const n of ['lou_torre', 'lou_campanario', 'lou_gradas']) a.pon(n, 0, 0); for (const [n, f] of ORIGEN) a.pon(n, 0, f);
  for (const s of [1, -1]) {
    const g = s > 0 ? 0 : M, aguja = (x: number, f: number, z: number, e = 1) => a.pon('lou_pinaculo', x, f, z, 0, { escala: e3(e) }); a.pon('lou_ala', s * 8.5, -3.6); a.pon('lou_esquina', s * 12.35, -4.1); aguja(s * 12.35, -4.1, 12.05, 1.15); for (const [x, f] of [[1.1, 0], [-1.1, 0], [0, 1.1], [0, -1.1]]) aguja(s * 12.35 + x, -4.1 + f, 12.05, 0.52);
    for (const t of [1, -1]) { aguja(s * 4.27, TC + t * 5.37, 19.6); aguja(s * 5.37, TC + t * 4.27, 19.6); a.pon('lou_pedestal', s * 3.75, TC + t * 3.75, 19.6); aguja(s * 3.75, TC + t * 3.75, 23.9); aguja(s * 3.4, TC + t * 3.4, 34.9, 1.5); }
    a.pon('lou_arranque', 0, ANTE, 0, g); TRAMOS.forEach((c, i) => a.pon(i < 3 ? 'lou_tramo' : 'lou_tramo_capilla', 0, c, 0, g)); for (const f of EJES) { a.pon('lou_contrafuerte', s * NAVE.fuera, f, 0, (s * M) / 2); a.pon('lou_contra_alto', s * 5.75, f, 0, (s * M) / 2); }
  }
  for (const [x, f, m] of PUERTAS) { const o = { escala: e3(m / 1.5) }; a.pon('lou_puerta', x - m, f, 0, 1.78, o); a.pon('lou_puerta', x + m, f, 0, M - 1.78, o); } for (const [x, f] of REJAS) a.pon('lou_reja', x, f, -0.95);

  // Naves.
  const z = ALTAR.z;
  a.pon('lou_altar', 0, ALTAR.mesa, z); a.pon('lou_sede', 0, -41, z); a.pon('lou_ambon', -3.2, -34.9, z); a.pon('lou_conopeo', 3.7, -36.2, z); a.pon('lou_cristo', 0, -37.7, 3.5);
  const GAJOS = ['lou_lateral_a', 'lou_lateral_b', 'lou_lateral_c'], lampara = (x: number, f: number, alto: number, cima: number) => { a.pon('lou_lampara', x, f, alto + 2.1, 0, { luz: 0.4 }); cilindro(a.obra, a.k, [x, alto + 2.1, f], 0.012, cima - alto - 2.1, 'hierro', ORO, 5); };
  for (const s of [1, -1]) {
    const g = s > 0 ? 0 : M; a.pon('lou_ramo', s * 2.3, -36.6, z); a.pon('lou_pilar', s * 2.3, G0 - 3.1, 0, (s > 0 ? 60 : 120) * RAD); a.pon('lou_lateral_t', 0, ANTE, 0, g); a.pon('lou_capilla', 0, CAPILLA, 0, g); a.pon('lou_pila', s * 3.75, -12.35);
    for (const f of EJES) { a.pon('lou_pilar', s * NAVE.pilar, f, 0, g); a.pon('lou_media', s * NAVE.muro, f, 0, g); a.pon('lou_lateral_arco', 0, f, 0, g); }
    TRAMOS.forEach((c, i) => { a.pon(i < 3 ? GAJOS[(i + (s > 0 ? 0 : 1)) % 3] : 'lou_lateral_boca', 0, c, 0, g); lampara(s * 8.2, c, 5.4, 9.8); }); lampara(s * 8.2, ANTE, 5.4, 9.8); lampara(s * 5.6, G0 - 5, 5.4, 9.8);
    [ANTE, ...TRAMOS.slice(0, 3)].forEach((c, i) => { for (const q of i ? [-1.9, 1.9] : [1.9]) a.pon(`lou_estacion_${'abc'[(i + (q > 0 ? 1 : 0) + (s > 0 ? 0 : 2)) % 3]}`, s * (NAVE.muro - 0.02), c + q, 1.7, (-s * M) / 2); });
    for (let i = 0; i < BANCAS.n; i++) a.pon('lou_banca', s * BANCAS.x, BANCAS.f - i * BANCAS.paso);
  }
  a.pon('lou_confesionario', 5.38, ANTE, 0, M / 2); EJES.forEach((f) => a.pon('lou_fajon', 0, f)); for (const c of TRAMOS) { a.pon('lou_nave', 0, c); a.pon('lou_arana', 0, c, 17.6, 0, { luz: 0.4 }); }
  for (const c of TRAMOS) { a.luz(0, c, 9.2, 0.4, true); for (const s of [-1, 1]) a.luz(s * 8.2, c, 5, 0.22, true); } for (const s of [-1, 1]) { a.luz(s * 8.2, ANTE, 5, 0.2, true); a.luz(s * 5.6, G0 - 5, 5, 0.26, true); a.luz(s * 13, CAPILLA, 5.4, 0.2, true); } a.luz(0, -6, 5.2, 0.24, true); a.luz(0, -38.4, 7.6, 0.4, true); a.luz(0, -52.4, 5.6, 0.34, true); a.luz(0, -55, 3.4, 0.2, true);

  // Pisos: losa afuera; adentro, damero gris y crema; mármol claro en el altar y la capilla del fondo.
  a.baldosas(-GRADAS.x, GRADAS.x, -4.6, 1.5, 0, 0.9, 'laja', LAJA); for (const s of [-1, 1]) a.obra.caja(a.k, [s * (GRADAS.x - 0.18), -0.62, -2.1], [0.4, 1.2, 7.2], 'canteria', PIEDRA, { canto: 0.4 });
  const damero = (w: number, f0: number, f1: number, h: number, tonos: Color[], q = 0.6) => { for (let j = Math.floor(f0 / q); j * q < f1; j++) for (let i = Math.floor(-w / q); i * q < w; i++) { const x0 = Math.max(-w, i * q), x1 = Math.min(w, (i + 1) * q), y0 = Math.max(f0, j * q), y1 = Math.min(f1, (j + 1) * q); if (x1 - x0 < 0.01 || y1 - y0 < 0.01) continue; const t = 0.95 + ((((i * 11 + j * 7) % 13) + 13) % 13) * 0.008, c = tonos[(i + j) & 1]; losa(a.pisos, a.k, x0, x1, y0, y1, h, 'liso', [c[0] * t, c[1] * t, c[2] * t], { ao: 0.95, canto: 0.05, suerte: ((((i * 5 + j * 3) % 17) + 17) % 17) / 17 }); } };
  damero(NAVE.muro, G0, -4.8, 0, GRIS); damero(9.7, -4.8, -4.5, 0, GRIS); damero(3.3, -4.5, -1.2, 0, GRIS); for (const s of [-1, 1]) { for (const [x0, x1, w] of [[11.2, 13.2, 2.9], [13.2, 14, 2.6], [14, 14.7, 1.8]]) a.baldosas(Math.min(s * x0, s * x1), Math.max(s * x0, s * x1), CAPILLA - w, CAPILLA + w, 0, 0.6, 'liso', MARMOL); }
  for (let f = G0; f > VIRGEN.piso; f -= 0.6) damero(ancho(f - 0.3) + 0.25, Math.max(VIRGEN.piso, f - 0.6), f, 0, GRIS); for (let f = VIRGEN.piso; f > VIRGEN.fondo; f -= 0.6) damero(ancho(f - 0.3) + 0.25, f - 0.6, f, VIRGEN.z, MARMOL);
  for (const s of [-1, 1]) a.obra.caja(a.k, [s * 2.65, 0.29, VIRGEN.piso - 0.08], [1.7, 0.58, 0.2], 'canteria', PIEDRA, { canto: 0.3 });

  // La plaza: ladrillo en espiga con cintas de losa, árboles grandes, bancas, farolas de dos brazos y sus vendedores.
  const suelo = (x: number, f: number) => plan.terrain.crudo(...a.s.punto(x, f)) + 0.24 - a.s.z;
  const nx = 28, nf = 17, X = (i: number) => -PLAZA.x + (2 * PLAZA.x * i) / nx, F_ = (j: number) => PLAZA.f0 + ((PLAZA.f1 - PLAZA.f0) * j) / nf;
  for (let i = 0; i < nx; i++) for (let j = 0; j < nf; j++) {
    const cinta = Math.abs(i - 13.5) === 5.5 || i === 0 || i === nx - 1 || j === 0 || j === nf - 1 || Math.abs(i - 13.5) < 1, v = ([[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]] as const).map(([p, q]) => a.k.p(X(p), suelo(X(p), F_(q)) + 0.03, F_(q)));
    const t = 0.93 + ((i * 7 + j * 11) % 9) * 0.017, c = cinta ? LAJA[(i + j) % 2] : LADRILLO[(i * 3 + j * 5) % 3]; a.pisos.cara([v[3], v[2], v[1], v[0]], cinta ? 'laja' : 'ladrillo', [c[0] * t, c[1] * t, c[2] * t], { ao: 0.95, canto: 0.05, suerte: ((i * 5 + j * 3) % 17) / 17 });
  }
  for (const [x, m, f0, f1] of JARDINES) for (let f = f0; f < f1 - 0.1; f += 1.72) { const h = suelo(x, f + 0.8), l = Math.min(1.72, f1 - f); for (const s of [-1, 1]) a.obra.caja(a.k, [x + s * (m - 0.12), h + 0.12, f + l / 2], [0.24, 0.6, l], 'ladrillo', LADRILLO[1], { canto: 0.4 }); if (f === f0) a.obra.caja(a.k, [x, h + 0.12, f0 + 0.12], [2 * m - 0.48, 0.6, 0.24], 'ladrillo', LADRILLO[1], { canto: 0.4 }); if (f + l > f1 - 0.1) a.obra.caja(a.k, [x, h + 0.12, f1 - 0.12], [2 * m - 0.48, 0.6, 0.24], 'ladrillo', LADRILLO[1], { canto: 0.4 }); losa(a.pisos, a.k, x - m + 0.2, x + m - 0.2, f, f + l, h + 0.34, 'tierra', TIERRA, { ao: 0.9 }); }
  // Alcorques en ladrillo: los árboles los siembra la ciudad con su especie.
  for (const [x, f] of ARBOLES) for (const [w, d, o] of [[2.6, 0.34, 1.13], [2.6, 0.34, -1.13]]) { a.obra.caja(a.k, [x, suelo(x, f) + 0.1, f + o], [w, 0.42, d], 'ladrillo', LADRILLO[1], { canto: 0.4 }); a.obra.caja(a.k, [x + o, suelo(x, f) + 0.1, f], [d, 0.42, 1.92], 'ladrillo', LADRILLO[1], { canto: 0.4 }); }
  for (const [x, f, s] of BANCOS) a.pon('lou_banco', x, f, suelo(x, f), (s * M) / 2, { luz: 0 }); for (const [x, f] of FAROLAS) { const h = suelo(x, f); a.pon('lou_farola', x, f, h - 0.03, a.azar() * 0.1); a.luz(x, f, h + 3.7, 0.7); } for (const [n, x, f, g] of PUESTOS) a.pon(n, x, f, suelo(x, f), g * RAD);
  for (const [x, f, h] of [[-8.5, 1.4, 4.4], [0, 1.8, 5.8], [8.5, 1.4, 4.4]]) a.luz(x, f, h, 0.5);

  // Gente: en misa, frente a la Virgen y en la plaza, que casi nunca está sola.
  const quien: Quien[] = ['senora', 'estudiante', 'abuelo', 'universitaria', 'artista', 'oficinista', 'madre', 'abuela', 'ejecutiva', 'campesino'], uno = () => quien[Math.floor(a.azar() * quien.length)], puestos = new Set<string>();
  for (let i = 0; i < 22; i++) { const s = a.azar() < 0.5 ? -1 : 1, fila = Math.floor(a.azar() * BANCAS.n), silla = Math.floor(a.azar() * 5), k = `${s}${fila}${silla}`; if (puestos.has(k)) continue; puestos.add(k); a.quieto(s * BANCAS.x + (silla - 2) * 0.64, BANCAS.f - fila * BANCAS.paso - 0.02, 0, -60, uno(), SENTADO, EN_BANCA, true, 'reza'); }
  for (const [x, f, X, F, q] of [[-0.8, -52.6, 0, -57, 'abuela'], [0.7, -53, 0, -57, 'madre'], [9.4, CAPILLA + 0.6, 14, CAPILLA, 'senora'], [-9.8, TRAMOS[1] + 1, -12, TRAMOS[1] + 1.9, 'abuelo'], [7.6, ANTE + 0.6, 5.4, ANTE, 'campesino'], [-1.6, 0.8, 0, 30, 'universitaria']] as [number, number, number, number, Quien][]) a.quieto(x, f, X, F, q, DE_PIE, undefined, f < -2, f < -2 ? 'reza' : undefined);
  for (const [x, f, X, F, q, p] of [[3.4, 13.4, 4.4, 13.9, 'senora', CONVERSA], [4.4, 13.9, 3.4, 13.4, 'oficinista', CONVERSA], [-4.4, 25.4, 0, 0, 'artista', DE_PIE], [-3.2, 18.2, -4, 19, 'estudiante', CONVERSA], [-4, 19, -3.2, 18.2, 'universitaria', CONVERSA], [15.4, 14.3, 17.2, 14.5, 'madre', DE_PIE], [15.8, 25.2, 17.6, 25.5, 'estudiante', DE_PIE], [-15.4, 29.2, -17.6, 29.5, 'abuelo', DE_PIE]] as [number, number, number, number, Quien, number][]) a.quieto(x, f, X, F, q, p, suelo(x, f));
  for (const [x, f, s] of BANCOS) if (a.azar() < 0.6) { const d = (a.azar() - 0.5) * 1.1; a.quieto(x + s * 0.02, f + d, x + s * 5, f + d, uno(), SENTADO, suelo(x, f) + EN_BANCA); }
  a.techo(-NAVE.muro, NAVE.muro, G0, NAVE.pies, 10); a.techo(-NAVE.medio, NAVE.medio, G0 - 3, -11, 17); a.techo(-8, 8, G0 - 5, G0, 9.8); a.techo(-3.6, 3.6, VIRGEN.fondo, G0 - 5, 9.8);
  return a.cerrar(pinta, reparto);
}
