// Catálogo en juego: qué vehículos existen, de qué color salen y qué tan seguido se ven.
import * as THREE from 'three';
import type { Traje } from './flota.ts';

export type Entrada = { id: string; modelo: string; nombre: string; frase: string; colores: string[]; mugre?: number };
export const CATALOGO: Entrada[] = [
  { id: 'articulado', modelo: 'articulado', nombre: 'Articulado', frase: 'Dieciocho metros rojos con carril propio.', colores: [] },
  { id: 'biarticulado', modelo: 'biarticulado', nombre: 'Biarticulado', frase: 'Dos fuelles y veintisiete metros para la hora pico.', colores: [] },
  { id: 'electrico', modelo: 'electrico', nombre: 'Articulado eléctrico', frase: 'El recién llegado: arranca sin ruido.', colores: [], mugre: 0.12 },
  { id: 'dual', modelo: 'dual', nombre: 'Dual', frase: 'Sale de la troncal y sigue por la Séptima.', colores: [] },
  { id: 'metro', modelo: 'metro', nombre: 'Metro de la Línea 1', frase: 'Seis vagones en pruebas sobre el viaducto.', colores: [], mugre: 0.06 },
  { id: 'zapatico', modelo: 'zapatico', nombre: 'Taxi zapatico', frase: 'Amarillo, bajito y capaz de meterse por donde no cabe.', colores: ['#eab312', '#e0a914', '#f0bd18', '#d9a116'], mugre: 0.34 },
  { id: 'compacto', modelo: 'compacto', nombre: 'Compacto', frase: 'El primer carro de media ciudad.', colores: ['#a9adb0', '#e8e8e6', '#7d1f22', '#2c5d92', '#26282b', '#d8c23a'], mugre: 0.3 },
  { id: 'sedan', modelo: 'sedan', nombre: 'Sedán', frase: 'Baúl grande, siempre lleno de mercado.', colores: ['#e6e6e4', '#8c9094', '#2a2c30', '#6d2126', '#3f5468', '#b7a98c'], mugre: 0.32 },
  { id: 'campero', modelo: 'campero', nombre: 'Campero', frase: 'Alto para el hueco y para el puente festivo.', colores: ['#6f6a5e', '#e3e4e2', '#24262a', '#8a4b2b', '#50606b', '#8f2a24'], mugre: 0.34 },
  { id: 'moto', modelo: 'moto', nombre: 'Moto', frase: 'La que más se ve, y la que siempre llega primero.', colores: ['#a11f22', '#1f4f94', '#1c1d20', '#c9cbcd'], mugre: 0.35 },
  { id: 'motociclista', modelo: 'motociclista', nombre: 'Motociclista', frase: 'Chaqueta impermeable por si acaso. Siempre es por si acaso.', colores: ['#1f4f94', '#a11f22', '#1c1d20'], mugre: 0.35 },
  { id: 'domicilio', modelo: 'domicilio', nombre: 'Domiciliario', frase: 'Trae el almuerzo de alguien y va tarde.', colores: ['#1c1d20', '#a11f22', '#c9cbcd'], mugre: 0.4 },
  { id: 'buseta', modelo: 'buseta', nombre: 'Buseta', frase: 'Tabla en el parabrisas y "siga que atrás hay puesto".', colores: ['#ece6d6', '#e2ae2c', '#9fbfa8'], mugre: 0.45 },
  { id: 'zonal', modelo: 'zonal', nombre: 'Zonal azul', frase: 'Une el barrio con todo lo demás.', colores: ['#2a67b2', '#2561a8', '#336fb0'], mugre: 0.3 },
  { id: 'amigo', modelo: 'amigo', nombre: 'Amigo fiel', frase: 'Palanca en el tablero y cuarenta años de paseos.', colores: ['#e9e2cf', '#9db9c6', '#b8402c', '#d9a52b', '#5e7350'], mugre: 0.4 },
  { id: 'ye', modelo: 'ye', nombre: 'Camioneta eléctrica', frase: 'Hace poco no había ninguna; ahora hay una en cada semáforo.', colores: ['#e6e7e8', '#1a1b1e', '#83888e', '#27426b', '#8c1c22'], mugre: 0.08 },
  { id: 'familiar', modelo: 'familiar', nombre: 'Camioneta familiar', frase: 'Siete puestos, gris oscuro, siempre bien parqueada.', colores: ['#41454a'], mugre: 0.08 },
];
/** Destinos propios de esta ciudad para los tableros; nunca más de dieciséis. */
export const RUTAS = ['B11 Portal Norte', 'H15 Portal Tunal', 'F19 Portal Américas', 'K16 Portal El Dorado', 'D22 Portal 80', 'C25 Portal Suba', 'G43 Portal Sur', 'L10 Portal 20 de Julio', 'J23 Las Aguas', '1 Universidades', '8 Banderas', 'M83 Museo del Oro', 'M51 Usaquén', 'H72 Usme', 'B74 Héroes', 'EN TRÁNSITO'];
/** Rutas de barrio del zonal y la buseta; nunca más de ocho. */
export const BARRIO = ['18 Germania', '624 Lomas', 'T25 Bosa La Libertad', 'E26 Usaquén', 'H60 Usme Pueblo', '742 Fontibón', 'C84 Suba Centro', '166 Egipto'];
/** Le escoge color, mugre y placa a un vehículo que sale a la calle. */
export function vestir(id: string, next: () => number, color?: string): Traje {
  const c = CATALOGO.find((e) => e.id === id), n = c?.colores.length ?? 0;
  // Los primeros colores de la lista son los más comunes.
  return { color: new THREE.Color(color ?? c?.colores[Math.floor(next() ** 1.5 * n)] ?? '#8a8d90'), mugre: (c?.mugre ?? 0.3) * (0.6 + next() * 0.9), suerte: next() };
}
