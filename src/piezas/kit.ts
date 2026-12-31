// Kit: carga las piezas modeladas y las reparte por miles, con dos niveles de detalle según la distancia.
import * as THREE from 'three';
import { abrir } from './compacto.ts';
import { MATERIAL, type Material } from './pintura.ts';

export type Color = [number, number, number];
const guardados = new Map<string, Color>();
/** Color en espacio lineal. */
export function color(hex: string): Color { let c = guardados.get(hex); if (!c) { const k = new THREE.Color(hex); guardados.set(hex, (c = [k.r, k.g, k.b])); } return c; }
const BLANCO: Color = [1, 1, 1];

export class Kit {
  readonly formas = new Map<string, { a: THREE.BufferGeometry; b: THREE.BufferGeometry }>();
  async cargar(...archivos: string[]) {
    await Promise.all(archivos.map(async (archivo) => { const r = await fetch(`${import.meta.env.BASE_URL}arte/piezas/${archivo}.pza`); if (!r.ok || !r.body) throw new Error(`Faltan las piezas «${archivo}»`); for (const m of await abrir(r.body)) {
      const nombre = m.nombre.slice(0, -2), nivel = m.nombre.slice(-1) as 'a' | 'b', forma = new THREE.BufferGeometry(); forma.setIndex(new THREE.BufferAttribute(m.ind, 1)); forma.setAttribute('position', new THREE.BufferAttribute(m.pos, 3)); forma.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(m.nor, 4), 3, 0, true)); forma.setAttribute('uv', new THREE.BufferAttribute(m.uv, 2)); forma.setAttribute('dato', new THREE.BufferAttribute(m.dato, 4, true)); forma.setAttribute('propio', new THREE.BufferAttribute(m.propio, 4, true)); if (archivo === 'ladrillo') cocer(forma, nivel); else if (nombre === 'com_toldo') entoldar(forma); else if (archivo === 'monserrate') encalar(forma); else if (MODERNAS.has(archivo)) { modernizar(forma, archivo !== 'estaciones' || /^est_(cable|metro)/.test(nombre)); if (/^per_(esquina_)?(franja|reticula)$/.test(nombre)) revocar(forma); }
      const par = this.formas.get(nombre) ?? { a: forma, b: forma }; par[nivel] = forma; this.formas.set(nombre, par);
    } }));
    return this;
  }
}

/** Estaciones y torres: su vidrio no es de casa y su pintura no se está cayendo. */
const MODERNAS = new Set(['estaciones', 'perfil', 'atrio', 'avianca', 'bacata', 'chile', 'colpatria']);
function modernizar(g: THREE.BufferGeometry, claro: boolean) { const d = g.getAttribute('dato'); for (let i = 0; i < d.count; i++) { const m = Math.round(d.getW(i) * 255); if (m === 12) d.setW(i, 29 / 255); else if (m === 23) d.setW(i, 30 / 255); else if (m === 22 || (claro && m === 9)) d.setW(i, 31 / 255); } }

/** El concreto y la piedra de los módulos genéricos pasan a revoque, que toma el color de cada edificio. */
function revocar(g: THREE.BufferGeometry) { const d = g.getAttribute('dato'), p = g.getAttribute('propio'); for (let i = 0; i < d.count; i++) { const m = Math.round(d.getW(i) * 255); if (m !== 20 && m !== 24) continue; d.setW(i, 25 / 255); const k = Math.min(1, (p.getX(i) + p.getY(i) + p.getZ(i)) / 2.55); p.setXYZ(i, k, k, k); } }

/** El santuario se encala cada año: revoque limpio, sin manchas de casa vieja. */
function encalar(g: THREE.BufferGeometry) { const d = g.getAttribute('dato'); for (let i = 0; i < d.count; i++) if (Math.round(d.getW(i) * 255) === 0) d.setW(i, 25 / 255); }

/** En los edificios de ladrillo las piezas toman el tono del muro: su ladrillo pasa a «cocido», que se tiñe por copia. De lejos las matas son pocas hojas grandes y van más oscuras. */
function cocer(g: THREE.BufferGeometry, nivel: 'a' | 'b') { const d = g.getAttribute('dato'), p = g.getAttribute('propio'); for (let i = 0; i < d.count; i++) { const m = Math.round(d.getW(i) * 255); if (m === 18) { const k = (p.getX(i) + p.getY(i) + p.getZ(i)) / 3; d.setW(i, 26 / 255); p.setXYZ(i, k, k, k); } else if (m === 0) d.setW(i, 25 / 255); else if (m === 13 && nivel === 'b') p.setXYZ(i, p.getX(i) * 0.72, p.getY(i) * 0.76, p.getZ(i) * 0.7); } }

/** Los toldos cambian de color: la franja roja pasa a «lona», que se tiñe por copia, y la amarilla queda crema. */
function entoldar(g: THREE.BufferGeometry) { const d = g.getAttribute('dato'), p = g.getAttribute('propio'); for (let i = 0; i < d.count; i++) if (Math.round(d.getW(i) * 255) === 10) { const roja = p.getY(i) < p.getX(i) * 0.55; if (roja) d.setW(i, 27 / 255); p.setXYZ(i, roja ? 0.98 : 0.95, roja ? 0.98 : 0.9, roja ? 0.98 : 0.78); } }

/** `a` tiñe la madera pintada, `b` el pañete. `luz` es lámpara propia y `suerte` varía cada copia. */
export type Puesta = { m: THREE.Matrix4; a: Color; b: Color; luz: number; suerte: number };
export type Alcance = { cerca: number; lejos: number; sombra?: boolean };
const NORMAL: Alcance = { cerca: 26, lejos: 125, sombra: true };

/** Copias de una sola obra, todavía sin mallas. */
export class Tanda {
  readonly puestas = new Map<string, Puesta[]>();
  constructor(private kit: Kit) {}
  poner(pieza: string, m: THREE.Matrix4, { a = BLANCO, b = BLANCO, luz = 0, suerte = 0.5 }: { a?: Color; b?: Color; luz?: number; suerte?: number } = {}) {
    if (!this.kit.formas.has(pieza)) throw new Error(`No hay pieza «${pieza}»`);
    (this.puestas.get(pieza) ?? this.puestas.set(pieza, []).get(pieza)!).push({ m, a, b, luz, suerte });
  }
  get copias() { let n = 0; for (const l of this.puestas.values()) n += l.length; return n; }
}

const CELDA = 9, CIFRAS = 24;
/** Copias vecinas de una pieza: matriz, tinte A y luz, tinte B y suerte, seguidas. */
type Celda = { x: number; y: number; z: number; r: number; n: number; datos: Float32Array };
type Clase = { alcance: Alcance; radio: number; celdas: Celda[]; a: Nivel; b: Nivel };
type Nivel = { malla: THREE.InstancedMesh; datos: THREE.InstancedInterleavedBuffer; cabe: number };

/** Reparte las piezas de todas las obras cercanas: suelta las lejanas y no dibuja lo que queda detrás. */
export type Lista = Map<string, Celda[]>;
export class Reparto {
  readonly grupo = new THREE.Group(); /** Copias dibujadas en el último reparto. */ vistas = 0;
  private clases = new Map<string, Clase>(); private obras = new Map<string, Map<string, Celda[]>>(); private apagadas = new Set<string>(); private cambio = true;
  private donde = new THREE.Vector3(1e9, 0, 0); private ojo = new THREE.Vector3(1e9, 0, 0); private rumbo = new THREE.Vector3(); private cono = new THREE.Frustum(); private p = new THREE.Matrix4(); private v = new THREE.Vector3(); private bola = new THREE.Sphere();
  constructor(private kit: Kit, private material: THREE.Material, private alcances: Record<string, Alcance> = {}) { this.grupo.name = 'piezas'; }
  sumar(id: string, tanda: Tanda, base?: THREE.Matrix4) { this.poner(id, this.preparar(tanda, base)); }
  poner(id: string, obra: Lista) { this.obras.set(id, obra); this.cambio = true; }
  /** Reparte la tanda en celdas sin mostrarla todavía. `base` lleva las copias de su espacio al del mundo. */
  preparar(tanda: Tanda, base?: THREE.Matrix4): Lista {
    const obra = new Map<string, Celda[]>(), m = new THREE.Matrix4();
    for (const [pieza, puestas] of tanda.puestas) {
      const grupos = new Map<string, number[]>(), datos = new Float32Array(puestas.length * CIFRAS); this.clase(pieza);
      puestas.forEach((q, i) => { (base ? m.multiplyMatrices(base, q.m) : q.m).toArray(datos, i * CIFRAS); datos.set([...q.a, q.luz, ...q.b, q.suerte], i * CIFRAS + 16); const k = `${Math.floor(datos[i * CIFRAS + 12] / CELDA)},${Math.floor(datos[i * CIFRAS + 14] / CELDA)}`; (grupos.get(k) ?? grupos.set(k, []).get(k)!).push(i); });
      obra.set(pieza, [...grupos.values()].map((g): Celda => {
        const d = new Float32Array(g.length * CIFRAS), min = [1e9, 1e9, 1e9], max = [-1e9, -1e9, -1e9]; g.forEach((i, n) => { d.set(datos.subarray(i * CIFRAS, (i + 1) * CIFRAS), n * CIFRAS); for (let e = 0; e < 3; e++) { const c = datos[i * CIFRAS + 12 + e]; min[e] = Math.min(min[e], c); max[e] = Math.max(max[e], c); } });
        return { x: (min[0] + max[0]) / 2, y: (min[1] + max[1]) / 2, z: (min[2] + max[2]) / 2, r: Math.hypot(max[0] - min[0], max[1] - min[1], max[2] - min[2]) / 2, n: g.length, datos: d };
      }));
    }
    return obra;
  }
  quitar(id: string) { if (this.obras.delete(id)) this.cambio = true; this.apagadas.delete(id); }
  encender(id: string, si: boolean) { if (this.apagadas.has(id) !== si) return; if (si) this.apagadas.delete(id); else this.apagadas.add(id); this.cambio = true; }
  private clase(pieza: string) { let c = this.clases.get(pieza); if (!c) { const f = this.kit.formas.get(pieza)!; f.a.computeBoundingSphere(); const s = f.a.boundingSphere!, alcance = this.alcances[pieza] ?? NORMAL; this.clases.set(pieza, (c = { alcance, radio: s.center.length() + s.radius, celdas: [], a: this.nivel(pieza, 'a', 32, alcance), b: this.nivel(pieza, 'b', 64, alcance) })); } return c; }
  private nivel(pieza: string, cual: 'a' | 'b', cabe: number, alcance: Alcance): Nivel {
    const g = new THREE.BufferGeometry(), f = this.kit.formas.get(pieza)![cual], datos = new THREE.InstancedInterleavedBuffer(new Float32Array(cabe * CIFRAS), CIFRAS); datos.setUsage(THREE.DynamicDrawUsage); g.setIndex(f.index); for (const [n, v] of Object.entries(f.attributes)) g.setAttribute(n, v);
    g.setAttribute('tinteA', new THREE.InterleavedBufferAttribute(datos, 4, 16)); g.setAttribute('tinteB', new THREE.InterleavedBufferAttribute(datos, 4, 20));
    const malla = new THREE.InstancedMesh(g, this.material, 0); malla.instanceMatrix = new THREE.InterleavedBufferAttribute(datos, 16, 0) as unknown as THREE.InstancedBufferAttribute; malla.name = `${pieza}_${cual}`; malla.count = 0; malla.visible = false; malla.frustumCulled = false; malla.castShadow = alcance.sombra !== false; malla.receiveShadow = true; this.grupo.add(malla); return { malla, datos, cabe };
  }
  private agrandar(pieza: string, cual: 'a' | 'b', c: Clase, n: number) { const viejo = c[cual]; this.grupo.remove(viejo.malla); viejo.malla.geometry.dispose(); (viejo.malla as THREE.EventDispatcher<{ dispose: object }>).dispatchEvent({ type: 'dispose' }); c[cual] = this.nivel(pieza, cual, Math.ceil(n * 1.35), c.alcance); }
  /** `x`, `z` es quien juega, que fija el nivel de detalle; la cámara decide qué queda a la vista. */
  actualizar(x: number, z: number, camara: THREE.PerspectiveCamera) {
    camara.updateMatrixWorld(); camara.getWorldDirection(this.v); const e = camara.matrixWorld.elements;
    if (!this.cambio && Math.hypot(x - this.donde.x, z - this.donde.z) < 1.5 && this.v.dot(this.rumbo) > 0.9975 && this.bola.center.set(e[12], e[13], e[14]).distanceTo(this.ojo) < 1.5) return false;
    if (this.cambio) { for (const [pieza, c] of this.clases) { c.celdas = []; for (const [id, o] of this.obras) if (!this.apagadas.has(id)) { const l = o.get(pieza); if (l) c.celdas.push(...l); } } this.cambio = false; }
    this.donde.set(x, 0, z); this.rumbo.copy(this.v); this.ojo.set(e[12], e[13], e[14]); this.cono.setFromProjectionMatrix(this.p.multiplyMatrices(camara.projectionMatrix, camara.matrixWorldInverse)); this.vistas = 0;
    for (const [pieza, c] of this.clases) {
      const { cerca, lejos } = c.alcance, van: [Celda[], Celda[]] = [[], []]; let na = 0, nb = 0;
      for (const q of c.celdas) {
        const d = Math.hypot(q.x - x, q.z - z); if (d - q.r > lejos) continue; const ojo = Math.hypot(q.x - this.ojo.x, q.y - this.ojo.y, q.z - this.ojo.z);
        // Lo que está al lado se queda aunque no se vea: su sombra sí se ve.
        if (ojo > 20 + q.r) { this.bola.center.set(q.x, q.y, q.z); this.bola.radius = q.r + c.radio + 3 + ojo * 0.09; if (!this.cono.intersectsSphere(this.bola)) continue; }
        if (d < cerca) { van[0].push(q); na += q.n; } else { van[1].push(q); nb += q.n; }
      }
      for (const [cual, lista, n] of [['a', van[0], na], ['b', van[1], nb]] as const) {
        if (n > c[cual].cabe) this.agrandar(pieza, cual, c, n); const { malla, datos } = c[cual]; malla.count = n; malla.visible = n > 0; this.vistas += n; if (!n) continue;
        let i = 0; const hasta = datos.array as Float32Array; for (const q of lista) { hasta.set(q.datos, i); i += q.datos.length; } datos.clearUpdateRanges(); datos.addUpdateRange(0, i); datos.needsUpdate = true;
      }
    }
    return true;
  }
  get copias() { let n = 0; for (const o of this.obras.values()) for (const l of o.values()) for (const c of l) n += c.n; return n; }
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
  /** Vértices que lleva. */ get tamano() { return this.n; }
  private pos: number[] = []; private nor: number[] = []; private uv: number[] = []; private dat: number[] = []; private pro: number[] = []; private ind: number[] = []; private n = 0;
  /** Polígono plano convexo o cuadrilátero en orden antihorario visto de frente. `ao` y `luz` van por vértice. Una punta repetida no daña la normal, y una cara sin área no se dibuja. */
  cara(p: P3[], mat: Material, c: Color, { uv, ao = 1, canto = 0, suerte = 0.5, luz = 0, normal }: { uv?: number[][]; ao?: number | number[]; canto?: number; suerte?: number; luz?: number | number[]; normal?: P3 } = {}) {
    const a = new THREE.Vector3(...p[1]).sub(new THREE.Vector3(...p[0])), b = new THREE.Vector3(...p[p.length - 1]).sub(new THREE.Vector3(...p[0])), n = normal ? new THREE.Vector3(...normal) : a.clone().cross(b); if (n.lengthSq() < 1e-14) { n.set(0, 0, 0); p.forEach((q, i) => { const r = p[(i + 1) % p.length]; n.x += (q[1] - r[1]) * (q[2] + r[2]); n.y += (q[2] - r[2]) * (q[0] + r[0]); n.z += (q[0] - r[0]) * (q[1] + r[1]); }); if (n.lengthSq() < 1e-14) return this; } n.normalize(); const t = Math.abs(n.y) > 0.8 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0).cross(n).normalize(), s = n.clone().cross(t), v = new THREE.Vector3(); if (Math.abs(n.y) > 0.8) s.set(0, 0, -1);
    p.forEach((q, i) => { v.set(...q); this.pos.push(...q); this.nor.push(n.x, n.y, n.z); this.uv.push(...(uv ? uv[i] : [v.dot(t), v.dot(s)])); this.dat.push(Array.isArray(ao) ? ao[i] : ao, canto, suerte, MATERIAL[mat] / 255); this.pro.push(...c.map((k) => Math.pow(k, 1 / 2.2)), 1 - (Array.isArray(luz) ? luz[i] : luz)); });
    for (let i = 2; i < p.length; i++) this.ind.push(this.n, this.n + i - 1, this.n + i); this.n += p.length; return this;
  }
  /** Caja en un marco: centro (x, z, f) y tamaño (ancho, alto, fondo). */
  caja(k: Marco, [x, z, f]: P3, [w, h, d]: P3, mat: Material, c: Color, op: { ao?: number; canto?: number; suerte?: number; luz?: number } = {}) {
    const [x0, x1, z0, z1, f0, f1] = [x - w / 2, x + w / 2, z - h / 2, z + h / 2, f - d / 2, f + d / 2], q = (a: number, b: number, e: number) => k.p(a, b, e), o = { ...op, suerte: op.suerte ?? (Math.abs(x * 7.13 + z * 3.7 + f) % 1) };
    return this.cara([q(x0, z0, f1), q(x1, z0, f1), q(x1, z1, f1), q(x0, z1, f1)], mat, c, o).cara([q(x1, z0, f0), q(x0, z0, f0), q(x0, z1, f0), q(x1, z1, f0)], mat, c, o).cara([q(x1, z0, f1), q(x1, z0, f0), q(x1, z1, f0), q(x1, z1, f1)], mat, c, o).cara([q(x0, z0, f0), q(x0, z0, f1), q(x0, z1, f1), q(x0, z1, f0)], mat, c, o).cara([q(x0, z1, f1), q(x1, z1, f1), q(x1, z1, f0), q(x0, z1, f0)], mat, c, o).cara([q(x0, z0, f0), q(x1, z0, f0), q(x1, z0, f1), q(x0, z0, f1)], mat, c, o);
  }
  geometria() {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    for (const [n, v] of [['dato', this.dat], ['propio', this.pro]] as const) g.setAttribute(n, new THREE.BufferAttribute(Uint8Array.from(v, (k) => Math.round(Math.max(0, Math.min(1, k)) * 255)), 4, true));
    g.setIndex(this.n > 65535 ? new THREE.Uint32BufferAttribute(this.ind, 1) : new THREE.Uint16BufferAttribute(this.ind, 1)); return g;
  }
  malla(material: THREE.Material) { const m = new THREE.Mesh(this.geometria(), material); m.castShadow = m.receiveShadow = true; return m; }
  get triangulos() { return this.ind.length / 3; }
  get vacia() { return !this.n; }
}
