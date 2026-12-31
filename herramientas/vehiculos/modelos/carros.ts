// Los carros hechos sobre el taller común de Blender (`coche.py`): cada uno tiene su ficha en `<id>.py`.
import type { Rueda } from '../../../src/vehiculos/formato.ts';
import type { Medidas } from '../auto.ts';
import { correrBlender } from '../blender.ts';

type Datos = { meta?: { a: number; b: number; c: number }; id: string; nombre: string; largo: number; ancho: number; alto: number; ejes: [number, number]; llanta: [r: number, ancho: number, rin: number]; via: number; arco: number };

function carro({ id, nombre, largo, ancho, alto, ejes, llanta: [r, w, rin], via, arco, meta = { a: 96000, b: 5400, c: 620 } }: Datos) {
  const medidas: Medidas = {
    largo, ancho, alto, ejes, via, llanta: { r, ancho: w, rin }, cuerpo: [], cabina: [], planta: [], plantaCabina: [], costado: [], cierre: [],
    proa: 0, popa: 0, comba: 0, combaTecho: 0, panoramico: 0, luneta: 0, redondo: { cuerpo: 0, cabina: 0, union: 0 }, arco: { r: arco, labio: 0.015 },
  };
  const ruedas: Rueda[] = ejes.flatMap((z, i) => ([1, -1] as const).map((lado) => ({ x: lado * (via - i * 0.006), y: r, z, r, giro: i === 0, lado, modelo: 'rin' })));
  return { id, nombre, hacer: () => correrBlender(`herramientas/vehiculos/modelos/${id}.py`, medidas), ruedas, meta, metaRueda: { a: 14000, b: 900, c: 80 } };
}

export default [
  carro({ id: 'compacto', nombre: 'Compacto', largo: 3.495, ancho: 1.595, alto: 1.48, ejes: [0.655, 3.025], llanta: [0.282, 0.165, 0.183], via: 0.690, arco: 0.324 }),
  carro({ id: 'sedan', nombre: 'Sedán', largo: 4.25, ancho: 1.74, alto: 1.525, ejes: [0.795, 3.425], llanta: [0.308, 0.185, 0.193], via: 0.752, arco: 0.35 }),
  carro({ id: 'campero', nombre: 'Campero', largo: 4.315, ancho: 1.822, alto: 1.69, ejes: [0.822, 3.495], llanta: [0.345, 0.215, 0.212], via: 0.785, arco: 0.405 }),
  carro({ id: 'amigo', nombre: 'Amigo fiel', largo: 3.668, ancho: 1.485, alto: 1.55, ejes: [0.66, 3.085], llanta: [0.29, 0.142, 0.17], via: 0.640, arco: 0.335 }),
  carro({ id: 'familiar', nombre: 'Camioneta familiar', largo: 4.652, ancho: 1.836, alto: 1.633, ejes: [0.9, 3.66], llanta: [0.33, 0.225, 0.216], via: 0.792, arco: 0.392 }),
  carro({ id: 'buseta', nombre: 'Buseta', largo: 7.1, ancho: 2.16, alto: 2.85, ejes: [1.06, 4.875], llanta: [0.395, 0.21, 0.212], via: 0.925, arco: 0.475, meta: { a: 122000, b: 6800, c: 680 } }),
  carro({ id: 'zonal', nombre: 'Zonal azul', largo: 8.9, ancho: 2.36, alto: 3.02, ejes: [1.34, 5.94], llanta: [0.4, 0.235, 0.224], via: 1.005, arco: 0.49, meta: { a: 130000, b: 7200, c: 720 } }),
];
