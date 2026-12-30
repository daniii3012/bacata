// Kit: carga las piezas modeladas y las reparte por miles, con dos niveles de detalle según la distancia.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MATERIAL, type Material } from './pintura.ts';

export type Color = [number, number, number];
const guardados = new Map<string, Color>();
/** Color en espacio lineal. */
export function color(hex: string): Color { let c = guardados.get(hex); if (!c) { const k = new THREE.Color(hex); guardados.set(hex, (c = [k.r, k.g, k.b])); } return c; }
const BLANCO: Color = [1, 1, 1];

export class Kit {
  readonly formas = new Map<string, { a: THREE.BufferGeometry; b: THREE.BufferGeometry }>();
  async cargar(...archivos: string[]) {
    const lector = new GLTFLoader();
    for (const g of await Promise.all(archivos.map((n) => lector.loadAsync(`${import.meta.env.BASE_URL}arte/piezas/${n}.glb`)))) g.scene.traverse((o) => {
      const m = o as THREE.Mesh; if (!m.isMesh) return; const nombre = m.name.slice(0, -2), nivel = m.name.slice(-1) as 'a' | 'b', forma = m.geometry; for (const [de, a] of [['color', 'dato'], ['color_1', 'propio']] as const) { forma.setAttribute(a, forma.getAttribute(de)); forma.deleteAttribute(de); }
      const par = this.formas.get(nombre) ?? { a: forma, b: forma }; par[nivel] = forma; this.formas.set(nombre, par);
    });
    return this;
  }
}

/** `a` tiñe la madera pintada, `b` el pañete. `luz` es lámpara propia y `suerte` varía cada copia. */
export type Puesta = { pieza: string; m: THREE.Matrix4; x: number; z: number; a: Color; b: Color; luz: number; suerte: number };
export type Alcance = { cerca: number; lejos: number; sombra?: boolean };
const NORMAL: Alcance = { cerca: 26, lejos: 125, sombra: true };

export class Reparto {
  readonly grupo = new THREE.Group();
  private lotes = new Map<string, { puestas: Puesta[]; a: THREE.InstancedMesh; b: THREE.InstancedMesh; alcance: Alcance }>(); private pendientes = new Map<string, Puesta[]>(); private ultimo = new THREE.Vector2(1e9, 1e9);
  constructor(private kit: Kit, private material: THREE.Material, private alcances: Record<string, Alcance> = {}) {}
  poner(pieza: string, m: THREE.Matrix4, { a = BLANCO, b = BLANCO, luz = 0, suerte = 0.5 }: { a?: Color; b?: Color; luz?: number; suerte?: number } = {}) {
    if (!this.kit.formas.has(pieza)) throw new Error(`No hay pieza «${pieza}»`);
    (this.pendientes.get(pieza) ?? this.pendientes.set(pieza, []).get(pieza)!).push({ pieza, m, x: m.elements[12], z: m.elements[14], a, b, luz, suerte });
  }
  /** Reserva las mallas cuando ya se sabe cuántas copias hay de cada pieza. */
  cerrar() {
    for (const [pieza, puestas] of this.pendientes) {
      const alcance = this.alcances[pieza] ?? NORMAL, forma = this.kit.formas.get(pieza)!;
      const [a, b] = (['a', 'b'] as const).map((nivel) => { const g = new THREE.BufferGeometry(), f = forma[nivel]; g.setIndex(f.index); for (const [n, v] of Object.entries(f.attributes)) g.setAttribute(n, v); for (const n of ['tinteA', 'tinteB']) g.setAttribute(n, new THREE.InstancedBufferAttribute(new Float32Array(puestas.length * 4), 4).setUsage(THREE.DynamicDrawUsage)); const m = new THREE.InstancedMesh(g, this.material, puestas.length); m.name = `${pieza}_${nivel}`; m.count = 0; m.frustumCulled = false; m.castShadow = alcance.sombra !== false; m.receiveShadow = true; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.grupo.add(m); return m; });
      this.lotes.set(pieza, { puestas, a, b, alcance });
    }
    this.pendientes.clear();
  }
  /** Reparte cada copia en su nivel; `x`, `z` van en el espacio del grupo. */
  actualizar(x: number, z: number, exacto = false) {
    if (!exacto && this.ultimo.distanceTo(new THREE.Vector2(x, z)) < 3) return; this.ultimo.set(x, z);
    for (const { puestas, a, b, alcance } of this.lotes.values()) {
      let na = 0, nb = 0; const c2 = alcance.cerca ** 2, l2 = alcance.lejos ** 2;
      for (const p of puestas) { const d = (p.x - x) ** 2 + (p.z - z) ** 2; if (d > l2) continue; const m = d < c2 ? a : b, i = d < c2 ? na++ : nb++; p.m.toArray(m.instanceMatrix.array, i * 16); (m.geometry.attributes.tinteA.array as Float32Array).set([p.a[0], p.a[1], p.a[2], p.luz], i * 4); (m.geometry.attributes.tinteB.array as Float32Array).set([p.b[0], p.b[1], p.b[2], p.suerte], i * 4); }
      for (const [m, n] of [[a, na], [b, nb]] as const) { const habia = m.count; m.count = n; m.visible = n > 0; if (!n && !habia) continue; for (const at of [m.instanceMatrix, m.geometry.attributes.tinteA, m.geometry.attributes.tinteB] as THREE.InstancedBufferAttribute[]) { at.clearUpdateRanges(); at.addUpdateRange(0, n * at.itemSize); at.needsUpdate = true; } }
    }
  }
  get copias() { let n = 0; for (const l of this.lotes.values()) n += l.puestas.length; return n; }
}

/** Marco de una pared: `x` corre de a hacia b, `z` sube y `f` sale hacia la calle. En espacio de la cuadra. */
export class Marco {
  readonly largo: number; readonly ux: number; readonly uy: number;
  constructor(readonly a: [number, number], readonly b: [number, number], readonly piso = 0) { this.largo = Math.hypot(b[0] - a[0], b[1] - a[1]); this.ux = (b[0] - a[0]) / this.largo; this.uy = (b[1] - a[1]) / this.largo; }
  /** Punto en three: x oriente, y arriba, z sur. */
  p(x: number, z: number, f = 0): [number, number, number] { return [this.a[0] + this.ux * x + this.uy * f, this.piso + z, -(this.a[1] + this.uy * x - this.ux * f)]; }
  planta(x: number, f = 0): [number, number] { return [this.a[0] + this.ux * x + this.uy * f, this.a[1] + this.uy * x - this.ux * f]; }
  /** Matriz para una pieza: giro sobre la vertical, cabeceo hacia la calle y escala. */
  m(x: number, z: number, f = 0, { giro = 0, cabeceo = 0, ladeo = 0, escala = [1, 1, 1] as [number, number, number] } = {}) {
    const q = new THREE.Quaternion().setFromAxisAngle(ARRIBA, Math.atan2(this.uy, this.ux) + giro).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(cabeceo, 0, ladeo, 'YXZ'))); return new THREE.Matrix4().compose(new THREE.Vector3(...this.p(x, z, f)), q, new THREE.Vector3(...escala));
  }
}
const ARRIBA = new THREE.Vector3(0, 1, 0);

type P3 = [number, number, number];
/** Malla que se va armando a mano con los mismos atributos de las piezas. */
export class Masa {
  private pos: number[] = []; private nor: number[] = []; private uv: number[] = []; private dat: number[] = []; private pro: number[] = []; private ind: number[] = []; private n = 0;
  /** Polígono plano convexo o cuadrilátero en orden antihorario visto de frente. `ao` y `luz` van por vértice. */
  cara(p: P3[], mat: Material, c: Color, { uv, ao = 1, canto = 0, suerte = 0.5, luz = 0, normal }: { uv?: number[][]; ao?: number | number[]; canto?: number; suerte?: number; luz?: number | number[]; normal?: P3 } = {}) {
    const a = new THREE.Vector3(...p[1]).sub(new THREE.Vector3(...p[0])), b = new THREE.Vector3(...p[p.length - 1]).sub(new THREE.Vector3(...p[0])), n = normal ? new THREE.Vector3(...normal) : a.clone().cross(b).normalize(), t = Math.abs(n.y) > 0.8 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0).cross(n).normalize(), s = n.clone().cross(t), v = new THREE.Vector3(); if (Math.abs(n.y) > 0.8) s.set(0, 0, -1);
    p.forEach((q, i) => { v.set(...q); this.pos.push(...q); this.nor.push(n.x, n.y, n.z); this.uv.push(...(uv ? uv[i] : [v.dot(t), v.dot(s)])); this.dat.push(Array.isArray(ao) ? ao[i] : ao, canto, suerte, MATERIAL[mat] / 255); this.pro.push(...c.map((k) => Math.pow(k, 1 / 2.2)), 1 - (Array.isArray(luz) ? luz[i] : luz)); });
    for (let i = 2; i < p.length; i++) this.ind.push(this.n, this.n + i - 1, this.n + i); this.n += p.length; return this;
  }
  /** Caja en un marco: centro (x, z, f) y tamaño (ancho, alto, fondo). */
  caja(k: Marco, [x, z, f]: P3, [w, h, d]: P3, mat: Material, c: Color, op: { ao?: number; canto?: number; suerte?: number; luz?: number } = {}) {
    const [x0, x1, z0, z1, f0, f1] = [x - w / 2, x + w / 2, z - h / 2, z + h / 2, f - d / 2, f + d / 2], q = (a: number, b: number, e: number) => k.p(a, b, e), o = { ...op, suerte: op.suerte ?? (Math.abs(x * 7.13 + z * 3.7 + f) % 1) };
    return this.cara([q(x0, z0, f1), q(x1, z0, f1), q(x1, z1, f1), q(x0, z1, f1)], mat, c, o).cara([q(x1, z0, f0), q(x0, z0, f0), q(x0, z1, f0), q(x1, z1, f0)], mat, c, o).cara([q(x1, z0, f1), q(x1, z0, f0), q(x1, z1, f0), q(x1, z1, f1)], mat, c, o).cara([q(x0, z0, f0), q(x0, z0, f1), q(x0, z1, f1), q(x0, z1, f0)], mat, c, o).cara([q(x0, z1, f1), q(x1, z1, f1), q(x1, z1, f0), q(x0, z1, f0)], mat, c, o).cara([q(x0, z0, f0), q(x1, z0, f0), q(x1, z0, f1), q(x0, z0, f1)], mat, c, o);
  }
  malla(material: THREE.Material) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    for (const [n, v] of [['dato', this.dat], ['propio', this.pro]] as const) g.setAttribute(n, new THREE.BufferAttribute(Uint8Array.from(v, (k) => Math.round(Math.max(0, Math.min(1, k)) * 255)), 4, true));
    g.setIndex(this.n > 65535 ? new THREE.Uint32BufferAttribute(this.ind, 1) : new THREE.Uint16BufferAttribute(this.ind, 1)); const m = new THREE.Mesh(g, material); m.castShadow = m.receiveShadow = true; return m;
  }
  get triangulos() { return this.ind.length / 3; }
}
