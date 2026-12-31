// El "zapatico": Hyundai Atos Prime (2004-2008) en versión taxi bogotano.
// Modelado por paneles en Blender 5.3 (`zapatico.py`) y horneado por `malla.ts`.
import type { Rueda } from '../../../src/vehiculos/formato.ts';
import type { Medidas } from '../auto.ts';
import { correrBlender } from '../blender.ts';

const L = 3.565, R = 0.274;
const medidas: Medidas = {
  largo: L, ancho: 1.525, alto: 1.570, ejes: [0.680, 3.060], via: 0.658,
  llanta: { r: R, ancho: 0.155, rin: 0.172 },
};

const ruedas: Rueda[] = [
  { x: 0.658, y: R, z: 0.680, r: R, giro: true, lado: 1, modelo: 'rin' },
  { x: -0.658, y: R, z: 0.680, r: R, giro: true, lado: -1, modelo: 'rin' },
  { x: 0.650, y: R, z: 3.060, r: R, giro: false, lado: 1, modelo: 'rin' },
  { x: -0.650, y: R, z: 3.060, r: R, giro: false, lado: -1, modelo: 'rin' },
];

export function zapatico() {
  return correrBlender('herramientas/vehiculos/modelos/zapatico.py', medidas);
}

export default {
  id: 'zapatico',
  nombre: 'Taxi zapatico',
  hacer: zapatico,
  ruedas,
  meta: { a: 96000, b: 5400, c: 620 },
  metaRueda: { a: 14000, b: 900, c: 80 },
};
