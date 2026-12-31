// Escenas de la Plaza de Bolívar: grupos con algo entre manos, no gente suelta en fila.
import type { Hacer, Quien, Quieto } from '../arte/gente.ts';
import type { Point } from '../mundo/plano.ts';

/** Donde se riega el maíz: allá llegan las palomas. */
export const MAIZ: Point[] = [[-19, 13]];
type Papel = [quien: Quien, x: number, y: number, hace: Hacer];
/** Cada escena mira a su propio centro, salvo quien trae otro punto. En metros, desde la estatua. */
const ESCENAS: { mira: Point; van: Papel[] }[] = [
  // El maíz y las palomas.
  { mira: [-19, 13], van: [['colegiala', -20.6, 13.6, 'palomas'], ['abuelo', -17.6, 14.4, 'palomas'], ['madre', -21.4, 15.2, 'contempla']] },
  // La foto con la catedral detrás.
  { mira: [17, 21], van: [['universitaria', 13.2, 18.6, 'foto']] }, { mira: [13.2, 18.6], van: [['senora', 16.6, 22, 'saluda'], ['hincha', 17.4, 21.2, 'espera'], ['colegial', 18.1, 20.4, 'saluda']] },
  // Un tiple y su corrillo.
  { mira: [25.5, -11], van: [['roquero', 24, -13, 'musica']] }, { mira: [24, -13], van: [['rapera', 26.2, -10.2, 'publico'], ['estudiante', 24.9, -9.6, 'publico'], ['abuela', 27.1, -11.6, 'publico'], ['oficinista', 23.4, -9.7, 'publico']] },
  // El recorrido por la historia del país.
  { mira: [-9.6, -23.6], van: [['cuentero', -8, -26, 'guia']] }, { mira: [-8, -26], van: [['viajera', -11, -23.4, 'contempla'], ['artista', -9.6, -22.8, 'foto'], ['deportista', -8.3, -22.9, 'contempla'], ['ejecutiva', -11.8, -24.6, 'espera']] },
  // Dos que arreglan el país, el tinto y la escoba.
  { mira: [-13, -7.5], van: [['abuelo', -13.5, -7.9, 'charla'], ['campesino', -12.6, -7.1, 'charla']] }, { mira: [30, 9], van: [['obrero', 31, 6, 'barre']] }, { mira: [12, -26], van: [['vendedora', 13.4, -24, 'vende'], ['oficinista', 12.3, -25.6, 'espera']] },
];
export const escenas = (): Quieto[] => ESCENAS.flatMap(({ mira, van }) => van.map(([quien, x, y, hace]): Quieto => ({ x, y, turn: -Math.atan2(mira[0] - x, mira[1] - y), quien, hace })));
