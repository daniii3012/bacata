// Las luces de la ciudad vistas de lejos: postes, ventanas y ríos de carros. Desde Monserrate o desde una azotea, la noche se lee como un tapiz.
import * as THREE from 'three';
import { centroid, Path, type Plan } from '../mundo/plano.ts';
import { air } from './aire.ts';

/** Cada luz: dónde está, hasta dónde corre (los carros), y fase, velocidad, fuerza y color. */
type Lote = { p: number[]; v: number[]; d: number[] };
const SODIO = 0, BLANCA = 1, VENTANA = 2, FAROLAS = 3, STOPS = 4, FRIA = 5, VAHO = 6;

export function lucesDeLejos(plan: Plan, pixeles: () => number) {
  const o: Lote = { p: [], v: [], d: [] }, t = plan.terrain; let n = 0; const azar = () => { n++; return Math.abs(Math.sin(n * 12.9898) * 43758.5453) % 1; };
  const pon = (x: number, y: number, h: number, fuerza: number, color: number, hasta: [number, number, number] = [0, 0, 0], ritmo = 0) => { o.p.push(x, h, -y); o.v.push(...hasta); o.d.push(azar(), ritmo, fuerza, color); };
  // Postes: uno cada treinta metros por el borde de cada manzana. Cada barrio tiene su mezcla de sodio viejo y led nuevo.
  for (const b of plan.blocks) { const r = b.rings[0], led = Math.abs(Math.sin(Math.floor(r[0][0] / 260) * 7.3 + Math.floor(r[0][1] / 260) * 3.1)) > 0.62 ? 0.75 : 0.14, path = new Path([...r, r[0]]), c = centroid(r); if (!b.orilla) pon(c[0], c[1], t.height(c[0], c[1]) + 12, 26 + azar() * 22, VAHO); for (let d = azar() * 18; d < path.length; d += 27 + azar() * 9) { const p = path.sample(d); pon(p.x, p.y, t.height(p.x, p.y) + 6.5, 0.75 + azar() * 0.5, azar() < led ? BLANCA : SODIO); } }
  // Avenidas: hileras más prietas y, entre ellas, los carros: blanco los que vienen, rojo los que se van.
  for (const a of plan.avenues) {
    if (['sendero', 'peatonal'].includes(a.tipo) || a.ancho < 9) continue; const path = new Path(a.line), m = a.ancho / 2 - 1; for (let d = 4; d < path.length; d += 24) for (const s of [-1, 1]) { const p = path.sample(d); const x = p.x + p.dy * m * s, y = p.y - p.dx * m * s; pon(x, y, t.height(x, y) + 9, 1.25, a.ancho > 24 ? BLANCA : SODIO); }
    const paso = 30, carriles = Math.min(3, Math.max(1, Math.floor(a.ancho / 9))); for (let d = 0; d + paso <= path.length; d += paso) { const p = path.sample(d), q = path.sample(d + paso); for (const s of [-1, 1]) for (let c = 0; c < carriles; c++) { const w = ((c + 0.6) / carriles) * m * 0.9 * s, x0 = p.x + p.dy * w, y0 = p.y - p.dx * w, x1 = q.x + q.dy * w, y1 = q.y - q.dx * w, h0 = t.height(x0, y0) + 0.9, h1 = t.height(x1, y1) + 0.9, va = s > 0, A = va ? [x0, y0, h0] : [x1, y1, h1], B = va ? [x1, y1, h1] : [x0, y0, h0]; for (const color of [FAROLAS, STOPS]) if (azar() < 0.62) pon(A[0], A[1], A[2], color === FAROLAS ? 1.15 : 0.8, color, [B[0] - A[0], B[2] - A[2], -(B[1] - A[1])], (0.24 + azar() * 0.05) * (30 / paso)); } }
  }
  // Ventanas: una por casa y varias en los edificios altos.
  for (const b of plan.buildings) { const k = b.height > 40 ? 9 : b.height > 16 ? 3 : azar() < 0.55 ? 1 : 0; for (let i = 0; i < k; i++) { const j = Math.floor(azar() * b.ring.length), u = azar(), a = b.ring[j], c = b.ring[(j + 1) % b.ring.length]; pon(a[0] + (c[0] - a[0]) * u, a[1] + (c[1] - a[1]) * u, b.base + 2 + azar() * Math.max(0.5, b.height - 3), 0.34 + azar() * 0.4, azar() < 0.2 ? FRIA : VENTANA); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(o.p), 3)); g.setAttribute('corre', new THREE.BufferAttribute(new Float32Array(o.v), 3)); g.setAttribute('dato', new THREE.BufferAttribute(new Float32Array(o.d), 4));
  const material = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uTime: air.uTime, uThick: air.uThick, uPixel: { value: 1 } },
    vertexShader: `attribute vec3 corre; attribute vec4 dato; uniform float uTime, uThick, uPixel; varying vec3 vTono; varying float vHondo;
      void main(){ vec3 p = position + corre * fract(dato.x + uTime * dato.y); vec4 q = modelViewMatrix * vec4(p, 1.); float lejos = length(q.xyz);
        float c = dato.w; vec3 tono = c < .5 ? vec3(1., .43, .07) : c < 1.5 ? vec3(1., .8, .52) : c < 2.5 ? vec3(1., .62, .26) : c < 3.5 ? vec3(1., .93, .8) : c < 4.5 ? vec3(1., .1, .05) : c < 5.5 ? vec3(.72, .86, 1.) : vec3(1., .38, .07);
        // El aire de la sabana las hace titilar.
        float tiembla = .86 + .14 * sin(uTime * (3. + dato.x * 5.) + dato.x * 90.), aire = exp(-pow(lejos * uThick * .42, 1.1));
        float px = dato.z * 1150. / lejos, luz = min(1., px) * smoothstep(240., 620., lejos) * aire * tiembla;
        bool vaho = c > 5.5; vHondo = vaho ? 1. : 0.; if (vaho) luz = .03 * aire * smoothstep(420., 1100., lejos) * min(1., 900. / lejos); vTono = tono * luz * 2.5; gl_Position = projectionMatrix * q; gl_Position.z -= .00025 * gl_Position.w; gl_PointSize = (vaho ? clamp(px * 1.6, 3., 72.) : clamp(px, 1., 3.4) * 1.35) * uPixel; if (luz < .002) gl_Position = vec4(2., 2., 2., 1.); }`,
    fragmentShader: 'varying vec3 vTono; varying float vHondo; void main(){ float r = length(gl_PointCoord - .5) * 2.; float n = vHondo > .5 ? pow(max(0., 1. - r), 1.6) : smoothstep(1., .15, r); gl_FragColor = vec4(vTono * n, 1.); }',
  });
  const puntos = new THREE.Points(g, material); puntos.frustumCulled = false; puntos.name = 'luces de lejos'; puntos.renderOrder = 5; puntos.onBeforeRender = () => { material.uniforms.uPixel.value = pixeles(); }; return puntos;
}
