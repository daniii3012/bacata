// Minimapa: la misma hoja del mapa grande, vista de cerca. A pie, plana y desde arriba; en un vehículo se inclina y levanta las casas.
import * as THREE from 'three';
import type { Carta } from '../mapa/carta.ts';
import type { Plan, Place } from '../mundo/plano.ts';

type Caja = [number, number, number, number];
const ALCANCE = 1100, FUERA = 750;

export class Minimap {
  private camara = new THREE.PerspectiveCamera(34, 1, 10, 4000); private hoja = new THREE.WebGLRenderTarget(4, 4, { samples: 4, type: THREE.HalfFloatType });
  private cuarto = new THREE.Scene(); private ojo = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); private vidrio: THREE.ShaderMaterial;
  private alza = 0; private rumbo = 0; private lejos = 400; private turno = 0; private marco: DOMRect | undefined; private v = new THREE.Vector3(); private anchos = new Map<string, number>();
  constructor(private plan: Plan, private carta: Carta, private target: HTMLCanvasElement) {
    this.vidrio = new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, uniforms: { tHoja: { value: this.hoja.texture }, uTam: { value: new THREE.Vector2(1, 1) }, uCielo: { value: new THREE.Color() } }, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }',
      fragmentShader: `uniform sampler2D tHoja; uniform vec2 uTam; varying vec2 vUv; void main(){ vec2 q = abs(vUv - .5) * uTam - uTam * .5 + 12.; float d = length(max(q, 0.)) - 12.; vec3 c = clamp(texture2D(tHoja, vUv).rgb, 0., 1.); c = mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c));
        // Sombra suave hacia el marco, para que se lea como una pieza del tablero.
        c *= 1. - .16 * smoothstep(-14., 0., d); gl_FragColor = vec4(c, 1. - smoothstep(-.7, .7, d)); }` });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.vidrio); m.frustumCulled = false; this.cuarto.add(m);
  }
  /** Al cambiar el tamaño de la ventana hay que volver a medir el recuadro. */
  medir() { this.marco = undefined; }

  /** Un cuadro: la hoja se redibuja una vez sí y otra no; el recuadro se pega siempre encima de la escena. */
  pintar(renderer: THREE.WebGLRenderer, dt: number, yo: { x: number; y: number; heading: number; speed: number }, enVehiculo: boolean, found: Set<string>, noche: boolean) {
    const r = (this.marco ??= this.target.getBoundingClientRect()); if (r.width < 4) { this.marco = undefined; return; }
    const paso = Math.min(1, dt * 3.2); this.alza += ((enVehiculo ? 1 : 0) - this.alza) * paso; if (Math.abs(this.alza - (enVehiculo ? 1 : 0)) < 0.002) this.alza = enVehiculo ? 1 : 0;
    this.rumbo += Math.atan2(Math.sin(yo.heading - this.rumbo), Math.cos(yo.heading - this.rumbo)) * Math.min(1, dt * 9); const meta = enVehiculo ? 330 + Math.min(300, Math.abs(yo.speed) * 11) : 400; this.lejos += (meta - this.lejos) * Math.min(1, dt * 1.6);
    if (this.turno++ % 2 === 0) this.trazar(renderer, r, yo, found, noche);
    const auto = renderer.autoClear; renderer.autoClear = false; renderer.setRenderTarget(null); renderer.setViewport(r.left, innerHeight - r.bottom, r.width, r.height); this.vidrio.uniforms.uTam.value.set(r.width, r.height); renderer.render(this.cuarto, this.ojo); renderer.setViewport(0, 0, innerWidth, innerHeight); renderer.autoClear = auto;
  }

  private trazar(renderer: THREE.WebGLRenderer, r: DOMRect, yo: { x: number; y: number }, found: Set<string>, noche: boolean) {
    const { carta, camara } = this, k = Math.min(2, devicePixelRatio || 1), w = Math.round(r.width * k), h = Math.round(r.height * k), u = this.alza * this.alza * (3 - 2 * this.alza), relieve = 0.0006 + u * 0.55;
    if (this.hoja.width !== w || this.hoja.height !== h) this.hoja.setSize(w, h);
    // En plano se mira derecho hacia abajo; inclinada, la cámara se va atrás y deja ver más calle por delante.
    const cabeceo = u * 0.98, s = Math.sin(this.rumbo), c = Math.cos(this.rumbo), adelante = this.lejos * (0.05 + u * 0.2), z = this.plan.terrain.height(yo.x, yo.y) * relieve, tx = yo.x + s * adelante, ty = yo.y + c * adelante, atras = Math.sin(cabeceo) * this.lejos, alto = Math.cos(cabeceo) * this.lejos;
    camara.up.set(s, 0, -c); camara.position.set(tx - s * atras, z + alto, -(ty - c * atras)); camara.lookAt(tx, z, -ty); camara.aspect = r.width / r.height; camara.near = Math.max(8, this.lejos * 0.12); camara.far = this.lejos * (2 + u * 5); camara.updateProjectionMatrix(); camara.updateMatrixWorld();
    const deshacer = carta.prestar(relieve, 1 - u); renderer.setRenderTarget(this.hoja); renderer.render(carta.scene, camara); renderer.setRenderTarget(null); deshacer(); this.letras(k, w, h, yo, relieve, found, noche);
  }

  private punto(x: number, y: number, z: number, w: number, h: number): [number, number, boolean] { this.v.set(x, z, -y).project(this.camara); return [(this.v.x * 0.5 + 0.5) * w, (-this.v.y * 0.5 + 0.5) * h, this.v.z < 1]; }
  private letras(k: number, w: number, h: number, yo: { x: number; y: number }, relieve: number, found: Set<string>, noche: boolean) {
    const { target, plan } = this, t = plan.terrain; if (target.width !== w || target.height !== h) { target.width = w; target.height = h; this.anchos.clear(); }
    const g = target.getContext('2d')!; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, w, h); g.lineJoin = 'round'; g.textBaseline = 'middle';
    const tinta = noche ? '#f5f2e6' : '#1f2b2a', halo = noche ? '#0e1730e6' : '#fbf7ede6', cerca: { p: Place; d: number }[] = []; for (const p of plan.places) { const d = Math.hypot(p.pos[0] - yo.x, p.pos[1] - yo.y); if (d < ALCANCE) cerca.push({ p, d }); }
    const peso = ({ p, d }: { p: Place; d: number }) => d - (p.nivel === 'A' ? 170 : p.nivel === 'B' ? 60 : 0); cerca.sort((a, b) => peso(a) - peso(b));
    const quien = this.punto(yo.x, yo.y, t.height(yo.x, yo.y) * relieve, w, h), ocupado: Caja[] = [[quien[0] - 11 * k, quien[1] - 12 * k, quien[0] + 11 * k, quien[1] + 12 * k]], borde = 9 * k; let nombres = 0;
    const visibles: { p: Place; x: number; y: number }[] = [];
    for (const { p, d } of cerca) {
      let [x, y, delante] = this.punto(p.pos[0], p.pos[1], t.height(...p.pos) * relieve, w, h); const dentro = delante && x > 4 * k && y > 4 * k && x < w - 4 * k && y < h - 4 * k, color = found.has(p.id) ? '#3f7d6e' : p.nivel === 'A' ? '#b0432a' : '#c67a3c'; if (!dentro && (p.nivel !== 'A' || d > FUERA)) continue;
      // Los lugares grandes que quedan por fuera se asoman en el borde, hacia donde están.
      if (!dentro) { const a = Math.atan2(p.pos[0] - yo.x, p.pos[1] - yo.y) - this.rumbo, dx = Math.sin(a), dy = -Math.cos(a), l = Math.min(...[dx > 0 ? (w - borde - quien[0]) / dx : dx < 0 ? (borde - quien[0]) / dx : 9e9, dy > 0 ? (h - borde - quien[1]) / dy : dy < 0 ? (borde - quien[1]) / dy : 9e9]); x = quien[0] + dx * l; y = quien[1] + dy * l; }
      const radio = (dentro ? (p.nivel === 'A' ? 4.6 : 3.4) : 3.2) * k; g.beginPath(); g.arc(x, y, radio, 0, 7); g.fillStyle = color; g.fill(); g.lineWidth = 1.5 * k; g.strokeStyle = '#fffaf0'; g.stroke(); if (dentro) visibles.push({ p, x, y });
    }
    for (const { x, y } of visibles) ocupado.push([x - 5 * k, y - 5 * k, x + 5 * k, y + 5 * k]);
    for (const { p, x, y } of visibles) {
      if (nombres >= 6) break; const grande = p.nivel === 'A', fuente = `${grande ? 720 : 620} ${(grande ? 11.5 : 10.5) * k}px "Archivo Variable", sans-serif`; g.font = fuente; const largo = this.anchos.get(p.id) ?? g.measureText(p.nombre).width; this.anchos.set(p.id, largo);
      // El nombre va a la derecha del punto, o a la izquierda, arriba o abajo si allí no cabe.
      const alto = 6.5 * k, lado = 8 * k, sitios: [number, number][] = [[x + lado, y], [x - lado - largo, y], [x - largo / 2, y - 12 * k], [x - largo / 2, y + 12 * k]];
      for (const [a, b] of sitios) { const caja: Caja = [a - 2 * k, b - alto, a + largo + 2 * k, b + alto]; if (caja[0] < 5 * k || caja[2] > w - 5 * k || caja[1] < 4 * k || caja[3] > h - 4 * k || ocupado.some((o) => o !== undefined && o[0] < caja[2] && o[2] > caja[0] && o[1] < caja[3] && o[3] > caja[1] && !(o[0] === x - 5 * k && o[1] === y - 5 * k))) continue; g.lineWidth = 3.4 * k; g.strokeStyle = halo; g.strokeText(p.nombre, a, b); g.fillStyle = tinta; g.fillText(p.nombre, a, b); ocupado.push(caja); nombres++; break; }
    }
    // Quien juega: una flecha tendida sobre la hoja, que se inclina con ella.
    const s = Math.sin(this.rumbo), c = Math.cos(this.rumbo), m = this.lejos * 0.034, z = t.height(yo.x, yo.y) * relieve + 0.5; g.beginPath(); ([[0, 1.25], [0.86, -0.95], [0, -0.45], [-0.86, -0.95]] as const).forEach(([a, b], i) => { const [x, y] = this.punto(yo.x + (c * a + s * b) * m, yo.y + (-s * a + c * b) * m, z, w, h); if (i) g.lineTo(x, y); else g.moveTo(x, y); }); g.closePath(); g.lineWidth = 3.4 * k; g.strokeStyle = noche ? '#0e1730' : '#fffaf0'; g.stroke(); g.fillStyle = noche ? '#fffaf0' : '#27302f'; g.fill();
  }
}
