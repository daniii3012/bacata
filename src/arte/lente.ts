// Lente: oclusión de contacto, resplandor, revelado de color y viñeta. Un solo dibujo de la escena.
import * as THREE from 'three';
import { air } from './aire.ts';

const QUAD = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const pass = (fragmentShader: string, uniforms: Record<string, THREE.IUniform>) => new THREE.ShaderMaterial({ vertexShader: QUAD, fragmentShader: `varying vec2 vUv;\n${fragmentShader}`, uniforms, depthTest: false, depthWrite: false });
const target = (samples = 0, type: THREE.TextureDataType = THREE.HalfFloatType) => new THREE.WebGLRenderTarget(4, 4, { type, samples, depthBuffer: samples > 0 });

export class Lens {
  /** Ajustes que cambian con la hora y con el estilo. */
  look = { exposure: 1, contact: 1, bloom: 0.5, shade: new THREE.Color('#2b3a66'), light: new THREE.Color('#ffe7c2'), split: 0.32, saturation: 1.12, vignette: 0.3, ink: 0 };
  private scene = target(4); private ao = target(0, THREE.UnsignedByteType); private down = [target(), target(), target(), target()]; private up = [target(), target(), target()];
  private quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); private room = new THREE.Scene(); private eye = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private aoPass; private shrink; private grow; private finish; private copia;
  constructor(private renderer: THREE.WebGLRenderer, readonly sharp = 1) {
    this.scene.depthTexture = new THREE.DepthTexture(4, 4, THREE.FloatType);
    this.room.add(this.quad); this.quad.frustumCulled = false;
    this.aoPass = pass(`uniform sampler2D tDepth; uniform mat4 uInv, uProj; uniform vec2 uTexel; uniform float uReach;
      // Se mira el centro exacto de cada píxel: medio píxel de error raya las superficies vistas de lado.
      vec3 place(vec2 uv){ uv = (floor(uv / uTexel) + .5) * uTexel; float d = texture2D(tDepth, uv).r; vec4 p = uInv * vec4(uv * 2. - 1., d * 2. - 1., 1.); return p.xyz / p.w; }
      void main(){ float raw = texture2D(tDepth, vUv).r; if (raw >= .999999) { gl_FragColor = vec4(1.); return; }
        vec2 q = vUv + uTexel * .25; vec3 p = place(q), a = place(q + vec2(uTexel.x, 0.)) - p, b = p - place(q - vec2(uTexel.x, 0.)), c = place(q + vec2(0., uTexel.y)) - p, d = p - place(q - vec2(0., uTexel.y));
        vec3 n = normalize(cross(abs(a.z) < abs(b.z) ? a : b, abs(c.z) < abs(d.z) ? c : d));
        float reach = uReach * clamp(-p.z * .045, 1., 5.); float spin = fract(52.98 * fract(dot(floor(gl_FragCoord.xy), vec2(.0671, .00584)))) * 6.283; float shade = 0.;
        float span = min(.16, reach * uProj[1][1] / -p.z * .5);
        for (int i = 0; i < 12; i++) { float k = (float(i) + .6) / 12., t = spin + float(i) * 2.4; vec2 uv = vUv + vec2(cos(t) * uProj[0][0] / uProj[1][1], sin(t)) * span * sqrt(k);
          vec3 v = place(uv) - p; float l = length(v); shade += max(0., dot(n, v / max(l, .001)) - .09) * smoothstep(reach * 1.5, reach * .2, l); }
        float ao = 1. - shade / 12. * 2.7; ao = mix(ao, 1., smoothstep(140., 420., -p.z)); gl_FragColor = vec4(vec3(clamp(ao, 0., 1.)), 1.); }`,
      { tDepth: { value: this.scene.depthTexture }, uInv: { value: new THREE.Matrix4() }, uProj: { value: new THREE.Matrix4() }, uTexel: { value: new THREE.Vector2() }, uReach: { value: 1.1 } });
    this.shrink = pass(`uniform sampler2D tMap; uniform vec2 uTexel; uniform float uCut; void main(){ vec3 c = vec3(0.); for (int i = -1; i <= 1; i += 2) for (int j = -1; j <= 1; j += 2) c += min(texture2D(tMap, vUv + vec2(i, j) * uTexel).rgb, vec3(14.)); c *= .25; float l = max(c.r, max(c.g, c.b)); c *= uCut > 0. ? smoothstep(uCut, uCut + .9, l) : 1.; gl_FragColor = vec4(c, 1.); }`, { tMap: { value: null }, uTexel: { value: new THREE.Vector2() }, uCut: { value: 0 } });
    this.grow = pass(`uniform sampler2D tMap, tSide; uniform vec2 uTexel; void main(){ vec3 c = texture2D(tMap, vUv).rgb * 4.; for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) if (i != 0 || j != 0) c += texture2D(tMap, vUv + vec2(i, j) * uTexel).rgb * (i == 0 || j == 0 ? 2. : 1.); gl_FragColor = vec4(c / 16. + texture2D(tSide, vUv).rgb, 1.); }`, { tMap: { value: null }, tSide: { value: null }, uTexel: { value: new THREE.Vector2() } });
    this.copia = pass(`uniform sampler2D tScene, tDepth; uniform vec2 uTexel; uniform vec3 uTinta; uniform float uNear, uFar;
      float depth(vec2 uv){ float z = texture2D(tDepth, uv).r * 2. - 1.; return 2. * uNear * uFar / (uFar + uNear - z * (uFar - uNear)); }
      void main(){ vec3 c = texture2D(tScene, vUv).rgb; float aqui = depth(vUv), e = 0.; for (int i = -1; i <= 1; i += 2) e += depth(vUv + vec2(i, 0) * uTexel) + depth(vUv + vec2(0, i) * uTexel);
        float filo = smoothstep(.008, .03, (e - aqui * 4.) / aqui) * smoothstep(5200., 900., aqui); c = mix(c, uTinta, filo * .55);
        c = clamp(c, 0., 1.); c = mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c)); gl_FragColor = vec4(c, 1.); }`,
      { tScene: { value: this.scene.texture }, tDepth: { value: this.scene.depthTexture }, uTexel: { value: new THREE.Vector2() }, uTinta: { value: null }, uNear: { value: 1 }, uFar: { value: 1 } });
    this.finish = pass(`uniform sampler2D tScene, tAo, tBloom, tDepth; uniform vec2 uTexel; uniform vec3 uShade, uLight; uniform float uExposure, uContact, uBloom, uSplit, uSaturation, uVignette, uInk, uNear, uFar, uTime;
      float depth(vec2 uv){ float z = texture2D(tDepth, uv).r * 2. - 1.; return 2. * uNear * uFar / (uFar + uNear - z * (uFar - uNear)); }
      void main(){ vec3 c = texture2D(tScene, vUv).rgb; float here = depth(vUv);
        float ao = 0., w = 0.; for (int i = -2; i <= 1; i++) for (int j = -2; j <= 1; j++) { vec2 uv = vUv + (vec2(i, j) + .5) * uTexel * 2.; float k = 1. / (.02 + abs(depth(uv) - here) / max(here, 1.)); ao += texture2D(tAo, uv).r * k; w += k; } ao = mix(1., ao / w, uContact);
        c *= mix(mix(uShade, vec3(1.), .28) * .55, vec3(1.), ao);
        if (uInk > 0.) { float e = 0.; for (int i = -1; i <= 1; i += 2) { e += depth(vUv + vec2(i, 0) * uTexel * 1.1) + depth(vUv + vec2(0, i) * uTexel * 1.1); } float line = smoothstep(.012, .05, abs(e - here * 4.) / here) * smoothstep(420., 60., here); c *= 1. - line * uInk; }
        c += texture2D(tBloom, vUv).rgb * uBloom; c *= uExposure;
        // Curva suave por canal: conserva color en la luz y no aplasta la sombra.
        c = (c * (2.18 * c + .06)) / (c * (2.03 * c + .72) + .12);
        float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(vec3(l), c, uSaturation);
        c = mix(c, c * mix(uShade * 2.4 + .1, uLight * 1.04, smoothstep(.03, .72, l)), uSplit);
        c = clamp(c, 0., 1.); c = mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c));
        vec2 q = vUv - .5; c *= 1. - dot(q, q) * uVignette; c += (fract(sin(dot(gl_FragCoord.xy + fract(uTime) * 61., vec2(12.9898, 78.233))) * 43758.5453) - .5) * .014;
        gl_FragColor = vec4(c, 1.); }`,
      { tScene: { value: this.scene.texture }, tAo: { value: this.ao.texture }, tBloom: { value: this.up[0].texture }, tDepth: { value: this.scene.depthTexture }, uTexel: { value: new THREE.Vector2() }, uShade: { value: null }, uLight: { value: null }, uExposure: { value: 1 }, uContact: { value: 1 }, uBloom: { value: 0 }, uSplit: { value: 0 }, uSaturation: { value: 1 }, uVignette: { value: 0 }, uInk: { value: 0 }, uNear: { value: 1 }, uFar: { value: 1 }, uTime: air.uTime });
  }
  /** La carta sale tal cual, con un filo de tinta donde un volumen se separa de lo que tiene detrás. */
  plano(scene: THREE.Scene, camera: THREE.PerspectiveCamera, tinta: THREE.Color) {
    const r = this.renderer, u = this.copia.uniforms; r.setRenderTarget(this.scene); r.render(scene, camera);
    u.uTexel.value.set(1 / this.scene.width, 1 / this.scene.height); u.uNear.value = camera.near; u.uFar.value = camera.far; u.uTinta.value = tinta; this.draw(this.copia, null);
  }
  size(width: number, height: number) {
    const k = this.renderer.getPixelRatio() * this.sharp, w = Math.round(width * k), h = Math.round(height * k);
    this.scene.setSize(w, h); this.ao.setSize(w >> 1, h >> 1); this.down.forEach((t, i) => t.setSize(Math.max(2, w >> (i + 1)), Math.max(2, h >> (i + 1)))); this.up.forEach((t, i) => t.setSize(Math.max(2, w >> (i + 1)), Math.max(2, h >> (i + 1))));
  }
  private draw(material: THREE.ShaderMaterial, to: THREE.WebGLRenderTarget | null) { this.quad.material = material; this.renderer.setRenderTarget(to); this.renderer.render(this.room, this.eye); }
  render(scene: THREE.Scene, camera: THREE.PerspectiveCamera) {
    const r = this.renderer, { look } = this, w = this.scene.width, h = this.scene.height;
    r.setRenderTarget(this.scene); r.render(scene, camera); const auto = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
    const a = this.aoPass.uniforms; a.uInv.value.copy(camera.projectionMatrixInverse); a.uProj.value.copy(camera.projectionMatrix); a.uTexel.value.set(1 / w, 1 / h); if (look.contact > 0) this.draw(this.aoPass, this.ao);
    let from = this.scene.texture; this.down.forEach((t, i) => { const u = this.shrink.uniforms; u.tMap.value = from; u.uTexel.value.set(0.75 / (w >> i), 0.75 / (h >> i)); u.uCut.value = i ? 0 : 0.95; this.draw(this.shrink, t); from = t.texture; });
    for (let i = 2; i >= 0; i--) { const u = this.grow.uniforms, small = i === 2 ? this.down[3] : this.up[i + 1]; u.tMap.value = small.texture; u.tSide.value = this.down[i].texture; u.uTexel.value.set(1 / small.width, 1 / small.height); this.draw(this.grow, this.up[i]); }
    const f = this.finish.uniforms; f.uTexel.value.set(1 / w, 1 / h); f.uShade.value = look.shade; f.uLight.value = look.light; f.uExposure.value = look.exposure; f.uContact.value = look.contact; f.uBloom.value = look.bloom * 0.3; f.uSplit.value = look.split; f.uSaturation.value = look.saturation; f.uVignette.value = look.vignette; f.uInk.value = look.ink; f.uNear.value = camera.near; f.uFar.value = camera.far;
    this.draw(this.finish, null); r.shadowMap.autoUpdate = auto;
  }
}
