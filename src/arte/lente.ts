// Lente: oclusión de contacto, color que rebota, rayos en el aire, resplandor, revelado de color y viñeta. Un solo dibujo de la escena.
import * as THREE from 'three';
import { air } from './aire.ts';

const QUAD = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const pass = (fragmentShader: string, uniforms: Record<string, THREE.IUniform>) => new THREE.ShaderMaterial({ vertexShader: QUAD, fragmentShader: `varying vec2 vUv;\n${fragmentShader}`, uniforms, depthTest: false, depthWrite: false });
const target = (samples = 0, type: THREE.TextureDataType = THREE.HalfFloatType) => new THREE.WebGLRenderTarget(4, 4, { type, samples, depthBuffer: samples > 0 });

export class Lens {
  /** Ajustes que cambian con la hora y con el estilo. */
  look = { exposure: 1, contact: 1, bloom: 0.5, shade: new THREE.Color('#2b3a66'), light: new THREE.Color('#ffe7c2'), split: 0.32, saturation: 1.12, vignette: 0.3, ink: 0, rebote: 0.8, haces: 0 };
  /** Luz con sombra que corta los rayos. Sin ella no hay rayos. */
  sol?: THREE.DirectionalLight;
  private scene = target(4); private ao = target(); private aire = target(); private down = [target(), target(), target(), target()]; private up = [target(), target(), target()];
  private quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); private room = new THREE.Scene(); private eye = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private aoPass; private haz; private shrink; private grow; private finish; private copia;
  constructor(private renderer: THREE.WebGLRenderer, readonly sharp = 1) {
    this.scene.depthTexture = new THREE.DepthTexture(4, 4, THREE.FloatType);
    this.room.add(this.quad); this.quad.frustumCulled = false;
    this.aoPass = pass(`uniform sampler2D tDepth, tScene; uniform mat4 uInv, uProj; uniform vec2 uTexel; uniform float uReach;
      // Se mira el centro exacto de cada píxel: medio píxel de error raya las superficies vistas de lado.
      vec3 place(vec2 uv){ uv = (floor(uv / uTexel) + .5) * uTexel; float d = texture2D(tDepth, uv).r; vec4 p = uInv * vec4(uv * 2. - 1., d * 2. - 1., 1.); return p.xyz / p.w; }
      void main(){ float raw = texture2D(tDepth, vUv).r; if (raw >= .999999) { gl_FragColor = vec4(0., 0., 0., 1.); return; }
        vec2 q = vUv + uTexel * .25; vec3 p = place(q), a = place(q + vec2(uTexel.x, 0.)) - p, b = p - place(q - vec2(uTexel.x, 0.)), c = place(q + vec2(0., uTexel.y)) - p, d = p - place(q - vec2(0., uTexel.y));
        vec3 n = normalize(cross(abs(a.z) < abs(b.z) ? a : b, abs(c.z) < abs(d.z) ? c : d));
        float reach = uReach * clamp(-p.z * .045, 1., 5.); float spin = fract(52.98 * fract(dot(floor(gl_FragCoord.xy), vec2(.0671, .00584)))) * 6.283; float shade = 0.;
        float span = min(.16, reach * uProj[1][1] / -p.z * .5);
        for (int i = 0; i < 12; i++) { float k = (float(i) + .6) / 12., t = spin + float(i) * 2.4; vec2 uv = vUv + vec2(cos(t) * uProj[0][0] / uProj[1][1], sin(t)) * span * sqrt(k);
          vec3 v = place(uv) - p; float l = length(v); shade += max(0., dot(n, v / max(l, .001)) - .09) * smoothstep(reach * 1.5, reach * .2, l); }
        float ao = 1. - shade / 12. * 2.7; ao = mix(ao, 1., smoothstep(140., 420., -p.z));
        // Rebote: lo que cada punto alcanza a ver alrededor le presta su color.
        vec3 presta = vec3(0.); float amplio = clamp(-p.z * .4, 2.4, 9.), ancho = min(.34, amplio * uProj[1][1] / -p.z * .5);
        for (int i = 0; i < 10; i++) { float k = (float(i) + .5) / 10., t = spin * 1.7 + float(i) * 2.4; vec2 uv = vUv + vec2(cos(t) * uProj[0][0] / uProj[1][1], sin(t)) * ancho * sqrt(k); if (uv.x < 0. || uv.y < 0. || uv.x > 1. || uv.y > 1.) continue;
          vec3 v = place(uv) - p; float l = length(v); presta += min(texture2D(tScene, uv).rgb, vec3(2.5)) * max(0., dot(n, v / max(l, .001)) - .05) * smoothstep(amplio * 1.3, amplio * .1, l); }
        gl_FragColor = vec4(presta / 10. * smoothstep(320., 120., -p.z), clamp(ao, 0., 1.)); }`,
      { tDepth: { value: this.scene.depthTexture }, tScene: { value: this.scene.texture }, uInv: { value: new THREE.Matrix4() }, uProj: { value: new THREE.Matrix4() }, uTexel: { value: new THREE.Vector2() }, uReach: { value: 1.1 } });
    // Rayos: se camina por el aire hasta donde llega la vista y se pregunta, paso a paso, si ahí da el sol. De noche, cada farol enciende la neblina que lo rodea.
    this.haz = pass(`uniform sampler2D tDepth, uGrain; uniform sampler2DShadow tSombra; uniform mat4 uAMundo, uASombra; uniform vec3 uOjo, uSun, uGlow, uSunTone; uniform float uFuerza, uPiso, uNight, uTime; uniform vec4 uLamps[16];
      void main(){ vec4 q = uAMundo * vec4(vUv * 2. - 1., texture2D(tDepth, vUv).r * 2. - 1., 1.); vec3 ray = q.xyz / q.w - uOjo; float lejos = length(ray); vec3 dir = ray / lejos; float hasta = min(lejos, 104.), suerte = fract(52.9829 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715)))), luz = 0.;
        for (int i = 0; i < 20; i++) { float u = (float(i) + suerte) / 20., t = hasta * u * u; vec3 p = uOjo + dir * t; vec4 s = uASombra * vec4(p, 1.); vec3 c = s.xyz / s.w; float da = c.x > 0. && c.x < 1. && c.y > 0. && c.y < 1. && c.z < 1. ? texture(tSombra, vec3(c.xy, c.z - .0004)) : 1.;
          float humo = exp(-max(p.y - uPiso, 0.) / 30.) * (.3 + 1.4 * texture2D(uGrain, p.xz * .011 + vec2(p.y * .013 + uTime * .0021, uTime * .0014)).r); luz += da * humo * u * exp(-t * .011); }
        float frente = max(dot(dir, uSun), 0.); vec3 c = mix(uSunTone, uGlow, .6) * luz / 10. * hasta * .012 * (.16 + .5 * pow(frente, 3.) + 1.3 * pow(frente, 14.)) * uFuerza;
        if (uNight > .05) { float halo = 0.; for (int i = 0; i < 16; i++) { vec3 L = uLamps[i].xyz - uOjo; float d = length(L); if (uLamps[i].w <= 0. || d > 70.) continue; float b = dot(L, dir), a = sqrt(max(d * d - b * b, .05)); halo += uLamps[i].w * (atan((min(lejos, 90.) - b) / a) + atan(b / a)) / a * smoothstep(70., 30., d); } c += vec3(1., .58, .26) * halo * uNight * .034; }
        gl_FragColor = vec4(min(c, vec3(4.)), 1.); }`,
      { tDepth: { value: this.scene.depthTexture }, tSombra: { value: null }, uAMundo: { value: new THREE.Matrix4() }, uASombra: { value: new THREE.Matrix4() }, uOjo: { value: new THREE.Vector3() }, uFuerza: { value: 0 }, uGrain: air.uGrain, uSun: air.uSun, uGlow: air.uGlow, uSunTone: air.uSunTone, uPiso: air.uPiso, uNight: air.uNight, uTime: air.uTime, uLamps: air.uLamps });
    this.shrink = pass(`uniform sampler2D tMap; uniform vec2 uTexel; uniform float uCut; void main(){ vec3 c = vec3(0.); for (int i = -1; i <= 1; i += 2) for (int j = -1; j <= 1; j += 2) c += min(texture2D(tMap, vUv + vec2(i, j) * uTexel).rgb, vec3(14.)); c *= .25; float l = max(c.r, max(c.g, c.b)); c *= uCut > 0. ? smoothstep(uCut, uCut + .9, l) : 1.; gl_FragColor = vec4(c, 1.); }`, { tMap: { value: null }, uTexel: { value: new THREE.Vector2() }, uCut: { value: 0 } });
    this.grow = pass(`uniform sampler2D tMap, tSide; uniform vec2 uTexel; void main(){ vec3 c = texture2D(tMap, vUv).rgb * 4.; for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) if (i != 0 || j != 0) c += texture2D(tMap, vUv + vec2(i, j) * uTexel).rgb * (i == 0 || j == 0 ? 2. : 1.); gl_FragColor = vec4(c / 16. + texture2D(tSide, vUv).rgb, 1.); }`, { tMap: { value: null }, tSide: { value: null }, uTexel: { value: new THREE.Vector2() } });
    this.copia = pass(`uniform sampler2D tScene, tDepth; uniform vec2 uTexel; uniform vec3 uTinta; uniform float uNear, uFar;
      float depth(vec2 uv){ float z = texture2D(tDepth, uv).r * 2. - 1.; return 2. * uNear * uFar / (uFar + uNear - z * (uFar - uNear)); }
      void main(){ vec3 c = texture2D(tScene, vUv).rgb; float aqui = depth(vUv), e = 0.; for (int i = -1; i <= 1; i += 2) e += depth(vUv + vec2(i, 0) * uTexel) + depth(vUv + vec2(0, i) * uTexel);
        float filo = smoothstep(.008, .03, (e - aqui * 4.) / aqui) * smoothstep(5200., 900., aqui); c = mix(c, uTinta, filo * .55);
        c = clamp(c, 0., 1.); c = mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c)); gl_FragColor = vec4(c, 1.); }`,
      { tScene: { value: this.scene.texture }, tDepth: { value: this.scene.depthTexture }, uTexel: { value: new THREE.Vector2() }, uTinta: { value: null }, uNear: { value: 1 }, uFar: { value: 1 } });
    this.finish = pass(`uniform sampler2D tScene, tAo, tAire, tBloom, tDepth; uniform vec2 uTexel; uniform vec3 uShade, uLight; uniform float uRebote, uAire, uExposure, uContact, uBloom, uSplit, uSaturation, uVignette, uInk, uNear, uFar, uTime;
      float depth(vec2 uv){ float z = texture2D(tDepth, uv).r * 2. - 1.; return 2. * uNear * uFar / (uFar + uNear - z * (uFar - uNear)); }
      void main(){ vec3 c = texture2D(tScene, vUv).rgb; float here = depth(vUv);
        float ao = 0., w = 0.; vec3 presta = vec3(0.), rayos = vec3(0.); for (int i = -2; i <= 1; i++) for (int j = -2; j <= 1; j++) { vec2 uv = vUv + (vec2(i, j) + .5) * uTexel * 2.; float k = 1. / (.02 + abs(depth(uv) - here) / max(here, 1.)); vec4 m = texture2D(tAo, uv); ao += m.a * k; presta += m.rgb * k; if (uAire > 0.) rayos += texture2D(tAire, uv).rgb * k; w += k; } ao = mix(1., ao / w, uContact);
        vec3 propio = c / (max(c.r, max(c.g, c.b)) + .06); c *= mix(mix(uShade, vec3(1.), .28) * .55, vec3(1.), ao); c += presta / w * propio * uRebote; c += rayos / w;
        if (uInk > 0.) { float e = 0.; for (int i = -1; i <= 1; i += 2) { e += depth(vUv + vec2(i, 0) * uTexel * 1.1) + depth(vUv + vec2(0, i) * uTexel * 1.1); } float line = smoothstep(.012, .05, abs(e - here * 4.) / here) * smoothstep(420., 60., here); c *= 1. - line * uInk; }
        c += texture2D(tBloom, vUv).rgb * uBloom; c *= uExposure;
        // Curva suave por canal: conserva color en la luz y no aplasta la sombra.
        c = (c * (2.18 * c + .06)) / (c * (2.03 * c + .72) + .12);
        float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(vec3(l), c, uSaturation);
        c = mix(c, c * mix(uShade * 2.4 + .1, uLight * 1.04, smoothstep(.03, .72, l)), uSplit);
        c = clamp(c, 0., 1.); c = mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c));
        vec2 q = vUv - .5; c *= 1. - dot(q, q) * uVignette; c += (fract(sin(dot(gl_FragCoord.xy + fract(uTime) * 61., vec2(12.9898, 78.233))) * 43758.5453) - .5) * .014;
        gl_FragColor = vec4(c, 1.); }`,
      { tScene: { value: this.scene.texture }, tAo: { value: this.ao.texture }, tAire: { value: this.aire.texture }, uRebote: { value: 0 }, uAire: { value: 0 }, tBloom: { value: this.up[0].texture }, tDepth: { value: this.scene.depthTexture }, uTexel: { value: new THREE.Vector2() }, uShade: { value: null }, uLight: { value: null }, uExposure: { value: 1 }, uContact: { value: 1 }, uBloom: { value: 0 }, uSplit: { value: 0 }, uSaturation: { value: 1 }, uVignette: { value: 0 }, uInk: { value: 0 }, uNear: { value: 1 }, uFar: { value: 1 }, uTime: air.uTime });
  }
  /** La carta sale tal cual, con un filo de tinta donde un volumen se separa de lo que tiene detrás. */
  plano(scene: THREE.Scene, camera: THREE.PerspectiveCamera, tinta: THREE.Color) {
    const r = this.renderer, u = this.copia.uniforms; r.setRenderTarget(this.scene); r.render(scene, camera);
    u.uTexel.value.set(1 / this.scene.width, 1 / this.scene.height); u.uNear.value = camera.near; u.uFar.value = camera.far; u.uTinta.value = tinta; this.draw(this.copia, null);
  }
  size(width: number, height: number) {
    const k = this.renderer.getPixelRatio() * this.sharp, w = Math.round(width * k), h = Math.round(height * k);
    this.scene.setSize(w, h); this.ao.setSize(w >> 1, h >> 1); this.aire.setSize(w >> 1, h >> 1); this.down.forEach((t, i) => t.setSize(Math.max(2, w >> (i + 1)), Math.max(2, h >> (i + 1)))); this.up.forEach((t, i) => t.setSize(Math.max(2, w >> (i + 1)), Math.max(2, h >> (i + 1))));
  }
  private draw(material: THREE.ShaderMaterial, to: THREE.WebGLRenderTarget | null) { this.quad.material = material; this.renderer.setRenderTarget(to); this.renderer.render(this.room, this.eye); }
  render(scene: THREE.Scene, camera: THREE.PerspectiveCamera) {
    const r = this.renderer, { look } = this, w = this.scene.width, h = this.scene.height;
    r.setRenderTarget(this.scene); r.render(scene, camera); const auto = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
    const a = this.aoPass.uniforms; a.uInv.value.copy(camera.projectionMatrixInverse); a.uProj.value.copy(camera.projectionMatrix); a.uTexel.value.set(1 / w, 1 / h); if (look.contact > 0) this.draw(this.aoPass, this.ao);
    const mapa = this.sol?.castShadow ? this.sol.shadow.map?.depthTexture : undefined, conRayos = !!mapa && look.haces > 0;
    if (conRayos) { const z = this.haz.uniforms; z.tSombra.value = mapa; z.uASombra.value.copy(this.sol!.shadow.matrix); z.uAMundo.value.multiplyMatrices(camera.matrixWorld, camera.projectionMatrixInverse); z.uOjo.value.setFromMatrixPosition(camera.matrixWorld); z.uFuerza.value = look.haces; this.draw(this.haz, this.aire); }
    let from = this.scene.texture; this.down.forEach((t, i) => { const u = this.shrink.uniforms; u.tMap.value = from; u.uTexel.value.set(0.75 / (w >> i), 0.75 / (h >> i)); u.uCut.value = i ? 0 : 0.95; this.draw(this.shrink, t); from = t.texture; });
    for (let i = 2; i >= 0; i--) { const u = this.grow.uniforms, small = i === 2 ? this.down[3] : this.up[i + 1]; u.tMap.value = small.texture; u.tSide.value = this.down[i].texture; u.uTexel.value.set(1 / small.width, 1 / small.height); this.draw(this.grow, this.up[i]); }
    const f = this.finish.uniforms; f.uTexel.value.set(1 / w, 1 / h); f.uShade.value = look.shade; f.uLight.value = look.light; f.uExposure.value = look.exposure; f.uContact.value = look.contact; f.uBloom.value = look.bloom * 0.3; f.uSplit.value = look.split; f.uSaturation.value = look.saturation; f.uVignette.value = look.vignette; f.uRebote.value = look.contact > 0 ? look.rebote : 0; f.uAire.value = conRayos ? 1 : 0; f.uInk.value = look.ink; f.uNear.value = camera.near; f.uFar.value = camera.far;
    this.draw(this.finish, null); r.shadowMap.autoUpdate = auto;
  }
}
