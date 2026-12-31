// Flota: carga los vehículos horneados y dibuja muchos a la vez. Cada cuadro se vacía, se anotan los que hay cerca y se cierra.
import { bultoDe, type Bulto } from '../calle/bultos.ts';
import * as THREE from 'three';
import { air } from '../arte/aire.ts';
import { ACABADO, type Ficha, type Nivel, type Pieza, type Rueda } from './formato.ts';
import type { Materia } from './materia.ts';

/** Cómo se ve un vehículo: color de la pintura propia, mugre de 0 a 1 y suerte (ruta, placa, manchas). */
export type Traje = { color: THREE.Color; mugre: number; suerte: number };
export type Gesto = { freno: number; direccional: -1 | 0 | 1; luces: number; /** Radianes girados por la llanta por cada metro de radio. */ rodado: number; timon: number };
export const QUIETO: Gesto = { freno: 0, direccional: 0, luces: 0, rodado: 0, timon: 0 };
type Clase = 'a' | 'b' | 'c';

/** Una geometría repetida; guarda en fila la matriz, el tinte y el estado de cada copia. */
class Lote {
  n = 0; private cupo = 0; private matriz!: THREE.InstancedBufferAttribute; private tinte!: THREE.InstancedBufferAttribute; private estado!: THREE.InstancedBufferAttribute;
  constructor(readonly mallas: THREE.InstancedMesh[], cupo: number) { this.crecer(cupo); }
  private crecer(cupo: number) {
    const nuevo = (lado: number, antes?: THREE.InstancedBufferAttribute) => { const d = new Float32Array(cupo * lado); if (antes) d.set(antes.array); return new THREE.InstancedBufferAttribute(d, lado).setUsage(THREE.DynamicDrawUsage); };
    this.matriz = nuevo(16, this.matriz); this.tinte = nuevo(4, this.tinte); this.estado = nuevo(4, this.estado); this.cupo = cupo;
    for (const m of this.mallas) { m.instanceMatrix = this.matriz; m.geometry.setAttribute('tinte', this.tinte); m.geometry.setAttribute('estado', this.estado); }
  }
  poner(m: THREE.Matrix4, r: number, g: number, b: number, mugre: number, freno: number, direccional: number, luces: number, suerte: number) {
    if (this.n === this.cupo) this.crecer(this.cupo * 2); const i = this.n++ * 4; m.toArray(this.matriz.array, i * 4);
    const t = this.tinte.array, e = this.estado.array; t[i] = r; t[i + 1] = g; t[i + 2] = b; t[i + 3] = mugre; e[i] = freno; e[i + 1] = direccional; e[i + 2] = luces; e[i + 3] = suerte;
  }
  cerrar() { for (const m of this.mallas) { m.count = this.n; m.visible = this.n > 0; } if (!this.n) return; for (const a of [this.matriz, this.tinte, this.estado]) { a.clearUpdateRanges(); a.addUpdateRange(0, this.n * a.itemSize); a.needsUpdate = true; } }
}
type Modelo = { ficha: Ficha; tramos: { a: Lote; b: Lote; c: Lote; letras?: Lote; ruedas: Rueda[] }[]; ruedas: Map<string, { a: Lote; b: Lote }>; fuelle?: Lote };

const geometria = (datos: Record<string, [ArrayLike<number>, number, boolean?]>, indice: Uint16Array | Uint32Array) => { const g = new THREE.BufferGeometry(); for (const [k, [d, n, normal]] of Object.entries(datos)) g.setAttribute(k, new THREE.BufferAttribute(d as Float32Array, n, normal)); g.setIndex(new THREE.BufferAttribute(indice, 1)); return g; };

/** Acordeón de caucho entre dos tramos. El cero es el pasador; `dato.b` va de 0 adelante a 1 atrás. */
function acordeon(antes: number, despues: number, w: number, abajo: number, arriba: number) {
  const aro: [number, number, number, number][] = [[w, abajo, 1, 0]], r = 0.18, pliegues = Math.round((antes + despues) / 0.095), n = pliegues * 2 + 1, pos: number[] = [], nor: number[] = [], col: number[] = [], dato: number[] = [], idx: number[] = [];
  for (const [lado, desde] of [[1, 0], [-1, 5]] as const) for (let i = 0; i <= 5; i++) { const a = ((i + desde) * Math.PI) / 10, c = Math.cos(a), s = Math.sin(a); aro.push([lado * (w - r) + c * r, arriba - r + s * r, c, s]); } aro.push([-w, abajo, -1, 0]);
  for (let i = 0; i < n; i++) { const u = i / (n - 1), hondo = i % 2 ? 0 : 0.055, z = -antes + u * (antes + despues); for (const [x, y, nx, ny] of aro) { pos.push(x - nx * hondo, y - ny * hondo, z); nor.push(nx, ny, 0); const t = i % 2 ? 58 : 16; col.push(t, t, t + 2, 255); dato.push(ACABADO.fuelle, i % 2 ? 235 : 90, Math.round(u * 255), 0); } }
  const k = aro.length; for (let i = 0; i < n - 1; i++) for (let j = 0; j < k - 1; j++) { const a = i * k + j; idx.push(a, a + 1, a + k, a + 1, a + k + 1, a + k); }
  // Tornamesa del piso.
  const base = pos.length / 3; for (const [x, z, u] of [[-w * 0.96, -antes, 0], [w * 0.96, -antes, 0], [-w * 0.96, despues, 1], [w * 0.96, despues, 1]]) { pos.push(x, abajo + 0.02, z); nor.push(0, -1, 0); col.push(26, 26, 28, 255); dato.push(ACABADO.fuelle, 60, u * 255, 0); } idx.push(base, base + 1, base + 2, base + 1, base + 3, base + 2);
  return geometria({ position: [new Float32Array(pos), 3], normal: [new Float32Array(nor), 3], color: [new Uint8Array(col), 4, true], dato: [new Uint8Array(dato), 4, true] }, new Uint16Array(idx));
}

/** Mancha de sombra debajo de la carrocería: es lo que lo pega al piso cuando el sol no llega. */
const HUELLA = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6, vertexShader: 'varying vec2 u; void main(){ u = position.xz * 2.; gl_Position = projectionMatrix * viewMatrix * modelMatrix * instanceMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 u; void main(){ vec2 q = abs(u); float a = (1. - smoothstep(.45, 1., q.x)) * (1. - smoothstep(.78, 1., q.y)); gl_FragColor = vec4(.012, .01, .016, a * .72); }' });
/** Lo que la luz de un carro le hace al asfalto: dos haces tibios adelante, o un charco rojo atrás al frenar. */
const HAZ = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8, uniforms: { uNight: air.uNight },
  vertexShader: 'attribute vec4 tinte, estado; varying vec2 u; varying vec4 vT, vE; varying float vLejos; void main(){ u = vec2(position.x * 2., .5 - position.z); vT = tinte; vE = estado; vec4 p = viewMatrix * modelMatrix * instanceMatrix * vec4(position, 1.); vLejos = -p.z; gl_Position = projectionMatrix * p; }',
  fragmentShader: `uniform float uNight; varying vec2 u; varying vec4 vT, vE; varying float vLejos; void main(){
    // u.y va de 0 pegado al carro a 1 en la punta del haz.
    float abre = .3 + u.y * .55, lado = (abs(u.x) - .34 * (1. - u.y * .5)) / abre * 1.9, dos = exp(-lado * lado), largo = smoothstep(0., .16, u.y) * pow(clamp(1. - u.y, 0., 1.), 1.7), haz = dos * largo * smoothstep(1., .7, abs(u.x));
    float charco = exp(-dot(vec2(u.x * 1.5, u.y * 2.4), vec2(u.x * 1.5, u.y * 2.4))) * smoothstep(1., .6, abs(u.x)) * smoothstep(1., .5, u.y) * smoothstep(0., .22, u.y);
    gl_FragColor = vec4(vT.rgb * mix(haz, charco, vT.a) * uNight * exp(-vLejos * .006), 1.); }` });
const CLASE: Record<string, number> = { ruta: 0, 'ruta-atras': 0, 'ruta-lado': 0, nombre: 1, numero: 2, placa: 3, metro: 4, particular: 5, taxi: 6, tabla: 7, barrio: 8, visera: 9, urbano: 10, movil: 11 };
const ARRIBA = new THREE.Vector3(0, 1, 0);
export class Flota {
  readonly grupo = new THREE.Group(); readonly modelos = new Map<string, Modelo>(); private lotes: Lote[] = []; private cerca = 26; private media = 95;
  private ojo = new THREE.Vector3(); private cono = new THREE.Frustum(); private bola = new THREE.Sphere(); private M = new THREE.Matrix4(); private R = new THREE.Matrix4(); private P = new THREE.Vector3(); private Q = new THREE.Quaternion(); private E = new THREE.Euler(0, 0, 0, 'YXZ'); private U = new THREE.Vector3(1, 1, 1); private E3 = new THREE.Vector3();
  private huellas: Lote; private haces: Lote;
  constructor(private materia: Materia) { this.grupo.name = 'flota'; this.huellas = this.lote([[new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), HUELLA, false]], 64); for (const m of this.huellas.mallas) { m.receiveShadow = false; m.renderOrder = 1; } this.haces = this.lote([[new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), HAZ, false]], 64); for (const m of this.haces.mallas) { m.receiveShadow = false; m.renderOrder = 2; } }

  async cargar(...ids: string[]) { await Promise.all(ids.map(async (id) => { const r = await fetch(`${import.meta.env.BASE_URL}${id.includes('/') ? id : `arte/vehiculos/${id}`}.bin`); if (!r.ok) throw new Error(`Falta el vehículo ${id}`); this.modelos.set(id, this.armar(await r.arrayBuffer())); })); return this; }

  private lote(partes: [THREE.BufferGeometry, THREE.Material, boolean][], cupo: number) {
    const mallas = partes.map(([g, m, sombra]) => { const o = new THREE.InstancedMesh(g, m, 1); o.frustumCulled = false; o.castShadow = sombra; o.receiveShadow = true; o.visible = false; if (m.transparent) o.renderOrder = 4; this.grupo.add(o); return o; }), l = new Lote(mallas, cupo); this.lotes.push(l); return l;
  }
  private armar(b: ArrayBuffer): Modelo {
    const d = new DataView(b); if (d.getUint32(0, true) !== 0x31564742) throw new Error('Este archivo no es un vehículo'); const largo = d.getUint32(4, true), ficha = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 8, largo))) as Ficha, base = 8 + largo;
    const indices = ([desde, n, ancho]: [number, number, 2 | 4]) => (ancho === 2 ? new Uint16Array(b, base + desde, n) : new Uint32Array(b, base + desde, n));
    const pieza = (p: Pieza): [THREE.BufferGeometry, THREE.Material, boolean] => {
      const [desde, n] = p.vertices, corto = new Int16Array(b, base + desde, n * 8), byte = new Uint8Array(b, base + desde, n * 16), signo = new Int8Array(b, base + desde, n * 16), pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), col = new Uint8Array(n * 4), dato = new Uint8Array(n * 4);
      for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) { pos[i * 3 + k] = corto[i * 8 + k] / 1000; nor[i * 4 + k] = signo[i * 16 + 8 + k]; col[i * 4 + k] = byte[i * 16 + 12 + k]; } col[i * 4 + 3] = 255; dato[i * 4] = byte[i * 16 + 6]; dato[i * 4 + 1] = byte[i * 16 + 7]; dato[i * 4 + 2] = !ficha.publico ? 0 : p.nombre === 'salon' ? 255 : 100; }
      return [geometria({ position: [pos, 3], normal: [nor, 4, true], color: [col, 4, true], dato: [dato, 4, true] }, indices(p.indices)), p.nombre === 'vidrio' ? this.materia.vidrio : this.materia.cuerpo, p.nombre === 'cuerpo'];
    };
    const nivel = (n: Nivel, cupo: number) => this.lote(n.map(pieza), cupo);
    const tramos = ficha.tramos.map((t) => {
      const pos: number[] = [], nor: number[] = [], aviso: number[] = [], idx: number[] = [];
      for (const l of t.letreros) { const v = new Float32Array(b, base + l.vertices[0], l.vertices[1] * 8), desde = pos.length / 3; for (let i = 0; i < v.length; i += 8) { pos.push(v[i], v[i + 1], v[i + 2]); nor.push(v[i + 3], v[i + 4], v[i + 5]); aviso.push(v[i + 6], v[i + 7], CLASE[l.que] ?? 1); } for (const i of indices(l.indices)) idx.push(i + desde); }
      const n = pos.length / 3, letras = n ? this.lote([[geometria({ position: [new Float32Array(pos), 3], normal: [new Float32Array(nor), 3], aviso: [new Float32Array(aviso), 3], color: [new Uint8Array(n * 4).fill(255), 4, true], dato: [new Uint8Array(n * 4).fill(255), 4, true] }, new Uint16Array(idx)), this.materia.letras, false]], 24) : undefined;
      return { a: nivel(t.niveles.a, 4), b: nivel(t.niveles.b, 16), c: nivel(t.niveles.c, 64), letras, ruedas: t.ruedas };
    });
    const con = ficha.tramos.find((t) => t.fuelle)?.fuelle, tren = ficha.id === 'metro', fuelle = con ? this.lote([[acordeon(con.antes, con.despues, 1.17, 0.32, 3.2), this.materia.cuerpo, true]], 16) : tren ? this.lote([[acordeon(0.38, 0.38, 1.25, 0.9, 3.48), this.materia.cuerpo, true]], 16) : undefined;
    return { ficha, tramos, fuelle, ruedas: new Map(Object.entries(ficha.ruedas).map(([k, r]) => [k, { a: nivel(r.a, 32), b: nivel(r.b, 64) }])) };
  }

  /** Empieza un cuadro: `cerca` y `media` son las distancias en metros donde cambia el detalle. */
  abrir(camara: THREE.PerspectiveCamera, cerca = 26, media = 95) { this.cerca = cerca; this.media = media; for (const l of this.lotes) l.n = 0; camara.updateMatrixWorld(); this.ojo.setFromMatrixPosition(camara.matrixWorld); this.cono.setFromProjectionMatrix(this.M.multiplyMatrices(camara.projectionMatrix, camara.matrixWorldInverse)); }
  /** Contorno de lo que hay a unos pasos de quien juega, sin contar lo que va manejando. */ readonly bultos: Bulto[] = []; propio = false; alcance = 18; private junto = { x: 9e9, y: 9e9 };
  /** Empieza la cuenta de lo que estorba alrededor de un punto. */
  estorbar(x: number, y: number) { this.bultos.length = 0; this.junto.x = x; this.junto.y = y; }
  /** Anota un tramo rígido; `base` lleva el cero del tramo a su sitio en el mundo. */
  tramo(id: string, n: number, base: THREE.Matrix4, traje: Traje, g: Gesto = QUIETO) {
    const m = this.modelos.get(id); if (!m) return; const t = m.tramos[n], largo = m.ficha.tramos[n].largo; this.bola.center.set(0, 1.5, largo / 2).applyMatrix4(base); this.bola.radius = largo / 2 + 1.4;
    if (!this.propio && Math.abs(this.bola.center.x - this.junto.x) + Math.abs(this.bola.center.z + this.junto.y) < this.alcance + largo) this.bultos.push(bultoDe(base.elements, largo, m.ficha.ancho * 0.96, m.ficha.alto));
    const lejos = Math.max(0, this.bola.center.distanceTo(this.ojo) - largo / 2); if (lejos > 70 && !this.cono.intersectsSphere(this.bola)) return;
    const clase: Clase = lejos < this.cerca ? 'a' : lejos < this.media ? 'b' : 'c', { color: c } = traje, poner = (l: Lote | undefined, x: THREE.Matrix4) => l?.poner(x, c.r, c.g, c.b, traje.mugre, g.freno, g.direccional, g.luces, traje.suerte);
    poner(t[clase], base); if (lejos < this.media * 1.6) poner(t.letras, base); if (lejos > this.media * 2.4) return;
    if (id !== 'metro') { this.M.multiplyMatrices(base, this.R.compose(this.P.set(0, 0.03, largo / 2), this.Q.identity(), this.E3.set(m.ficha.ancho * 1.22, 1, largo * 1.06))); poner(this.huellas, this.M); }
    if (air.uNight.value > 0.05 && g.luces > 0.5 && id !== 'metro') {
      const moto = m.ficha.ancho < 1, w = m.ficha.ancho, luz = (largoHaz: number, z: number, ancho: number, r: number, v: number, a: number, rojo: number, voltea: boolean) => { this.M.multiplyMatrices(base, this.R.compose(this.P.set(0, 0.05, z), voltea ? this.Q.setFromAxisAngle(ARRIBA, Math.PI) : this.Q.identity(), this.E3.set(ancho, 1, largoHaz))); this.haces.poner(this.M, r, v, a, rojo, g.freno, 0, g.luces, traje.suerte); };
      if (!n) luz(13, -6.5, moto ? 3.4 : w * 2.5, 0.4, 0.32, 0.2, 0, false);
      if (n === m.tramos.length - 1) luz(5.4, largo + 1.5, w * 2.2, 0.1 + g.freno * 0.42, 0.012 + g.freno * 0.03, 0.01, 1, true);
    }
    for (const r of t.ruedas) {
      // La misma rueda sirve a los dos lados: se voltea dándole media vuelta.
      this.E.set((r.lado < 0 ? 1 : -1) * (g.rodado / r.r), (r.giro ? -g.timon : 0) + (r.lado < 0 ? Math.PI : 0), 0); this.M.multiplyMatrices(base, this.R.compose(this.P.set(r.x, r.y, r.z), this.Q.setFromEuler(this.E), this.U)); poner(m.ruedas.get(r.modelo)?.[clase === 'a' ? 'a' : 'b'], this.M);
    }
  }
  /** Fuelle entre dos tramos: `base` es el tramo de atrás; `dobla` y `cabecea`, cuánto se aparta el de adelante. */
  fuelle(id: string, base: THREE.Matrix4, dobla: number, cabecea: number, suerte: number) { if (this.P.setFromMatrixPosition(base).distanceTo(this.ojo) < 260) this.modelos.get(id)?.fuelle?.poner(base, 0.1, 0.1, 0.1, 0.5, dobla, cabecea, 0, suerte); }
  cerrar() { for (const l of this.lotes) l.cerrar(); }
}
