// Armado de un hito: lo que todos repiten al montar sus piezas, su piso, sus luces y su gente.
import * as THREE from 'three';
import type { Farol } from '../arte/detalle.ts';
import type { Bulto } from '../calle/bultos.ts';
import type { Quien, Quieto, Hacer } from '../arte/gente.ts';
import { pisoDe, situar, type Hito, type Sitio } from '../mundo/hito.ts';
import { dado } from '../mundo/lote.ts';
import type { Plan, Ring } from '../mundo/plano.ts';
import { Marco, Masa, Tanda, type Color, type Kit, type Reparto } from './kit.ts';
import type { Material, Pintura } from './pintura.ts';
import { losa } from './trazos.ts';

export type Techo = { ring: Ring; z: number; abierto?: boolean };
export type Montado = { grupo: THREE.Group; faroles: Farol[]; gente: Quieto[]; techos: Techo[]; rutas: Ring[]; /** Lo que cambia con el tiempo, según dónde está quien camina. */ mover?(dt: number, x: number, y: number): void; /** Qué tan encendida va la Ofrenda para quien está adentro. */ readonly ofrenda?: number; /** Atracciones a las que uno se puede subir. */ readonly feria?: Feria; /** Pared donde se puede dejar algo pintado. */ readonly muro?: Pared; /** Carros que siempre están parqueados ahí. */ readonly carros?: { modelo: string; x: number; y: number; rumbo: number }[]; /** Qué tan duro suena el avión más cercano, de 0 a 1. */ readonly turbina?: number };
export interface Pared { ofrece(x: number, y: number, z: number): Oferta | undefined; hacer(x: number, y: number): { titulo: string; dice: string; rumbo: number }; readonly pinta: number }
/** A qué se puede subir quien está parado ahí. `lista` es falso mientras hay que esperar. */
export type Oferta = { id: string; texto: string; lista: boolean };
export interface Feria { readonly montado?: string; ofrece(x: number, y: number, z: number): Oferta | undefined; subir(id: string, x: number, y: number): { titulo: string; dice: string }; /** Dónde queda parado quien se baja. */ bajar(): { x: number; y: number; rumbo: number }; /** Pone la cámara en la silla. Devuelve verdadero cuando la vuelta terminó. */ ver(camara: THREE.PerspectiveCamera, mando: { throttle: number; steer: number; look: number; tilt: number }, dt: number): boolean; bultos(x: number, y: number): Bulto[] }
export const grande = (cerca: number, lejos: number) => ({ cerca, lejos, sombra: true }), adentro = (cerca: number, lejos = 74) => ({ cerca, lejos, sombra: false });

export class Armado implements Montado {
  readonly grupo = new THREE.Group(); readonly faroles: Farol[] = []; readonly gente: Quieto[] = []; readonly techos: Techo[] = []; readonly rutas: Ring[];
  readonly s: Sitio; readonly k: Marco; readonly obra = new Masa(); readonly pisos = new Masa(); /** Pintura sobre la calzada: se dibuja por encima del asfalto también de lejos. */ readonly marcas = new Masa(); /** Piso que de noche queda bajo los reflectores. */ readonly campo = new Masa(); readonly azar: () => number; private tanda: Tanda;
  /** `bano`: cuánta luz de noche le llega a cada pieza; negativo es reflector sobre la piedra. */
  constructor(plan: Plan, kit: Kit, readonly h: Hito, private bano: Record<string, number> = {}) {
    this.s = situar(plan, h)!; this.k = new Marco(this.s.punto(0, 0), this.s.punto(1, 0), this.s.z); this.tanda = new Tanda(kit); this.azar = dado(h.id); this.grupo.name = h.id; this.rutas = h.rondas.map((r) => r.map((p) => this.s.punto(...p)));
  }
  pon(pieza: string, x: number, f: number, z = 0, giro = 0, op: Parameters<Tanda['poner']>[2] & { escala?: [number, number, number] } = {}) {
    const { escala, ...o } = op; this.tanda.poner(pieza, this.k.m(x, z, f, { giro, ...(escala ? { escala } : {}) }), { luz: this.bano[pieza] ?? 0.06, suerte: 0.25 + this.azar() * 0.6, ...o });
  }
  luz(x: number, f: number, z: number, fuerza: number, dentro = false) { const p = this.s.punto(x, f); this.faroles.push([p[0], this.s.z + z, -p[1], fuerza, dentro]); }
  /** Piso de losas con el tono de cada una apenas distinto. */
  baldosas(x0: number, x1: number, f0: number, f1: number, z: number, lado: number, mat: Material, tonos: Color[], ao = 0.95) {
    const n = Math.max(1, Math.round((x1 - x0) / lado)), m = Math.max(1, Math.round((f1 - f0) / lado));
    for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = (v: number) => x0 + ((x1 - x0) * v) / n, b = (v: number) => f0 + ((f1 - f0) * v) / m, t = 0.94 + ((i * 11 + j * 7) % 13) * 0.01, c = tonos[(i + j) % tonos.length]; losa(this.pisos, this.k, a(i), a(i + 1), b(j), b(j + 1), z, mat, [c[0] * t, c[1] * t, c[2] * t], { ao, canto: 0.05, suerte: ((i * 5 + j * 3) % 17) / 17 }); }
  }
  /** Alguien quieto en (x, f) que mira hacia (X, F). */
  quieto(x: number, f: number, X: number, F: number, quien: Quien, pose: number, z = pisoDe(this.h, x, f) ?? 0, dentro = false, hace?: Hacer) { const p = this.s.punto(x, f), h = this.s.punto(X, F); this.gente.push({ x: p[0], y: p[1], turn: -Math.atan2(h[0] - p[0], h[1] - p[1]), quien, pose, z: this.s.z + z, ...(dentro ? { adentro: true } : {}), ...(hace ? { hace } : {}) }); }
  techo(x0: number, x1: number, f0: number, f1: number, z: number, abierto = false) { const s = this.s; this.techos.push({ ring: [s.punto(x0, f0), s.punto(x1, f0), s.punto(x1, f1), s.punto(x0, f1)], z: s.z + z, ...(abierto ? { abierto } : {}) }); }
  cerrar(pinta: Pintura, reparto: Reparto): Montado {
    reparto.sumar(this.h.id, this.tanda);
    for (const [m, nombre, noche, mat] of [[this.obra, this.h.id, -0.1, pinta.material], [this.pisos, `${this.h.id} pisos`, 0, pinta.material], [this.marcas, `${this.h.id} marcas`, this.campo.tamano ? -0.5 : 0, pinta.suelo], [this.campo, `${this.h.id} campo`, -0.8, pinta.material]] as const) {
      if (!m.tamano) continue; const g = m.malla(mat).geometry, malla = new THREE.InstancedMesh(g, mat, 1); malla.setMatrixAt(0, new THREE.Matrix4()); malla.name = nombre; malla.castShadow = m === this.obra; malla.receiveShadow = true;
      for (const [a, w] of [['tinteA', noche], ['tinteB', 0.4]] as const) g.setAttribute(a, new THREE.InstancedBufferAttribute(new Float32Array([1, 1, 1, w]), 4)); malla.computeBoundingSphere(); this.grupo.add(malla);
    }
    return this;
  }
}
