// Revisión de choques, solo en desarrollo: compara lo que se ve entre la rodilla y el pecho con lo que frena a quien camina.
// Se usa desde la consola con `bogota.choques()` estando a pie en el sitio que se quiere revisar.
import * as THREE from 'three';
import { WATER, type SolidWorld } from '../calle/mundo-solido.ts';

type Mancha = { que: string; x: number; y: number; area: number; peor: number };
export type Informe = { sitio: string; libre: number; atraviesa: Mancha[]; invisible: Mancha[]; lienzo: HTMLCanvasElement };
type Mundo = { scene: THREE.Scene; renderer: THREE.WebGLRenderer; world: SolidWorld; x: number; y: number; oculta: THREE.Object3D[]; /** Acomoda las copias para una cámara que mira desde arriba. */ previo: (camara: THREE.Camera) => void };
/** Cosas que se atraviesan sin que se sienta mal: hojas, telas, cables, animales y gente en movimiento. */
export const BLANDO = /^(relieve|lejania|calles|avenidas|manzanas|verdes|marcas|caminos|hierba|fauna|cables|sardinel|cascada|fondo|talud)/;

const VERTICE = /* glsl */ `uniform vec4 uCaja; uniform sampler2D uPiso; uniform vec2 uCorre; varying vec3 vSitio;
  void main(){ vec4 p = vec4(position, 1.);
  #ifdef USE_INSTANCING
    p = instanceMatrix * p;
  #endif
    p = modelMatrix * p; vSitio = p.xyz; vec2 q = (vec2(p.x, -p.z) - uCaja.xy) * uCaja.zw; float h = p.y - textureLod(uPiso, clamp(q, 0., 1.), 0.).r; gl_Position = vec4(q * 2. - 1. + uCorre * h, clamp(h * .01, -.9, .9), 1.); }`;
const TROZO = /* glsl */ `uniform vec4 uCaja; uniform sampler2D uPiso; uniform vec2 uFranja; uniform float uQuien; varying vec3 vSitio;
  void main(){ vec2 q = (vec2(vSitio.x, -vSitio.z) - uCaja.xy) * uCaja.zw; if (q.x < 0. || q.y < 0. || q.x > 1. || q.y > 1.) discard; float h = vSitio.y - texture2D(uPiso, q).r; if (h < uFranja.x || h > uFranja.y) discard;
    gl_FragColor = vec4(mod(uQuien, 256.) / 255., floor(uQuien / 256.) / 255., 0., 1.); }`;

export function auditar(m: Mundo, sitio: string, { lado = 44, radio = 0.45, franja = [0.4, 1.5] as [number, number] } = {}): Informe {
  const { scene, renderer, world, x, y } = m, PX = 1024, K = PX / lado, x0 = x - lado / 2, y0 = y - lado / 2, N = 128, piso = new Float32Array(N * N);
  const alto = (a: number, b: number) => world.piso(a, b) + world.lift(a, b);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) piso[j * N + i] = alto(x0 + ((i + 0.5) / N) * lado, y0 + ((j + 0.5) / N) * lado);
  const tex = new THREE.DataTexture(piso, N, N, THREE.RedFormat, THREE.FloatType); tex.magFilter = tex.minFilter = THREE.LinearFilter; tex.needsUpdate = true;
  const u = { uCaja: { value: new THREE.Vector4(x0, y0, 1 / lado, 1 / lado) }, uPiso: { value: tex }, uCorre: { value: new THREE.Vector2() }, uFranja: { value: new THREE.Vector2(...franja) }, uQuien: { value: 0 } };
  const material = new THREE.ShaderMaterial({ vertexShader: VERTICE, fragmentShader: TROZO, uniforms: u, side: THREE.DoubleSide }), nombres = ['?'], antes = new Map<THREE.Object3D, THREE.Object3D['onBeforeRender']>(), fuera: THREE.Object3D[] = [];
  const camara = new THREE.OrthographicCamera(-lado / 2, lado / 2, lado / 2, -lado / 2, 0, 4000); camara.position.set(x, 2000, -y); camara.up.set(0, 0, -1); camara.lookAt(x, 0, -y); camara.updateMatrixWorld(); m.previo(camara);
  for (const o of m.oculta) if (o.visible) { o.visible = false; fuera.push(o); }
  scene.traverse((o) => {
    const malla = o as THREE.InstancedMesh; if (!malla.isMesh) return; let nombre = o.name, p = o.parent; while (!nombre && p) { nombre = p.name; p = p.parent; }
    if (BLANDO.test(nombre) || (o as unknown as { isSkinnedMesh?: boolean }).isSkinnedMesh) { if (o.visible) { o.visible = false; fuera.push(o); } return; }
    const n = nombres.push(nombre || `? ${o.type} ${Object.keys(malla.geometry.attributes).length} ${malla.count ?? ''}`) - 1; antes.set(o, o.onBeforeRender); o.onBeforeRender = () => { u.uQuien.value = n; material.uniformsNeedUpdate = true; };
  });
  const rt = new THREE.WebGLRenderTarget(PX, PX, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }), bytes = new Uint8Array(PX * PX * 4), quien = new Uint16Array(PX * PX), fondo = scene.background, niebla = scene.fog, sombra = renderer.shadowMap.autoUpdate, limpio = new THREE.Color(), alfa = renderer.getClearAlpha(); renderer.getClearColor(limpio);
  scene.background = null; scene.fog = null; scene.overrideMaterial = material; renderer.shadowMap.autoUpdate = false; renderer.setClearColor(0, 0);
  // Las paredes son filos vistas desde arriba: se inclinan un poco hacia los cuatro lados para que dejen huella.
  for (const c of [[0.05, 0.05], [-0.05, 0.05], [0.05, -0.05], [-0.05, -0.05]]) { u.uCorre.value.set((c[0] * 2) / lado, (c[1] * 2) / lado); renderer.setRenderTarget(rt); renderer.clear(); renderer.render(scene, camara); renderer.readRenderTargetPixels(rt, 0, 0, PX, PX, bytes); for (let i = 0; i < quien.length; i++) if (bytes[i * 4 + 3]) quien[i] = bytes[i * 4] + bytes[i * 4 + 1] * 256; }
  renderer.setRenderTarget(null); scene.background = fondo; scene.fog = niebla; scene.overrideMaterial = null; renderer.shadowMap.autoUpdate = sombra; renderer.setClearColor(limpio, alfa); for (const [o, f] of antes) o.onBeforeRender = f; for (const o of fuera) o.visible = true; rt.dispose(); tex.dispose(); material.dispose();

  // Distancia de cada punto a lo dibujado más cercano.
  const d = new Float32Array(PX * PX).fill(1e6), de = new Uint16Array(PX * PX), D = Math.SQRT2; for (let i = 0; i < d.length; i++) if (quien[i]) { d[i] = 0; de[i] = quien[i]; }
  const pasa = (i: number, j: number, k: number) => { if (d[j] + k < d[i]) { d[i] = d[j] + k; de[i] = de[j]; } };
  for (let r = 1; r < PX; r++) for (let c = 1; c < PX - 1; c++) { const i = r * PX + c; pasa(i, i - 1, 1); pasa(i, i - PX, 1); pasa(i, i - PX - 1, D); pasa(i, i - PX + 1, D); }
  for (let r = PX - 2; r >= 0; r--) for (let c = PX - 2; c > 0; c--) { const i = r * PX + c; pasa(i, i + 1, 1); pasa(i, i + PX, 1); pasa(i, i + PX + 1, D); pasa(i, i + PX - 1, D); }

  // Adónde se llega caminando desde donde se está parado.
  const PASO = 4, M = PX / PASO, frena = new Uint8Array(M * M), h = new Float32Array(M * M), llega = new Uint8Array(M * M), en = (i: number): [number, number] => [x0 + (((i % M) + 0.5) * PASO) / K, y0 + ((Math.floor(i / M) + 0.5) * PASO) / K];
  for (let i = 0; i < M * M; i++) { const [a, b] = en(i); h[i] = alto(a, b); frena[i] = world.at(a, b) === WATER || world.resolve(a, b, radio, world.piso(a, b)).hit ? 1 : 0; }
  const cola = [Math.floor(M / 2) * M + Math.floor(M / 2)]; for (let e = 0; frena[cola[0]] && e < 400; e++) cola[0] = Math.floor(M / 2 + Math.sin(e) * e * 0.05) * M + Math.floor(M / 2 + Math.cos(e) * e * 0.05); llega[cola[0]] = 1;
  while (cola.length) { const i = cola.pop()!, c = i % M; for (const j of [c ? i - 1 : -1, c < M - 1 ? i + 1 : -1, i - M, i + M]) if (j >= 0 && j < M * M && !llega[j] && !frena[j] && Math.abs(h[j] - h[i]) < 0.3) { llega[j] = 1; cola.push(j); } }
  const medio = (i: number) => (Math.floor(i / M) * PASO + PASO / 2) * PX + (i % M) * PASO + PASO / 2, toca = (i: number) => { const c = i % M, f = Math.floor(i / M); for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) { const q = c + a, w = f + b; if (q >= 0 && w >= 0 && q < M && w < M && llega[w * M + q]) return true; } return false; };
  const tipo = new Uint8Array(M * M); for (let i = 0; i < M * M; i++) { const cerca = d[medio(i)] / K; if (llega[i] && cerca < 0.14) tipo[i] = 1; else if (frena[i] && cerca > radio + 0.3 && toca(i)) tipo[i] = 2; }
  const juntar = (t: number) => {
    const vistas = new Uint8Array(M * M), salida: Mancha[] = [];
    for (let s = 0; s < M * M; s++) { if (tipo[s] !== t || vistas[s]) continue; const pila = [s], celdas: number[] = []; vistas[s] = 1; while (pila.length) { const i = pila.pop()!; celdas.push(i); for (const j of [i - 1, i + 1, i - M, i + M, i - M - 1, i - M + 1, i + M - 1, i + M + 1]) if (j >= 0 && j < M * M && tipo[j] === t && !vistas[j]) { vistas[j] = 1; pila.push(j); } }
      const cuenta = new Map<string, number>(); let peor = 0, mejor = celdas[0]; for (const i of celdas) { const k = nombres[de[medio(i)]]; cuenta.set(k, (cuenta.get(k) ?? 0) + 1); const v = d[medio(i)] / K; if (t === 2 && v < 1000 && v > peor) { peor = v; mejor = i; } } const [a, b] = en(t === 2 ? mejor : celdas[celdas.length >> 1]);
      salida.push({ que: [...cuenta].sort((p, q) => q[1] - p[1])[0][0], x: +a.toFixed(1), y: +b.toFixed(1), area: +((celdas.length * PASO * PASO) / K / K).toFixed(2), peor: +peor.toFixed(2) }); }
    return salida.sort((p, q) => q.area - p.area);
  };
  const lienzo = document.createElement('canvas'); lienzo.width = lienzo.height = PX; const g = lienzo.getContext('2d')!, foto = g.createImageData(PX, PX);
  for (let r = 0; r < PX; r++) for (let c = 0; c < PX; c++) { const i = r * PX + c, k = Math.floor(r / PASO) * M + Math.floor(c / PASO), o = ((PX - 1 - r) * PX + c) * 4, base = quien[i] ? [40, 40, 46] : llega[k] ? [238, 234, 224] : frena[k] ? [176, 172, 164] : [214, 208, 196], t = tipo[k], v = t === 1 ? [226, 44, 40] : t === 2 && !quien[i] ? [48, 98, 230] : base; foto.data.set([v[0], v[1], v[2], 255], o); }
  g.putImageData(foto, 0, 0); return { sitio, libre: +((llega.reduce((a, b) => a + b, 0) * PASO * PASO) / K / K).toFixed(0), atraviesa: juntar(1), invisible: juntar(2), lienzo };
}
