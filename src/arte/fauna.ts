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
    #if defined(VUELO)
      // El ala gira en el hombro y la punta llega tarde. Al subir se recoge; entre tandas planea en v.
      if (dato.b > .5) {
        float hx = .117 * H, d = abs(p.x) - hx, fuera = clamp(d / (H * 1.2), 0., 1.), w = t * (H > .2 ? 44. : H > .13 ? 52. : 66.), planea = smoothstep(.55, .8, sin(t * 1.7 + gesto.w * 20.)) * gesto.y, a = mix(sin(w - fuera * .95) * mix(.62, .95, fuera) + .12, .3, planea * .85), sube = max(0., cos(w - fuera * .6)) * (1. - planea);
        float ca = cos(a), sa = sin(a), h = p.y - .565 * H; d = max(0., d) * (1. - .24 * sube * fuera); p.x = lado * (hx + d * ca - h * sa); p.y = .565 * H + d * sa + h * ca; p.z -= d * fuera * .3 * sube; float nx = n.x * lado; n.x = lado * (nx * ca - n.y * sa); n.y = nx * sa + n.y * ca;
      }
      { float c = cos(gesto.x), s = sin(gesto.x); vec2 q = vec2(p.y - H * .5, p.z); p.y = H * .5 + q.x * c - q.y * s; p.z = q.x * s + q.y * c; n.yz = vec2(n.y * c - n.z * s, n.y * s + n.z * c); }
    #elif defined(PALOMA)
      // Parada: el cuello va por su cuenta. Camina a golpes de cabeza, mira a los lados y se agacha a picotear.
      float cuello = smoothstep(0., .2, y - .7 + (z - .17) * .5), pie = step(.043, dato.a) * step(dato.a, .062) * step(y, .42), paso = t * 11.;
      if (pie > .5) { p.z += sin(paso + (lado > 0. ? 0. : 3.14159)) * f * .5 * max(0., .38 * H - p.y); p.y += max(0., cos(paso + (lado > 0. ? 0. : 3.14159))) * f * .06 * H * smoothstep(.38, .1, y); }
      else {
        float k = floor(t * 1.4), g = mix(sin(k * 12.9), sin((k + 1.) * 12.9), smoothstep(.78, .95, fract(t * 1.4))) * .85 * (1. - min(1., gesto.x * 3.)) * cuello, cg = cos(g), sg = sin(g), zc = .29 * H; p.xz = vec2(p.x * cg + (p.z - zc) * sg, zc - p.x * sg + (p.z - zc) * cg); n.xz = vec2(n.x * cg + n.z * sg, -n.x * sg + n.z * cg);
        p.z += cuello * f * H * .085 * (abs(fract(paso / 3.14159) * 2. - 1.) * 2. - 1.);
        float a = gesto.x * 1.9 * cuello, c = cos(a), s = sin(a); vec2 q = vec2(p.y - H * .66, p.z - H * .2); p.y = H * .66 + q.x * c - q.y * s; p.z = H * .2 + q.x * s + q.y * c; n.yz = vec2(n.y * c - n.z * s, n.y * s + n.z * c);
        a = gesto.x * .75; c = cos(a); s = sin(a); q = vec2(p.y - H * .4, p.z); p.y = H * .4 + q.x * c - q.y * s; p.z = q.x * s + q.y * c; n.yz = vec2(n.y * c - n.z * s, n.y * s + n.z * c);
      }
    #elif defined(AVE)
      // Copetón y mirla: el cuerpo se inclina sobre las patas para picotear.
      float c = cos(gesto.x), s = sin(gesto.x); vec2 q = vec2(p.y - H * .42, p.z); if (y > .28) { p.y = H * .42 + q.x * c - q.y * s; p.z = q.x * s + q.y * c; }
    #else
      float pata = 1. - smoothstep(.3, .56, y), par = (z > 0. ? 1. : -1.) * lado, paso = gesto.x + (par > 0. ? 0. : 3.14159), va = sin(paso);
      p.z += va * .52 * f * max(0., .54 * H - p.y) * pata; p.y += max(0., cos(paso)) * .1 * H * f * pata * pata; p.y += abs(sin(gesto.x)) * .022 * H * f * (1. - pata);
      float cola = smoothstep(-.44, -.66, z) * step(.42, y); p.x += sin(t * mix(5., 11., f)) * .15 * H * cola;
      float cabeza = smoothstep(.34, .52, z) * step(.55, y); p.y += (sin(gesto.x * 2.) * .02 * f - .05 * sin(t * .6) * (1. - f)) * H * cabeza; p.x += sin(t * .47) * .1 * H * cabeza * (1. - f * .6);
    #endif
  }`;
type Clase = 'PERRO' | 'AVE' | 'PALOMA' | 'VUELO';
function pelaje(clase: Clase) {
  const ave = clase !== 'PERRO', pinta = clase === 'PALOMA' || clase === 'VUELO';
  const material = new THREE.MeshLambertMaterial(), pelos = PELOS.map((c) => new THREE.Color(c)); material.defines = { [clase]: '' };
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, air, { uPelos: { value: pelos } });
    shader.vertexShader = shader.vertexShader.replace('#include <common>', `#include <common>\nuniform float uTime; uniform vec3 uPelos[6]; varying vec3 vPelo; varying vec4 vRoce;${pinta ? ' varying float vTorna;' : ''}\n${TROTE}`)
      .replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nvec3 puesto = position; mover(puesto, objectNormal);')
      .replace('#include <begin_vertex>', `vec3 transformed = puesto; vPelo = propio.rgb${ave ? '' : ' * uPelos[int(fract(gesto.w * 7.13) * 5.99)]'}; vRoce = vec4(position / gesto.z, dato.r);${pinta ? `
        // Palomas: casi todas grises de dos barras; unas oscuras, unas cafés, unas pintadas de blanco y alguna blanca del todo.
        vTorna = 0.; if (gesto.z > .2 && dato.a < .043) { float s = fract(gesto.w * 7.13), l = dot(vPelo, vec3(.3, .55, .15)), claro = fract(s * 23.); vec3 c = vPelo * mix(.86, 1.12, claro); vTorna = dato.g;
          if (s > .96) { c = vec3(.84, .83, .8) * (.86 + .2 * l); vTorna = 0.; } else if (s > .86) { float mancha = step(.1, sin(position.x * 41. + s * 90.) * sin(position.z * 33. + s * 70.) + sin(position.y * 47. + s * 50.) * .5); c = mix(c, vec3(.82, .81, .78), mancha); vTorna *= 1. - mancha; } else if (s > .74) { c = vec3(.86, .55, .4) * (l * 1.05 + .03); vTorna *= .35; } else if (s > .56) c *= mix(.5, .62, claro);
          vPelo = c; }` : ''}`);
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vPelo; varying vec4 vRoce;${pinta ? ' varying float vTorna;' : ''}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
${pinta ? `
        { float barba = grano(vec2(vRoce.z * 2.2, (vRoce.y + abs(vRoce.x) * .6) * 9.)).g, tinta = grano(vec2(vRoce.z * .7 + vRoce.y, vRoce.x * 1.3 + vRoce.y * .5)).g; vec3 c = vPelo * (.6 + .3 * smoothstep(.25, .75, tinta) + .2 * barba);
          // Cuello tornasol: del verde al morado según desde dónde se mire.
          float mira = dot(normalize(vNormal), normalize(vViewPosition)), onda = .5 + .5 * sin(mira * 7. + vRoce.y * 16.); c = mix(c, mix(vec3(.035, .15, .11), vec3(.17, .07, .17), onda) * (.6 + .8 * barba), vTorna * .62);
          diffuseColor.rgb = c * mix(vec3(.34, .27, .36), vec3(1.), smoothstep(.1, .85, vRoce.w)); }` : `
        { float mechon = grano(vec2(vRoce.z * .5 + vRoce.y * .22, (vRoce.x + vRoce.y) * 1.7)).g, fino = grano(vec2(vRoce.z * 1.6, (vRoce.y + vRoce.x * .7) * 5.5) + .4).g; vec3 c = vPelo * (.66 + .42 * smoothstep(.28, .74, mechon) + .26 * fino);
          diffuseColor.rgb = c * mix(vec3(.32, .24, .32), vec3(1.), smoothstep(.1, .9, vRoce.w)); }`}`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        { vec3 N = normalize(vNormal); float filo = pow(1. - max(dot(N, normalize(vViewPosition)), 0.), 2.6); totalEmissiveRadiance += mix(uHaze, uSunTone, .6) * diffuseColor.rgb * filo * mix(.9, .16, uDark); }`);
  };
  material.customProgramCacheKey = () => `fauna ${clase}`; dress(material); return material;
}
function sombra(clase: Clase) {
  const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); m.defines = { ...m.defines, [clase]: '' };
  m.onBeforeCompile = (shader) => { shader.uniforms.uTime = air.uTime; shader.vertexShader = shader.vertexShader.replace('#include <common>', `#include <common>\nuniform float uTime;\n${TROTE}`).replace('#include <begin_vertex>', 'vec3 transformed = position, nada = vec3(0.); mover(transformed, nada);'); };
  m.customProgramCacheKey = () => `sombra ${clase}`; return m;
}

/** Sombra tendida en el piso: las de la ciudad son para cosas grandes y se comen las de un ave o las de un zapato. `noche` dice cuánta queda sin sol. */
export class Sombritas {
  readonly mesh: THREE.InstancedMesh; private n = 0; private m = new THREE.Matrix4(); private x = new THREE.Vector3(); private y = new THREE.Vector3(0, 1, 0); private z = new THREE.Vector3();
  constructor(private cabe: number, noche = 0) {
    const material = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4, uniforms: { uNight: air.uNight, uClouds: air.uClouds },
      vertexShader: 'varying vec2 q; void main(){ q = position.xz * 2.; gl_Position = projectionMatrix * viewMatrix * modelMatrix * instanceMatrix * vec4(position, 1.); }',
      fragmentShader: `varying vec2 q; uniform float uNight, uClouds; void main(){ float r = length(q); gl_FragColor = vec4(vec3(.05, .04, .08), smoothstep(1., .35, r) * .5 * mix(1., ${noche.toFixed(2)}, uNight) * (1. - uClouds * .45)); }` });
    this.mesh = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), material, cabe); this.mesh.frustumCulled = false; this.mesh.renderOrder = 1;
  }
  /** La mancha donde pisa alguien: es la que lo pega al piso. */
  pisar(x: number, z: number, y: number, ancho: number) { if (this.n >= this.cabe) return; this.m.makeScale(ancho, 1, ancho).setPosition(x, y + 0.012, z); this.mesh.setMatrixAt(this.n++, this.m); }
  /** `giro` del ave y su alto; la sombra se estira al lado contrario del sol. */
  poner(x: number, z: number, y: number, giro: number, alto: number) {
    if (this.n >= this.cabe) return; const sol = air.uSun.value, l = Math.hypot(sol.x, sol.z) || 1, [dx, dy] = [-sol.x / l, -sol.z / l], tan = Math.min(2.6, l / Math.max(0.05, sol.y)), c = dx * Math.sin(giro) + dy * Math.cos(giro), s2 = 1 - c * c, [a, b] = [alto * 0.66, alto * 0.23], largo = Math.hypot(a * c, b * Math.sqrt(s2)) + alto * 0.26 * tan, ancho = Math.hypot(a * Math.sqrt(s2), b * c);
    this.m.makeBasis(this.x.set(dx, 0, dy).multiplyScalar(largo * 2.4), this.y, this.z.set(-dy, 0, dx).multiplyScalar(ancho * 2.4)).setPosition(x + dx * alto * 0.45 * tan, y, z + dy * alto * 0.45 * tan); this.mesh.setMatrixAt(this.n++, this.m);
  }
  cerrar() { this.mesh.count = this.n; this.mesh.visible = this.n > 0; this.mesh.instanceMatrix.needsUpdate = true; this.n = 0; }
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

type Pajaro = { ave: Ave; x: number; y: number; giro: number; suerte: number; salto: number; hacia: Point; vuela: number; dura: number; de: Point; a?: Point; alto: number; z0: number; z1: number; manso?: boolean };
const PICO: Record<Ave, { talla: number; alto: number; susto: number }> = { copeton: { talla: 1.15, alto: 0.104, susto: 3.4 }, mirla: { talla: 1.05, alto: 0.15, susto: 5 }, paloma: { talla: 1.05, alto: 0.226, susto: 2.7 } };
const dado = (n: number) => { const s = Math.sin(n * 127.1 + 3.7) * 43758.5453; return s - Math.floor(s); };

export class Fauna {
  readonly grupo = new THREE.Group(); private perros = new Map<Raza, [Manada, Manada]>(); private aves = new Map<Ave, [Manada, Manada]>(); private vuelos = new Map<Ave, [Manada, Manada]>(); private correas: THREE.InstancedMesh; private sombritas = new Sombritas(160); private nc = 0;
  /** Donde alguien riega maíz: palomas mansas, bien juntas. */ comederos: Point[] = [];
  private vivos: Pajaro[] = []; private celda = ''; private m = new THREE.Matrix4(); private q = new THREE.Quaternion(); private e = new THREE.Euler(0, 0, 0, 'YXZ'); private p = new THREE.Vector3(); private s = new THREE.Vector3(); private alza = new THREE.Vector3(0, 1, 0);
  /** Lo oye la ciudad: alguien asustó una bandada. */ aletea = 0;
  /** `posa` dice qué pájaro cabe en un punto, o nada si es calle o agua. */
  constructor(sueltas: Map<string, Suelta>, private piso: (x: number, y: number) => number, private posa: (x: number, y: number) => 'prado' | 'plaza' | 'anden' | undefined) {
    this.grupo.name = 'fauna'; const pelo = pelaje('PERRO'), sp = sombra('PERRO'), pluma = pelaje('AVE'), sa = sombra('AVE'), fina = pelaje('PALOMA'), sf = sombra('PALOMA'), alada = pelaje('VUELO'), sv = sombra('VUELO'), par = (n: string, a: number, b: number, m: THREE.Material, s: THREE.Material): [Manada, Manada] => { const f = sueltas.get(n); if (!f) throw new Error(`Falta el animal «${n}»`); const r: [Manada, Manada] = [new Manada(f.a, a, m, s), new Manada(f.b, b, m, undefined)]; this.grupo.add(r[0].mesh, r[1].mesh); return r; };
    for (const r of RAZAS) this.perros.set(r, par(r, 18, 40, pelo, sp)); for (const a of ['copeton', 'mirla', 'paloma'] as const) { this.aves.set(a, a === 'paloma' ? par(a, 60, 240, fina, sf) : par(a, 60, 240, pluma, sa)); this.vuelos.set(a, par(`${a}_vuelo`, 40, 240, alada, sv)); }
    const tubo = new THREE.CylinderGeometry(0.0065, 0.0065, 1, 4, 1, true); this.correas = new THREE.InstancedMesh(tubo, new THREE.MeshLambertMaterial({ color: '#4a2f28' }), 60); this.correas.frustumCulled = false; dress(this.correas.material as THREE.Material); this.grupo.add(this.correas, this.sombritas.mesh);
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
    this.maiz(x, y, ya);
  }
  private maiz(x: number, y: number, ya: Set<number>) {
    this.comederos.forEach(([cx, cy], k) => { if (Math.hypot(cx - x, cy - y) > 60) return; for (let g = 0; g < 17; g++) { const suerte = dado(k * 41.7 + g * 6.31 + 0.5); if (ya.has(Math.floor(suerte * 1e6))) continue; const r = 0.25 + 1.35 * Math.sqrt(dado(suerte * 71)), h = dado(suerte * 37) * 6.28, bx = cx + Math.cos(h) * r, by = cy + Math.sin(h) * r; this.vivos.push({ ave: 'paloma', x: bx, y: by, giro: Math.atan2(-Math.cos(h), Math.sin(h)), suerte, salto: suerte * 2, hacia: [bx, by], vuela: 0, dura: 0, de: [bx, by], alto: 0, z0: 0, z1: 0, manso: true }); } });
  }
  update(dt: number, t: number, x: number, y: number, rapido: number, noche: number) {
    this.grupo.visible = true; this.aletea = Math.max(0, this.aletea - dt); if (noche < 0.6) this.poblar(x, y); else { this.vivos = []; this.celda = ''; }
    for (const b of this.vivos) {
      const { talla, alto, susto } = PICO[b.ave]; let fase = 0, fuerza = 0, z: number, giro = b.giro, ladea = 0; 
      if (b.vuela > 0) {
        b.vuela += dt / b.dura; const k = Math.min(1, b.vuela), e = k * k * (3 - 2 * k), h = Math.sin(Math.PI * Math.min(1, k * 1.02)); b.x = b.de[0] + (b.hacia[0] - b.de[0]) * e; b.y = b.de[1] + (b.hacia[1] - b.de[1]) * e; z = b.z0 + (b.z1 - b.z0) * e + h * b.alto; fuerza = Math.min(1, k * 14, (1 - k) * 9); fase = -0.62 * Math.abs(Math.cos(Math.PI * k)) ** 1.6; fuerza = k > 0.2 && k < 0.8 ? 1 : 0; giro = b.giro + Math.sin(k * 6 + b.suerte * 6) * 0.25; ladea = Math.cos(k * 6 + b.suerte * 6) * -0.4 * Math.sin(Math.PI * k); if (b.vuela >= 1) { b.vuela = 0; b.salto = t + 1 + b.suerte; b.hacia = [b.x, b.y]; }
      } else {
        const d = Math.hypot(b.x - x, b.y - y); z = this.piso(b.x, b.y) + 0.012;
        if (d < (b.manso ? susto * 0.3 : susto) + rapido * 0.9 + b.suerte * (b.manso ? 0.4 : 1.2)) {
          const huye = Math.atan2(b.y - y, b.x - x); for (let i = 0; i < 9; i++) { const h = huye + (dado(b.suerte * 91 + i * 3.7 + Math.floor(t)) - 0.5) * (1.4 + i * 0.4), r = 11 + dado(b.suerte * 13 + i + Math.floor(t)) * 15, q: Point = [b.x + Math.cos(h) * r, b.y + Math.sin(h) * r]; if (!this.posa(...q) && i < 8) continue; b.hacia = q; b.de = [b.x, b.y]; b.dura = r / (b.ave === 'paloma' ? 6.4 : 7.6); b.alto = 1.8 + r * 0.17 + b.suerte * 1.6; b.z0 = z; b.z1 = this.piso(...q) + 0.012; b.giro = Math.atan2(Math.cos(h), -Math.sin(h)); b.vuela = 1e-3; this.aletea = 0.7; break; }
        } else if (t > b.salto) { const h = b.giro + (dado(b.suerte * 31 + Math.floor(t * 3)) - 0.5) * 2.4, r = b.ave === 'paloma' ? 0.22 : 0.3, q: Point = [b.x + Math.sin(h) * r, b.y - Math.cos(h) * r * -1]; b.giro = Math.atan2(q[0] - b.x, -(q[1] - b.y)); if (this.posa(...q)) b.hacia = q; b.salto = t + 0.5 + dado(b.suerte * 17 + Math.floor(t * 2)) * 2.6; }
        const dx = b.hacia[0] - b.x, dy = b.hacia[1] - b.y, falta = Math.hypot(dx, dy); if (!b.vuela && falta > 0.01) { const k = Math.min(1, (dt * (b.ave === 'paloma' ? 0.5 : 1.5)) / falta); b.x += dx * k; b.y += dy * k; if (b.ave !== 'paloma') z += 0.05 * Math.sin(Math.PI * Math.min(1, falta / 0.3)); else fuerza = 1; }
        else if (!b.vuela) { const w = Math.sin(t * 1.1 + b.suerte * 40); if (w > 0.25) fase = Math.min(1, (w - 0.25) * 9) * (b.ave === 'paloma' ? 0.72 + 0.28 * Math.sin(t * 11 + b.suerte * 9) : 0.55 + 0.35 * Math.sin(t * 13 + b.suerte * 9)); }
      }
      const lejos = Math.hypot(b.x - x, b.y - y); this.e.set(0, giro, ladea); this.m.compose(this.p.set(b.x, z, -b.y), this.q.setFromEuler(this.e), this.s.setScalar(talla * (0.92 + b.suerte * 0.16))); (b.vuela > 0 ? this.vuelos : this.aves).get(b.ave)![lejos < 13 ? 0 : 1].poner(this.m, fase, fuerza, alto, b.suerte); if (b.vuela <= 0 && lejos < 30) this.sombritas.poner(b.x, -b.y, z + 0.004, giro, alto);
    }
    this.sombritas.cerrar(); for (const par of [...this.perros.values(), ...this.aves.values(), ...this.vuelos.values()]) for (const m of par) m.cerrar(); this.correas.count = this.nc; this.correas.visible = this.nc > 0; this.correas.instanceMatrix.needsUpdate = true; this.nc = 0;
  }
}
