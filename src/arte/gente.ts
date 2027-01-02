// Gente: personas modeladas que caminan, se sientan y conversan. El movimiento lo hace la tarjeta gráfica.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { air, dress } from './aire.ts';
import { Fauna, type Raza, Sombritas, type Suelta } from './fauna.ts';
import { BRAZO_D, CANALES, CIERRA_D, CODO, CUBITO, HOMBRO, HUMERO, MANO_D, MUNECA, NUDILLO, posar, preparar, SENTADOS, TRAE, type Accion, type Enser } from './gestos.ts';
import { andando, CARGA, EN_GRADA, haciendo, type Hacer } from './oficios-gente.ts';
export type { Hacer } from './oficios-gente.ts';
import { esDeTeja } from '../mundo/colonial.ts';
import { hitoDe } from '../mundo/hitos.ts';
import { centroid, inside, Path, pisaVia, seeded, type Plan, type Point, type Ring } from '../mundo/plano.ts';

export const DE_PIE = 0, CUENTA = 1, SENTADO = 2, CONVERSA = 3;
/** Cuánto baja, desde el piso, quien se sienta en una banca corriente: el asiento está a 46 cm y la cadera de la figura, a 92. */
export const EN_BANCA = -0.46;
export type Quien = 'estudiante' | 'universitaria' | 'abuelo' | 'senora' | 'oficinista' | 'artista' | 'cuentero' | 'viajera'
  | 'celador' | 'vendedora' | 'colegial' | 'colegiala' | 'obrero' | 'ejecutiva' | 'domiciliario' | 'reciclador' | 'abuela' | 'rapera' | 'roquero' | 'hincha' | 'deportista' | 'madre' | 'campesino';
/** Alguien que no camina. `z` es la altura de los pies cuando no están en el suelo. */
export type Quieto = { x: number; y: number; turn: number; quien?: Quien; pose?: number; z?: number; adentro?: boolean; /** Sentado en algo más bajo que una banca: cuánto más arriba le queda el piso a los pies. */ pies?: number; /** En qué anda; si no se dice, lo decide quién es y a quién tiene al lado. */ hace?: Hacer };
type Nivel = 'a' | 'b' | 'c';
type Ropa = 'piel' | 'arriba' | 'abajo' | 'pelo' | 'extra';
export type Pinta = Partial<Record<Ropa, string | string[]>>;

const formas = new Map<string, Record<Nivel, THREE.BufferGeometry>>();
/** Animales y cosas de mano que vienen en el mismo archivo de los vecinos. */
export const sueltas = new Map<string, Suelta>();
export async function cargarGente() {
  preparar();
  for (const g of await Promise.all(['personas', 'vecinos', 'enseres'].map((n) => new GLTFLoader().loadAsync(`${import.meta.env.BASE_URL}arte/piezas/${n}.glb`)))) g.scene.traverse((o) => {
    const m = o as THREE.Mesh; if (!m.isMesh) return; const f = m.geometry, quien = m.name.slice(0, -2).replace(/^vec_/, ''), nivel = m.name.slice(-1) as Nivel, viva = f.hasAttribute('_hueso'), todas = (viva ? formas : sueltas) as Map<string, Record<Nivel, THREE.BufferGeometry>>;
    for (const [de, a] of [['color', 'dato'], ['color_1', 'propio'], ['_hueso', 'hueso']] as const) if (f.hasAttribute(de)) { f.setAttribute(a, f.getAttribute(de)); f.deleteAttribute(de); }
    todas.set(quien, { ...(todas.get(quien) ?? { a: f, b: f, c: f }), [nivel]: f });
  });
}

const PIEL = ['#8c614a', '#ab7e62', '#c9a085', '#6b4938', '#d3ab8d'], CURTIDA = ['#8c614a', '#ab7e62', '#77503d', '#9c6d53', '#c9a085'], NEGRO = ['#1e1815', '#2b211b', '#3a2c22', '#241a15', '#4a3324'], CANAS = ['#8a827a', '#a39c92', '#6d6660', '#57514c', '#b8b2a8'];
const PINTAS: Record<Quien, Required<Record<Ropa, string[]>>> = {
  estudiante: { piel: PIEL, pelo: NEGRO, arriba: ['#59603f', '#7a3b34', '#3d4a63', '#6b6560', '#a5803c'], abajo: ['#2b3648', '#3a3a3e', '#4a5a72', '#22262c', '#5a5144'], extra: ['#a83a2c', '#2f6b62', '#c98f36', '#33425c', '#6a4a6e'] },
  universitaria: { piel: PIEL, pelo: ['#2b1a14', '#1e1815', '#4a2c1c', '#523527', '#30221c'], arriba: ['#c98f36', '#8a3b3b', '#39695f', '#4a5578', '#b9a78a'], abajo: ['#3a3a3e', '#2b3648', '#22262c', '#5b4a40', '#4a5a72'], extra: ['#7a4157', '#d3c3a2', '#2f6b7a', '#a83a2c', '#59603f'] },
  abuelo: { piel: PIEL, pelo: CANAS, arriba: ['#d6cbb5', '#b9ab92', '#a9b0ae', '#cfc4a4', '#98a3ad'], abajo: ['#4d4437', '#3a3a3e', '#5a5046', '#2f2f33', '#5f5a50'], extra: ['#8f7a5c', '#5b5148', '#a89a80', '#6b3b30', '#4b4a4f'] },
  senora: { piel: PIEL, pelo: ['#4a403a', '#6d6660', '#2b211b', '#8a827a', '#57514c'], arriba: ['#7a4157', '#39695f', '#a04a35', '#4a5578', '#c0a06a'], abajo: ['#2f4a63', '#3a3338', '#5a3a35', '#3f4a3f', '#4a4058'], extra: ['#c4b08a', '#8f4a3a', '#e0d5bd', '#5f7a78', '#a7786a'] },
  oficinista: { piel: PIEL, pelo: NEGRO, arriba: ['#3d3d45', '#6a5540', '#2f3b4c', '#7d776c', '#4a3230'], abajo: ['#22262c', '#3a3a3e', '#2b2b30', '#403a34', '#2b3648'], extra: ['#a83a2c', '#c9b89a', '#4f6f5a', '#c98f36', '#5a6a8a'] },
  artista: { piel: PIEL, pelo: NEGRO, arriba: ['#39695f', '#4a5a72', '#7a5a34', '#3d3d45', '#8a3b3b'], abajo: ['#2b3648', '#3a3a3e', '#5a5144', '#22262c', '#4a4a3a'], extra: ['#c98f36', '#b9ab92', '#a83a2c', '#2f6b7a', '#6a7a4a'] },
  cuentero: { piel: ['#ab7e62'], pelo: ['#3a2c22'], arriba: ['#7a2e24'], abajo: ['#3b3a40'], extra: ['#d8c9a8'] },
  viajera: { piel: ['#ab7e62'], pelo: ['#241a15'], arriba: ['#2f4a63'], abajo: ['#3a3a3e'], extra: ['#c98f36'] },
  celador: { piel: PIEL, pelo: NEGRO, arriba: ['#384c61', '#3b3f45', '#4a4436', '#2f4a4a', '#384c61'], abajo: ['#242f42', '#2a2b30', '#33302a', '#22262c', '#242f42'], extra: ['#c49646', '#b9ab92', '#c49646', '#a83a2c', '#c98f36'] },
  vendedora: { piel: PIEL, pelo: ['#2b211d', '#4a3a32', '#6d6660', '#241a15', '#3a2c22'], arriba: ['#804235', '#5a4a72', '#39695f', '#a5803c', '#6f3a4d'], abajo: ['#423950', '#3a3a3e', '#4a4038', '#2f3b4c', '#5a3a35'], extra: ['#49978e', '#c4553a', '#5a7ab0', '#d0a24a', '#8fa05a'] },
  // Los de un mismo colegio van iguales: cada colegio, su color.
  colegiala: { piel: PIEL, pelo: NEGRO, arriba: ['#7f2834', '#2b3f63', '#2f5a48', '#7f2834', '#4a4a52'], abajo: ['#34445b', '#4a3038', '#3a4a40', '#34445b', '#5a3a35'], extra: ['#c49340', '#a83a2c', '#5a7ab0', '#6a4a6e', '#49978e'] },
  colegial: { piel: PIEL, pelo: NEGRO, arriba: ['#7f2834', '#2b3f63', '#2f5a48', '#344563', '#4a4a52'], abajo: ['#646365', '#55565c', '#4a4c55', '#646365', '#3a3d48'], extra: ['#933f3e', '#33425c', '#c98f36', '#2f6b62', '#22262c'] },
  obrero: { piel: PIEL, pelo: NEGRO, arriba: ['#385566', '#5a5a52', '#6a4a3a', '#3d4a63', '#4a5a42'], abajo: ['#544e49', '#4a5a72', '#3a3a3e', '#5f5648', '#2b3648'], extra: ['#d76c23', '#d9b02c', '#d76c23', '#c9d23a', '#d76c23'] },
  ejecutiva: { piel: PIEL, pelo: ['#3a221d', '#241a15', '#523527', '#8a6a4a', '#1e1815'], arriba: ['#534359', '#2f3b4c', '#7d6a5a', '#3a3a40', '#6f3a3f'], abajo: ['#473e56', '#2b3648', '#4a4038', '#2b2b30', '#3a2a30'], extra: ['#c6483e', '#d8b46a', '#5f9a94', '#b98aa0', '#e0d5bd'] },
  domiciliario: { piel: PIEL, pelo: NEGRO, arriba: ['#c68c25', '#b8452f', '#2f7a6a', '#3a5a8a', '#4a4a50'], abajo: ['#252f3e', '#2a2a2e', '#3a3f48', '#252f3e', '#33302c'], extra: ['#147676', '#c4452c', '#d08a24', '#2f5a9a', '#5a3a6a'] },
  reciclador: { piel: PIEL, pelo: ['#251e1a', '#57514c', '#3a2c22', '#6d6660', '#241a15'], arriba: ['#4c6a5b', '#6a5a42', '#4a5578', '#7a4a3a', '#5a5a5e'], abajo: ['#34343d', '#4a4438', '#2f3b4c', '#3f3a36', '#34343d'], extra: ['#924738', '#c98f36', '#2f6b7a', '#7a7a42', '#a83a2c'] },
  abuela: { piel: PIEL, pelo: CANAS, arriba: ['#8b4157', '#5a6a8a', '#7a5a3a', '#4f7a6a', '#8a6a9a'], abajo: ['#354841', '#4a3a42', '#3a3f4f', '#4f4438', '#2f3a48'], extra: ['#dbbb7c', '#c4553a', '#6f9a8a', '#d8cdbd', '#a87a9a'] },
  rapera: { piel: PIEL, pelo: ['#211817', '#3a2220', '#241a15', '#5a2f3a', '#1e1815'], arriba: ['#4d3d6a', '#a5562c', '#2f5a5a', '#6a2f3f', '#3a4a2f'], abajo: ['#2b3449', '#3a3a3e', '#4a4a3a', '#22262c', '#4a5a72'], extra: ['#d68759', '#d9c02c', '#5fb0a0', '#c4452c', '#d8cdbd'] },
  roquero: { piel: PIEL, pelo: ['#241d1a', '#1a1614', '#4a3324', '#2b211b', '#5a3a28'], arriba: ['#28272b', '#33282a', '#2a2f2c', '#28272b', '#3a3230'], abajo: ['#353741', '#22262c', '#2b3648', '#353741', '#2a2a2e'], extra: ['#9c372a', '#7a7a7e', '#5a4a72', '#b9ab92', '#9c372a'] },
  // Azules y rojos: la ciudad se reparte entre las dos.
  hincha: { piel: PIEL, pelo: NEGRO, arriba: ['#2b5096', '#b22c2c', '#2b5096', '#b22c2c', '#2b5096'], abajo: ['#3c4049', '#2b3648', '#4a5a72', '#33302c', '#2b2b30'], extra: ['#efd79d', '#f0ead8', '#f0ead8', '#efd79d', '#c9c2b0'] },
  deportista: { piel: PIEL, pelo: ['#301f1b', '#241a15', '#4a3324', '#523527', '#1e1815'], arriba: ['#d55946', '#2f8a8a', '#d0a02c', '#5a6ab0', '#6aa04a'], abajo: ['#313b48', '#2a2a2e', '#3a2f48', '#2b3648', '#22262c'], extra: ['#83baba', '#e0d5bd', '#d68759', '#c9d23a', '#b98aa0'] },
  madre: { piel: PIEL, pelo: ['#261a19', '#3a2c22', '#4a2c1c', '#1e1815', '#523527'], arriba: ['#86744d', '#6a4a5a', '#4f7a6a', '#a04a35', '#5a6a8a'], abajo: ['#423938', '#2b3648', '#4a5a72', '#3a3a3e', '#4a4038'], extra: ['#42767b', '#c98f36', '#a87a9a', '#d8cdbd', '#7a8a4a'] },
  campesino: { piel: CURTIDA, pelo: ['#44342c', '#57514c', '#8a827a', '#2b211b', '#6d6660'], arriba: ['#684237', '#5a5a56', '#4a4038', '#7a6a52', '#3f4a42'], abajo: ['#36423c', '#3a3a3e', '#4a4438', '#2f3b4c', '#36423c'], extra: ['#796453', '#a83a2c', '#4f6f5a', '#5a5046', '#8a6a3a'] },
};
const ORDEN: Ropa[] = ['piel', 'arriba', 'abajo', 'pelo', 'extra'];

const v3 = (v: readonly number[]) => `vec3(${v.map((n) => n.toFixed(5)).join(', ')})`;
/** El mismo esqueleto de `gestos.ts`, punto por punto: cada vértice sigue las articulaciones que le tocan. */
const GESTO = `attribute vec4 dato, propio, hueso, gesto; uniform highp sampler2D uPosturas;
  vec4 junta(int k){ return texelFetch(uPosturas, ivec2(k, int(gesto.x + .5)), 0); }
  void doblar(inout vec3 p, inout vec3 n, float eje, float a){ float c = cos(a), s = sin(a); p.y -= eje; p.yz = vec2(p.y * c - p.z * s, p.y * s + p.z * c); p.y += eje; n.yz = vec2(n.y * c - n.z * s, n.y * s + n.z * c); }
  void girar(inout vec3 p, inout vec3 n, float a){ float c = cos(a), s = sin(a); p.xz = vec2(p.x * c + p.z * s, -p.x * s + p.z * c); n.xz = vec2(n.x * c + n.z * s, -n.x * s + n.z * c); }
  void ladear(inout vec3 p, inout vec3 n, vec2 o, float a){ float c = cos(a), s = sin(a); vec2 q = p.xy - o; p.xy = vec2(q.x * c - q.y * s, q.x * s + q.y * c) + o; n.xy = vec2(n.x * c - n.y * s, n.x * s + n.y * c); }
  vec3 vuelta(vec3 v, vec3 d, float a){ float c = cos(a); return v * c + cross(d, v) * sin(a) + d * dot(d, v) * (1. - c); }
  void torcer(inout vec3 p, inout vec3 n, vec3 o, vec3 d, float a){ p = vuelta(p - o, d, a) + o; n = vuelta(n, d, a); }
  void mover(inout vec3 p, inout vec3 n){
    float clase = floor(hueso.x * 3. + .5), lado = hueso.y, s = lado < 0. ? -1. : 1., alto = position.y, rig = step(.5, dato.y); vec3 m = vec3(s, 1., 1.); vec4 tronco = junta(4), raiz = junta(8), fin = junta(9);
    if (clase == 1.) { vec4 a = mix(junta(3), junta(2), lado * .5 + .5), pies = junta(7); float w = hueso.z;
      doblar(p, n, .075, (lado < 0. ? pies.y : pies.x) * smoothstep(.15, .06, alto) * step(.2, hueso.w)); doblar(p, n, .5, -a.w * hueso.w); { vec3 o = vec3(lado * .095, .92, 0.); torcer(p, n, o, vec3(0., -1., 0.), a.z * lado * w); } doblar(p, n, .92, a.x * w); ladear(p, n, vec2(s * .095, .92), a.y * lado * w); }
    if (clase == 2.) { vec4 a = mix(junta(1), junta(0), lado * .5 + .5), q = junta(6); vec2 mano = lado < 0. ? q.zw : q.xy; float w = hueso.z, cierra = lado < 0. ? fin.y : fin.x;
      ladear(p, n, ${v3(NUDILLO)}.xy * m.xy, -cierra * .9 * s * smoothstep(.832, .772, alto) * hueso.w * (1. - rig)); ladear(p, n, ${v3(MUNECA)}.xy * m.xy, -mano.x * s * max(rig, smoothstep(.94, .885, alto)) * hueso.w);
      torcer(p, n, ${v3(CODO)} * m, ${v3(CUBITO)} * m, mano.y * s * max(rig, smoothstep(1.12, .93, alto)) * hueso.w); doblar(p, n, 1.14, a.w * hueso.w);
      torcer(p, n, ${v3(HOMBRO)} * m, ${v3(HUMERO)} * m, a.z * lado * w * max(rig, smoothstep(1.37, 1.17, alto))); doblar(p, n, 1.405, a.x * w); ladear(p, n, vec2(s * .163, 1.405), a.y * lado * w); p.y += junta(7).z * w; }
    if (clase == 3.) { vec4 c = junta(5); float w = hueso.z; ladear(p, n, vec2(0., 1.49), -c.z * w); doblar(p, n, 1.49, -c.x * w); girar(p, n, -c.y * w); p.z -= junta(7).w * w; }
    if (clase != 1.) { float brazo = clase == 2. ? hueso.z : rig, w = max(brazo, smoothstep(.85, 1.1, alto)); p.z -= fin.z * smoothstep(1.08, 1.24, alto) * smoothstep(1.44, 1.32, alto) * step(p.z, 0.) * (1. - brazo);
      girar(p, n, -tronco.z * max(brazo, smoothstep(.95, 1.32, alto))); ladear(p, n, vec2(0., .92), -tronco.y * w); doblar(p, n, .92, -tronco.x * w); }
    p.xy += raiz.zy; if (raiz.x != 0.) doblar(p, n, 0., -raiz.x);
  }`;
/** Las posturas de todos, en una sola imagen: una fila por persona. La primera es la de quien no se mueve. */
const FILAS = 1400, FIJAS = 120;
class Posturas {
  readonly datos = new Float32Array(CANALES * FILAS); readonly imagen = new THREE.DataTexture(this.datos, CANALES / 4, FILAS, THREE.RGBAFormat, THREE.FloatType); private fijas = 1; private turno = FIJAS; readonly uniforme = { value: this.imagen };
  constructor() { this.imagen.needsUpdate = true; }
  /** Filas que se quedan con su dueño. */
  aparta(n: number) { if (this.fijas + n > FIJAS) throw new Error('No caben más posturas fijas'); const i = this.fijas; this.fijas += n; return i; }
  fila(i: number) { return this.datos.subarray(i * CANALES, (i + 1) * CANALES); }
  /** Fila prestada por un cuadro; devuelve 0 si ya no hay. */
  presta() { return this.turno < FILAS ? this.turno++ : 0; }
  empezar() { this.turno = FIJAS; } subir() { this.imagen.needsUpdate = true; }
}
const posturas = new Posturas();
/** Tela y piel pintadas: sombra de color, pincelada y un filo de sol. */
function tela(pinta: Pinta, base: Record<Ropa, string[]>, medias?: string, foco = { value: 0 }) {
  const material = new THREE.MeshLambertMaterial(), ropa = ORDEN.flatMap((r) => { const v = pinta[r] ?? base[r], l = Array.isArray(v) ? v : [v]; return Array.from({ length: 5 }, (_, i) => new THREE.Color(l[i % l.length])); });
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, air, { uRopa: { value: ropa }, uPosturas: posturas.uniforme, uFoco: foco, uMedias: { value: medias ? new THREE.Color(medias) : new THREE.Color(-1, 0, 0) } });
    shader.vertexShader = shader.vertexShader.replace('#include <common>', `#include <common>\nuniform float uTime; uniform vec3 uRopa[25], uMedias; varying vec3 vTela, vPierna; varying vec4 vTrazo, vCorte; varying float vAdentro, vLuce;\n${GESTO}`)
      .replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nvec3 puesto = position; /* De pantaloneta: de la rodilla para abajo la pierna se adelgaza. */ if (uMedias.r >= 0. && int(propio.a * 255. + .5) == 2) puesto.xz = mix(puesto.xz, vec2(sign(position.x) * .1, .0), .3 * smoothstep(.6, .55, position.y)); mover(puesto, objectNormal);')
      .replace('#include <begin_vertex>', `vec3 transformed = puesto; { int prenda = int(propio.a * 255. + .5), azar = int(fract(gesto.w * (float(prenda) * 7.31 + 3.17) + float(prenda) * .37) * 4.999); vTela = prenda > 4 ? pow(propio.rgb, vec3(2.2)) : uRopa[prenda * 5 + azar] * propio.rgb; vPierna = uRopa[int(fract(gesto.w * 3.17) * 4.999)]; vTrazo = vec4(uv, dato.r, float(prenda)); vCorte = vec4(position, hueso.x * 3.); vAdentro = step(1., gesto.w); vLuce = step(.5, dato.y) * step(abs(dato.w * 255. - 14.), .5); }`);
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uMedias; uniform float uFoco; varying vec3 vTela, vPierna; varying vec4 vTrazo, vCorte; varying float vAdentro, vLuce;\n  float costura(float d, float w, float px){ return (1. - smoothstep(w, w + px, abs(d))) * min(1., 1.6 * w / px); }')
      .replace('#include <color_fragment>', `#include <color_fragment>
        { bool piel = vTrazo.w < .5 || vTrazo.w > 4.5, cuero = vTrazo.w < .5; float ao = vTrazo.z; vec3 R = vCorte.xyz, c = vTela; float cl = floor(vCorte.w + .5), ax = abs(R.x), lado = R.x < 0. ? -1. : 1., px = max(fwidth(R.y) + fwidth(R.x) * .5, 1e-4);
          if (uMedias.r >= 0. && vTrazo.w > 1.5 && vTrazo.w < 2.5 && R.y < .585) { if (R.y > .4) { c = vPierna; piel = cuero = true; } else c = uMedias; }
          float brocha = grano(vTrazo.xy * vec2(1.3, .9) + R.y * .35).g, fino = grano(vTrazo.xy * vec2(6., 4.) + .3).g;
          if (cuero) { c *= .96 + .08 * brocha;
            // Como se pinta un retrato: frente dorada, franja de las mejillas rosada, mandíbula fría. Los nudillos, rosados.
            if (cl > 2.5) c *= mix(mix(vec3(.95, .955, .985), vec3(1.05, .955, .935), smoothstep(1.555, 1.592, R.y)), vec3(1.025, 1.005, .955), smoothstep(1.64, 1.672, R.y));
            else if (cl > 1.5) c *= mix(vec3(1.), vec3(1.05, .93, .9), smoothstep(.85, .815, R.y) * smoothstep(.765, .8, R.y)); }
          else if (piel) c *= .95 + .1 * brocha;
          else if (vTrazo.w > 2.5 && vTrazo.w < 3.5) c *= .74 + .38 * smoothstep(.3, .72, brocha) + .16 * fino;
          else { float cerca = smoothstep(.012, .003, px), talle = step(cl, .5) + step(1.5, cl) * step(cl, 2.5) * step(ax, .17);
            // Dobleces pintados: bajan de la axila al ombligo, se amontonan en el codo, la rodilla y el tobillo.
            vec2 cae = cl > .5 && cl < 1.5 ? vec2(R.z * 1.1 + ax * .6, R.y * 2.6 + R.z * 1.8) : ax > .19 ? vec2(R.z * 1.2, R.y * 3.1 + R.z * 2.2 * lado) : vec2(R.x * .9 + R.y * .5 * lado, R.y * 2.1 - ax * 2.6);
            float junto = cl > .5 && cl < 1.5 ? .35 + .65 * max(smoothstep(.12, .0, abs(R.y - .52)), smoothstep(.26, .12, R.y)) : ax > .19 ? .4 + .6 * smoothstep(.13, .0, abs(R.y - 1.14)) : .45 + .55 * smoothstep(1.02, .92, R.y);
            float onda = grano(cae).g, hondo = smoothstep(.56, .46, onda), cresta = smoothstep(.56, .66, onda);
            c *= .93 + .12 * brocha + .05 * fino; c *= 1. - .2 * hondo * junto; c = mix(c, c * vec3(1.16, 1.1, 1.), cresta * junto * .7);
            float hilo = 0.;
            if (vTrazo.w > .5 && vTrazo.w < 1.5) { hilo = max(hilo, costura(R.y - .902, .0011, px)); hilo = max(hilo, costura(ax - .021, .0011, px) * step(R.z, -.02) * talle); hilo = max(hilo, costura(R.y - .945, .0011, px) * step(.2, ax)); }
            if (cl > .5 && cl < 1.5) { hilo = max(hilo, costura(R.z - .004, .0013, px) * step(.112, ax)); hilo = max(hilo, costura(R.y - .096, .0011, px)); c *= 1. + .16 * smoothstep(.09, .0, abs(R.z + .06)) * smoothstep(.34, .6, R.y) * smoothstep(.5, .7, brocha + .1); }
            c *= 1. - .34 * hilo * cerca; }
          c = mix(c, c * vec3(1.06, 1.01, .94), smoothstep(.45, .8, brocha) * .4);
          if (!cuero) c = mix(vec3(dot(c, vec3(.3, .59, .11))), c, .8); // la ropa se usa y se lava: nada de color de juguete
          // La sombra propia no es gris: se va hacia el violeta y en la piel hacia el rojo.
          diffuseColor.rgb = c * mix(cuero ? vec3(.58, .35, .31) : piel ? vec3(.46, .3, .3) : vec3(.3, .22, .34), vec3(1.), smoothstep(.1, .9, ao)); }`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        { vec3 N = normalize(vNormal); float filo = pow(1. - max(dot(N, normalize(vViewPosition)), 0.), 3.2), arriba = .5 + .5 * dot(N, (viewMatrix * vec4(0., 1., 0., 0.)).xyz); totalEmissiveRadiance += mix(uHaze, uSunTone, .6) * diffuseColor.rgb * filo * (.25 + .75 * arriba) * mix(.85, .16, uDark);
          // Bajo techo alumbran las lámparas del cuarto.
          totalEmissiveRadiance += diffuseColor.rgb * vec3(1., .7, .4) * vAdentro * (.12 + .5 * arriba * arriba) + diffuseColor.rgb * vec3(1., .96, .86) * uFoco * (.3 + .55 * arriba); totalEmissiveRadiance += vTela * vLuce * (.35 + .9 * uDark); }`);
  };
  material.customProgramCacheKey = () => 'gente'; dress(material); return material;
}
let bulto: THREE.MeshDepthMaterial | undefined;
/** La sombra también camina. */
function sombra() {
  if (bulto) return bulto; bulto = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
  bulto.onBeforeCompile = (shader) => { shader.uniforms.uPosturas = posturas.uniforme; shader.vertexShader = shader.vertexShader.replace('#include <common>', `#include <common>\n${GESTO}`).replace('#include <begin_vertex>', 'vec3 transformed = position, nada = vec3(0.); mover(transformed, nada);'); };
  bulto.customProgramCacheKey = () => 'gente'; return bulto;
}

type Asiento = { hip: number; lean: number; /** Dónde quedan los puños: alto y adelante, en metros desde el piso y desde el centro. */ manos: [number, number]; pedal: number };
/** Acomoda a alguien en una bici o una moto: dobla cada miembro hasta que alcanza el pedal y el manubrio. */
function montar(forma: THREE.BufferGeometry, { hip, lean, manos, pedal }: Asiento) {
  const g = forma.clone(), pos = g.getAttribute('position') as THREE.BufferAttribute, nor = g.getAttribute('normal'), hue = g.getAttribute('hueso'), P = new Float32Array(pos.count * 3), N = new Float32Array(pos.count * 3), L = Math.atan(lean), suave = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  const alcanzar = (dy: number, dz: number, a: number, b: number) => { const d = Math.min(a + b - 0.004, Math.hypot(dy, dz)); return { hacia: Math.atan2(-dz, -dy), abre: Math.acos(Math.max(-1, Math.min(1, (a * a + d * d - b * b) / (2 * a * d)))), dobla: Math.PI - Math.acos(Math.max(-1, Math.min(1, (a * a + b * b - d * d) / (2 * a * b)))) }; };
  const pierna = [-1, 1].map((s) => { const r = alcanzar(pedal + s * 0.09 + 0.08 - hip, -0.13, 0.42, 0.42); return { a: r.hacia + r.abre, k: r.dobla }; }), hy = 0.485 * Math.cos(L), hz = -0.485 * Math.sin(L), brazo = (() => { const r = alcanzar(manos[0] - hip - hy, -manos[1] - hz, 0.265, 0.345); return { a: r.hacia - r.abre + L, k: -r.dobla }; })();
  const v = { y: 0, z: 0, ny: 0, nz: 0 }, doblar = (eje: number, a: number) => { const c = Math.cos(a), s = Math.sin(a), y = v.y - eje; [v.y, v.z] = [y * c - v.z * s + eje, y * s + v.z * c]; [v.ny, v.nz] = [v.ny * c - v.nz * s, v.ny * s + v.nz * c]; };
  for (let i = 0; i < pos.count; i++) {
    const clase = Math.round(hue.getX(i) * 3), lado = hue.getY(i), y0 = pos.getY(i); Object.assign(v, { y: y0, z: pos.getZ(i), ny: nor.getY(i), nz: nor.getZ(i) });
    if (clase === 1) { const p = pierna[lado > 0 ? 1 : 0]; doblar(0.5, -p.k * hue.getW(i)); doblar(0.92, p.a * hue.getZ(i)); }
    else { if (clase === 2) { doblar(1.14, -brazo.k * hue.getW(i)); doblar(1.405, brazo.a * hue.getZ(i)); } if (clase === 3) doblar(1.49, L * 0.8 * hue.getZ(i)); /* El brazo va con el torso aunque la mano cuelgue por debajo de la cadera. */ doblar(0.92, -L * Math.max(clase === 2 ? hue.getZ(i) : 0, suave(0.84, 1.04, y0))); }
    P.set([pos.getX(i), v.y - 0.92 + hip, v.z], i * 3); N.set([nor.getX(i), v.ny, v.nz], i * 3);
  }
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('hueso', new THREE.BufferAttribute(new Float32Array(pos.count * 4), 4)); return g;
}

/** Lo que hace alguien suelto cuando nadie le dice nada. */
const ESPERANDO: Accion = { lista: ['descanso', 'bolsillos', 'descanso', 'media_jarra'], cambia: 16 };
/** Varias copias de una misma persona con un nivel de detalle. */
export class People {
  readonly mesh: THREE.InstancedMesh; private gesto: THREE.InstancedBufferAttribute; private propias = 0;
  /** `prestadas`: las filas de postura las reparte quien la usa. */
  constructor(quien: Quien, readonly room = 1, { pinta = {}, nivel = 'a', asiento, bronce, medias, foco, prestadas = false }: { /** Cuánto lo alumbran los reflectores. */ foco?: { value: number }; pinta?: Pinta; /** De pantaloneta y con medias de este color. */ medias?: string; nivel?: Nivel; asiento?: Asiento; bronce?: string; prestadas?: boolean } = {}, material?: THREE.Material) {
    const f = formas.get(quien); if (!f) throw new Error(`Falta cargar a «${quien}»`); const g = asiento ? montar(f[nivel], asiento) : f[nivel].clone();
    if (bronce) { const p = g.getAttribute('propio'), a = new Uint8Array(p.count * 4).fill(255); for (let i = 0; i < p.count; i++) a[i * 4 + 3] = 1; g.setAttribute('propio', new THREE.BufferAttribute(a, 4, true)); pinta = { arriba: bronce }; }
    this.gesto = new THREE.InstancedBufferAttribute(new Float32Array(room * 4), 4).setUsage(THREE.DynamicDrawUsage) as THREE.InstancedBufferAttribute; g.setAttribute('gesto', this.gesto); if (!prestadas && !asiento) this.propias = posturas.aparta(room);
    this.mesh = new THREE.InstancedMesh(g, material ?? tela(pinta, PINTAS[quien], medias, foco), room); this.mesh.name = `gente ${quien}`; this.mesh.customDepthMaterial = sombra(); this.mesh.frustumCulled = false; this.mesh.castShadow = this.mesh.receiveShadow = true; const m = new THREE.Matrix4(); for (let i = 0; i < room; i++) this.mesh.setMatrixAt(i, m);
  }
  /** La copia `i` sigue la postura de esa fila. */
  sigue(i: number, fila: number, suerte: number) { this.gesto.setXYZW(i, fila, 0, 0, suerte); this.gesto.needsUpdate = true; }
  /** Da un paso: `fase` es el ángulo del paso y `fuerza` va de 0, quieto, a 1.5, trotando. */
  step(i: number, fase: number, fuerza: number, accion: Accion = ESPERANDO, suerte = 0.5) { if (this.propias) { posar(posturas.fila(this.propias + i), accion, air.uTime.value, suerte, fase, fuerza); posturas.subir(); } this.sigue(i, this.propias ? this.propias + i : 0, suerte); }
}

const HASTA: Record<Nivel, number> = { a: 11, b: 38, c: 1e9 }, CUPO: Record<Nivel, number> = { a: 14, b: 40, c: 60 };
/** Una persona del reparto en sus tres niveles; cada copia cae en el que le toca por distancia. */
class Papel {
  readonly niveles: Record<Nivel, People>; private n: Record<Nivel, number> = { a: 0, b: 0, c: 0 };
  constructor(quien: Quien, grupo: THREE.Group) { const m = tela({}, PINTAS[quien]); this.niveles = { a: new People(quien, CUPO.a, { nivel: 'a', prestadas: true }, m), b: new People(quien, CUPO.b, { nivel: 'b', prestadas: true }, m), c: new People(quien, CUPO.c, { nivel: 'c', prestadas: true }, m) }; for (const p of Object.values(this.niveles)) grupo.add(p.mesh); }
  poner(m: THREE.Matrix4, lejos: number, fila: number, suerte: number) {
    for (const k of ['a', 'b', 'c'] as const) if (lejos < HASTA[k] && this.n[k] < CUPO[k]) { const i = this.n[k]++; this.niveles[k].mesh.setMatrixAt(i, m); this.niveles[k].sigue(i, fila, suerte); return; }
  }
  cerrar() { for (const k of ['a', 'b', 'c'] as const) { const { mesh } = this.niveles[k]; mesh.count = this.n[k]; mesh.visible = this.n[k] > 0; mesh.instanceMatrix.needsUpdate = true; this.n[k] = 0; } }
}
/** Hasta dónde se alcanza a ver lo que cada quien trae en la mano. */
const SE_VE = 34, CUANTAS = 48;
/** Vasos, celulares, periódicos: siguen el mismo hueso de la mano que los lleva. */
class Cosas {
  private mallas = new Map<string, { malla: THREE.InstancedMesh; gesto: THREE.InstancedBufferAttribute; n: number }>(); private material = tela({}, PINTAS.estudiante);
  constructor(private grupo: THREE.Group) {}
  private hacer(que: Enser, zurda: boolean) {
    const f = formas.get(`mano_${que}`); if (!f) return undefined; const g = f.a.clone();
    // En la mano izquierda va la misma cosa vista en el espejo.
    if (zurda) { for (const k of ['position', 'normal', 'hueso']) { const a = g.getAttribute(k).clone() as THREE.BufferAttribute, eje = k === 'hueso' ? 1 : 0; for (let i = 0; i < a.count; i++) a.setComponent(i, eje, -a.getComponent(i, eje)); g.setAttribute(k, a); } const ix = g.index!.clone(); for (let i = 0; i < ix.count; i += 3) { const q = ix.getX(i); ix.setX(i, ix.getX(i + 1)); ix.setX(i + 1, q); } g.setIndex(ix); }
    const gesto = new THREE.InstancedBufferAttribute(new Float32Array(CUANTAS * 4), 4).setUsage(THREE.DynamicDrawUsage) as THREE.InstancedBufferAttribute; g.setAttribute('gesto', gesto); const malla = new THREE.InstancedMesh(g, this.material, CUANTAS); malla.name = `en la mano ${que}`; malla.customDepthMaterial = sombra(); malla.frustumCulled = false; malla.castShadow = malla.receiveShadow = true; this.grupo.add(malla); return { malla, gesto, n: 0 };
  }
  poner(que: Enser, zurda: boolean, m: THREE.Matrix4, fila: number, suerte: number) { const k = que + (zurda ? '<' : '>'); let c = this.mallas.get(k); if (!c) { c = this.hacer(que, zurda); if (!c) return; this.mallas.set(k, c); } if (c.n >= CUANTAS) return; c.malla.setMatrixAt(c.n, m); c.gesto.setXYZW(c.n++, fila, 0, 0, suerte); }
  cerrar() { for (const c of this.mallas.values()) { c.malla.count = c.n; c.malla.visible = c.n > 0; c.malla.instanceMatrix.needsUpdate = c.gesto.needsUpdate = true; c.n = 0; } }
}

/** Alguien que da vueltas; `perros` van adelante, cada uno con su lugar, y `solo` es un perro sin dueño a la vista. */
type Paseo = { /** Cuánto se corre hacia un lado para dar paso, y cuánto lleva esperando. */ quite?: number; espera?: number; path: Path; at: number; way: 1 | -1; /** Le da la vuelta a una manzana. */ anden?: boolean; speed: number; id: number; lane: number; quien: Quien; trota: boolean; perros: { raza: Raza; adelante: number; lado: number }[]; solo: boolean; accion: Accion; /** Con quién va, y a qué lado. */ junto?: { quien: Quien; lado: number; accion: Accion }; /** Cuánto falta para volver a andar, o para detenerse un momento. */ pausa: number; para: number; /** De 0, quieto, a 1, a su paso. */ paso: number };
type Reparto = Partial<Record<Quien, number>>;
/** Quién camina por cada clase de barrio, con su peso. */
const POR_BARRIO: Record<string, Reparto> = {
  oficina: { oficinista: 4, ejecutiva: 4, universitaria: 2, estudiante: 2, domiciliario: 1.5, senora: 1, roquero: 0.6, artista: 0.8, madre: 0.6, abuelo: 0.6, celador: 0.4, obrero: 0.7, reciclador: 0.3 },
  viejo: { estudiante: 2.5, universitaria: 2.5, artista: 2, rapera: 1.3, roquero: 1.2, abuelo: 1.3, senora: 1.2, ejecutiva: 0.8, oficinista: 1, colegial: 0.8, colegiala: 0.8, reciclador: 0.4, abuela: 0.8, campesino: 0.3, madre: 0.6 },
  popular: { senora: 1.6, abuela: 1.4, colegial: 1.8, colegiala: 1.8, madre: 1.5, obrero: 1.7, hincha: 1.5, estudiante: 1.4, universitaria: 1.2, abuelo: 1.2, rapera: 1.1, reciclador: 0.8, domiciliario: 1, oficinista: 0.8, campesino: 0.4, vendedora: 0.6 },
  casa: { senora: 1.4, abuela: 1.4, abuelo: 1.4, madre: 1.4, colegial: 1.2, colegiala: 1.2, universitaria: 1.6, estudiante: 1.6, deportista: 1.2, ejecutiva: 1.2, oficinista: 1.2, domiciliario: 1.1, roquero: 0.7, artista: 0.9, hincha: 0.6, obrero: 0.5 },
  parque: { deportista: 3.2, madre: 1.7, abuelo: 1.4, abuela: 1.1, universitaria: 1.8, estudiante: 1.8, colegial: 1, colegiala: 1, senora: 1, artista: 0.8, rapera: 0.8, hincha: 0.7, roquero: 0.5 },
  pueblo: { campesino: 3, senora: 1.5, abuela: 1.5, abuelo: 1.5, colegial: 1, colegiala: 1, madre: 1, estudiante: 0.8, obrero: 1 },
};
const COMO: Record<string, string> = { torres: 'oficina', oficinas: 'oficina', comercio: 'casa', republicano: 'viejo', colonial: 'viejo', campus: 'viejo', popular: 'popular', ladera: 'popular', bodega: 'popular', pueblo: 'pueblo' };
const sorteo = (r: Reparto, k: number): Quien => { const l = Object.entries(r) as [Quien, number][]; let q = k * l.reduce((a, [, v]) => a + v, 0); for (const [n, v] of l) if ((q -= v) <= 0) return n; return l[0][0]; };
/** Estatura de cada quien frente al modelo y cuántos se recogen cuando cae la noche. */
const TALLA: Partial<Record<Quien, number>> = { colegial: 0.83, colegiala: 0.82, abuela: 0.9, senora: 0.94, vendedora: 0.93, madre: 0.95, campesino: 0.95, ejecutiva: 0.98, rapera: 0.96, abuelo: 0.96 };
const SE_RECOGE: Partial<Record<Quien, number>> = { colegial: 1, colegiala: 1, abuela: 0.9, abuelo: 0.75, madre: 0.85, obrero: 0.8, campesino: 0.85, vendedora: 0.6, senora: 0.6, deportista: 0.45, domiciliario: 0.05, celador: 0 };
const TODOS: Reparto = { ...POR_BARRIO.casa };
const LENTOS = new Set<Quien>(['abuelo', 'abuela', 'campesino', 'reciclador']), CON: Partial<Record<Quien, Quien[]>> = { estudiante: ['universitaria', 'universitaria', 'rapera', 'artista', 'estudiante'], universitaria: ['universitaria', 'estudiante', 'artista', 'roquero'], colegial: ['colegiala', 'colegial'], colegiala: ['colegiala', 'colegiala', 'colegial'], senora: ['abuela', 'colegial', 'colegiala', 'senora'], abuela: ['abuelo', 'senora', 'colegiala'], abuelo: ['abuela', 'colegial'], oficinista: ['ejecutiva', 'oficinista'], ejecutiva: ['oficinista', 'ejecutiva'], hincha: ['hincha', 'hincha'], roquero: ['universitaria', 'roquero'], rapera: ['rapera', 'estudiante'], obrero: ['obrero'], artista: ['universitaria'], campesino: ['senora'] };
/** Transeúntes que dan la vuelta a su manzana por el andén, y quienes se quedan en su sitio. */
export class Crowd {
  /** Quienes están a unos pasos de quien juega: círculos x, y, radio. */ readonly cuerpos: [number, number, number][] = []; alcance = 9;
  readonly group = new THREE.Group(); private papeles = new Map<Quien, Papel>(); private cosas = new Cosas(this.group); private pisadas = new Sombritas(220, 0.55); private sienta = false; private dicho = new WeakMap<Quieto, Accion>(); private walks = new Map<string, Paseo[]>(); private live: Paseo[] = []; private last = new THREE.Vector2(9e9, 9e9); private id = 0; /** Cuánta gente hay a menos de 30 m. */ cerca = 0;
  /** `piso` dice cuánto sube el andén sobre el terreno. */
  constructor(private plan: Plan, amount: number, private piso: (x: number, y: number, anden?: boolean) => number, readonly fauna?: Fauna) {
    if (fauna) this.group.add(fauna.grupo); this.group.add(this.pisadas.mesh);
    const next = seeded(90), busy: Record<string, number> = { torres: 2.2, comercio: 2.4, colonial: 1.6, republicano: 1.8, popular: 1.5, ladera: 1.3 }, propia = (p: Point) => plan.cuadras.some((q) => inside(p, q.contorno));
    for (const b of plan.blocks) {
      const ring = b.rings[0], c = centroid(ring), teja = esDeTeja(plan.districts[b.district].tipologia), tipo = plan.districts[b.district].tipologia, tienda = tipo === 'comercio'; if (propia(c)) continue; const loop: Ring = [...ring, ring[0]].map(([x, y]) => { const d = Math.hypot(c[0] - x, c[1] - y) || 1, k = Math.min(teja ? 0.8 : tienda ? 1.38 : 1.5, d * 0.2) / d; return [x + (c[0] - x) * k, y + (c[1] - y) * k]; }), path = new Path(loop), n = Math.floor((path.length / 46) * amount * (busy[plan.districts[b.district].tipologia] ?? 1) * (0.5 + next()));
      for (let i = 0; i < n; i++) this.pasear(path, c, next, (next() - 0.5) * (teja || tienda ? 0.5 : 1.1), COMO[tipo] ?? 'casa', true);
    }
    this.strolls((line, n, donde) => { const c = centroid(line); if (propia(c)) return; const path = new Path(line); for (let i = 0; i < n; i++) this.pasear(path, c, next, 0, donde); });
  }
  private pasear(path: Path, c: Point, next: () => number, lane = 0, donde = 'viejo', anden = false) {
    const key = `${Math.floor(c[0] / 80)},${Math.floor(c[1] / 80)}`, id = this.id++, at = next() * path.length, way = next() < 0.5 ? 1 : -1, speed = 0.85 + next() * 0.6, k = (n: number) => { const s = Math.sin(id * 91.7 + n * 37.3) * 43758.5453; return s - Math.floor(s); };
    let quien = sorteo(POR_BARRIO[donde], k(1)); const trota = quien === 'deportista' && k(2) < 0.62, perros: Paseo['perros'] = [], raza = (n: number): Raza => (k(n) < 0.42 ? 'perro_criollo' : k(n) < 0.74 ? 'perro_chiquito' : 'perro_grande'), solo = (donde === 'popular' || donde === 'pueblo') && k(3) < 0.07;
    if (solo) perros.push({ raza: 'perro_criollo', adelante: 0, lado: 0 });
    // Quien pasea los perros de la cuadra: cuatro o cinco correas en una mano.
    else if ((donde === 'casa' || donde === 'parque') && k(4) < 0.022) { quien = k(5) < 0.5 ? 'estudiante' : 'universitaria'; for (let i = 0, n = 4 + Math.round(k(6)); i < n; i++) perros.push({ raza: raza(7 + i), adelante: 0.75 + k(12 + i) * 0.75, lado: (i - (n - 1) / 2) * 0.36 }); }
    else if (['senora', 'abuelo', 'universitaria', 'estudiante', 'artista', 'reciclador', 'deportista', 'abuela'].includes(quien) && k(4) > (quien === 'reciclador' ? 0.55 : donde === 'parque' ? 0.8 : 0.93)) perros.push({ raza: quien === 'reciclador' ? 'perro_criollo' : raza(8), adelante: 0.7 + k(9) * 0.4, lado: 0.34 });
    (this.walks.get(key) ?? this.walks.set(key, []).get(key)!).push({ path, at, way, anden, speed: trota ? 2.5 + k(10) * 0.5 : perros.length ? Math.min(1.15, speed) : LENTOS.has(quien) ? speed * 0.72 : speed, id, lane, quien, trota, perros, solo, accion: trota ? ESPERANDO : andando(quien, k(20), perros.length > 0), junto: trota || perros.length ? undefined : this.acompanar(quien, donde, k), pausa: 0, para: 12 + k(21) * 60, paso: 1 });
  }
  /** Hay quien va en pareja, y quien lleva un niño de la mano. */
  private acompanar(quien: Quien, donde: string, k: (n: number) => number): Paseo['junto'] {
    if (k(22) > (donde === 'parque' || donde === 'viejo' ? 0.34 : 0.24)) return undefined; const con = CON[quien]; if (!con) return undefined; const otro = con[Math.floor(k(23) * con.length)]; return { quien: otro, lado: (k(24) < 0.5 ? -1 : 1) * (0.56 + k(25) * 0.1), accion: andando(otro, k(26), false) };
  }
  /** Rutas a la medida de una cuadra de autor. */
  rondar(rutas: Ring[], seed = 31, donde = 'viejo') { const next = seeded(seed); for (const r of rutas) this.pasear(new Path([...r, r[0]]), centroid(r), next, 0, donde); this.last.set(9e9, 9e9); }
  /** Cruces en diagonal por plazas y parques. */
  private strolls(add: (line: Ring, n: number, donde: string) => void) {
    const vias = this.plan.avenues.filter((a) => !['sendero', 'peatonal'].includes(a.tipo)), enCalle = (l: Ring) => { const p = new Path(l); for (let d = 0; d < p.length; d += 3) { const s = p.sample(d); if (vias.some((a) => pisaVia(a, s.x, s.y))) return true; } return false; };
    const next = seeded(515), cross = (ring: Ring, each: number, donde: string) => { const c = centroid(ring), size = Math.max(...ring.map((p) => Math.hypot(p[0] - c[0], p[1] - c[1]))), n = Math.min(34, Math.ceil((size * size) / each)); for (let i = 0; i < n; i++) { const pick = () => { const p = ring[Math.floor(next() * ring.length)], q = ring[Math.floor(next() * ring.length)], u = next(), k = 0.45 + next() * 0.45; return [c[0] + (p[0] + (q[0] - p[0]) * u - c[0]) * k, c[1] + (p[1] + (q[1] - p[1]) * u - c[1]) * k] as [number, number]; }, a = pick(), b = pick(), d = pick(); if (Math.hypot(a[0] - b[0], a[1] - b[1]) > 8 && !enCalle([a, b, d, a])) add([a, b, d, a], 1, donde); } };
    for (const g of this.plan.greens) if (hitoDe(g.id)) continue; else if (g.tipo === 'plaza') cross(g.ring, 70, 'viejo'); else if (g.tipo === 'parque') cross(g.ring, 380, 'parque');
    for (const p of this.plan.places) if (p.planta && p.categoria === 'plaza' && !hitoDe(p.id)) { const a = (p.giro * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a), [w, h] = [p.planta[0] / 2, p.planta[1] / 2]; cross(([[-w, -h], [w, -h], [w, h], [-w, h]] as Ring).map(([x, y]) => [p.pos[0] + x * c + y * s, p.pos[1] - x * s + y * c]), 90, 'viejo'); }
  }
  /** Qué hace quien se queda en su sitio: lo que le dijeron, o lo que pide la gente que tiene al lado. */
  private decidir(s: Quieto, quien: Quien, todos: Quieto[], suerte: number): Accion {
    let hace = s.hace; if (!hace && (s.pose ?? DE_PIE) !== CUENTA) for (const o of todos) { const dx = o.x - s.x, dy = o.y - s.y, d = Math.hypot(dx, dy); if (o === s || d > 1.7 || d < 0.05 || Math.abs((o.z ?? 0) - (s.z ?? 0)) > 0.4) continue; const frente = (-Math.sin(s.turn) * dx + Math.cos(s.turn) * dy) / d; if (s.pose === SENTADO ? d < 1.3 : frente > 0.55) { hace = 'charla'; break; } }
    const accion = haciendo(quien, s.pose ?? DE_PIE, hace, suerte); return s.pies ? { ...accion, pies: s.pies, ...(s.pies > 0.12 ? { lista: EN_GRADA[Math.floor(suerte * 2.99)], piernas: SENTADOS[Math.floor(suerte * 71) % 3] } : {}) } : accion;
  }
  private papel(q: Quien) { let p = this.papeles.get(q); if (!p) this.papeles.set(q, (p = new Papel(q, this.group))); return p; }
  /** Quien viene de frente se corre a un lado; si no alcanza, espera y al rato da la vuelta. Devuelve a qué paso sigue. */
  private ceder(w: Paseo, x: number, y: number, rapido: number, dt: number) {
    const p = w.path.sample(w.at), px = p.x + p.dy * w.lane, py = p.y - p.dx * w.lane, ax = x - px, ay = y - py, ve = 2.8 + rapido * 0.8; if (Math.abs(ax) + Math.abs(ay) > ve * 1.5 + 1) { if (w.quite) w.quite *= Math.exp(-dt * 2); w.espera = 0; return 1; }
    const dx = p.dx * w.way, dy = p.dy * w.way, frente = ax * dx + ay * dy, lado = ax * dy - ay * dx, ancho = rapido > 3.5 ? 1.7 : 0.75, viene = frente > -0.7 && frente < ve && Math.abs(lado) < ancho + 0.45, quiere = viene ? (lado > 0 ? -1 : 1) * ancho : 0; w.quite = (w.quite ?? 0) + (quiere - (w.quite ?? 0)) * Math.min(1, dt * (viene ? 4.5 : 1.6));
    if (viene && frente > 0.1 && frente < 0.95 && Math.abs(lado - w.quite) < 0.55) { if ((w.espera = (w.espera ?? 0) + dt) > 3) { w.way = w.way > 0 ? -1 : 1; w.espera = 0; w.quite = -w.quite; } return 0; } return 1;
  }
  private t = 0; private m = new THREE.Matrix4(); private q = new THREE.Quaternion(); private up = new THREE.Vector3(0, 1, 0); private one = new THREE.Vector3(); private donde = new THREE.Vector3();
  update(dt: number, x: number, y: number, active: boolean, standing: Quieto[] = [], ojo?: THREE.Vector3, rapido = 0, alto = 0, aPie = true) {
    this.cuerpos.length = 0; this.group.visible = active; if (!active) return; this.t += dt; const noche = Math.min(1, air.uNight.value * 1.05);
    if (this.last.distanceTo(new THREE.Vector2(x, y)) > 14) { this.last.set(x, y); const i = Math.floor(x / 80), j = Math.floor(y / 80); this.live = []; for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) this.live.push(...(this.walks.get(`${i + a},${j + b}`) ?? [])); const near = (w: Paseo) => { const p = w.path.sample(w.at); return Math.hypot(p.x - x, p.y - y); }; this.live = this.live.map((w) => [near(w), w] as const).sort((a, b) => a[0] - b[0]).slice(0, 170).map(([, w]) => w); }
    const azar = (n: number) => { const s = Math.sin(n * 127.1 + 3.7) * 43758.5453; return s - Math.floor(s); }; posturas.empezar();
    const poner = (quien: Quien, px: number, py: number, pz: number, giro: number, alto: number, fase: number, fuerza: number, accion: Accion, suerte: number, mira?: [number, number, number]) => {
      // Nadie se le atraviesa a la cámara.
      if (ojo && (ojo.x - px) ** 2 + (ojo.z + py) ** 2 < 2.2 && Math.abs(ojo.y - pz - 1) < 1.6) return; const lejos = Math.hypot(px - x, py - y), talla = alto * (TALLA[quien] ?? 1), entera = suerte % 1; if (lejos < 30) this.cerca++; if (lejos < 48 && !this.sienta) this.pisadas.pisar(px, -py, pz, 0.74 * talla);
      // A quien pasa muy cerca se le mira un momento.
      if (!mira && lejos < 5.5 && azar(suerte * 13) < 0.72) { const a = Math.atan2(x - px, y - py) + giro, g = Math.atan2(Math.sin(a), Math.cos(a)), ganas = Math.min(1, Math.max(0, (5.5 - lejos) / 2.2)) * Math.min(1, Math.max(0, 1.9 - Math.abs(g))) * Math.min(1, Math.max(0, 0.75 + Math.sin(this.t * 0.55 + suerte * 60) * 1.3)); if (ganas > 0) mira = [g, 0, ganas]; }
      this.q.setFromAxisAngle(this.up, giro); this.m.compose(this.donde.set(px, pz, -py), this.q, this.one.setScalar(talla)); const fila = posturas.presta(), o = posturas.fila(fila), gesto = fila ? posar(o, accion, this.t, entera, fase, fuerza, mira) : 'descanso', carga = CARGA.has(quien); if (carga && fila) { for (let i = 0; i < 4; i++) o[BRAZO_D + i] = [0.03 - Math.sin(fase) * 0.16 * Math.min(1, fuerza), 0.06, 0.1, 0.12][i]; o[MANO_D] = o[MANO_D + 1] = 0; o[CIERRA_D] = 0.9; }
      this.papel(quien).poner(this.m, lejos, fila, suerte); const trae = TRAE[gesto]; if (trae && lejos < SE_VE && fila) this.cosas.poner(trae, !!accion.zurdo && fuerza < 0.3, this.m, fila, entera); };
    this.cerca = 0; for (const s of standing) { if (Math.abs(s.x - x) > 130 || Math.abs(s.y - y) > 130) continue; const a = azar(s.x * 3.1 + s.y * 7.7), pisa = s.z ?? this.plan.terrain.height(s.x, s.y) + this.piso(s.x, s.y), quien = s.quien ?? sorteo(TODOS, a); if (Math.abs(s.x - x) + Math.abs(s.y - y) < this.alcance && Math.abs(pisa - alto) < 1.5) this.cuerpos.push([s.x, s.y, 0.24]); let hace = this.dicho.get(s); if (!hace) this.dicho.set(s, (hace = this.decidir(s, quien, standing, azar(a * 37)))); this.sienta = s.pose === SENTADO; poner(quien, s.x, s.y, pisa, s.turn, 0.95 + a * 0.1, 0, 0, hace, azar(a * 91) + (s.adentro ? 1 : 0)); }
    this.sienta = false; if (aPie && active) this.pisadas.pisar(x, -y, alto, 0.74);
    for (const w of this.live) {
      const cede = this.ceder(w, x, y, rapido, dt); if (!w.trota && !w.solo && !w.perros.length) { if (w.pausa > 0) w.pausa -= dt; else if ((w.para -= dt) < 0) { w.pausa = 3.5 + azar(w.id + this.t) * 6; w.para = 25 + azar(w.id * 3 + this.t) * 70; } } const quiere = w.pausa > 0 ? 0 : cede; w.paso += (quiere - w.paso) * Math.min(1, dt * 3.4);
      w.at = (w.at + w.speed * w.paso * w.way * dt + w.path.length) % w.path.length; if (noche > 0.3 && azar(w.id + 0.9) < (SE_RECOGE[w.quien] ?? 0.4) * noche) continue;
      const L = w.path.length, en = (d: number, lado: number) => { const s = (w.at + d * w.way + L * 2) % L, p = w.path.sample(s), a = w.path.sample((s - 0.5 + L) % L), b = w.path.sample((s + 0.5) % L), dx = (b.x - a.x) * w.way || p.dx, dy = (b.y - a.y) * w.way || p.dy, l = Math.hypot(dx, dy) || 1; return { x: p.x + p.dy * w.lane + (dy / l) * lado, y: p.y - p.dx * w.lane - (dx / l) * lado, dx, dy }; }, medio = w.junto ? w.junto.lado / 2 : 0, p = en(0, (w.quite ?? 0) - medio), talla = 0.94 + azar(w.id) * 0.12;
      if (aPie && !w.solo && Math.abs(p.x - x) + Math.abs(p.y - y) < 5 && Math.abs(this.plan.terrain.height(p.x, p.y) - alto) < 2.4) this.cuerpos.push([p.x, p.y, 0.2]);
      // Cada quien tiene su zancada: a más velocidad, paso más largo.
      const fase = (alto: number, q: Quien) => (w.at * w.way * (w.trota ? 2.5 : 4.95 - 0.55 * w.speed)) / (alto * (TALLA[q] ?? 1)) + w.id, fuerza = (w.trota ? 1.5 : 0.62 + 0.3 * w.speed) * w.paso;
      if (!w.solo) {
        // Los que van juntos se miran por turnos.
        const turno = Math.sin(this.t * 0.6 + w.id), hacia = w.junto ? Math.sign(w.junto.lado) : 0; poner(w.quien, p.x, p.y, this.plan.terrain.height(p.x, p.y) + this.piso(p.x, p.y, w.anden), -Math.atan2(p.dx, p.dy), talla, fase(talla, w.quien), fuerza, w.accion, azar(w.id + 0.5), w.junto && turno > 0.1 ? [hacia * 1.05, 0, Math.min(1, (turno - 0.1) * 3)] : undefined);
        if (w.junto) { const j = en(-0.06, (w.quite ?? 0) + medio), alto = 0.94 + azar(w.id + 7) * 0.12; if (aPie && Math.abs(j.x - x) + Math.abs(j.y - y) < 5) this.cuerpos.push([j.x, j.y, 0.2]); poner(w.junto.quien, j.x, j.y, this.plan.terrain.height(j.x, j.y) + this.piso(j.x, j.y, w.anden), -Math.atan2(j.dx, j.dy), alto, fase(alto, w.junto.quien) + 0.7, fuerza, w.junto.accion, azar(w.id + 0.71), turno < 0.45 ? [-hacia * 1.05, 0, Math.min(1, (0.45 - turno) * 2)] : undefined); }
      }
      if (!this.fauna || !w.perros.length) continue; const lejos = Math.hypot(p.x - x, p.y - y); if (lejos > 85) continue; const l = Math.hypot(p.dx, p.dy) || 1, alza = this.plan.terrain.height(p.x, p.y) + this.piso(p.x, p.y, w.anden), mano: [number, number, number] = [p.x + (p.dy / l) * 0.25 + (p.dx / l) * 0.14, p.y - (p.dx / l) * 0.25 + (p.dy / l) * 0.14, alza + 0.86 * talla * (TALLA[w.quien] ?? 1)];
      w.perros.forEach((c, i) => { const vaiven = Math.sin(this.t * 0.5 + w.id + i * 2), d = en(c.adelante + vaiven * 0.12, c.lado + vaiven * 0.06), H = c.raza === 'perro_grande' ? 8 : c.raza === 'perro_criollo' ? 10 : 16; this.fauna!.perro(c.raza, d.x, d.y, d.dx, d.dy, w.at * w.way * H + i * 2.1, 0.9, azar(w.id * 1.7 + i), lejos, w.solo ? undefined : mano); });
    }
    this.fauna?.update(dt, this.t, x, y, rapido, noche);
    for (const p of this.papeles.values()) p.cerrar(); this.cosas.cerrar(); this.pisadas.cerrar(); posturas.subir();
  }
}
