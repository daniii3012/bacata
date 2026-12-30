// Formato de los vehículos horneados por `herramientas/vehiculos`. Lo comparten el horno y el juego.
/** `vertices`: [byte, cuántos] de 16 bytes; `indices`: [byte, cuántos, bytes por índice]. */
export type Pieza = { nombre: string; vertices: [number, number]; indices: [number, number, 2 | 4] };
export type Nivel = Pieza[];
/** Cuadros con letras: tableros de ruta, número del bus, placa. Vértices sueltos: posición, normal y uv en ocho flotantes. */
export type Letrero = { que: string; vertices: [number, number]; indices: [number, number, 2 | 4] };
export type Rueda = { x: number; y: number; z: number; r: number; giro: boolean; lado: 1 | -1; modelo: string };
/** Un tramo rígido. El cero de z es la trompa del primer tramo y, en los demás, el pasador que lo une al anterior. */
export type Tramo = { largo: number; niveles: Record<'a' | 'b' | 'c', Nivel>; ruedas: Rueda[]; letreros: Letrero[]; fuelle?: { antes: number; despues: number } };
/** `publico` prende el salón de noche, como en los buses. */
export type Ficha = { publico?: boolean; id: string; nombre: string; credito: string; largo: number; ancho: number; alto: number; tramos: Tramo[]; ruedas: Record<string, Record<'a' | 'b', Nivel>> };
/** Acabados. Los siete primeros son los mismos de `arte/carroceria.ts`. */
export const ACABADO = { mate: 0, pintura: 1, vidrio: 2, farola: 3, stop: 4, metal: 5, led: 6, plastico: 7, direccional: 8, salon: 9, propia: 10, caucho: 11, fuelle: 12, lente: 13 } as const;
