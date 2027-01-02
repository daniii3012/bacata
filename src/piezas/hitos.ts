// Todos los hitos armados con piezas propias, en una sola entrega para el mundo.
import * as THREE from 'three';
import type { Plan } from '../mundo/plano.ts';
import { ALCANCES_CARMEN, carmen } from './carmen.ts';
import { ALCANCES_ESTACION, estacionBaja } from './estacion-baja.ts';
import type { Montado } from './hito.ts';
import type { Kit, Reparto } from './kit.ts';
import { ALCANCES_LOURDES, lourdes } from './lourdes.ts';
import { ALCANCES_MUSEO, museoDelOro } from './museo-oro.ts';
import { ALCANCES_PALACIO, palacio } from './palacio.ts';
import { ALCANCES_SANTANDER, parqueSantander } from './parque-santander.ts';
import { ALCANCES_PANOPTICO, museoNacional } from './panoptico.ts';
import type { Pintura } from './pintura.ts';
import { ALCANCES_BARBARA, santaBarbara } from './santa-barbara.ts';
import { ALCANCES_TORRES_PARQUE, torresDelParque } from './torres-parque.ts';
import { ALCANCES_USAQUEN, plazaDeUsaquen } from './usaquen.ts';
import { ALCANCES_VICTORINO, sanVictorino } from './victorino.ts';
import { ALCANCES_BARCO, virgilioBarco } from './virgilio-barco.ts';
import { ALCANCES_BANDERAS, monumentoBanderas } from './banderas.ts';
import { ALCANCES_JULIO, veinteJulio } from './veinte-julio.ts';
import { ALCANCES_CAMPIN, estadioCampin } from './campin.ts';
import { ALCANCES_SALITRE, salitreMagico } from './salitre.ts';
import { ALCANCES_GRAFFITI, distritoGraffiti } from './graffiti.ts';
import { aeropuerto, ALCANCES_DORADO, torreDeControl } from './dorado.ts';
import { ALCANCES_MIRADOR, miradorDeAviones } from './mirador.ts';
import { ALCANCES_PLANETARIO, planetario } from './planetario.ts';

export const ALCANCES_HITOS = { ...ALCANCES_PALACIO, ...ALCANCES_CARMEN, ...ALCANCES_LOURDES, ...ALCANCES_TORRES_PARQUE, ...ALCANCES_ESTACION, ...ALCANCES_MUSEO, ...ALCANCES_SANTANDER, ...ALCANCES_VICTORINO, ...ALCANCES_PANOPTICO, ...ALCANCES_USAQUEN, ...ALCANCES_BARBARA, ...ALCANCES_BARCO, ...ALCANCES_BANDERAS, ...ALCANCES_JULIO, ...ALCANCES_CAMPIN, ...ALCANCES_SALITRE, ...ALCANCES_GRAFFITI, ...ALCANCES_DORADO, ...ALCANCES_MIRADOR, ...ALCANCES_PLANETARIO };
export const PIEZAS_HITOS = ['justicia', 'carmen', 'lourdes', 'torres', 'funicular', 'museo', 'santander', 'victorino', 'panoptico', 'acervo', 'pulgas', 'barbara', 'barco', 'banderas', 'julio', 'campin', 'salitre', 'graffiti', 'dorado', 'mirador', 'planetario'];
export function hitos(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto): Montado {
  const todos = [palacio, carmen, lourdes, torresDelParque, estacionBaja, museoDelOro, parqueSantander, sanVictorino, museoNacional, plazaDeUsaquen, santaBarbara, virgilioBarco, monumentoBanderas, veinteJulio, estadioCampin, salitreMagico, distritoGraffiti, aeropuerto, torreDeControl, miradorDeAviones, planetario].map((h) => h(plan, kit, pinta, reparto)), grupo = new THREE.Group(); grupo.name = 'hitos'; grupo.add(...todos.map((h) => h.grupo));
  return { grupo, faroles: todos.flatMap((h) => h.faroles), gente: todos.flatMap((h) => h.gente), techos: todos.flatMap((h) => h.techos), rutas: todos.flatMap((h) => h.rutas), mover: (dt, x, y) => { for (const h of todos) h.mover?.(dt, x, y); }, get ofrenda() { return todos.find((h) => h.ofrenda !== undefined)?.ofrenda; }, feria: todos.find((h) => h.feria)?.feria, muro: todos.find((h) => h.muro)?.muro, carros: todos.flatMap((h) => h.carros ?? []), get turbina() { return Math.max(0, ...todos.map((h) => h.turbina ?? 0)); } };
}
