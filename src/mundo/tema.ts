// Paletas y materiales. La dirección de arte vive aquí: ladrillo cálido, sombra fría y neblina de sabana.
import * as THREE from 'three';

export type Theme = 'dia' | 'atardecer' | 'noche';
export const THEMES: Record<Theme, { nombre: string; sky: string; horizon: string; sun: string; sunPower: number; ambient: string; ground: string; ambientPower: number; night: number; fog: number; sunAt: [number, number, number] }> = {
  dia: { nombre: 'Día', sky: '#7fb0cf', horizon: '#dfe6e0', sun: '#fff1d6', sunPower: 2.7, ambient: '#bcd3e6', ground: '#8c7f68', ambientPower: 1.55, night: 0, fog: 0.00013, sunAt: [-0.55, 0.72, 0.42] },
  atardecer: { nombre: 'Atardecer', sky: '#6f7fa8', horizon: '#f3b98a', sun: '#ffbe85', sunPower: 2.9, ambient: '#9fa6cf', ground: '#7a5a4c', ambientPower: 1.15, night: 0.45, fog: 0.00019, sunAt: [-0.9, 0.34, 0.22] },
  noche: { nombre: 'Noche', sky: '#0e1730', horizon: '#2c3556', sun: '#8fa6e0', sunPower: 0.75, ambient: '#5a6ba6', ground: '#2a2838', ambientPower: 0.85, night: 1, fog: 0.00021, sunAt: [0.4, 0.8, 0.3] },
};

export const GROUND = {
  asphalt: '#6c6d72', avenue: '#5d5f66', troncal: '#8d5a50', curb: '#b9b3a5', block: '#c9c1b0', path: '#cbb894', dirt: '#b59c76', line: '#e9e4d2', yellow: '#e8b93a',
  park: '#7fa35a', plaza: '#cdb89a', wetland: '#7f9a62', runway: '#55585f', field: '#a3b06a', water: '#5b93a6', deep: '#3f7487',
  pasture: '#a7b566', forest: '#5d7f4d', pine: '#456a4b', paramo: '#a89a62', rock: '#8f8672',
};

/** Muros por tipología: varios tonos para que ninguna cuadra se repita. */
export const WALLS: Record<string, string[]> = {
  colonial: ['#f4ecdc', '#efe3cb', '#e7c274', '#c9d7cd', '#d98f6a', '#8fb3b0', '#f0dcc8'],
  pueblo: ['#f6f0e3', '#efe6d2', '#f3e7cf', '#dfeae4'],
  republicano: ['#cdbd9f', '#b9ad98', '#d8ccb4', '#a9705a', '#9c9a93', '#c79f7f', '#8f8d8a'],
  torres: ['#8e9aa3', '#b0a795', '#7b8790', '#b96f50', '#9fa7a8', '#c2b8a4'],
  comercio: ['#c96b4a', '#d9a25c', '#cfc4ad', '#8fa3a0', '#b9543f', '#e2d3b2', '#a8875f'],
  inglesa: ['#b8674a', '#c27a58', '#a85a42', '#e8dcc4', '#c98a68'],
  ladrillo: ['#b4583d', '#bf6747', '#a84f38', '#c77a55', '#b0614a'],
  'ladrillo-ladera': ['#b85c3e', '#c06a49', '#aa523b', '#ca7f5b'],
  casa: ['#e3d6bb', '#c9805c', '#d8b48a', '#b9654a', '#cdd3c4', '#e6c28f'],
  popular: ['#c0694b', '#b85f44', '#d9b384', '#cf8a63', '#a9bfae', '#e0cfae', '#bb7a6a'],
  ladera: ['#d66a4a', '#e3a24f', '#c25b45', '#6fa7a0', '#e6cf9c', '#b85a43', '#d98a7a', '#7d9cc0'],
  conjunto: ['#c06a4a', '#cf8b63', '#d9c3a0', '#b75f45'],
  'conjunto-alto': ['#c9a27e', '#c0745a', '#d7c8b0', '#b9694e', '#a8a49a'],
  bodega: ['#b9bcb6', '#9fb0b8', '#d5cdb8', '#a5a89c', '#c2a27c'],
  oficinas: ['#93a5ad', '#a9b4b5', '#b8a58c', '#7f929c'],
};
export const ROOFS = { teja: ['#a9553a', '#b5613f', '#9b4c35'], aguda: ['#7d4636', '#8a4f3c', '#6f4034'], plana: ['#a39d92', '#8f8b84', '#b3aca0'], terraza: ['#aaa396', '#b9afa0', '#97928a'], diente: ['#c4c8c5', '#aab4b7', '#d0c9ba'] };

/** Uniformes que comparten todas las fachadas: la noche enciende ventanas sin tocar la malla. */
export const shared = { night: { value: 0 }, time: { value: 0 }, detail: { value: 1 } };

export function facadeMaterial() {
  const material = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, side: THREE.DoubleSide });
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, { uNight: shared.night, uDetail: shared.detail });
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 facade; varying vec3 vFacade;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvFacade = facade;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec3 vFacade; uniform float uNight; uniform float uDetail; vec3 windowGlow = vec3(0.0);
        float hash21(vec2 p){ p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
        float band(float x, float a, float b, float w){ return smoothstep(a - w, a + w, x) - smoothstep(b - w, b + w, x); }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        float kind = floor(vFacade.z); float seed = fract(vFacade.z);
        if (kind > 0.5) {
          vec2 cell = kind < 1.5 ? vec2(2.9 + seed * 0.8, 2.9) : kind < 2.5 ? vec2(5.4, 3.4) : kind < 3.5 ? vec2(1.7, 3.4) : kind < 4.5 ? vec2(7.0, 8.0) : vec2(3.4, 3.2);
          vec2 at = vec2(vFacade.x, max(vFacade.y, 0.0)) / cell; vec2 id = floor(at), f = fract(at);
          vec2 w = fwidth(at) * 0.75 + 0.012; float near = (1.0 - smoothstep(0.25, 0.85, max(w.x, w.y))) * uDetail;
          vec4 r = kind < 1.5 ? vec4(0.24, 0.76, 0.32, 0.8) : kind < 2.5 ? vec4(-1.0, 2.0, 0.34, 0.82) : kind < 3.5 ? vec4(0.08, 0.92, 0.12, 0.9) : kind < 4.5 ? vec4(0.2, 0.8, 0.66, 0.84) : vec4(0.16, 0.84, 0.3, 0.8);
          float glass = band(f.x, r.x, r.y, w.x) * band(f.y, r.z, r.w, w.y);
          float cover = (min(r.y, 1.0) - max(r.x, 0.0)) * (r.w - r.z);
          float ground = step(vFacade.y, 3.1);
          if (kind > 4.5 && ground > 0.5) { glass = band(f.x, 0.07, 0.93, w.x) * band(vFacade.y, 0.25, 2.6, 0.08); cover = 0.7; }
          glass = mix(cover * 0.8, glass, near);
          float pick = hash21(id + seed * 57.0);
          vec3 pane = mix(vec3(0.075, 0.1, 0.13), vec3(0.2, 0.28, 0.34), pick * 0.6 + smoothstep(0.0, 40.0, vFacade.y) * 0.4);
          float lit = step(0.52 + 0.2 * step(2.5, kind), hash21(id * 1.7 + seed * 91.0)) * uNight; if (kind > 4.5 && ground > 0.5) lit = step(0.25, pick) * uNight;
          vec3 lamp = mix(vec3(1.0, 0.62, 0.27), vec3(0.85, 0.9, 1.0), step(0.8, pick));
          diffuseColor.rgb = mix(diffuseColor.rgb, pane, glass * 0.88);
          windowGlow = lamp * mix(lit, 0.36 * uNight, 1.0 - near) * glass * 0.95;
          float floorLine = band(f.y, 0.0, 0.05, w.y) * near; diffuseColor.rgb *= 1.0 - 0.14 * floorLine;
        }
        diffuseColor.rgb *= mix(0.72, 1.0, smoothstep(0.0, 7.0, vFacade.y + (kind < 0.5 ? 7.0 : 0.0)));`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += windowGlow;');
  };
  return material;
}

/** Suelo por capas coplanares: a mayor capa, más cerca del ojo. */
export const groundMaterial = (layer: number, options: THREE.MeshLambertMaterialParameters = {}) => new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: layer > 0, polygonOffsetFactor: -layer, polygonOffsetUnits: -layer * 6, ...options });
