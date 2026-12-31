// El Palacio de Justicia de cerca: terraza con bolardos, portada con la frase de Santander, patio, puente y bloque alto.
import { CONVERSA, DE_PIE, type Quien } from '../arte/gente.ts';
import { ALA, ASTAS, FAROLAS, GRADAS, MATERAS, MAYOR, PALACIO, PATIO, PORTADA, REJA, TERRAZA } from '../mundo/palacio.ts';
import type { Plan } from '../mundo/plano.ts';
import { Armado, grande } from './hito.ts';
import { color, type Kit, type Reparto } from './kit.ts';
import type { Pintura } from './pintura.ts';

const LAJA = [color('#cbbd9c'), color('#bfb08c')], CLARA = [color('#d8caa8')];
const BANO = { jus_portada: -0.3, jus_ala: -0.24, jus_mayor: -0.2, jus_podio: -0.08, jus_puente: 0.05, jus_domo: 0.1, jus_frase: -0.2 };
export const ALCANCES_PALACIO = { jus_portada: grande(75, 6000), jus_ala: grande(95, 6000), jus_mayor: grande(90, 9000), jus_podio: grande(105, 2600), jus_domo: grande(60, 2600), jus_puente: grande(55, 900), jus_frase: { cerca: 95, lejos: 260, sombra: false }, jus_reja: { cerca: 40, lejos: 420, sombra: true }, jus_garaje: { cerca: 40, lejos: 600, sombra: false }, jus_jardinera: { cerca: 30, lejos: 260, sombra: true } };

export function palacio(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto) {
  const a = new Armado(plan, kit, PALACIO, BANO), M = Math.PI, T = TERRAZA, G = GRADAS;
  a.pon('jus_portada', 0, 0); a.pon('jus_frase', 0, 0); a.pon('jus_domo', 0, -10, 17.5); a.pon('jus_mayor', 0, MAYOR.f); a.pon('jus_puente', 0, -12); a.pon('jus_podio', 0, 0); a.pon('jus_garaje', -57.6, ALA.f);
  for (const s of [-1, 1]) { a.pon('jus_ala', s * ALA.x, ALA.f); a.pon('jus_reja', (s * (PORTADA.x + PATIO)) / 2, REJA); }
  for (const [x, f, s] of MATERAS) a.pon('jus_jardinera', x, f, 0, (s * M) / 2);
  a.pon('mon_bandera_col', ...ASTAS[0], 0, 0.2); a.pon('mon_bandera_bog', ...ASTAS[1], 0, 0.2);
  for (const [x, f] of FAROLAS) { a.pon('mon_farola', x, f, -0.03); a.luz(x, f, 3.3, 0.7); }

  // Pisos: la terraza con las gradas recortadas, las bocas de las alas y el patio.
  a.baldosas(T.x0, -G.x, ALA.f, T.borde - 0.05, 0, 1.1, 'canteria', LAJA); a.baldosas(G.x, T.x1, ALA.f, T.borde - 0.05, 0, 1.1, 'canteria', LAJA); a.baldosas(-G.x, G.x, ALA.f, G.f - 0.27, 0, 1.1, 'canteria', LAJA);
  for (const s of [-1, 1]) a.baldosas(s * ALA.x - ALA.boca, s * ALA.x + ALA.boca, ALA.f - ALA.hondo, ALA.f, 0, 1.1, 'canteria', LAJA, 0.8);
  a.baldosas(-PATIO, PATIO, MAYOR.f, ALA.f, 0, 1.25, 'canteria', [LAJA[0], LAJA[1], CLARA[0]]); a.baldosas(-MAYOR.portico, MAYOR.portico, MAYOR.vidriera, MAYOR.f, 0, 1.2, 'liso', CLARA, 0.8);

  a.luz(0, -10, 9.5, 0.75); for (const s of [-1, 1]) { a.luz(s * 12, -41.7, 3.9, 0.5); a.luz(s * ALA.x, -3, 5.6, 0.45); } a.luz(0, -41.7, 3.9, 0.5);

  for (const [x, f, X, F, q, p] of [[-3.8, -8, -2.7, -8.4, 'ejecutiva', CONVERSA], [-2.7, -8.4, -3.8, -8, 'oficinista', CONVERSA], [6.4, -37.4, 7.4, -37.8, 'oficinista', CONVERSA], [7.4, -37.8, 6.4, -37.4, 'universitaria', CONVERSA], [-12.4, 1.6, -12, 30, 'celador', DE_PIE], [3.6, -42.6, 3.4, -30, 'celador', DE_PIE], [22, 7.6, 22, 40, 'abuelo', DE_PIE], [-24, 7.6, -20, 40, 'estudiante', DE_PIE], [-23, 7.4, -24, 7.6, 'universitaria', CONVERSA], [33, 3, 34, 3.4, 'madre', CONVERSA], [34, 3.4, 33, 3, 'ejecutiva', CONVERSA]] as [number, number, number, number, Quien, number][]) a.quieto(x, f, X, F, q, p);
  a.techo(-14.8, 14.8, PORTADA.fondo + 0.3, -0.3, 12.4, true); a.techo(-MAYOR.portico, MAYOR.portico, MAYOR.vidriera, MAYOR.f, 4.6, true);
  return a.cerrar(pinta, reparto);
}
