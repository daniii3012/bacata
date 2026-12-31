// Las motos, hechas en Blender (`moto.py`): la misma máquina sola, con quien la maneja o con maleta de domicilios.
import type { Rueda } from '../../../src/vehiculos/formato.ts';
import type { Medidas } from '../auto.ts';
import { correrBlender } from '../blender.ts';

const R = 0.305, EJES: [number, number] = [0.305, 1.605];
const m = { largo: 1.985, ancho: 0.79, alto: 1.09, ejes: EJES, via: 0, llanta: { r: R, ancho: 0.089, rin: 0.237 } } as unknown as Medidas;
const ruedas: Rueda[] = EJES.map((z, k) => ({ x: 0, y: R, z, r: R, giro: !k, lado: 1, modelo: 'rin' }));
const moto = (id: string, nombre: string, a: number) => ({ id, nombre, hacer: () => correrBlender('herramientas/vehiculos/modelos/moto.py', m, [id]), ruedas, meta: { a, b: 4200, c: 420 }, metaRueda: { a: 9000, b: 700, c: 70 } });
export default [moto('moto', 'Moto', 72000), moto('motociclista', 'Motociclista', 104000), moto('domicilio', 'Domiciliario', 110000)];
