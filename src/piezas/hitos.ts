// Todos los hitos armados con piezas propias, en una sola entrega para el mundo.
import * as THREE from 'three';
import type { Plan } from '../mundo/plano.ts';
import { ALCANCES_CARMEN, carmen } from './carmen.ts';
import { ALCANCES_ESTACION, estacionBaja } from './estacion-baja.ts';
import type { Montado } from './hito.ts';
import type { Kit, Reparto } from './kit.ts';
import { ALCANCES_LOURDES, lourdes } from './lourdes.ts';
import { ALCANCES_PALACIO, palacio } from './palacio.ts';
import type { Pintura } from './pintura.ts';
import { ALCANCES_TORRES_PARQUE, torresDelParque } from './torres-parque.ts';

export const ALCANCES_HITOS = { ...ALCANCES_PALACIO, ...ALCANCES_CARMEN, ...ALCANCES_LOURDES, ...ALCANCES_TORRES_PARQUE, ...ALCANCES_ESTACION };
export const PIEZAS_HITOS = ['justicia', 'carmen', 'lourdes', 'torres', 'funicular'];
export function hitos(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto): Montado {
  const todos = [palacio, carmen, lourdes, torresDelParque, estacionBaja].map((h) => h(plan, kit, pinta, reparto)), grupo = new THREE.Group(); grupo.name = 'hitos'; grupo.add(...todos.map((h) => h.grupo));
  return { grupo, faroles: todos.flatMap((h) => h.faroles), gente: todos.flatMap((h) => h.gente), techos: todos.flatMap((h) => h.techos), rutas: todos.flatMap((h) => h.rutas) };
}
