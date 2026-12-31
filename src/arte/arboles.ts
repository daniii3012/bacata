// Árboles por anillos: ramilletes en cada ramita cerca, menos y más grandes a media distancia, y su retrato a lo lejos.
import * as THREE from 'three';
import { air, dress, NOISE } from './aire.ts';
import { FLORA, forma, type Esqueletos, type Species } from './flora.ts';
import { laminaDeHojas } from './hojas.ts';
import { cruz, estampado, retratar } from './retratos.ts';
import { seeded, type Terrain } from '../mundo/plano.ts';

export type { Species } from './flora.ts';
/** `z` es para lo que no crece sobre el terreno, como un talud. */
export type Spot = { x: number; y: number; size: number; kind: Species; z?: number };

/** Balanceo con el viento, igual para hojas y pasto. */
const VIENTO = '#include <begin_vertex>\nvec3 pie = instanceMatrix[3].xyz; float w = uTime * 1.3 + pie.x * .13 + pie.z * .11; transformed.x += sway * (sin(w) * .16 + sin(w * 2.7 + position.y) * .05); transformed.z += sway * cos(w * .9 + position.x) * .1;';
const CONTRALUZ = `#include <emissivemap_fragment>\nif (vLeaf > .4) { float contra = pow(max(dot(normalize(vWorld - cameraPosition), uSun), 0.), 3.); totalEmissiveRadiance += diffuseColor.rgb * vec3(1.25, 1.2, .42) * uSunTone * (contra * 1.4 + .06) * (1. - uNight * .9); }`;

/** Ramilletes y corteza en un solo material: la hoja sale de la lámina y la corteza se pinta según su clase. */
function follaje(map: THREE.Texture) {
  const material = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, map, alphaTest: 0.4, alphaToCoverage: true });
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, air);
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute float sway; attribute vec3 piel; uniform float uTime; varying float vLeaf; varying vec3 vPiel; varying float vSuerte;')
      .replace('#include <begin_vertex>', `${VIENTO}\nvPiel = piel; vLeaf = 1. - step(.5, piel.z); vSuerte = fract(sin(pie.x * 12.9 + pie.z * 78.2) * 43758.5);`);
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', `#include <common>\n${NOISE} varying float vLeaf; varying vec3 vPiel; varying float vSuerte; uniform float uNight;`)
      .replace('#include <map_fragment>', `
        { vec2 g = vMapUv * 2048.; vec2 gx = dFdx(g), gy = dFdy(g);
          if (vLeaf > .5) { vec4 hoja = texture2D(map, vMapUv); float nivel = max(0., .5 * log2(max(dot(gx, gx), dot(gy, gy))));
            // La lámina pierde silueta al achicarse; se le devuelve para que la copa no se deshoje con la distancia.
            diffuseColor.a = hoja.a * (1. + min(nivel, 5.) * .28); vec3 c = hoja.rgb; c *= mix(vec3(.84, .92, .88), vec3(1.14, 1.03, .92), vSuerte); c = mix(vec3(dot(c, vec3(.3, .59, .11))), c, .78); diffuseColor.rgb *= c * 1.36; }
          else { diffuseColor.a = 1.; vec2 q = vPiel.xy; vec3 c = diffuseColor.rgb;
            if (vPiel.z < 1.5) { float veta = grano(vec2(q.x * .9, q.y * .12)).g, grieta = grano(vec2(q.x * .55 + veta * .08, q.y * .11)).a; c *= mix(.3, 1.05, smoothstep(.04, .55, grieta)) * mix(.6, 1.2, smoothstep(.3, .7, veta)) * .62; c = mix(c, vec3(.42, .47, .28) * mix(.6, 1., veta), smoothstep(.56, .72, grano(q * .11 + vSuerte).r) * .5); }
            else if (vPiel.z < 2.5) { c *= vec3(.74, .72, .7); float tira = grano(vec2(q.x * .16 + vSuerte, q.y * .035)).r, fina = grano(vec2(q.x * .5, q.y * .06)).g; c = mix(c, vec3(.44, .33, .26), smoothstep(.5, .6, tira) * .8); c = mix(c, vec3(.62, .66, .6), smoothstep(.55, .42, tira) * .4); c *= mix(.8, 1.1, fina); c = mix(c, vec3(.3, .24, .2), exp(-max(q.y, 0.) * .9) * .6); }
            else if (vPiel.z < 3.5) { float anillo = fract(q.y * 3.2 + grano(q * .2).g * .3); c *= mix(.62, 1.05, smoothstep(0., .16, anillo)) * mix(.85, 1.08, grano(q * .3).g); }
            else c *= mix(.88, 1.1, vSuerte);
            diffuseColor.rgb = c * .78; } }`)
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nif (vLeaf > .5) normal = normalize(vNormal);').replace('#include <emissivemap_fragment>', CONTRALUZ);
  };
  material.customProgramCacheKey = () => 'follaje'; dress(material); return material;
}
/** Mata de kikuyo pintada: hojas delgadas, algo de trébol y uno que otro diente de león. */
function laminaDePasto() {
  const W = 512, H = 128, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d')!, next = seeded(77); g.lineCap = 'round';
  for (let i = 0; i < 150; i++) { const x = next() * W, h = (0.22 + 0.62 * next() * next() + 0.1 * next()) * H, dx = (next() - 0.5) * 46, luz = 74 + next() * 26, seca = next() < 0.09; for (const o of [-W, 0, W]) { g.fillStyle = seca ? `hsl(44 34% ${luz * 0.9}%)` : `hsl(${78 + next() * 14} ${14 + next() * 14}% ${luz}%)`; const w = 2.4 + next() * 2.4; g.beginPath(); g.moveTo(x + o - w, H); g.quadraticCurveTo(x + o + dx * 0.2 - w * 0.6, H - h * 0.6, x + o + dx, H - h); g.quadraticCurveTo(x + o + dx * 0.2 + w * 0.8, H - h * 0.55, x + o + w, H); g.fill(); } }
  for (let i = 0; i < 26; i++) { const x = next() * W, y = H - 14 - next() * 34; g.fillStyle = `hsl(${104 + next() * 16} 22% ${62 + next() * 20}%)`; for (let k = 0; k < 3; k++) { const a = k * 2.1 + next(); g.beginPath(); g.ellipse(x + Math.cos(a) * 5, y + Math.sin(a) * 4, 5.4, 4.2, a, 0, 6.3); g.fill(); } }
  for (const [x, y] of [[371, 58]]) { g.strokeStyle = 'hsl(80 24% 74%)'; g.lineWidth = 2; g.beginPath(); g.moveTo(x + 5, H); g.lineTo(x, y); g.stroke(); g.fillStyle = 'hsl(48 92% 62%)'; g.beginPath(); g.ellipse(x, y, 6, 5, 0, 0, 6.3); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 4; return t;
}
/** El color sale de las mismas manchas del prado, para que la mata no se despegue del suelo. */
function hierba() {
  const material = new THREE.MeshLambertMaterial({ map: laminaDePasto(), side: THREE.DoubleSide, alphaTest: 0.38, alphaToCoverage: true });
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, air);
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute float sway; uniform float uTime; varying float vAlto;').replace('#include <begin_vertex>', `${VIENTO}\nvAlto = uv.y; vMapUv.x += fract(pie.x * 3.7 + pie.z * 5.1);`)
      // El prado se dibuja corrido hacia la cámara para no pelear con el suelo; el pasto se corre igual, solo en profundidad, o quedaría enterrado.
      .replace('#include <project_vertex>', '#include <project_vertex>\n{ float d = length(mvPosition.xyz); vec4 frente = projectionMatrix * vec4(mvPosition.xyz * (1. - min(.2, (.05 + d * d * .0042) / d)), 1.); gl_Position.z = frente.z / frente.w * gl_Position.w; }');
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', `#include <common>\n${NOISE} varying float vAlto; uniform float uNight;`)
      .replace('#include <map_fragment>', `{ vec4 h = texture2D(map, vMapUv); vec2 g = vWorld.xz; float A = grano(g * .0041).r, a = grano(g * .19).g, seco = smoothstep(.55, .75, grano(g * .031).g); vec3 c = vec3(.175, .245, .075) * mix(vec3(.62, .74, .5), vec3(1.22, 1.12, .82), smoothstep(.25, .75, A * .5 + a * .5)); c = mix(c, vec3(.3, .27, .12), seco * .35);
        c = mix(vec3(dot(c, vec3(.3, .59, .11))), c, .84) * h.rgb * mix(1.15, 2.5, vAlto); if (h.r > h.b * 2.4 && h.r > .5) c = vec3(.72, .6, .07); diffuseColor = vec4(c, h.a * 1.25); }`)
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normalize(vNormal);').replace('#include <emissivemap_fragment>', CONTRALUZ.replace('vLeaf > .4', 'vAlto > .2'));
  };
  material.customProgramCacheKey = () => 'hierba'; dress(material); return material;
}

const NEAR = 72, MIDDLE = 210;
type Anillo = { mesh: THREE.InstancedMesh; clave: string; from: number; to: number };
export class Trees {
  readonly group = new THREE.Group();
  private cells = new Map<string, Spot[]>(); private rings = new Map<string, [Anillo, Anillo]>();
  private last = new THREE.Vector2(9e9, 9e9);
  private lamina = laminaDeHojas();
  constructor(private terrain: Terrain, private spots: Spot[], huesos: Esqueletos) {
    const hojas = follaje(this.lamina), usadas = new Set(spots.map((s) => this.variante(s)));
    for (const s of spots) { const k = `${Math.floor(s.x / 70)},${Math.floor(s.y / 70)}`; (this.cells.get(k) ?? this.cells.set(k, []).get(k)!).push(s); }
    for (const kind of Object.keys(FLORA) as Species[]) for (const clave of FLORA[kind].formas) { if (!usadas.has(clave)) continue;
      const anillo = (cerca: boolean, from: number, to: number, room: number): Anillo => { const mesh = new THREE.InstancedMesh(forma(huesos, kind, clave, cerca), hojas, room); mesh.name = `árbol ${kind}`; mesh.count = 0; mesh.frustumCulled = false; mesh.castShadow = true; mesh.receiveShadow = cerca; mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.group.add(mesh); return { mesh, clave, from, to }; };
      this.rings.set(clave, [anillo(true, 0, NEAR, 320), anillo(false, NEAR, MIDDLE, 2600)]); }
  }
  /** Llena el horizonte con los retratos de cada especie, por zonas. */
  retratar(renderer: THREE.WebGLRenderer) {
    const { lamina, estampas } = retratar(renderer, new Map([...this.rings].map(([k, [cerca]]) => [k, cerca.mesh.geometry])), this.lamina), material = estampado(lamina, MIDDLE), base = cruz(), zonas = new Map<string, Spot[]>();
    for (const s of this.spots) { const k = `${Math.floor(s.x / 900)},${Math.floor(s.y / 900)}`; (zonas.get(k) ?? zonas.set(k, []).get(k)!).push(s); }
    for (const list of zonas.values()) {
      const g = base.clone(), casilla = new Float32Array(list.length * 4), caja = new Float32Array(list.length * 2), mesh = new THREE.InstancedMesh(g, material, list.length), centro = new THREE.Vector3(), borde = new THREE.Box3();
      list.forEach((s, i) => { const e = estampas.get(this.variante(s))!; mesh.setMatrixAt(i, this.pose(s)); borde.expandByPoint(this.en); casilla.set([...e.lado, ...e.arriba], i * 4); caja.set([e.ancho, e.alto], i * 2); });
      g.setAttribute('casilla', new THREE.InstancedBufferAttribute(casilla, 4)); g.setAttribute('caja', new THREE.InstancedBufferAttribute(caja, 2)); mesh.boundingSphere = new THREE.Sphere(borde.getCenter(centro).clone(), borde.getSize(centro).length() / 2 + 24); this.group.add(mesh);
    }
  }
  private variante(s: Spot) { const f = FLORA[s.kind].formas; return f.length < 2 ? f[0] : f[Math.floor((Math.abs(Math.sin(s.x * 7.3 + s.y * 3.9) * 9571.3) % 1) * f.length)]; }
  private m = new THREE.Matrix4(); private q = new THREE.Quaternion(); private up = new THREE.Vector3(0, 1, 0); private en = new THREE.Vector3(); private talla = new THREE.Vector3();
  private pose(s: Spot) { const turn = s.x * 3.1 + s.y * 1.7; this.q.setFromAxisAngle(this.up, turn); const tall = s.size * (0.9 + Math.abs(Math.sin(turn * 7)) * 0.28); return this.m.compose(this.en.set(s.x, (s.z ?? this.terrain.height(s.x, s.y)) - 0.1, -s.y), this.q, this.talla.set(s.size, tall, s.size)); }
  /** Reparte los anillos alrededor de la cámara. Con `active` en falso todo queda en retrato. */
  update(x: number, y: number, active: boolean) {
    if (!active) { if (air.uEye.value.y < 1e8) { air.uEye.value.set(9e9, 9e9, 9e9); for (const q of this.rings.values()) for (const r of q) r.mesh.count = 0; this.last.set(9e9, 9e9); } return; }
    if (Math.hypot(this.last.x - x, this.last.y - y) < 7) return; this.last.set(x, y); air.uEye.value.set(x, 0, -y);
    const reach = Math.ceil(MIDDLE / 70), ci = Math.floor(x / 70), cj = Math.floor(y / 70); for (const q of this.rings.values()) for (const r of q) r.mesh.count = 0;
    for (let i = -reach; i <= reach; i++) for (let j = -reach; j <= reach; j++) for (const s of this.cells.get(`${ci + i},${cj + j}`) ?? []) { const d = Math.hypot(s.x - x, s.y - y); if (d >= MIDDLE) continue; const [cerca, media] = this.rings.get(this.variante(s))!, r = d < NEAR && cerca.mesh.count < cerca.mesh.instanceMatrix.count ? cerca : media; if (r.mesh.count < r.mesh.instanceMatrix.count) r.mesh.setMatrixAt(r.mesh.count++, this.pose(s)); }
    for (const q of this.rings.values()) for (const r of q) r.mesh.instanceMatrix.needsUpdate = true;
  }
}

/** Pasto alrededor de quien camina, solo donde el suelo es campo o parque. */
export class Grass {
  readonly mesh: THREE.InstancedMesh; private last = new THREE.Vector2(9e9, 9e9);
  constructor(private terrain: Pick<Terrain, 'height'>, private open: (x: number, y: number) => boolean, private reach = 26, private step = 0.3) {
    const p: number[] = [], uv: number[] = [], sway: number[] = [], ix: number[] = [];
    for (let k = 0; k < 3; k++) { const a = (k / 3) * Math.PI + 0.3, dx = Math.cos(a) * 0.3, dz = Math.sin(a) * 0.3, ox = Math.sin(k * 2.1) * 0.07, oz = Math.cos(k * 2.1) * 0.07, de = sway.length; for (const [w, v] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { p.push(ox + dx * w, v * 0.165 - 0.025, oz + dz * w); uv.push(k * 0.31 + (w > 0 ? 0.3 : 0), v); sway.push(v * 0.22); } ix.push(de, de + 1, de + 2, de, de + 2, de + 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(p.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('sway', new THREE.Float32BufferAttribute(sway, 1)); g.setIndex(ix);
    const n = Math.ceil((reach * 2) / step) ** 2; this.mesh = new THREE.InstancedMesh(g, hierba(), n); this.mesh.name = 'hierba'; this.mesh.count = 0; this.mesh.frustumCulled = false; this.mesh.receiveShadow = true;
  }
  update(x: number, y: number, active: boolean) {
    if (!active) { this.mesh.count = 0; this.last.set(9e9, 9e9); return; }
    if (this.last.distanceTo(new THREE.Vector2(x, y)) < 3) return; this.last.set(x, y);
    const { step, reach } = this, m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0); let k = 0;
    for (let i = Math.floor((x - reach) / step); i * step < x + reach; i++) for (let j = Math.floor((y - reach) / step); j * step < y + reach; j++) {
      const h = Math.abs(Math.sin(i * 127.1 + j * 311.7) * 43758.5) % 1, h2 = (h * 97.3) % 1, px = (i + h) * step, py = (j + h2) * step, d = Math.hypot(px - x, py - y); if (d > reach * (0.62 + h2 * 0.38) || !this.open(px, py)) continue;
      const s = 0.7 + h * 0.6, alto = s * (0.55 + ((h * 31.7) % 1) * 0.75) * Math.min(1, (reach - d) / 7); m.compose(new THREE.Vector3(px, this.terrain.height(px, py) + 0.17, -py), q.setFromAxisAngle(up, h * 6.283), new THREE.Vector3(s, alto, s)); if (k < this.mesh.instanceMatrix.count) this.mesh.setMatrixAt(k++, m);
    }
    this.mesh.count = k; this.mesh.instanceMatrix.needsUpdate = true;
  }
}
