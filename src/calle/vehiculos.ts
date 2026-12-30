// Catálogo de medios de transporte. Cifras en metros y segundos; el modelo sale de `arte/carroceria.ts`.
import * as THREE from 'three';
import { articulated, bicycle, bus, car, carriage, gondola, locomotive, metroCar, motorbike } from '../arte/carroceria.ts';
import { figure, People } from '../arte/gente.ts';

export type Vehicle = {
  id: string; nombre: string; frase: string;
  /** `libre` se maneja por cualquier calle; `riel` sigue su línea. */
  manejo: 'pie' | 'libre' | 'riel';
  top: number; power: number; brake: number; wheelbase: number; steer: number; radius: number; climb: number; offroad: number;
  camera: [number, number]; trailer?: number;
  build: () => THREE.Group;
};

type Seat = { hip: number; lean: number; reach: number; pedal: number };
/** Quien juega: ruana a pie, morral en bici o moto. */
const walker = () => { const g = new THREE.Group(), p = new People(figure('morral'), 1, { skin: '#a9714d', top: '#2f4a63', pants: '#3a3a3e', dark: '#241a15', extra: '#c98f36' }); g.add(p.mesh); g.userData.walk = p; return g; };
const riding = (machine: THREE.Group, seat: Seat, look: Record<string, string>) => { const p = new People(figure('saco', seat), 1, look); machine.add(p.mesh); return machine; };
const train = () => { const g = locomotive(); for (let i = 1; i <= 3; i++) { const wagon = carriage('#7d2720', 11); wagon.name = 'vagon'; wagon.position.z = 12.2 * i - 1.4; g.add(wagon); } return g; };
const metroTrain = () => { const g = new THREE.Group(); g.add(metroCar(-1)); for (let i = 1; i < 6; i++) { const c = metroCar(i === 5 ? 1 : 0); c.name = 'vagon'; c.position.z = i * 22.3; g.add(c); } return g; };
const YELLOW = '#e8b21e';

export const VEHICLES: Vehicle[] = [
  { id: 'pie', nombre: 'A pie', frase: 'Entra a todas partes', manejo: 'pie', top: 5.2, power: 18, brake: 24, wheelbase: 1, steer: 3, radius: 0.45, climb: 0.95, offroad: 1, camera: [5.2, 2.5], build: walker },
  { id: 'bici', nombre: 'Bicicleta', frase: 'Vuela en bajada y se cuela por los parques', manejo: 'libre', top: 9.5, power: 3.6, brake: 9, wheelbase: 1.1, steer: 0.62, radius: 0.6, climb: 0.5, offroad: 0.72, camera: [6, 2.7], build: () => riding(bicycle(), { hip: 0.98, lean: 0.62, reach: 0.44, pedal: 0.3 }, { skin: '#a9714d', top: '#c98f36', pants: '#2b3648', dark: '#e8e2d2' }) },
  { id: 'moto', nombre: 'Moto', frase: 'La más ágil entre el trancón', manejo: 'libre', top: 25, power: 7.5, brake: 14, wheelbase: 1.35, steer: 0.5, radius: 0.7, climb: 0.55, offroad: 0.5, camera: [7, 2.9], build: () => riding(motorbike(), { hip: 0.94, lean: 0.24, reach: 0.38, pedal: 0.34 }, { skin: '#8d5a3b', top: '#3d3d45', pants: '#2b3648', dark: '#b9432f' }) },
  { id: 'carro', nombre: 'Carro', frase: 'Cómodo para cruzar la ciudad', manejo: 'libre', top: 27, power: 6, brake: 13, wheelbase: 2.6, steer: 0.56, radius: 1.15, climb: 0.42, offroad: 0.42, camera: [9, 3.6], build: () => car({ color: '#2a5d8c' }) },
  { id: 'taxi', nombre: 'Taxi', frase: 'Amarillo, terco y conoce los atajos', manejo: 'libre', top: 26, power: 6.4, brake: 13, wheelbase: 2.5, steer: 0.6, radius: 1.1, climb: 0.42, offroad: 0.42, camera: [8.6, 3.5], build: () => car({ color: YELLOW, taxi: true, length: 3.7, tall: 1.52, trunk: 0, width: 0.82 }) },
  { id: 'buseta', nombre: 'Buseta', frase: 'Pesada, colorida y con tablero de rutas', manejo: 'libre', top: 18, power: 3.2, brake: 8, wheelbase: 4.4, steer: 0.62, radius: 1.5, climb: 0.32, offroad: 0.3, camera: [13, 5.2], build: () => bus({ length: 7.4, color: '#e9e2d0', low: '#1f7a5c', band: '#c8402e', route: 'Germania · 20 de Julio', tall: 2.95 }) },
  { id: 'transmilenio', nombre: 'TransMilenio', frase: 'Dieciocho metros con carril propio', manejo: 'libre', top: 18.5, power: 2.6, brake: 7, wheelbase: 6, steer: 0.68, radius: 1.6, climb: 0.26, offroad: 0.2, camera: [19, 7], trailer: 7.4, build: () => articulated('B74 Portal Norte') },
  { id: 'cable', nombre: 'TransMiCable', frase: 'Por encima de los tejados de la loma', manejo: 'riel', top: 7, power: 2.5, brake: 5, wheelbase: 1, steer: 0, radius: 1, climb: 9, offroad: 1, camera: [11, 1.5], build: () => gondola() },
  { id: 'metro', nombre: 'Metro', frase: 'En pruebas: sin pasajeros y con la obra al frente', manejo: 'riel', top: 22, power: 1.5, brake: 3.4, wheelbase: 1, steer: 0, radius: 1.4, climb: 9, offroad: 1, camera: [30, 15], build: metroTrain },
  { id: 'funicular', nombre: 'Funicular', frase: 'Directo al santuario', manejo: 'riel', top: 7, power: 2.5, brake: 5, wheelbase: 1, steer: 0, radius: 1, climb: 9, offroad: 1, camera: [13, 5], build: () => carriage('#a5472f', 7) },
  { id: 'tren', nombre: 'Tren de la Sabana', frase: 'Humo, pito y carrilera', manejo: 'riel', top: 14, power: 1.6, brake: 4, wheelbase: 1, steer: 0, radius: 1.4, climb: 9, offroad: 1, camera: [24, 9], build: train },
];
export const trafficModels = {
  carro: [{ color: '#cfccc2' }, { color: '#6d767b', trunk: 0, length: 3.8 }, { color: '#27405c' }, { color: '#8a2a24', trunk: 0, length: 3.7 }, { color: '#2d3034', tall: 1.62, trunk: 0, width: 0.92 }].map((style) => () => car(style)),
  taxi: () => car({ color: YELLOW, taxi: true, length: 3.7, tall: 1.52, trunk: 0, width: 0.82 }), bus: () => bus({ length: 9, color: '#24619e', band: '#dfe3e4' }), articulated: () => articulated(),
};
