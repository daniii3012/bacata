// Aire de Bogotá: neblina con altura, resol alrededor del sol, sombras de nube y cielo.
import * as THREE from 'three';

/** Uniformes comunes a todos los materiales del mundo. */
export const air = {
  uSun: { value: new THREE.Vector3(0, 1, 0) }, uSunTone: { value: new THREE.Color('#ffe9c4') }, uHaze: { value: new THREE.Color('#cfdde0') }, uGlow: { value: new THREE.Color('#ffe2b4') }, uSky: { value: new THREE.Color('#5f9ac4') },
  uThick: { value: 0.0005 }, uBase: { value: 0 }, uWet: { value: 0.2 }, uClouds: { value: 0.5 }, uTime: { value: 0 }, uNight: { value: 0 }, uGrain: { value: null as THREE.Texture | null }, /** Altura del piso donde está quien camina, y cuánto entibia una pared al sol a la de enfrente. */ uPiso: { value: 0 }, uRebote: { value: 0 }, /** Qué tan encendida va la sala de la Ofrenda. */ uOfrenda: { value: 0.3 }, /** Bajo techo las lámparas alumbran también de día. */ uAdentro: { value: 0 }, /** Lámparas cercanas: dónde están y con qué fuerza alumbran. */ uLamps: { value: Array.from({ length: 16 }, () => new THREE.Vector4(0, -9e3, 0, 0)) }, uHead: { value: new THREE.Vector4(0, -9e3, 0, 0) }, uHeadWay: { value: new THREE.Vector3(0, 0, -1) }, uEye: { value: new THREE.Vector3(0, 9e9, 0) },
};

/** Textura de ruido que se repite: R manchas grandes, G medianas, B grano, A grietas. */
export function grain(size = 256) {
  const data = new Uint8Array(size * size * 4);
  const hash = (x: number, y: number, s: number) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(s, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967295; };
  const value = (x: number, y: number, cells: number, s: number) => { const fx = (x / size) * cells, fy = (y / size) * cells, i = Math.floor(fx), j = Math.floor(fy), u = fx - i, v = fy - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v), g = (p: number, q: number) => hash(((p % cells) + cells) % cells, ((q % cells) + cells) % cells, s); return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b; };
  const fbm = (x: number, y: number, cells: number, octaves: number, s: number) => { let sum = 0, k = 0.5, n = 0; for (let o = 0; o < octaves; o++) { sum += value(x, y, cells << o, s + o) * k; n += k; k *= 0.5; } return sum / n; };
  const cells = 14, seeds = Array.from({ length: cells * cells }, (_, i) => [hash(i, 1, 9), hash(i, 2, 9)]);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const px = (x / size) * cells, py = (y / size) * cells, ci = Math.floor(px), cj = Math.floor(py); let d1 = 9, d2 = 9;
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const a = ((ci + i) % cells + cells) % cells, b = ((cj + j) % cells + cells) % cells, s = seeds[b * cells + a], d = Math.hypot(ci + i + s[0] - px, cj + j + s[1] - py); if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d; }
    data.set([fbm(x, y, 4, 4, 11) * 255, fbm(x, y, 16, 3, 23) * 255, (hash(x, y, 5) * 0.65 + value(x, y, 128, 31) * 0.35) * 255, Math.min(1, (d2 - d1) * 5) * 255], (y * size + x) * 4);
  }
  const t = new THREE.DataTexture(data, size, size); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}

export const NOISE = 'uniform sampler2D uGrain; vec4 grano(vec2 p){ return texture2D(uGrain, p); }';
export const SKY = `
  float nubes(vec2 q){ float a = grano(q * .055 + uTime * .0006).r, b = grano(q * .13 - uTime * .0009).g, c = grano(q * .31).g; return a * .58 + b * .27 + c * .15; }
  vec3 cielo(vec3 d){
    float up = max(d.y, 0.); vec3 c = mix(uHaze, uSky, pow(smoothstep(0., .55, up), .62));
    float s = max(dot(d, uSun), 0.); c += uGlow * (pow(s, 6.) * .22 + pow(s, 48.) * .5 + smoothstep(.9994, .9998, s) * 9.) * (1. - uNight * .8);
    return c; }`;

const dressed = new WeakSet<THREE.Material>();
/** Le pone aire a cualquier material de three sin quitarle lo que ya tenga. */
export function dress(material: THREE.Material) {
  if (dressed.has(material) || (material as THREE.ShaderMaterial).isShaderMaterial) return; dressed.add(material);
  const before = material.onBeforeCompile, key = material.customProgramCacheKey();
  material.onBeforeCompile = (shader, renderer) => {
    before.call(material, shader, renderer); Object.assign(shader.uniforms, air);
    if (!shader.vertexShader.includes('varying vec3 vWorld;')) shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWorld;');
    shader.vertexShader = shader.vertexShader.replace('#include <fog_vertex>', '#include <fog_vertex>\n{ vec4 w = vec4(transformed, 1.); \n#ifdef USE_INSTANCING\n w = instanceMatrix * w;\n#endif\n vWorld = (modelMatrix * w).xyz; }');
    if (!shader.fragmentShader.includes('varying vec3 vWorld;')) shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWorld;');
    if (!shader.fragmentShader.includes('uniform sampler2D uGrain')) shader.fragmentShader = shader.fragmentShader.replace('#include <common>', `#include <common>\n${NOISE}`);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform vec3 uSun, uHaze, uGlow, uSunTone; uniform float uAdentro, uPiso, uRebote, uThick, uBase, uClouds, uAirTime, uDark; uniform vec4 uLamps[16]; uniform vec4 uHead; uniform vec3 uHeadWay;')
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        { float sombra = smoothstep(.42, .62, grano(vWorld.xz * .00052 + uAirTime * .0011).r); reflectedLight.directDiffuse *= 1. - sombra * uClouds;
          // Luz de segunda mano: la pared al sol entibia a la de enfrente, y el piso a lo que tiene encima.
          vec3 nm = inverseTransformDirection(normal, viewMatrix); float bajo = exp(-max(vWorld.y - uPiso, 0.) / 17.), espalda = max(-dot(normalize(uSun.xz + 1e-4), nm.xz), 0.) * mix(.35, 1., bajo), panza = (.5 - .5 * nm.y) * bajo * max(uSun.y, .12);
          reflectedLight.indirectDiffuse += diffuseColor.rgb * uSunTone * vec3(1., .84, .66) * (espalda + panza * .8) * uRebote * (1. - sombra * uClouds * .8); }
        // De noche alumbran los postes cercanos y las farolas de quien maneja.
        float alumbra = max(uDark, uAdentro * .5); if (alumbra > .05) { float lumbre = 0.; for (int i = 0; i < 16; i++) { vec3 L = uLamps[i].xyz - vWorld; float d = dot(L, L); if (d < 784.) { float fade = 1. - d / 784.; vec3 l = normalize((viewMatrix * vec4(L, 0.)).xyz); lumbre += uLamps[i].w * fade * fade / (1. + d * max(.03, mix(.3, .05, uLamps[i].w))) * (max(dot(normal, l), 0.) * .85 + .15); } }
          reflectedLight.directDiffuse += diffuseColor.rgb * mix(vec3(1., .5, .2), vec3(1., .66, .36), min(lumbre, 1.)) * alumbra * 2.1 * lumbre / (1. + lumbre * .32);
          if (uHead.w > 0.) { vec3 L = vWorld - uHead.xyz; float d = length(L); float cono = smoothstep(.8, .97, dot(L / max(d, .01), uHeadWay)); reflectedLight.directDiffuse += diffuseColor.rgb * vec3(1., .9, .72) * uDark * 2.2 * cono / (1. + d * d * .009); } }`)
      .replace('#include <fog_fragment>', `
        { vec3 ray = vWorld - cameraPosition; float far = length(ray); vec3 dir = ray / max(far, .001);
          float low = exp(-max(mix(cameraPosition.y, vWorld.y, .6) - uBase, 0.) / 190.);
          float veil = 1. - exp(-pow(far * uThick * (.3 + .7 * low), 1.18));
          float s = max(dot(dir, uSun), 0.); vec3 tint = mix(uHaze, uGlow, pow(s, 5.) * .75);
          gl_FragColor.rgb = mix(gl_FragColor.rgb, tint, clamp(veil, 0., 1.)); }`);
    shader.uniforms.uAirTime = air.uTime; shader.uniforms.uDark = air.uNight;
  };
  material.customProgramCacheKey = () => `${key}|aire`;
  material.needsUpdate = true;
}

export function skyDome() {
  const dome = new THREE.Mesh(new THREE.SphereGeometry(12000, 32, 16), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false, uniforms: air,
    vertexShader: 'varying vec3 v; void main(){ v = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `varying vec3 v; uniform vec3 uSky, uHaze, uGlow, uSun, uSunTone; uniform float uTime, uNight, uClouds; ${NOISE} ${SKY}
      float h(vec3 p, float s){ return fract(sin(dot(p, vec3(12.98, 78.23, 37.71)) + s) * 43758.5); }
      // Cada estrella es un punto redondo dentro de su celda, con su propio brillo y su titilar.
      float estrellas(vec3 d){ vec3 i = floor(d * 230.); float k = h(i, 0.); if (k < .986) return 0.; vec3 q = i + .5 + (vec3(h(i, 1.), h(i, 2.), h(i, 3.)) - .5) * .5; float r = length(q); if (abs(r - 230.) > .32) return 0.; float e = distance(d * 230., q * (230. / r)), b = h(i, 4.); return exp(-e * e * mix(46., 20., b)) * (.18 + b * b * b * 1.5) * (.82 + .18 * sin(uTime * 2.4 + k * 9000.)); }
      void main(){ vec3 d = normalize(v); vec3 c = cielo(d); float up = max(d.y, 0.);
        vec2 q = d.xz / (up + .13) * 1.25; float m = nubes(q), edge = .56 - uClouds * .16; float body = smoothstep(edge, edge + .13, m) * smoothstep(.015, .16, up);
        // La nube recibe luz del lado del sol y se enfría por debajo.
        float lift = nubes(q + normalize(uSun.xz + .001) * .22); float lit = clamp(.62 + (m - lift) * 5., 0., 1.);
        float s = max(dot(d, uSun), 0.); vec3 cloud = mix(mix(uSky, uHaze, .62) * .86, uSunTone * 1.18 + uGlow * pow(s, 4.) * .5, lit); cloud *= 1. - uNight * .78;
        c = mix(c, cloud, body * .93);
        c += estrellas(d) * vec3(1., .97, .9) * uNight * smoothstep(.08, .4, up) * (1. - body);
        gl_FragColor = vec4(c, 1.); }`,
  }));
  dome.renderOrder = -10; dome.frustumCulled = false; return dome;
}
