// Paletas y materiales. La dirección de arte vive aquí: ladrillo cálido, sombra fría y neblina de sabana.
import * as THREE from 'three';

export type Theme = 'dia' | 'atardecer' | 'noche';
type Mood = { nombre: string; sky: string; haze: string; glow: string; sun: string; sunPower: number; ambient: string; ground: string; ambientPower: number; night: number; thick: number; wet: number; clouds: number; exposure: number; bloom: number; shade: string; light: string; split: number; saturation: number; /** Luz de segunda mano entre muros, y fuerza de los rayos en el aire. */ rebote: number; haces: number; sunAt: [number, number, number] };
export const THEMES: Record<Theme, Mood> = {
  dia: { nombre: 'Día', sky: '#4d8fc4', haze: '#b9d2da', glow: '#ffe6bd', sun: '#ffeccb', sunPower: 4.6, ambient: '#b7c8d6', ground: '#a8855f', ambientPower: 1.5, night: 0, thick: 0.00042, wet: 0.1, clouds: 0.55, exposure: 1, bloom: 0.55, shade: '#37506e', light: '#ffeed2', split: 0.2, saturation: 1.1, rebote: 0.2, haces: 0.34, sunAt: [-0.62, 0.6, 0.5] },
  atardecer: { nombre: 'Atardecer', sky: '#5b6ea6', haze: '#e0a184', glow: '#ff9f58', sun: '#ffa35e', sunPower: 5.2, ambient: '#8a97d6', ground: '#9a6450', ambientPower: 1.45, night: 0.4, thick: 0.0007, wet: 0.62, clouds: 0.45, exposure: 1.06, bloom: 0.95, shade: '#39356f', light: '#ffd9ae', split: 0.42, saturation: 1.18, rebote: 0.26, haces: 1.15, sunAt: [-0.92, 0.25, 0.3] },
  noche: { nombre: 'Noche', sky: '#0b1733', haze: '#26335c', glow: '#6377a8', sun: '#a9bfe8', sunPower: 0.75, ambient: '#7487b5', ground: '#4a4048', ambientPower: 0.62, night: 1, thick: 0.0007, wet: 0.85, clouds: 0.4, exposure: 1.2, bloom: 1.25, shade: '#27335c', light: '#ffe4c2', split: 0.22, saturation: 1.05, rebote: 0.02, haces: 0.12, sunAt: [0.45, 0.7, 0.35] },
};

export const GROUND = {
  asphalt: '#6e6c69', avenue: '#625f5d', troncal: '#8d5a50', curb: '#b9b3a5', block: '#b5ada0', path: '#cbb894', dirt: '#b59c76', line: '#e9e4d2', yellow: '#e8b93a',
  park: '#7d9552', median: '#66834a', plaza: '#bfb09a', wetland: '#7f9a62', runway: '#55585f', field: '#a3b06a', water: '#5b93a6', deep: '#3f7487',
  pasture: '#a7b566', forest: '#5d7f4d', pine: '#456a4b', paramo: '#a89a62', rock: '#8f8672',
};

/** Muros por tipología: varios tonos para que ninguna cuadra se repita. */
export const WALLS: Record<string, string[]> = {
  colonial: ['#f4ecdc', '#efe3cb', '#e7c274', '#c9d7cd', '#d98f6a', '#8fb3b0', '#f0dcc8'],
  pueblo: ['#f6f0e3', '#efe6d2', '#f3e7cf', '#dfeae4'],
  republicano: ['#cdbd9f', '#b9ad98', '#d8ccb4', '#a9705a', '#9c9a93', '#c79f7f', '#8f8d8a'],
  torres: ['#8e9aa3', '#b0a795', '#7b8790', '#b96f50', '#9fa7a8', '#c2b8a4'],
  comercio: ['#c96b4a', '#d9a25c', '#cfc4ad', '#8fa3a0', '#b9543f', '#e2d3b2', '#a8875f'],
  inglesa: ['#b8674a', '#c27a58', '#a85a42', '#e8dcc4', '#c98a68'],
  ladrillo: ['#b4583d', '#bf6747', '#a84f38', '#c77a55', '#b0614a', '#b95a35', '#c48a5c', '#8f4a38', '#cc9468', '#c2714c'],
  'ladrillo-ladera': ['#b85c3e', '#c06a49', '#aa523b', '#ca7f5b', '#c48a5c', '#94503c', '#b95a35'],
  casa: ['#e3d6bb', '#c9805c', '#d8b48a', '#b9654a', '#cdd3c4', '#e6c28f'],
  popular: ['#c0694b', '#b85f44', '#d9b384', '#cf8a63', '#a9bfae', '#e0cfae', '#bb7a6a'],
  ladera: ['#d66a4a', '#e3a24f', '#c25b45', '#6fa7a0', '#e6cf9c', '#b85a43', '#d98a7a', '#7d9cc0'],
  conjunto: ['#c06a4a', '#cf8b63', '#d9c3a0', '#b75f45'],
  'conjunto-alto': ['#c9a27e', '#c0745a', '#d7c8b0', '#b9694e', '#a8a49a'],
  bodega: ['#b9bcb6', '#9fb0b8', '#d5cdb8', '#a5a89c', '#c2a27c'],
  oficinas: ['#93a5ad', '#a9b4b5', '#b8a58c', '#7f929c'],
  campus: ['#f1eee4', '#e9e5d8', '#f4f1e8', '#e4e2d8'],
};
export const ROOFS = { teja: ['#a9553a', '#b5613f', '#9b4c35'], aguda: ['#7d4636', '#8a4f3c', '#6f4034'], plana: ['#a39d92', '#8f8b84', '#b3aca0'], terraza: ['#aaa396', '#b9afa0', '#97928a'], diente: ['#c4c8c5', '#aab4b7', '#d0c9ba'] };
