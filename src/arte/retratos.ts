// Retratos de los árboles: al arrancar se dibuja cada especie de lado y desde arriba, y con esas estampas se llena el horizonte.
import * as THREE from 'three';
import { air, dress, NOISE } from './aire.ts';

const FILAS = 8, CASILLA = 256, MARGEN = 0.09, HONDO = 0.35;
/** Dónde está cada estampa y cuánto mide el árbol: [u y v del lado, u y v desde arriba, medio ancho, alto]. */
export type Estampa = { lado: [number, number]; arriba: [number, number]; ancho: number; alto: number };

export function retratar(renderer: THREE.WebGLRenderer, formas: Map<string, THREE.BufferGeometry>, hojas: THREE.Texture) {
  const total = FILAS * CASILLA, lienzo = new THREE.WebGLRenderTarget(total, total, { samples: 4, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }), estampas = new Map<string, Estampa>();
  // Se guarda la raíz del color para no perder los verdes oscuros, y multiplicado por la silueta para que el borde no se ensucie.
  const tinta = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { map: { value: hojas } }, vertexShader: 'attribute vec3 color; attribute vec3 piel; varying vec2 vUv; varying vec3 vC; varying float vHoja; void main(){ vUv = uv; vC = color; vHoja = 1. - step(.5, piel.z); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform sampler2D map; varying vec2 vUv; varying vec3 vC; varying float vHoja; void main(){ vec3 c = vC * .5; if (vHoja > .5) { vec4 h = texture2D(map, vUv); if (h.a < .3) discard; c = mix(vec3(dot(h.rgb, vec3(.3, .59, .11))), h.rgb, .78) * vC * 1.36; } gl_FragColor = vec4(sqrt(c), 1.); }' });
  const escena = new THREE.Scene(), modelo = new THREE.Mesh(undefined, tinta), camara = new THREE.OrthographicCamera(); modelo.frustumCulled = false; escena.add(modelo);
  const antes = renderer.getRenderTarget(), limpia = renderer.autoClear, fondo = renderer.getClearColor(new THREE.Color()), velo = renderer.getClearAlpha(); renderer.setClearColor(0, 0); renderer.setRenderTarget(lienzo); renderer.clear(); renderer.autoClear = false;
  let n = 0; const casilla = (medio: number, bajo: number, alto: number): [number, number] => {
    const c = n % FILAS, f = Math.floor(n / FILAS), mx = medio / (1 - 2 * MARGEN), my = (alto - bajo) / 2 / (1 - 2 * MARGEN), cy = (alto + bajo) / 2; n++; camara.left = -mx; camara.right = mx; camara.bottom = cy - my; camara.top = cy + my; camara.near = 0; camara.far = 200; camara.updateProjectionMatrix();
    lienzo.viewport.set(c * CASILLA, f * CASILLA, CASILLA, CASILLA); lienzo.scissor.copy(lienzo.viewport); lienzo.scissorTest = true; renderer.setRenderTarget(lienzo); renderer.render(escena, camara); return [c / FILAS, f / FILAS];
  };
  for (const [clave, g] of formas) {
    g.computeBoundingBox(); const b = g.boundingBox!, ancho = Math.max(-b.min.x, b.max.x, -b.min.z, b.max.z), alto = b.max.y; modelo.geometry = g;
    camara.position.set(0, 0, 100); camara.up.set(0, 1, 0); camara.lookAt(0, 0, 0); const lado = casilla(ancho, -HONDO, alto); camara.position.set(0, 100, 0); camara.up.set(0, 0, -1); camara.lookAt(0, 0, 0); estampas.set(clave, { lado, arriba: casilla(ancho, -ancho, ancho), ancho, alto });
  }
  lienzo.scissorTest = false; lienzo.viewport.set(0, 0, total, total); renderer.setRenderTarget(antes); renderer.autoClear = limpia; renderer.setClearColor(fondo, velo); tinta.dispose(); return { lamina: lienzo.texture, estampas };
}

/** Dos estampas de lado en cruz y una acostada en la copa. `uv` recorre la casilla y `cara` dice de cuál se trata. */
export function cruz() {
  const p: number[] = [], uv: number[] = [], cara: number[] = [], ix: number[] = [];
  for (const [i, f] of [(a: number, b: number) => [a, b, 0], (a: number, b: number) => [0, b, a], (a: number, b: number) => [a, 0.6, 1 - 2 * b]].entries()) { const de = cara.length; for (const [a, b] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { p.push(...f(a, b)); uv.push(a / 2 + 0.5, b); cara.push(i === 2 ? 1 : 0); } ix.push(de, de + 1, de + 2, de, de + 2, de + 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(p.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('cara', new THREE.Float32BufferAttribute(cara, 1)); g.setIndex(ix); return g;
}
/** `hide`: a menos de esa distancia ya hay un árbol de verdad. */
export function estampado(lamina: THREE.Texture, hide: number) {
  const material = new THREE.MeshLambertMaterial({ map: lamina, side: THREE.DoubleSide, alphaTest: 0.36, alphaToCoverage: true });
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, air);
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute float cara; attribute vec4 casilla; attribute vec2 caja; uniform vec3 uEye; varying float vSuerte;')
      .replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nobjectNormal = normalize(vec3(position.x, cara > .5 ? 1.4 : (position.y - .45) * 1.5 + .35, position.z));')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        vec3 pie = instanceMatrix[3].xyz; vSuerte = fract(sin(pie.x * 12.9 + pie.z * 78.2) * 43758.5); transformed = vec3(position.x * caja.x, mix(position.y * (caja.y + ${HONDO}) - ${HONDO}, caja.y * position.y, cara), position.z * caja.x);
        if (distance(pie.xz, uEye.xz) < ${hide.toFixed(1)}) transformed *= 0.;
        vMapUv = mix(casilla.xy, casilla.zw, cara) + (${MARGEN} + uv * ${1 - 2 * MARGEN}) / ${FILAS.toFixed(1)};`);
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', `#include <common>\n${NOISE} varying float vSuerte; uniform float uNight;`)
      .replace('#include <map_fragment>', `{ vec4 e = texture2D(map, vMapUv); vec3 c = e.rgb / max(e.a, .02); c *= c; c *= mix(vec3(.68, .75, .7), vec3(.96, .87, .76), vSuerte); diffuseColor = vec4(c, min(1., e.a * 1.35)); }`)
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normalize(vNormal);')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n{ float contra = pow(max(dot(normalize(vWorld - cameraPosition), uSun), 0.), 3.); totalEmissiveRadiance += diffuseColor.rgb * vec3(1.25, 1.2, .42) * uSunTone * (contra * 1.1 + .04) * (1. - uNight * .9); }');
  };
  material.customProgramCacheKey = () => `estampa${hide}`; dress(material); return material;
}
