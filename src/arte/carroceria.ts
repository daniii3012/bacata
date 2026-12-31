// Carrocerías: cuerpos curvos hechos por secciones, con pintura que refleja el cielo, vidrio, farolas y polvo.
import * as THREE from 'three';
import { paint } from './materia.ts';

export const MATTE = 0, PAINT = 1, GLASS = 2, LAMP = 3, STOP = 4, METAL = 5, LED = 6;
type Point2 = [number, number]; type Look = [string, number]; type Section = { z: number; ring: Point2[] };
const tones = new Map<string, THREE.Color>(); const hue = (hex: string) => tones.get(hex) ?? tones.set(hex, new THREE.Color(hex)).get(hex)!;

export const bodywork = paint(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), ['attribute float finish; varying float vFinish; varying vec3 vOut;', `vFinish = finish; vOut = objectNormal;\n#ifdef USE_INSTANCING\n vOut = mat3(instanceMatrix) * vOut;\n#endif\n vOut = mat3(modelMatrix) * vOut;`], 'varying float vFinish; varying vec3 vOut;', `
  { vec3 V = normalize(cameraPosition - vWorld), N = normalize(vOut); if (dot(N, V) < 0.) N = -N; float f = floor(vFinish + .5), nv = max(dot(N, V), 0.); vec3 R = reflect(-V, N);
    vec3 suelo = mix(vec3(.07, .075, .085), uHaze * .3, .35) * (1. - uNight * .75); float borde = .02 + .26 * grano(vec2(atan(R.x, R.z) * .45, .17)).r; vec3 entorno = mix(suelo, cielo(vec3(R.x, max(R.y, .01), R.z)), smoothstep(borde - .05, borde + .03, R.y));
    float chispa = pow(max(dot(R, uSun), 0.), 140.) * (1. - uNight * .7), roce = pow(1. - nv, 5.), polvo = grano(vWorld.xz * .4 + vWorld.y).g;
    if (f == 1.) { diffuseColor.rgb *= .9 + .16 * polvo; brillo += entorno * (.045 + .62 * roce) + uSunTone * chispa * 2.4; }
    else if (f == 2.) { diffuseColor.rgb = vec3(.012, .016, .02); brillo += entorno * (.16 + .72 * roce) + uSunTone * chispa * 3.; }
    else if (f == 3.) brillo += diffuseColor.rgb * (.22 + 3.4 * uNight) + entorno * .1;
    else if (f == 4.) brillo += diffuseColor.rgb * (.12 + 1.7 * uNight) + entorno * .06;
    else if (f == 5.) { brillo += diffuseColor.rgb * entorno * (.55 + .4 * roce) + uSunTone * chispa; diffuseColor.rgb *= .5; }
    else if (f == 6.) { vec2 d = vec2(dot(vWorld.xz, normalize(vec2(-N.z, N.x) + 1e-5)), vWorld.y) * 26.; float on = step(.42, grano(floor(d) * vec2(.031, .11)).b) * smoothstep(.5, .3, length(fract(d) - .5)); diffuseColor.rgb = vec3(.01); brillo += diffuseColor.rgb + vec3(1.6, .72, .08) * on; }
    else diffuseColor.rgb *= .84 + .28 * polvo; }`);

export class Shell {
  private position: number[] = []; private normal: number[] = []; private color: number[] = []; private finish: number[] = [];
  private put(p: THREE.Vector3, n: THREE.Vector3, [tint, finish]: Look) { const c = hue(tint); this.position.push(p.x, p.y, p.z); this.normal.push(n.x, n.y, n.z); this.color.push(c.r, c.g, c.b); this.finish.push(finish); }
  /** Une secciones de igual número de puntos. `look(i, k)` da tono y acabado al tramo i y al lado k; suaviza salvo en aristas marcadas. */
  loft(sections: Section[], look: (span: number, side: number) => Look, end: Look = ['#26272b', MATTE], crease = 0.5) {
    const at = sections.map((s) => s.ring.map(([x, y]) => new THREE.Vector3(x, y, s.z))), sides = at[0].length - 1, spans = at.length - 1, middle = at.map((r) => r.reduce((s, p) => s.add(p), new THREE.Vector3()).divideScalar(r.length));
    const flat = Array.from({ length: spans }, (_, i) => Array.from({ length: sides }, (_, k) => { const n = at[i + 1][k + 1].clone().sub(at[i][k]).cross(at[i + 1][k].clone().sub(at[i][k + 1])); if (n.lengthSq() < 1e-12) return n; n.normalize(); const c = at[i][k].clone().add(at[i + 1][k + 1]).multiplyScalar(0.5), out = c.sub(middle[i].clone().add(middle[i + 1]).multiplyScalar(0.5)); return n.dot(out) < 0 ? n.negate() : n; }));
    const smooth = (i: number, k: number, own: THREE.Vector3) => { const n = new THREE.Vector3(); for (const a of [i - 1, i]) for (const b of [k - 1, k]) { const f = flat[a]?.[b]; if (f && f.dot(own) > crease) n.add(f); } return n.lengthSq() ? n.normalize() : own; };
    for (let i = 0; i < spans; i++) for (let k = 0; k < sides; k++) { const f = flat[i][k], tint = look(i, k); if (!f.lengthSq()) continue; for (const [a, b] of [[i, k], [i + 1, k], [i, k + 1], [i, k + 1], [i + 1, k], [i + 1, k + 1]]) this.put(at[a][b], smooth(a, b, f), tint); }
    for (const [i, z] of [[0, Math.sign(sections[0].z - sections[1].z)], [spans, Math.sign(sections[spans].z - sections[spans - 1].z)]]) { const n = new THREE.Vector3(0, 0, z); for (let k = 0; k <= sides; k++) for (const p of [middle[i], at[i][k], at[i][(k + 1) % (sides + 1)]]) this.put(p, n, end); }
    const down = new THREE.Vector3(0, -1, 0); for (let i = 0; i < spans; i++) for (const p of [at[i][0], at[i][sides], at[i + 1][0], at[i + 1][0], at[i][sides], at[i + 1][sides]]) this.put(p, down, ['#17181a', MATTE]);
    return this;
  }
  add(g: THREE.BufferGeometry, look: Look, at: [number, number, number] = [0, 0, 0], spin: [number, number, number] = [0, 0, 0]) {
    const s = g.index ? g.toNonIndexed() : g, m = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...spin)).setPosition(...at), p = new THREE.Vector3(), n = new THREE.Vector3();
    for (let i = 0; i < s.attributes.position.count; i++) this.put(p.fromBufferAttribute(s.attributes.position, i).applyMatrix4(m), n.fromBufferAttribute(s.attributes.normal, i).transformDirection(m), look); return this;
  }
  box(w: number, h: number, d: number, look: Look, at: [number, number, number], spin?: [number, number, number]) { return this.add(new THREE.BoxGeometry(w, h, d), look, at, spin); }
  ball(a: number, b: number, c: number, look: Look, at: [number, number, number]) { return this.add(new THREE.SphereGeometry(1, 10, 7).scale(a, b, c), look, at); }
  tube(points: [number, number, number][], r: number, look: Look, sides = 6) { return this.add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points.map((p) => new THREE.Vector3(...p)), false, 'catmullrom', 0.1), Math.max(2, points.length * 2), r, sides), look); }
  mesh(name = '') { const g = new THREE.BufferGeometry(); for (const [k, v, n] of [['position', this.position, 3], ['normal', this.normal, 3], ['color', this.color, 3], ['finish', this.finish, 1]] as const) g.setAttribute(k, new THREE.Float32BufferAttribute(v, n)); const mesh = new THREE.Mesh(g, bodywork); mesh.castShadow = mesh.receiveShadow = true; mesh.name = name; return mesh; }
}
const mirror = (half: Point2[]): Point2[] => [...half, ...half.slice(0, half.at(-1)![0] === 0 ? -1 : undefined).reverse().map(([x, y]): Point2 => [-x, y])];
const RUBBER: Look = ['#1c1d20', MATTE], TRIM: Look = ['#232528', MATTE], CHROME: Look = ['#c9cdd0', METAL], WHITE: Look = ['#fff1cf', LAMP], RED: Look = ['#c81f18', STOP], WINDOW: Look = ['#10161a', GLASS], PLATE: Look = ['#e9b92c', MATTE];

/** Rueda con llanta de radios; gira sola con el avance. */
export function wheel(r: number, w: number, at: [number, number, number], front = false, rim = '#b9bec2') {
  const s = new Shell(), tire = new THREE.LatheGeometry([[r * 0.62, -w / 2], [r * 0.9, -w / 2], [r, -w * 0.32], [r, w * 0.32], [r * 0.9, w / 2], [r * 0.62, w / 2]].map(([x, y]) => new THREE.Vector2(x, y)), 18); tire.rotateZ(Math.PI / 2); s.add(tire, RUBBER);
  const disc = new THREE.CylinderGeometry(r * 0.63, r * 0.63, w * 0.72, 14); disc.rotateZ(Math.PI / 2); s.add(disc, ['#2b2d30', MATTE]);
  for (let i = 0; i < 5; i++) { const a = (i / 5) * Math.PI * 2; s.box(w * 0.86, r * 0.56, r * 0.16, [rim, METAL], [0, Math.cos(a) * r * 0.32, Math.sin(a) * r * 0.32], [a, 0, 0]); }
  const hub = new THREE.CylinderGeometry(r * 0.17, r * 0.17, w * 0.94, 8); hub.rotateZ(Math.PI / 2); s.add(hub, [rim, METAL]);
  const mesh = s.mesh(front ? 'rueda-giro' : 'rueda'); mesh.position.set(...at); mesh.rotation.order = 'YXZ'; mesh.userData.r = r; return mesh;
}
const arch = (s: Shell, x: number, r: number, z: number) => { for (const k of [-1, 1]) { const g = new THREE.CylinderGeometry(r * 1.2, r * 1.2, 0.04, 18); g.rotateZ(Math.PI / 2); s.add(g, RUBBER, [k * x, r, z]); } };

type CarStyle = { color: string; roof?: string; length?: number; width?: number; tall?: number; trunk?: number; taxi?: boolean };
/** Automóvil: `trunk` es el largo del baúl; con 0 queda compacto. */
export function car({ color, roof = color, length = 4.2, width = 0.86, tall = 1.46, trunk = 0.75, taxi = false }: CarStyle) {
  const s = new Shell(), h = length / 2, w = width, axle = h - 0.78, r = 0.31;
  const hull = (z: number, k: number, y0: number, y1: number): Section => ({ z, ring: mirror([[w * k * 0.9, y0], [w * k, y0 + 0.14], [w * k * 1.015, y0 + (y1 - y0) * 0.55], [w * k * 0.985, y1 - 0.09], [w * k * 0.9, y1 - 0.015], [w * k * 0.5, y1 + 0.02], [0, y1 + 0.03]]) });
  const back = trunk ? 0.95 : 1;
  s.loft([hull(-h, 0.74, 0.36, 0.6), hull(-h + 0.07, 0.87, 0.27, 0.7), hull(-h + 0.3, 0.96, 0.2, 0.78), hull(-h + 0.8, 1, 0.19, 0.84), hull(-h + 1.2, 1, 0.19, 0.91), hull(0, 1, 0.19, 0.93), hull(h - 0.9, 1, 0.19, back), hull(h - 0.3, 0.97, 0.21, back), hull(h - 0.06, 0.9, 0.28, back - 0.07), hull(h, 0.8, 0.38, back - 0.16)],
    (_, k) => (k === 0 || k === 11 ? TRIM : [color, PAINT]), [color, PAINT]);
  const z0 = -h + 1.08, z1 = h - (trunk ? trunk * 0.62 : 0.08), front = z0 + 0.74, rear = z1 - (trunk ? 0.62 : 0.34), mid = (front + rear) / 2 - 0.08, top = tall;
  const glass = (z: number, y: number, k = 1): Section => { const u = Math.max(0.02, (y - 0.88) / (top - 0.88)), b = w * 0.93 * k, a = b - (b - w * 0.7) * u; return { z, ring: mirror([[b, 0.86], [a, 0.88 + (y - 0.93) * 0.94], [a * 0.9, y - 0.006], [a * 0.5, y + 0.02 * u], [0, y + 0.03 * u]]) }; };
  const cuts: [number, number, boolean?][] = [[z0, 0.9], [front, top - 0.05], [front + 0.07, top - 0.03, true], [mid, top], [mid + 0.09, top, true], [rear - 0.09, top - 0.03], [rear, top - 0.06, true], [z1, back - 0.02]];
  s.loft(cuts.map(([z, y]) => glass(z, y)), (i, k) => (k === 0 || k === 7 ? (cuts[i + 1][2] ? [color, PAINT] : WINDOW) : i === 0 || i === cuts.length - 2 ? (k === 1 || k === 6 ? [color, PAINT] : WINDOW) : [roof, PAINT]), WINDOW, 0.7);
  for (const k of [-1, 1]) {
    s.ball(0.2, 0.085, 0.13, WHITE, [k * w * 0.68, 0.64, -h + 0.13]).ball(0.13, 0.1, 0.1, RED, [k * w * 0.72, back - 0.2, h - 0.09]).box(0.17, 0.11, 0.07, [color, PAINT], [k * (w + 0.06), 0.97, z0 + 0.5], [0, k * 0.25, 0]);
    for (const z of [front + 0.02, mid + 0.045]) s.box(0.012, 0.5, 0.012, TRIM, [k * (w * 1.013), 0.62, z]); for (const z of [mid - 0.12, rear - 0.2]) s.box(0.03, 0.03, 0.15, CHROME, [k * (w * 1.012), 0.78, z]);
  }
  s.box(w * 0.95, 0.13, 0.05, TRIM, [0, 0.47, -h - 0.005]).box(0.36, 0.13, 0.02, PLATE, [0, 0.38, -h - 0.04]).box(0.36, 0.13, 0.02, PLATE, [0, back - 0.36, h + 0.015]);
  if (taxi) { s.box(0.5, 0.17, 0.17, ['#fbf4da', LAMP], [0, top + 0.12, mid + 0.05]); for (const k of [-1, 1]) for (let i = 0; i < 7; i++) s.box(0.014, 0.075, 0.15, [i % 2 ? '#1d1e21' : '#e9e6dc', PAINT], [k * w * 1.018, 0.56, -0.62 + i * 0.2]); }
  arch(s, w * 0.995, r, -axle); arch(s, w * 0.995, r, axle);
  const g = new THREE.Group(); g.add(s.mesh('carroceria')); for (const z of [-axle, axle]) for (const k of [-1, 1]) g.add(wheel(r, 0.2, [k * (w - 0.075), r, z], z < 0)); return g;
}

type Coach = { length: number; width: number; floor: number; tall: number; color: string; low?: string; band?: string; top?: string; sill?: number; head?: number; bay?: number; front?: number; back?: number; doors?: number[]; pillar?: Look };
/** Vagón o bus: caja redondeada con ventanería continua, parales y puntas curvas (`front`, `back` = metros de curva). */
export function coach(s: Shell, c: Coach) {
  const { length, width: w, floor, tall, color, low = color, band = low, top = '#e6e2d8', sill = floor + 0.95, head = sill + 1.12, bay = 1.45, front = 0.5, back = 0.3, doors = [], pillar = ['#1a1f23', MATTE] } = c, h = length / 2;
  const ring = (z: number, k: number, drop = 0, rise = 0): Section => ({ z, ring: mirror([[w * 0.95 * k, floor + rise], [w * k, floor + 0.16 + rise], [w * k, sill - 0.24], [w * k, sill], [w * 0.985 * k, head - drop * 0.6], [w * 0.95 * k, head + 0.16 - drop], [w * 0.78 * k, tall - 0.07 - drop], [w * 0.4 * k, tall - drop], [0, tall + 0.02 - drop]]) });
  const cuts: { s: Section; kind: 'cara' | 'vidrio' | 'paral' }[] = [], push = (z: number, k: number, kind: 'cara' | 'vidrio' | 'paral', drop = 0, rise = 0) => cuts.push({ s: ring(z, k, drop, rise), kind });
  if (front) { push(-h, 0.8, 'cara', 0.3, 0.12); push(-h + front * 0.16, 0.9, 'cara', 0.16, 0.05); push(-h + front * 0.5, 0.97, 'cara', 0.05); } push(-h + front, 1, 'cara');
  const z0 = -h + front, z1 = h - back, n = Math.max(1, Math.round((z1 - z0) / bay)), step = (z1 - z0) / n; for (let i = 0; i < n; i++) { push(z0 + i * step + 0.07, 1, 'paral'); push(z0 + (i + 1) * step - 0.07, 1, 'vidrio'); } push(z1, 1, 'paral');
  if (back) { push(h - back * 0.4, 0.97, 'cara', 0.05); push(h, 0.88, 'cara', 0.18); }
  s.loft(cuts.map((c) => c.s), (i, k) => { const m = Math.min(k, 15 - k), kind = cuts[i + 1].kind; return m === 0 ? TRIM : m === 1 ? [low, PAINT] : m === 2 ? [band, PAINT] : m === 3 ? (kind === 'vidrio' || kind === 'cara' ? WINDOW : pillar) : m === 4 || m === 5 ? [color, PAINT] : [top, PAINT]; }, [color, PAINT], 0.6);
  for (const z of doors) s.box(0.03, head - floor - 0.16, 1.2, [color, PAINT], [w + 0.005, (head + floor) / 2 + 0.03, z]).box(0.03, head - floor - 0.5, 0.5, WINDOW, [w + 0.02, (head + floor) / 2 + 0.06, z - 0.28]).box(0.03, head - floor - 0.5, 0.5, WINDOW, [w + 0.02, (head + floor) / 2 + 0.06, z + 0.28]);
  return { sill, head, h };
}
function board(text: string, w: number, h: number) {
  const c = document.createElement('canvas'); c.width = 512; c.height = Math.round((512 * h) / w); const g = c.getContext('2d')!; g.fillStyle = '#0c0d0e'; g.fillRect(0, 0, 512, c.height); g.fillStyle = '#ffb02e'; g.font = `700 ${c.height * 0.66}px "Archivo", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 256, c.height * 0.54, 490); g.fillStyle = 'rgba(0,0,0,.34)'; for (let y = 0; y < c.height; y += 5) g.fillRect(0, y, 512, 1.6); for (let x = 0; x < 512; x += 5) g.fillRect(x, 0, 1.6, c.height);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t })); m.rotation.y = Math.PI; m.name = 'tablero'; return m;
}
type BusStyle = { length: number; color: string; low?: string; band: string; top?: string; front?: boolean; back?: boolean; route?: string; doors?: number[]; tall?: number };
export function bus({ length, color, low = color, band, top, front = true, back = true, route, doors = [], tall = 3.12 }: BusStyle) {
  const s = new Shell(), { sill, head, h } = coach(s, { length, width: 1.27, floor: 0.34, tall, color, low, band, top, sill: 1.32, head: 2.5, front: front ? 0.62 : 0, back: back ? 0.34 : 0, doors }), axle = h - (length > 9 ? 2.5 : 1.35), r = 0.47;
  if (front) { s.box(1.9, head - sill + 0.1, 0.05, WINDOW, [0, (head + sill) / 2 + 0.02, -h - 0.015]).box(0.03, head - sill, 0.02, TRIM, [0, (head + sill) / 2, -h - 0.045]).box(1.5, 0.27, 0.05, ['#0c0d0e', LED], [0, head + 0.2, -h - 0.02]).box(2, 0.2, 0.14, TRIM, [0, 0.5, -h + 0.02]).box(0.5, 0.17, 0.02, PLATE, [0, 0.62, -h - 0.06]); for (const k of [-1, 1]) s.ball(0.2, 0.12, 0.09, WHITE, [k * 0.78, 0.86, -h + 0.04]).ball(0.07, 0.24, 0.1, TRIM, [k * 1.42, 2.05, -h + 0.02]).tube([[k * 1.1, 2.5, -h + 0.2], [k * 1.36, 2.45, -h + 0.04], [k * 1.42, 2.25, -h + 0.02]], 0.022, TRIM, 5); }
  if (back) { s.box(1.6, 0.75, 0.04, WINDOW, [0, 2.05, h + 0.01]).box(1.5, 0.45, 0.04, TRIM, [0, 0.95, h + 0.01]); for (const k of [-1, 1]) s.box(0.16, 0.42, 0.05, RED, [k * 0.92, 1.15, h + 0.01]); }
  s.box(1.5, 0.2, Math.min(3, length * 0.3), ['#d5d2c8', MATTE], [0, tall + 0.1, h * 0.25]);
  const zs = front ? [-axle, axle] : [axle * 0.6]; for (const z of zs) arch(s, 1.268, r, z);
  const g = new THREE.Group(); g.add(s.mesh('carroceria')); for (const z of zs) for (const k of [-1, 1]) g.add(wheel(r, 0.29, [k * 1.15, r, z], z < 0 && front, '#9aa0a3')); if (route) { const b = board(route, 1.5, 0.27); b.position.set(0, head + 0.2, -h - 0.05); g.add(b); } return g;
}
export function articulated(route?: string) {
  const g = new THREE.Group(), red = '#b9211a', gold = '#e3ab2e'; g.add(bus({ length: 10.4, color: red, band: gold, top: '#c23a2f', back: false, route, doors: [], tall: 3.2 }));
  const tail = bus({ length: 7.6, color: red, band: gold, top: '#c23a2f', front: false, tall: 3.2 }); tail.position.z = 4.45; tail.name = 'remolque-cuerpo';
  const fold = new Shell(); for (let i = 0; i < 5; i++) fold.box(2.36 - (i % 2) * 0.14, 2.6, 0.13, ['#25272a', MATTE], [0, 1.78, -0.28 + i * 0.14]); const hinge = new THREE.Group(); hinge.name = 'remolque'; hinge.position.z = 5.3; hinge.add(tail, fold.mesh('fuelle')); g.add(hinge); return g;
}
export function bicycle(color = '#1f8f86') {
  const s = new Shell(), c: Look = [color, PAINT], k: Look = ['#202226', MATTE], F: [number, number, number] = [0, 0.34, -0.54], B: [number, number, number] = [0, 0.34, 0.5], P: [number, number, number] = [0, 0.29, 0.06], S: [number, number, number] = [0, 0.8, 0.24], H: [number, number, number] = [0, 0.86, -0.38];
  s.tube([P, S], 0.018, c).tube([P, [0, 0.72, -0.4]], 0.021, c).tube([S, [0, 0.84, -0.37]], 0.017, c).tube([[0, 0.76, 0.22], B], 0.011, c).tube([P, B], 0.012, c).tube([H, [0, 0.62, -0.43], F], 0.015, c).tube([S, [0, 0.93, 0.28]], 0.013, CHROME).ball(0.075, 0.03, 0.13, k, [0, 0.95, 0.29]).tube([[0, 0.86, -0.38], [0, 0.98, -0.42]], 0.014, CHROME).tube([[-0.24, 1, -0.38], [-0.12, 0.99, -0.45], [0.12, 0.99, -0.45], [0.24, 1, -0.38]], 0.014, k).box(0.2, 0.02, 0.07, k, [0, 0.29, 0.06]).box(0.06, 0.05, 0.05, WHITE, [0, 0.93, -0.47]).box(0.05, 0.04, 0.03, RED, [0, 0.82, 0.31]);
  const g = new THREE.Group(); g.add(s.mesh('cuadro'));
  for (const at of [F, B]) { const w = new Shell(); w.add(new THREE.TorusGeometry(0.325, 0.017, 6, 26).rotateY(Math.PI / 2), RUBBER).add(new THREE.TorusGeometry(0.303, 0.009, 4, 26).rotateY(Math.PI / 2), CHROME); for (let i = 0; i < 9; i++) w.box(0.004, 0.6, 0.004, CHROME, [0, 0, 0], [(i / 9) * Math.PI, 0, 0]); const m = w.mesh(at === F ? 'rueda-giro' : 'rueda'); m.position.set(...at); m.rotation.order = 'YXZ'; m.userData.r = 0.34; g.add(m); } return g;
}
export function motorbike(color = '#a92a22') {
  const s = new Shell(), c: Look = [color, PAINT], k: Look = ['#1d1f22', MATTE];
  s.ball(0.17, 0.15, 0.28, c, [0, 0.84, -0.16]).ball(0.14, 0.075, 0.38, k, [0, 0.83, 0.34]).ball(0.12, 0.09, 0.2, c, [0, 0.82, 0.68]).ball(0.17, 0.17, 0.2, ['#5c6064', METAL], [0, 0.48, -0.02]).tube([[0.13, 0.4, -0.16], [0.17, 0.28, 0.1], [0.18, 0.36, 0.72]], 0.038, CHROME, 7).tube([[0, 0.9, -0.42], [0, 0.6, 0.1], [0, 0.34, 0.62]], 0.03, k);
  for (const x of [-0.09, 0.09]) s.tube([[x, 0.98, -0.46], [x, 0.32, -0.7]], 0.024, CHROME); s.tube([[-0.34, 1.04, -0.32], [-0.16, 1.05, -0.45], [0.16, 1.05, -0.45], [0.34, 1.04, -0.32]], 0.016, k).ball(0.1, 0.11, 0.09, WHITE, [0, 0.93, -0.6]).box(0.12, 0.05, 0.03, RED, [0, 0.84, 0.88]).box(0.2, 0.14, 0.02, PLATE, [0, 0.68, 0.9]).add(new THREE.CylinderGeometry(0.36, 0.36, 0.13, 14, 1, true, 0.3, 1.6).rotateZ(Math.PI / 2).rotateX(-1.2), c, [0, 0.33, -0.7]);
  for (const x of [-1, 1]) s.tube([[x * 0.26, 1.05, -0.42], [x * 0.33, 1.2, -0.45]], 0.008, k, 4).ball(0.07, 0.045, 0.015, k, [x * 0.35, 1.23, -0.45]);
  const g = new THREE.Group(); g.add(s.mesh('chasis'), wheel(0.31, 0.11, [0, 0.31, -0.7], true), wheel(0.31, 0.13, [0, 0.31, 0.62])); return g;
}
/** Vagón del metro: rojo y amarillo; la punta inclinada recuerda al águila del escudo. */
export function metroCar(nose: -1 | 0 | 1) {
  const s = new Shell(), red = '#a81c19', gold = '#e2a728', pale = '#cfd1ce', w = 1.45, half = 11, tip = nose ? 4 : 0, length = 22 - tip - (nose ? 0 : 0.4);
  // La caja se arma centrada y la nariz se añade hacia +z; al final se gira y se corre para que el vagón ocupe sus 22 m.
  coach(s, { length, width: w, floor: 0.5, tall: 3.72, color: red, band: gold, top: pale, sill: 1.62, head: 2.92, bay: 2.05, front: 0, back: 0, pillar: [red, PAINT] });
  const end = length / 2;
  if (nose) {
    s.loft([0, 0.18, 0.4, 0.62, 0.82, 1].map((u) => { const k = 1 - 0.36 * u * u, d = 1.35 * u * u; return { z: end + u * tip, ring: mirror([[w * 0.95 * k, 0.5 + u * u * 0.12], [w * k, 0.72], [w * k, 1.38], [w * k, 1.62], [w * 0.985 * k, 2.92 - d * 0.55], [w * 0.95 * k, 3.1 - d * 0.75], [w * 0.78 * k, 3.65 - d], [w * 0.4 * k, 3.72 - d * 1.02], [0, 3.74 - d * 1.02]]) }; }),
      (i, k) => { const m = Math.min(k, 15 - k); return m === 0 ? TRIM : m === 1 ? [red, PAINT] : m === 2 ? [gold, PAINT] : m === 3 ? (i ? WINDOW : [red, PAINT]) : i >= 2 ? WINDOW : m > 5 ? [pale, PAINT] : [red, PAINT]; }, WINDOW, 0.6);
    for (const x of [-1, 1]) s.box(0.42, 0.1, 0.12, WHITE, [x * 0.55, 1.2, end + tip + 0.02]).box(0.2, 0.07, 0.1, RED, [x * 0.75, 0.98, end + tip - 0.02]); s.box(1.2, 0.35, 0.3, TRIM, [0, 0.72, end + tip - 0.1]);
  }
  s.box(1.9, 0.34, 12, ['#b9bbb8', MATTE], [0, 3.86, 0]).box(2.2, 0.5, length - 3, ['#2e3134', MATTE], [0, 0.34, 0]);
  for (let z = -end + 2.6; z < end - 1.5; z += 4.1) for (const x of [-1, 1]) { s.box(0.04, 2.1, 1.35, ['#c13026', PAINT], [x * (w + 0.005), 1.78, z]); for (const o of [-0.32, 0.32]) s.box(0.04, 1.05, 0.5, WINDOW, [x * (w + 0.022), 2.2, z + o]); }
  const mesh = s.mesh('vagon-cuerpo'), g = new THREE.Group(); if (nose) { mesh.rotation.y = nose < 0 ? Math.PI : 0; mesh.position.z = nose * (half - tip - end); } g.add(mesh); return g;
}
export function carriage(color: string, length: number, stripe = '#e6dcc2') {
  const s = new Shell(), { h } = coach(s, { length, width: 1.18, floor: 0.75, tall: 3.35, color, band: stripe, top: '#4a4641', sill: 1.75, head: 2.75, bay: 1.25, front: 0.14, back: 0.14, pillar: [color, PAINT] });
  s.box(2, 0.16, length + 0.5, ['#2c2d2e', MATTE], [0, 0.72, 0]); const g = new THREE.Group(); g.add(s.mesh('vagon-cuerpo')); for (const z of [-h + 1.4, h - 1.4]) for (const k of [-1, 1]) g.add(wheel(0.38, 0.12, [k * 0.76, 0.38, z], false, '#54585b')); return g;
}
export function locomotive() {
  const s = new Shell(), black: Look = ['#23282a', PAINT], brass: Look = ['#c79a3e', METAL], red: Look = ['#7d2720', PAINT], pipe = (r: number, l: number, sides = 20) => new THREE.CylinderGeometry(r, r, l, sides).rotateX(Math.PI / 2);
  s.box(2.1, 0.34, 8.6, black, [0, 1.12, 0.2]).add(pipe(0.86, 5.2), black, [0, 2.2, -1.5]).add(pipe(0.92, 0.5), ['#34393b', PAINT], [0, 2.2, -4]); for (const z of [-3.2, -1.6, 0]) s.add(pipe(0.885, 0.09), brass, [0, 2.2, z]);
  s.add(new THREE.LatheGeometry([[0.2, 0], [0.2, 0.8], [0.4, 1.15], [0.42, 1.35], [0.3, 1.36]].map(([x, y]) => new THREE.Vector2(x, y)), 14), black, [0, 2.95, -3.6]).add(new THREE.SphereGeometry(0.4, 14, 8), brass, [0, 3.05, -1.9]).add(new THREE.SphereGeometry(0.32, 12, 8), black, [0, 3.02, -0.4]).add(pipe(0.24, 0.34, 14), brass, [0, 3.15, -4.15]).ball(0.2, 0.2, 0.05, WHITE, [0, 3.15, -4.34]);
  coach(s, { length: 2.6, width: 1.2, floor: 1.2, tall: 4, color: red[0], band: red[0], top: '#2b2c2c', sill: 2.35, head: 3.35, bay: 1.2, front: 0.06, back: 0.06, pillar: red });
  for (let i = -4; i <= 4; i++) s.box(0.08, 0.75, 0.08, red, [i * 0.24, 0.6, -4.7 + Math.abs(i) * 0.09], [0.55, 0, 0]);
  const g = new THREE.Group(); g.add(s.mesh('caldera')); for (const [z, r] of [[-3.3, 0.42], [-1.6, 0.68], [0, 0.68], [1.6, 0.68], [3.5, 0.42]]) for (const k of [-1, 1]) g.add(wheel(r, 0.14, [k * 0.78, r, z], false, '#8d2a22')); const rod = new Shell(); for (const k of [-1, 1]) rod.box(0.05, 0.11, 3.5, CHROME, [k * 0.9, 0.62, 0]); g.add(rod.mesh('biela')); return g;
}
/** Cabina del cable: burbuja roja con vidrio alrededor, colgada de su brazo. */
export function gondola(color = '#b8261f') {
  const s = new Shell(), y = -4.25; coach(s, { length: 2.5, width: 1.02, floor: y, tall: y + 2.2, color, low: color, band: '#e8e2d4', top: '#ddd8cc', sill: y + 0.85, head: y + 1.75, bay: 0.95, front: 0.62, back: 0.62 });
  for (const w of [1, -1]) s.box(0.74, 0.86, 0.03, WINDOW, [0, y + 1.3, w * 1.245]);
  s.tube([[0, y + 2.2, 0], [0, -1.2, 0.1], [0.28, -0.5, 0.05], [0.1, 0, 0]], 0.055, ['#6c7175', METAL]).box(0.26, 0.24, 0.9, ['#3a3d42', MATTE], [0.02, 0.04, 0]); const g = new THREE.Group(); g.add(s.mesh('cabina')); return g;
}
