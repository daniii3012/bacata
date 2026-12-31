// Animales: perros que trotan junto a su dueño o por su cuenta, y pájaros que brincan, picotean y salen volando.
import * as THREE from 'three';
import { air, dress } from './aire.ts';
import type { Point } from '../mundo/plano.ts';

export type Raza = 'perro_criollo' | 'perro_grande' | 'perro_chiquito';
export type Ave = 'copeton' | 'mirla' | 'paloma';
export type Suelta = { a: THREE.BufferGeometry; b: THREE.BufferGeometry; c?: THREE.BufferGeometry };
export const RAZAS: Raza[] = ['perro_criollo', 'perro_chiquito', 'perro_grande'];
/** Alto del lomo a la cruz y pelajes: multiplican los colores del modelo. */
const ALTO: Record<Raza, number> = { perro_criollo: 0.53, perro_grande: 0.69, perro_chiquito: 0.32 };
const PELOS = ['#ffffff', '#5a5152', '#d8cdbd', '#8a6248', '#f2dcb8', '#40393a'];

const TROTE = `attribute vec4 dato, propio, gesto;
  void mover(inout vec3 p, inout vec3 n){
    float H = gesto.z, f = gesto.y, y = p.y / H, z = p.z / H, t = uTime + gesto.w * 40., lado = p.x < 0. ? -1. : 1.;
    #ifdef AVE
      // Volar: los costados del cuerpo se abren como alas y baten; picotear: el cuerpo se inclina sobre las patas.
      float ala = smoothstep(.3, .95, abs(p.x) / (H * .32)) * f * smoothstep(-.75, -.1, z) * (1. - smoothstep(.45, .8, z)) * step(.3, y), bate = sin(t * (H > .2 ? 26. : 44.));
      p.x += lado * ala * H * 1.35; p.y += ala * bate * H * .95; if (y < .3) p.y = mix(p.y, H * .3, f * .8);
      float c = cos(gesto.x), s = sin(gesto.x); vec2 q = vec2(p.y - H * .42, p.z); if (y > .28) { p.y = H * .42 + q.x * c - q.y * s; p.z = q.x * s + q.y * c; }
    #else
      float pata = 1. - smoothstep(.3, .56, y), par = (z > 0. ? 1. : -1.) * lado, paso = gesto.x + (par > 0. ? 0. : 3.14159), va = sin(paso);
      p.z += va * .52 * f * max(0., .54 * H - p.y) * pata; p.y += max(0., cos(paso)) * .1 * H * f * pata * pata; p.y += abs(sin(gesto.x)) * .022 * H * f * (1. - pata);
      float cola = smoothstep(-.44, -.66, z) * step(.42, y); p.x += sin(t * mix(5., 11., f)) * .15 * H * cola;
      float cabeza = smoothstep(.34, .52, z) * step(.55, y); p.y += (sin(gesto.x * 2.) * .02 * f - .05 * sin(t * .6) * (1. - f)) * H * cabeza; p.x += sin(t * .47) * .1 * H * cabeza * (1. - f * .6);
    #endif
  }`;
function pelaje(ave: boolean) {
  const material = new THREE.MeshLambertMaterial(), pelos = PELOS.map((c) => new THREE.Color(c)); if (ave) material.defines = { AVE: '' };
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, air, { uPelos: { value: pelos } });
    shader.vertexShader = shader.vertexShader.replace('#include <common>', `#include <common>\nuniform float uTime; uniform vec3 uPelos[6]; varying vec3 vPelo; varying vec4 vRoce;\n${TROTE}`)
      .replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nvec3 puesto = position; mover(puesto, objectNormal);')
      .replace('#include <begin_vertex>', `vec3 transformed = puesto; vPelo = propio.rgb${ave ? '' : ' * uPelos[int(fract(gesto.w * 7.13) * 5.99)]'}; vRoce = vec4(position / gesto.z, dato.r);${ave ? `
        // Palomas: casi todas de gris pizarra con cuello tornasol y cola oscura; alguna café y alguna blanca.
        if (gesto.z > .2 && position.y > gesto.z * .3) { float s = fract(gesto.w * 7.13), y = vRoce.y, z = vRoce.z, cuello = smoothstep(.52, .64, y) * (1. - smoothstep(.8, .88, y)); vec3 c = s < .74 ? mix(vec3(.2, .235, .29), vec3(.34, .37, .42), fract(s * 9.)) : s < .9 ? vec3(.3, .2, .155) : vec3(.78, .77, .74); if (s < .9) { c = mix(c, mix(vec3(.09, .2, .17), vec3(.2, .1, .22), fract(s * 23.)), cuello * .75); c *= 1. - .55 * smoothstep(-.5, -.62, z); c *= 1. - .5 * step(.1, fract(z * 3.1 + .2)) * step(fract(z * 3.1 + .2), .3) * step(z, -.05) * step(-.45, z); } vPelo = c; }` : ''}`);
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vPelo; varying vec4 vRoce;')
      .replace('#include <color_fragment>', `#include <color_fragment>
        { float mechon = grano(vec2(vRoce.z * .5 + vRoce.y * .22, (vRoce.x + vRoce.y) * 1.7)).g, fino = grano(vec2(vRoce.z * 1.6, (vRoce.y + vRoce.x * .7) * 5.5) + .4).g; vec3 c = vPelo * (.66 + .42 * smoothstep(.28, .74, mechon) + .26 * fino);
          diffuseColor.rgb = c * mix(vec3(.32, .24, .32), vec3(1.), smoothstep(.1, .9, vRoce.w)); }`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        { vec3 N = normalize(vNormal); float filo = pow(1. - max(dot(N, normalize(vViewPosition)), 0.), 2.6); totalEmissiveRadiance += mix(uHaze, uSunTone, .6) * diffuseColor.rgb * filo * mix(.9, .16, uDark); }`);
  };
  material.customProgramCacheKey = () => (ave ? 'ave' : 'perro'); dress(material); return material;
}
function sombra(ave: boolean) {
  const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); if (ave) m.defines = { ...m.defines, AVE: '' };
  m.onBeforeCompile = (shader) => { shader.uniforms.uTime = air.uTime; shader.vertexShader = shader.vertexShader.replace('#include <common>', `#include <common>\nuniform float uTime;\n${TROTE}`).replace('#include <begin_vertex>', 'vec3 transformed = position, nada = vec3(0.); mover(transformed, nada);'); };
  m.customProgramCacheKey = () => (ave ? 'ave' : 'perro'); return m;
}

/** Copias de un animal con un nivel de detalle. */
class Manada {
  readonly mesh: THREE.InstancedMesh; n = 0; private gesto: THREE.InstancedBufferAttribute;
  constructor(forma: THREE.BufferGeometry, private cabe: number, material: THREE.Material, bulto: THREE.Material | undefined) {
    const g = forma.clone(); this.gesto = new THREE.InstancedBufferAttribute(new Float32Array(cabe * 4), 4).setUsage(THREE.DynamicDrawUsage) as THREE.InstancedBufferAttribute; g.setAttribute('gesto', this.gesto);
    this.mesh = new THREE.InstancedMesh(g, material, cabe); this.mesh.frustumCulled = false; this.mesh.castShadow = !!bulto; this.mesh.receiveShadow = true; if (bulto) this.mesh.customDepthMaterial = bulto;
  }
  poner(m: THREE.Matrix4, fase: number, fuerza: number, alto: number, suerte: number) { if (this.n >= this.cabe) return; this.mesh.setMatrixAt(this.n, m); this.gesto.setXYZW(this.n++, fase, fuerza, alto, suerte); }
  cerrar() { this.mesh.count = this.n; this.mesh.visible = this.n > 0; this.mesh.instanceMatrix.needsUpdate = this.gesto.needsUpdate = true; this.n = 0; }
}

type Pajaro = { ave: Ave; x: number; y: number; giro: number; suerte: number; salto: number; hacia: Point; vuela: number; dura: number; de: Point; a?: Point; alto: number; z0: number; z1: number };
const PICO: Record<Ave, { talla: number; alto: number; susto: number }> = { copeton: { talla: 1.15, alto: 0.104, susto: 3.4 }, mirla: { talla: 1.05, alto: 0.15, susto: 5 }, paloma: { talla: 1.05, alto: 0.23, susto: 2.7 } };
const dado = (n: number) => { const s = Math.sin(n * 127.1 + 3.7) * 43758.5453; return s - Math.floor(s); };

export class Fauna {
  readonly grupo = new THREE.Group(); private perros = new Map<Raza, [Manada, Manada]>(); private aves = new Map<Ave, [Manada, Manada]>(); private correas: THREE.InstancedMesh; private nc = 0;
  private vivos: Pajaro[] = []; private celda = ''; private m = new THREE.Matrix4(); private q = new THREE.Quaternion(); private e = new THREE.Euler(0, 0, 0, 'YXZ'); private p = new THREE.Vector3(); private s = new THREE.Vector3(); private alza = new THREE.Vector3(0, 1, 0);
  /** Lo oye la ciudad: alguien asustó una bandada. */ aletea = 0;
  /** `posa` dice qué pájaro cabe en un punto, o nada si es calle o agua. */
  constructor(sueltas: Map<string, Suelta>, private piso: (x: number, y: number) => number, private posa: (x: number, y: number) => 'prado' | 'plaza' | 'anden' | undefined) {
    this.grupo.name = 'fauna'; const pelo = pelaje(false), pluma = pelaje(true), sp = sombra(false), sa = sombra(true), par = (n: string, a: number, b: number, m: THREE.Material, s: THREE.Material): [Manada, Manada] => { const f = sueltas.get(n); if (!f) throw new Error(`Falta el animal «${n}»`); const r: [Manada, Manada] = [new Manada(f.a, a, m, s), new Manada(f.b, b, m, undefined)]; this.grupo.add(r[0].mesh, r[1].mesh); return r; };
    for (const r of RAZAS) this.perros.set(r, par(r, 18, 40, pelo, sp)); for (const a of ['copeton', 'mirla', 'paloma'] as const) this.aves.set(a, par(a, 60, 240, pluma, sa));
    const tubo = new THREE.CylinderGeometry(0.0065, 0.0065, 1, 4, 1, true); this.correas = new THREE.InstancedMesh(tubo, new THREE.MeshLambertMaterial({ color: '#4a2f28' }), 60); this.correas.frustumCulled = false; dress(this.correas.material as THREE.Material); this.grupo.add(this.correas);
  }
  /** Un perro en su sitio; `mano` es de donde lo llevan. `lejos` escoge el detalle. */
  perro(raza: Raza, x: number, y: number, dx: number, dy: number, fase: number, fuerza: number, suerte: number, lejos: number, mano?: [number, number, number]) {
    const H = ALTO[raza], talla = 0.92 + dado(suerte * 71) * 0.16, z = this.piso(x, y), l = Math.hypot(dx, dy) || 1; this.q.setFromAxisAngle(this.alza, Math.atan2(dx, -dy)); this.m.compose(this.p.set(x, z, -y), this.q, this.s.setScalar(talla)); this.perros.get(raza)![lejos < 24 ? 0 : 1].poner(this.m, fase, fuerza, H, suerte);
    if (!mano || lejos > 34 || this.nc >= 60) return; const cuello = new THREE.Vector3(x + (dx / l) * H * 0.42, z + H * 0.78, -(y + (dy / l) * H * 0.42)), de = new THREE.Vector3(mano[0], mano[2], -mano[1]), v = cuello.clone().sub(de), largo = v.length();
    this.m.compose(this.p.copy(de).add(cuello).multiplyScalar(0.5), this.q.setFromUnitVectors(this.alza, v.divideScalar(largo)), this.s.set(1, largo, 1)); this.correas.setMatrixAt(this.nc++, this.m);
  }
  /** Bandadas alrededor de (x, y): siempre las mismas en el mismo sitio. */
  private poblar(x: number, y: number) {
    const L = 18, i = Math.floor(x / L), j = Math.floor(y / L), k = `${i},${j}`; if (k === this.celda) return; const antes = this.celda; this.celda = k;
    this.vivos = this.vivos.filter((b) => Math.hypot(b.x - x, b.y - y) < 62); const ya = new Set(this.vivos.map((b) => Math.floor(b.suerte * 1e6)));
    for (let a = -2; a <= 2; a++) for (let c = -2; c <= 2; c++) {
      const n = (i + a) * 73.13 + (j + c) * 19.37, cx = (i + a + 0.2 + dado(n) * 0.6) * L, cy = (j + c + 0.2 + dado(n + 1) * 0.6) * L, donde = this.posa(cx, cy); if (!donde) continue;
      const u = dado(n + 2), ave: Ave | undefined = donde === 'plaza' ? (u < 0.62 ? 'paloma' : undefined) : donde === 'prado' ? (u < 0.34 ? 'copeton' : u < 0.56 ? 'mirla' : u < 0.62 ? 'paloma' : undefined) : u < 0.1 ? 'copeton' : u < 0.15 ? 'paloma' : undefined; if (!ave) continue;
      const cuantos = ave === 'paloma' ? (donde === 'plaza' ? 7 : 4) + Math.floor(dado(n + 3) ** 2 * (donde === 'plaza' ? 26 : 8)) : ave === 'copeton' ? 2 + Math.floor(dado(n + 3) * 4) : 1 + Math.floor(dado(n + 3) * 2);
      for (let g = 0; g < cuantos; g++) { const suerte = dado(n * 3.1 + g * 7.7); if (ya.has(Math.floor(suerte * 1e6))) continue; const r = (ave === 'paloma' ? 1.6 + cuantos * 0.15 : 2.6) * Math.sqrt(dado(n + g * 5.3)), h = dado(n + g * 9.1) * 6.28, bx = cx + Math.cos(h) * r, by = cy + Math.sin(h) * r; if (!this.posa(bx, by) || (antes && Math.hypot(bx - x, by - y) < 12)) continue;
        this.vivos.push({ ave, x: bx, y: by, giro: dado(n + g * 2.3) * 6.28, suerte, salto: suerte * 2, hacia: [bx, by], vuela: 0, dura: 0, de: [bx, by], alto: 0, z0: 0, z1: 0 }); }
    }
  }
  update(dt: number, t: number, x: number, y: number, rapido: number, noche: number) {
    this.grupo.visible = true; this.aletea = Math.max(0, this.aletea - dt); if (noche < 0.6) this.poblar(x, y); else { this.vivos = []; this.celda = ''; }
    for (const b of this.vivos) {
      const { talla, alto, susto } = PICO[b.ave]; let fase = 0, fuerza = 0, z: number, giro = b.giro;
      if (b.vuela > 0) {
        b.vuela += dt / b.dura; const k = Math.min(1, b.vuela), e = k * k * (3 - 2 * k), h = Math.sin(Math.PI * Math.min(1, k * 1.02)); b.x = b.de[0] + (b.hacia[0] - b.de[0]) * e; b.y = b.de[1] + (b.hacia[1] - b.de[1]) * e; z = b.z0 + (b.z1 - b.z0) * e + h * b.alto; fuerza = Math.min(1, k * 14, (1 - k) * 9); fase = -0.5 * Math.cos(Math.PI * k) * fuerza; giro = b.giro + Math.sin(k * 6 + b.suerte * 6) * 0.25; if (b.vuela >= 1) { b.vuela = 0; b.salto = t + 1 + b.suerte; b.hacia = [b.x, b.y]; }
      } else {
        const d = Math.hypot(b.x - x, b.y - y); z = this.piso(b.x, b.y) + 0.012;
        if (d < susto + rapido * 0.9 + b.suerte * 1.2) {
          const huye = Math.atan2(b.y - y, b.x - x); for (let i = 0; i < 9; i++) { const h = huye + (dado(b.suerte * 91 + i * 3.7 + Math.floor(t)) - 0.5) * (1.4 + i * 0.4), r = 11 + dado(b.suerte * 13 + i + Math.floor(t)) * 15, q: Point = [b.x + Math.cos(h) * r, b.y + Math.sin(h) * r]; if (!this.posa(...q) && i < 8) continue; b.hacia = q; b.de = [b.x, b.y]; b.dura = r / (b.ave === 'paloma' ? 6.4 : 7.6); b.alto = 1.8 + r * 0.17 + b.suerte * 1.6; b.z0 = z; b.z1 = this.piso(...q) + 0.012; b.giro = Math.atan2(Math.cos(h), -Math.sin(h)); b.vuela = 1e-3; this.aletea = 0.7; break; }
        } else if (t > b.salto) { const h = b.giro + (dado(b.suerte * 31 + Math.floor(t * 3)) - 0.5) * 2.4, r = b.ave === 'paloma' ? 0.22 : 0.3, q: Point = [b.x + Math.sin(h) * r, b.y - Math.cos(h) * r * -1]; b.giro = Math.atan2(q[0] - b.x, -(q[1] - b.y)); if (this.posa(...q)) b.hacia = q; b.salto = t + 0.5 + dado(b.suerte * 17 + Math.floor(t * 2)) * 2.6; }
        const dx = b.hacia[0] - b.x, dy = b.hacia[1] - b.y, falta = Math.hypot(dx, dy); if (!b.vuela && falta > 0.01) { const k = Math.min(1, (dt * (b.ave === 'paloma' ? 0.5 : 1.5)) / falta); b.x += dx * k; b.y += dy * k; if (b.ave !== 'paloma') z += 0.05 * Math.sin(Math.PI * Math.min(1, falta / 0.3)); else fase = 0.12 * Math.sin(t * 14); }
        else if (!b.vuela) { const w = Math.sin(t * 1.1 + b.suerte * 40); if (w > 0.25) fase = 0.55 + 0.35 * Math.sin(t * 13 + b.suerte * 9); }
      }
      const lejos = Math.hypot(b.x - x, b.y - y); this.e.set(0, giro, 0); this.m.compose(this.p.set(b.x, z, -b.y), this.q.setFromEuler(this.e), this.s.setScalar(talla * (0.92 + b.suerte * 0.16))); this.aves.get(b.ave)![lejos < 13 ? 0 : 1].poner(this.m, fase, fuerza, alto, b.suerte);
    }
    for (const par of [...this.perros.values(), ...this.aves.values()]) for (const m of par) m.cerrar(); this.correas.count = this.nc; this.correas.visible = this.nc > 0; this.correas.instanceMatrix.needsUpdate = true; this.nc = 0;
  }
}
