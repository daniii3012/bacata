// Lo que el horno necesita saber de un vehículo hecho en Blender: sus medidas y las mallas que salieron.
import type { Malla } from './malla.ts';

/** En metros. `ejes` se mide desde la trompa; `via`, del centro del carro al centro de la llanta. */
export type Medidas = { largo: number; ancho: number; alto: number; ejes: [number, number]; via: number; llanta: { r: number; ancho: number; rin: number } };
export type Obra = { m: Medidas; opaca: Malla; vidrio: Malla; salon: Malla; rueda: Malla; /** Juntas, empaques y boceles. Van encima de la lata, no le hacen sombra ni se simplifican. */ sobre: Malla; /** Piezas finas que solo se ven de cerca. */ adorno: Malla; letreros: { que: string; v: number[]; i: number[] }[] };
