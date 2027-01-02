// Las atracciones del parque en movimiento, y quien se sube a ellas: la cámara viaja en la silla.
import * as THREE from 'three';
import type { Bulto } from '../calle/bultos.ts';
import { Parque, VAGONES, type Pose } from '../calle/parque.ts';
import type { Sitio } from '../mundo/hito.ts';
import { ANDEN, BARCO, CARROS, CARRUSEL, CHOCONES, ESTACION, PARADA, RUEDA, VOLADORAS } from '../mundo/salitre.ts';
import type { Feria, Oferta } from './hito.ts';
import { color, type Color, type Kit, type Marco } from './kit.ts';
import type { Pintura } from './pintura.ts';

const X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3(), M = new THREE.Matrix4(), BLANCO: Color = [1, 1, 1];
/** Matriz de una pose en el marco del parque: `x` a la derecha, arriba y hacia la calle. */
const puesta = ({ p, t, n }: Pose, m = M) => { Y.set(n[0], n[2], n[1]); Z.set(t[0], t[2], t[1]); X.crossVectors(Y, Z); return m.makeBasis(X, Y, Z).setPosition(p[0], p[2], p[1]); };
/** Varias copias de una pieza que se mueven juntas, con su versión sencilla para cuando están lejos. */
export class Copias {
  private mallas: THREE.InstancedMesh[];
  constructor(kit: Kit, material: THREE.Material, pieza: string, readonly n: number, grupo: THREE.Group, luz: number, tintes: Color[] = [BLANCO]) {
    const sitios = new THREE.InstancedBufferAttribute(new Float32Array(n * 16), 16), a = new Float32Array(n * 4), b = new Float32Array(n * 4); sitios.setUsage(THREE.DynamicDrawUsage); for (let i = 0; i < n; i++) { a.set([...tintes[i % tintes.length], luz], i * 4); b.set([1, 1, 1, 0.3 + ((i * 7) % 11) * 0.05], i * 4); }
    this.mallas = (['a', 'b'] as const).map((nivel) => { const f = kit.formas.get(pieza)![nivel], g = new THREE.BufferGeometry(); g.setIndex(f.index); for (const [k, v] of Object.entries(f.attributes)) g.setAttribute(k, v); g.setAttribute('tinteA', new THREE.InstancedBufferAttribute(a, 4)); g.setAttribute('tinteB', new THREE.InstancedBufferAttribute(b, 4)); const m = new THREE.InstancedMesh(g, material, n); m.instanceMatrix = sitios; m.frustumCulled = false; m.castShadow = m.receiveShadow = true; m.name = `${pieza}_${nivel}`; grupo.add(m); return m; });
  }
  poner(i: number, m: THREE.Matrix4) { this.mallas[0].setMatrixAt(i, m); }
  listo(d: number, cerca: number, lejos: number) { this.mallas[0].instanceMatrix.needsUpdate = true; this.mallas[0].visible = d < cerca; this.mallas[1].visible = d >= cerca && d < lejos; }
}
/** Dónde queda el ojo en cada silla (derecha, adelante, arriba) y hacia dónde mira al subirse. */
type Silla = { titulo: string; dice: string; ojo: [number, number, number]; gira: number; baja: number; fov: number };
const SILLAS: Record<string, Silla> = {
  rueda: { titulo: 'La Rueda', dice: 'Casi dos minutos por vuelta. Arrastra para mirar alrededor.', ojo: [0, 0.5, -0.92], gira: 0, baja: -0.06, fov: 66 },
  montana: { titulo: 'Doble Vértigo', dice: 'Veintiséis metros de subida y dos rizos. Agárrate.', ojo: [0, 0.26, 1.3], gira: 0, baja: -0.06, fov: 76 },
  tren: { titulo: 'El Trencito', dice: 'Le da la vuelta a todo el parque.', ojo: [0, 0, 1.42], gira: -1, baja: -0.04, fov: 66 },
  carrusel: { titulo: 'El Carrusel', dice: 'Este caballo estaba libre.', ojo: [0, -0.24, 2.02], gira: 0, baja: -0.1, fov: 64 },
  sillas: { titulo: 'Sillas voladoras', dice: 'Espera el turno: ya arrancan.', ojo: [0, 0.02, -3.4], gira: 0, baja: -0.12, fov: 70 },
  galeon: { titulo: 'El Galeón', dice: 'La última fila es la que más sube.', ojo: [4.0, 0, -5.72], gira: 1.57, baja: -0.05, fov: 70 },
  chocones: { titulo: 'Carros chocones', dice: 'Este sí lo manejas: W, A, S y D.', ojo: [0, -0.3, 1.34], gira: 0, baja: -0.12, fov: 70 },
};
const PINTAS = { cabinas: ['#b8332c', '#26282d', '#2c5f9e'], caballos: ['#b8332c', '#2c5f9e', '#3d7d54', '#7a4a8a', '#dd7a2c'], carros: ['#3d7d54', '#c8372f', '#2c5f9e', '#e6b432', '#7a4a8a', '#dd7a2c'], vagones: ['#2c5f9e', '#3d7d54', '#dd7a2c', '#7a4a8a', '#b8332c'] };

export class Atracciones implements Feria {
  readonly grupo = new THREE.Group(); readonly parque: Parque; montado?: string; private cual = 0; private salio = false; private gira = 0; private baja = 0; private yo = { x: 0, y: 0 }; private c: Record<string, Copias>; private ojo = new THREE.Matrix4(); private sacude = 0;
  private s: Sitio; private altura: (x: number, f: number) => number;
  constructor(s: Sitio, k: Marco, kit: Kit, pinta: Pintura, azar: () => number, altura: (x: number, f: number) => number) {
    this.s = s; this.altura = (x, f) => altura(x, f) + 0.07; this.parque = new Parque(azar); this.grupo.name = 'atracciones'; this.grupo.applyMatrix4(k.m(0, 0, 0)); this.grupo.updateMatrixWorld(true); const de = (pieza: string, n: number, luz = -0.45, tintes?: string[]) => new Copias(kit, pinta.material, `sal_${pieza}`, n, this.grupo, luz, tintes?.map(color));
    this.c = { rueda: de('rueda', 1, -0.5), cabina: de('cabina', RUEDA.n, -0.5, PINTAS.cabinas), frente: de('frente', 1), carro: de('carro', CARROS.n - 1), voladoras: de('voladoras', 1, -0.6), silla: de('silla', VOLADORAS.n - 1), sola: de('silla_v', 1), carrusel: de('carrusel', 1, -0.7), caballo: de('caballo', CARRUSEL.n / 2, -0.7, PINTAS.caballos), jinete: de('caballo_n', CARRUSEL.n / 2, -0.7, PINTAS.caballos), barco: de('barco', 1), libre: de('chocon_v', 1, -0.6, PINTAS.carros), chocon: de('chocon', CHOCONES.n - 1, -0.6, PINTAS.carros.slice(1)), loco: de('loco', 1), vagon: de('vagon', VAGONES, -0.4, PINTAS.vagones) };
    this.poner(0);
  }
  private caballo(i: number): Pose { const g = this.parque.carrusel + (i * Math.PI * 2) / CARRUSEL.n, r = i % 2 ? 3.3 : 4.75, s = Math.sin(g), c = Math.cos(g); return { p: [CARRUSEL.x + r * s, CARRUSEL.f + r * c, 0.62 + 0.2 * Math.sin(this.parque.carrusel * 7 + i * 1.9)], t: [c, -s, 0], n: [0, 0, 1] }; }
  private chocon(i: number): Pose { const c = this.parque.carros[i]; return { p: [c.x, c.f, CHOCONES.z + 0.03 + 0.04 * c.golpe * Math.abs(Math.sin(c.golpe * 9))], t: [Math.sin(c.rumbo), Math.cos(c.rumbo), 0], n: [0, 0, 1] }; }
  private poner(d: number) {
    const q = this.parque, c = this.c, giro = (x: number, f: number, z: number, g: number) => puesta({ p: [x, f, z], t: [Math.sin(g), Math.cos(g), 0], n: [0, 0, 1] });
    // La rueda da la vuelta sobre su eje, que apunta a la calle.
    M.makeRotationZ(-q.rueda).setPosition(RUEDA.x, RUEDA.z, RUEDA.f); c.rueda.poner(0, M); for (let i = 0; i < RUEDA.n; i++) c.cabina.poner(i, puesta(q.cabina(i))); for (let i = 0; i < CARROS.n; i++) (i ? c.carro : c.frente).poner(Math.max(0, i - 1), puesta(q.carro(i)));
    c.voladoras.poner(0, giro(VOLADORAS.x, VOLADORAS.f, q.corona - VOLADORAS.z, q.sillas)); for (let i = 0; i < VOLADORAS.n; i++) (i ? c.silla : c.sola).poner(Math.max(0, i - 1), puesta(q.silla(i))); c.carrusel.poner(0, giro(CARRUSEL.x, CARRUSEL.f, 0, q.carrusel)); for (let i = 0; i < CARRUSEL.n; i++) (i % 2 ? c.jinete : c.caballo).poner(i >> 1, puesta(this.caballo(i)));
    c.barco.poner(0, puesta(q.galeonEn())); for (let i = 0; i < CHOCONES.n; i++) (i ? c.chocon : c.libre).poner(Math.max(0, i - 1), puesta(this.chocon(i))); for (let i = 0; i <= VAGONES; i++) (i ? c.vagon : c.loco).poner(Math.max(0, i - 1), puesta(q.vagon(i, this.altura)));
    c.rueda.listo(d, 130, 9000); c.cabina.listo(d, 58, 2600); c.frente.listo(d, 70, 900); c.carro.listo(d, 70, 900); c.voladoras.listo(d, 80, 2200); for (const k of ['silla', 'sola']) c[k].listo(d, 48, 700); c.carrusel.listo(d, 75, 1600); for (const k of ['caballo', 'jinete']) c[k].listo(d, 38, 300); c.barco.listo(d, 72, 1800); for (const k of ['chocon', 'libre']) c[k].listo(d, 62, 400); for (const k of ['loco', 'vagon']) c[k].listo(d, 85, 600);
  }
  mover(dt: number, x: number, y: number) {
    const [lx, lf] = this.s.local([x, y]), d = Math.hypot(lx, lf); if (d > 1700 && !this.montado) { this.grupo.visible = false; return; } this.grupo.visible = true; if (!dt) return; const q = this.parque, E = ESTACION; q.aguarda = this.montado !== 'montana' && lx > E.x0 && lx < E.x1 && lf > E.f0 && lf < E.f1;
    // El trencito frena si alguien va por la carrilera.
    let libre = true; if (this.montado !== 'tren' && d < 130) for (const e of [1.6, 2.6, 3.8, 5]) { const c = q.vagon(0, () => 0), p = [c.p[0] + c.t[0] * e, c.p[1] + c.t[1] * e]; if (Math.hypot(p[0] - lx, p[1] - lf) < 1.15) libre = false; }
    for (let t = Math.min(dt, 0.1); t > 0; t -= 1 / 60) q.avanzar(Math.min(t, 1 / 60), libre); this.poner(d);
  }
  ofrece(x: number, y: number, z: number): Oferta | undefined {
    const [u, v] = this.s.local([x, y]), q = this.parque, alto = z - this.s.z, en = (a: { x0: number; x1: number; f0: number; f1: number }) => u > a.x0 && u < a.x1 && v > a.f0 && v < a.f1; if (Math.hypot(u, v) > 104) return; const si = (id: string, lista = true, espera = ''): Oferta => ({ id, lista, texto: lista ? `Subirse: ${SILLAS[id].titulo}` : espera });
    if (en(ANDEN)) return si('rueda'); if (en(ESTACION) && alto > 0.6) return si('montana', q.cargando, 'El carro ya viene…'); if (en(PARADA)) return si('tren', q.vTren === 0, 'El trencito ya viene…'); if (Math.hypot(u - CARRUSEL.x, v - CARRUSEL.f) < CARRUSEL.reja) return si('carrusel'); if (Math.hypot(u - VOLADORAS.x, v - VOLADORAS.f) < VOLADORAS.reja) return si('sillas'); if (en(BARCO)) return si('galeon'); if (en(CHOCONES)) return si('chocones'); return undefined;
  }
  subir(id: string, x: number, y: number) { this.yo = { x, y }; const q = this.parque, a = SILLAS[id]; this.montado = id; this.cual = id === 'rueda' ? q.abajo : 0; this.salio = false; this.gira = a.gira; this.baja = a.baja; if (id === 'chocones') q.mando = { acelera: 0, gira: 0 }; if (id === 'montana') q.espera = Math.min(q.espera, 2.5); return { titulo: a.titulo, dice: a.dice }; }
  bajar() {
    const id = this.montado, q = this.parque; this.montado = undefined; q.mando = undefined; let { x, y } = this.yo, rumbo = 0; const mira = (u: number, f: number) => { const p = this.s.punto(u, f); rumbo = Math.atan2(p[0] - x, p[1] - y); };
    if (id === 'tren' && q.vTren > 0.05) { [x, y] = this.adentro(q.vagon(2, () => 0)); mira(0, 0); } else mira(...(({ rueda: [-46, -10], montana: [40, 6], tren: [-28, 30], carrusel: [0, 40], sillas: [26, 40], galeon: [58, 30], chocones: [42, 20] } as Record<string, [number, number]>)[id ?? 'rueda']));
    return { x, y, rumbo };
  }
  /** Al lado del vagón que da hacia el centro del parque. */
  private adentro(v: Pose): [number, number] { let mejor: [number, number] = [this.yo.x, this.yo.y], d = 1e9; for (const e of [-1, 1]) { const u = v.p[0] + v.t[1] * 1.6 * e, f = v.p[1] - v.t[0] * 1.6 * e, h = Math.hypot(u, f); if (h < d) { d = h; mejor = this.s.punto(u, f); } } return mejor; }
  private asiento(): Pose { const q = this.parque; switch (this.montado) { case 'montana': return q.carro(0); case 'tren': return q.vagon(2, this.altura); case 'carrusel': return this.caballo(0); case 'sillas': return q.silla(0); case 'galeon': return q.galeonEn(); case 'chocones': return this.chocon(0); default: return q.cabina(this.cual); } }
  ver(camara: THREE.PerspectiveCamera, o: { throttle: number; steer: number; look: number; tilt: number }, dt: number) {
    const q = this.parque, id = this.montado!, a = SILLAS[id]; if (id === 'chocones') { q.mando = { acelera: o.throttle, gira: o.steer }; this.gira += o.look; if (!o.look) this.gira *= Math.exp(-dt * 0.8); } else this.gira += o.look + o.steer * dt * 1.5; this.baja = THREE.MathUtils.clamp(this.baja - o.tilt + (id === 'chocones' ? 0 : o.throttle * dt), -1.25, 1.1); if (id === 'montana') this.gira = THREE.MathUtils.clamp(this.gira, -2.2, 2.2);
    puesta(this.asiento(), this.ojo); const v = id === 'montana' ? q.v / 14 : id === 'chocones' ? q.carros[0].golpe : 0; this.sacude += dt * (18 + v * 30); const t = this.sacude, h = id === 'chocones' ? v * v * 0.035 : v * 0.008; this.ojo.multiply(M.makeTranslation(a.ojo[0] + Math.sin(t * 1.3) * h, a.ojo[2] + Math.sin(t) * h, a.ojo[1]));
    // La cámara mira hacia su −Z: media vuelta para que vea hacia adelante.
    this.ojo.multiply(M.makeRotationY(Math.PI - this.gira)).multiply(M.makeRotationX(this.baja)).premultiply(this.grupo.matrixWorld); this.ojo.decompose(camara.position, camara.quaternion, X); if (Math.abs(camara.fov - a.fov) > 0.05) { camara.fov += (a.fov - camara.fov) * Math.min(1, dt * 4); camara.updateProjectionMatrix(); }
    if (id === 'montana') { if (q.v > 5) this.salio = true; if (this.salio && q.cargando) return true; } return false;
  }
  /** El trencito y los carros, para que no se atraviese a quien camina. */
  bultos(x: number, y: number): Bulto[] { const [u, f] = this.s.local([x, y]), out: Bulto[] = []; if (this.montado || Math.hypot(u, f) > 112) return out; for (let i = 0; i <= VAGONES; i++) { const v = this.parque.vagon(i, this.altura); if (Math.abs(v.p[0] - u) + Math.abs(v.p[1] - f) > 9) continue; const p = this.s.punto(v.p[0], v.p[1]), h = this.s.punto(v.p[0] + v.t[0], v.p[1] + v.t[1]); out.push({ x: p[0], y: p[1], dx: h[0] - p[0], dy: h[1] - p[1], largo: i ? 1.15 : 1.45, ancho: 0.56, z: this.s.z + v.p[2], alto: 2.05 }); } return out; }
}
