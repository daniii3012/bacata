// Catálogo de medios de transporte. Cifras en metros y segundos; el modelo sale de `arte/carroceria.ts`.
import * as THREE from 'three';
import { bicycle, carriage, gondola, locomotive } from '../arte/carroceria.ts';
import { People, type Pinta } from '../arte/gente.ts';

export type Vehicle = {
  id: string; nombre: string; frase: string;
  /** `libre` se maneja por cualquier calle; `riel` sigue su línea. */
  manejo: 'pie' | 'libre' | 'riel';
  top: number; power: number; brake: number; wheelbase: number; steer: number; radius: number; climb: number; offroad: number;
  camera: [number, number];
  /** Modelo de la flota y su color; los demás se arman con `build`. */
  modelo?: string; color?: string; build?: () => THREE.Group;
  /** No sale en la barra: hay que encontrarlo parqueado. */
  oculto?: boolean;
};

type Seat = { hip: number; lean: number; manos: [number, number]; pedal: number };
/** Quien juega: chaqueta de lluvia y morral amarillo, a pie o sobre ruedas. */
const walker = () => { const g = new THREE.Group(), p = new People('viajera'); g.add(p.mesh); g.userData.walk = p; return g; };
const riding = (machine: THREE.Group, seat: Seat, pinta: Pinta = {}) => { const p = new People('viajera', 1, { asiento: seat, pinta }); machine.add(p.mesh); return machine; };
const train = () => { const g = locomotive(); for (let i = 1; i <= 3; i++) { const wagon = carriage('#7d2720', 11); wagon.name = 'vagon'; wagon.position.z = 12.2 * i - 1.4; g.add(wagon); } return g; };

export const VEHICLES: Vehicle[] = [
  { id: 'pie', nombre: 'A pie', frase: 'Entra a todas partes', manejo: 'pie', top: 5.2, power: 18, brake: 24, wheelbase: 1, steer: 3, radius: 0.45, climb: 0.95, offroad: 1, camera: [5.2, 2.5], build: walker },
  { id: 'bici', nombre: 'Bicicleta', frase: 'Vuela en bajada y se cuela por los parques', manejo: 'libre', top: 9.5, power: 3.6, brake: 9, wheelbase: 1.1, steer: 0.62, radius: 0.6, climb: 0.5, offroad: 0.72, camera: [6, 2.7], build: () => riding(bicycle(), { hip: 0.98, lean: 0.62, manos: [0.95, 0.42], pedal: 0.3 }) },
  { id: 'moto', nombre: 'Moto', frase: 'La más ágil entre el trancón', manejo: 'libre', top: 25, power: 7.5, brake: 14, wheelbase: 1.3, steer: 0.5, radius: 0.7, climb: 0.55, offroad: 0.5, camera: [6.2, 2.6], modelo: 'motociclista', color: '#a11f22' },
  { id: 'carro', nombre: 'Carro', frase: 'Cómodo para cruzar la ciudad', manejo: 'libre', top: 27, power: 6, brake: 13, wheelbase: 2.4, steer: 0.58, radius: 1.1, climb: 0.42, offroad: 0.42, camera: [8, 3.1], modelo: 'compacto', color: '#2c5d92' },
  { id: 'amigo', nombre: 'Amigo fiel', frase: 'Palanca en el tablero y suspensión de sofá', manejo: 'libre', top: 19, power: 3.8, brake: 9, wheelbase: 2.43, steer: 0.6, radius: 1.05, climb: 0.46, offroad: 0.6, camera: [8, 3.1], modelo: 'amigo', color: '#9db9c6', oculto: true },
  { id: 'taxi', nombre: 'Taxi', frase: 'Amarillo, terco y conoce los atajos', manejo: 'libre', top: 26, power: 6.4, brake: 13, wheelbase: 2.38, steer: 0.62, radius: 1.05, climb: 0.42, offroad: 0.42, camera: [8, 3.1], modelo: 'zapatico' },
  { id: 'zonal', nombre: 'Bus zonal', frase: 'Azul, de barrio en barrio', manejo: 'libre', top: 18, power: 3, brake: 8, wheelbase: 4.6, steer: 0.68, radius: 1.45, climb: 0.32, offroad: 0.3, camera: [13.5, 5], modelo: 'zonal' },
  { id: 'transmilenio', nombre: 'TransMilenio', frase: 'Dieciocho metros con carril propio', manejo: 'libre', top: 18.5, power: 2.6, brake: 7, wheelbase: 5.5, steer: 0.72, radius: 1.6, climb: 0.26, offroad: 0.2, camera: [18, 6.4], modelo: 'articulado' },
  { id: 'cable', nombre: 'TransMiCable', frase: 'Por encima de los tejados de la loma', manejo: 'riel', top: 7, power: 2.5, brake: 5, wheelbase: 1, steer: 0, radius: 1, climb: 9, offroad: 1, camera: [11, 1.5], build: () => gondola() },
  { id: 'metro', nombre: 'Metro', frase: 'En pruebas: sin pasajeros y con la obra al frente', manejo: 'riel', top: 22, power: 1.5, brake: 3.4, wheelbase: 1, steer: 0, radius: 1.4, climb: 9, offroad: 1, camera: [30, 15], modelo: 'metro' },
  { id: 'funicular', nombre: 'Funicular', frase: 'Directo al santuario', manejo: 'riel', top: 7, power: 2.5, brake: 5, wheelbase: 1, steer: 0, radius: 1, climb: 9, offroad: 1, camera: [13, 5], build: () => carriage('#a5472f', 7) },
  { id: 'tren', nombre: 'Tren de la Sabana', frase: 'Humo, pito y carrilera', manejo: 'riel', top: 14, power: 1.6, brake: 4, wheelbase: 1, steer: 0, radius: 1.4, climb: 9, offroad: 1, camera: [24, 9], build: train },
  // Los que se encuentran parqueados o en la vía.
  { id: 'buseta', nombre: 'Buseta', frase: 'Ya no presta servicio: si aparece una, es un milagro', manejo: 'libre', top: 18, power: 3.2, brake: 8, wheelbase: 3.815, steer: 0.64, radius: 1.4, climb: 0.32, offroad: 0.3, camera: [12, 4.8], modelo: 'buseta', oculto: true },
  { id: 'sedan', nombre: 'Sedán', frase: 'Baúl grande, siempre lleno de mercado', manejo: 'libre', top: 28, power: 6, brake: 13, wheelbase: 2.63, steer: 0.56, radius: 1.15, climb: 0.42, offroad: 0.4, camera: [8.6, 3.2], modelo: 'sedan', oculto: true },
  { id: 'campero', nombre: 'Campero', frase: 'Alto para el hueco y para el puente festivo', manejo: 'libre', top: 26, power: 5.6, brake: 12, wheelbase: 2.67, steer: 0.56, radius: 1.2, climb: 0.62, offroad: 0.8, camera: [8.8, 3.4], modelo: 'campero', oculto: true },
  { id: 'ye', nombre: 'Camioneta eléctrica', frase: 'Arranca antes de que uno termine de pensarlo', manejo: 'libre', top: 32, power: 10, brake: 14, wheelbase: 2.89, steer: 0.55, radius: 1.2, climb: 0.5, offroad: 0.4, camera: [9, 3.3], modelo: 'ye', oculto: true },
  { id: 'familiar', nombre: 'Camioneta familiar', frase: 'Siete puestos y siempre bien parqueada', manejo: 'libre', top: 28, power: 6, brake: 13, wheelbase: 2.76, steer: 0.56, radius: 1.2, climb: 0.48, offroad: 0.5, camera: [9, 3.4], modelo: 'familiar', oculto: true },
];
