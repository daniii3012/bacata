// La carta: el mapa de la ciudad como mapa. Pocos colores, volúmenes lisos y solo los lugares con color propio.
// En 3D se levanta; en 2D toda la hoja se aplana con un mismo número.
import earcut from 'earcut';
import * as THREE from 'three';
import { ACCESOS, alMundo, ANILLO, OJOS, PASEOS, PICO, PLAZAS, recintoDe } from '../mundo/campus.ts';
import { Drape } from '../mundo/malla.ts';
import { area, centroid, type Plan, type Point, type Ring } from '../mundo/plano.ts';
import type { Theme } from '../mundo/tema.ts';

const TINTAS = ['cielo', 'campo', 'monte', 'paramo', 'calle', 'manzana', 'verde', 'plaza', 'agua', 'pista', 'via', 'orilla', 'arteria', 'troncal', 'filo', 'peatonal', 'techo', 'muro', 'hito', 'predio', 'tierra', 'huerta', 'prado', 'ojo', 'pico', 'hondo'] as const;
type Tinta = (typeof TINTAS)[number];
/** Tres hojas: de día clara, al atardecer cálida y de noche azul. */
export const CARTA: Record<Theme, Record<Tinta, string>> = {
  dia: { cielo: '#dce7ea', campo: '#e7ecd2', monte: '#bdd4a4', paramo: '#d8d2ab', calle: '#fffdf8', manzana: '#efe9dc', verde: '#bcd99f', plaza: '#ecd8b6', agua: '#9ccadd', pista: '#cfd4d6', via: '#ffffff', orilla: '#d6cbb6', arteria: '#fbe3a4', troncal: '#f3bd5c', filo: '#d4913a', peatonal: '#edbda2', techo: '#fbf8f0', muro: '#d6cab4', hito: '#e8b296', predio: '#f0dabd', tierra: '#dfcda8', huerta: '#cddcab', prado: '#d9ecba', ojo: '#e39a78', pico: '#f0b35a', hondo: '#3f6b4c' },
  atardecer: { cielo: '#f0cdb6', campo: '#ecdcb6', monte: '#b9bd90', paramo: '#d9bf97', calle: '#fff4e6', manzana: '#f2dcc6', verde: '#c3c98e', plaza: '#efcda3', agua: '#9fb4cf', pista: '#d3c4c0', via: '#fff7ec', orilla: '#d9b79c', arteria: '#fdd793', troncal: '#f0a553', filo: '#c4703a', peatonal: '#eaa98c', techo: '#fdeedd', muro: '#cfae9a', hito: '#e59a7c', predio: '#f2ccac', tierra: '#ddbb93', huerta: '#cfcb9a', prado: '#dfe0aa', ojo: '#d98463', pico: '#ee9f45', hondo: '#5a6b45' },
  noche: { cielo: '#101a31', campo: '#1a2a3f', monte: '#1c3a40', paramo: '#2c3444', calle: '#3b4a6d', manzana: '#212e4c', verde: '#24493f', plaza: '#4a4358', agua: '#16456a', pista: '#36405a', via: '#5b6c93', orilla: '#18233f', arteria: '#8d7f63', troncal: '#d99a4a', filo: '#5a3f2c', peatonal: '#80595a', techo: '#33436a', muro: '#1a2543', hito: '#a35a45', predio: '#463f57', tierra: '#3a3a4c', huerta: '#264238', prado: '#37705a', ojo: '#b8644b', pico: '#e59a3f', hondo: '#0d1c26' },
};

const RECETA = /* glsl */ `
  uniform vec3 uTintas[${TINTAS.length}]; uniform float uNoche, uAplanado; varying float vLejos;
  // Luz de cartógrafo: siempre del noroccidente.
  float relieve(vec3 n){ return dot(normalize(n), normalize(vec3(-.62, .9, -.5))); }
  vec4 papel(vec3 c){ return vec4(mix(c, uTintas[0], smoothstep(8800., 17000., vLejos) * .96 * (1. - uAplanado)), 1.); }`;
const MIRA = 'varying float vLejos; vec4 puesto(vec3 p){ vec4 q = modelViewMatrix * vec4(p, 1.); vLejos = length(q.xyz); return projectionMatrix * q; }';

export class Carta {
  readonly scene = new THREE.Scene(); readonly hoja = new THREE.Group();
  private tintas = { value: TINTAS.map(() => new THREE.Color()) }; private noche = { value: 0 }; private aplanado = { value: 0 };
  readonly cielo = new THREE.Color(); readonly tinta = new THREE.Color();
  /** 1 en 3D, 0 en 2D. */ alto = 1;

  constructor(private plan: Plan, mundo: THREE.Object3D) {
    this.scene.add(this.hoja);
    const toma = (nombre: string) => { const out: THREE.BufferGeometry[] = []; mundo.traverse((o) => { if (o.name === nombre && (o as THREE.Mesh).isMesh) out.push((o as THREE.Mesh).geometry); }); return out; };
    const pon = (geometrias: THREE.BufferGeometry[], material: THREE.Material, orden: number) => geometrias.forEach((g) => { const m = new THREE.Mesh(g, material); m.renderOrder = orden; this.hoja.add(m); });
    pon([...toma('relieve'), ...toma('lejania')], this.suelo('campo', 0, true), 0);
    pon(toma('calles'), this.suelo('calle', 1), 1); pon(toma('manzanas'), this.suelo('manzana', 2), 2);
    const { verdes, bordes, vias } = this.trazos(); pon([verdes], this.suelo(undefined, 3), 3);
    bordes.forEach((g, i) => pon([g], this.suelo(undefined, 6 + i * 0.4), 6 + i * 0.4)); vias.forEach((g, i) => pon([g], this.suelo(undefined, 7 + i * 0.4), 7 + i * 0.4));
    pon(toma('rio'), this.suelo('agua', 4), 4); pon(toma('laguna'), this.suelo('agua', 5), 5);
    for (const lago of plan.greens.filter((g) => g.tipo === 'lago')) { const d = new Drape(plan.terrain); d.polygon([lago.ring], this.clase('agua'), 0.3); pon([d.geometry()], this.suelo(undefined, 5), 5); }
    pon(this.casas(), this.volumen(), 11); pon([...toma('lugares'), ...toma('metro')], this.lugar(), 12);
  }

  tema(tema: Theme) { TINTAS.forEach((t, i) => this.tintas.value[i].set(CARTA[tema][t])); this.cielo.set(CARTA[tema].cielo); this.tinta.set(tema === 'noche' ? '#7f93c4' : tema === 'atardecer' ? '#a0705a' : '#a3947a'); this.noche.value = tema === 'noche' ? 1 : 0; }
  /** Levanta o aplana la hoja. */
  aplanar(alto: number) { this.alto = alto; this.aplanado.value = 1 - alto; this.hoja.scale.y = Math.max(0.0006, alto); }

  /** La tinta de un trazo viaja en el canal rojo del color. */
  private clase(t: Tinta): [number, number, number] { return [TINTAS.indexOf(t), 0, 0]; }
  private comunes() { return { uTintas: this.tintas, uNoche: this.noche, uAplanado: this.aplanado }; }

  /** Suelo: una sola tinta, o la que traiga cada trazo. El campo se pinta según altura y pendiente, con curvas de nivel. */
  private suelo(tinta: Tinta | undefined, capa: number, campo = false) {
    return new THREE.ShaderMaterial({
      uniforms: this.comunes(), side: THREE.DoubleSide, polygonOffset: capa > 0, polygonOffsetFactor: -capa * 1.2, polygonOffsetUnits: -capa * 10,
      vertexShader: `${MIRA} ${tinta ? '' : 'attribute vec3 color; varying float vTinta;'} varying vec3 vN; varying vec3 vP; void main(){ ${tinta ? '' : 'vTinta = color.r;'} vN = normal; vP = position; gl_Position = puesto(position); }`,
      fragmentShader: `${RECETA} ${tinta ? '' : 'varying float vTinta;'} varying vec3 vN; varying vec3 vP;
        void main(){ vec3 n = normalize(vN); float luz = relieve(n) - relieve(vec3(0., 1., 0.));
        ${campo ? `float s = 1. - n.y, alto = vP.y; vec3 c = mix(uTintas[1], uTintas[2], max(smoothstep(.012, .07, s), smoothstep(60., 150., alto)));
          c = mix(c, uTintas[3], smoothstep(120., 210., alto) * smoothstep(2300., 3100., vP.z));
          float f = alto / 25., w = fwidth(f), raya = 1. - smoothstep(0., w * 1.3, abs(fract(f - .5) - .5)); c = mix(c, c * (uNoche > .5 ? 1.35 : .88), raya * (1. - smoothstep(.16, .5, w)) * smoothstep(38., 60., alto));
          c *= 1. + luz * (uNoche > .5 ? .7 : .52);` : `vec3 c = uTintas[${tinta ? TINTAS.indexOf(tinta) : 'int(vTinta + .5)'}]; ${tinta === 'calle' ? `c = mix(c, uTintas[${TINTAS.indexOf('manzana')}], smoothstep(1800., 7000., vLejos) * .62);` : ''} c *= 1. + luz * .34;`}
          gl_FragColor = papel(c); }`,
    });
  }

  /** Casas: techo claro y muros en sombra, un poco más oscuros abajo. En 2D quedan como huella. */
  private volumen() {
    return new THREE.ShaderMaterial({ uniforms: this.comunes(), polygonOffset: true, polygonOffsetFactor: -13, polygonOffsetUnits: -110,
      vertexShader: `${MIRA} attribute vec4 dato; varying vec4 vD; void main(){ vD = dato; gl_Position = puesto(position); }`,
      fragmentShader: `${RECETA} varying vec4 vD; const int T = ${TINTAS.indexOf('techo')}, M = ${TINTAS.indexOf('muro')}, C = ${TINTAS.indexOf('manzana')};
        void main(){ vec3 techo = mix(uTintas[T], uTintas[M], vD.z * .26), muro = mix(uTintas[M], uTintas[T], vD.x * .62) * mix(.9, 1.02, vD.y), plano = mix(uTintas[C], uTintas[M], .42 + vD.z * .3); plano = mix(plano, uTintas[C], smoothstep(1800., 7500., vLejos) * .6); muro = mix(muro, techo, smoothstep(3000., 9000., vLejos) * .25);
          gl_FragColor = papel(mix(vD.w > .5 ? techo : muro, plano, uAplanado)); }` });
  }

  /** Los lugares guardan su silueta y su color, en tonos de papel. */
  private lugar() {
    return new THREE.ShaderMaterial({ uniforms: this.comunes(), side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -14, polygonOffsetUnits: -120,
      vertexShader: `${MIRA} uniform float uAplanado; attribute vec3 color; varying vec3 vC, vP; void main(){ vC = color; vP = position; gl_Position = puesto(position);
        // Aplanado, todo queda a la misma altura: la altura real decide qué se ve encima.
        float cerca = -gl_Position.w * (1. - uAplanado * position.y * .0002); gl_Position.z = -(projectionMatrix[2][2] + projectionMatrix[3][2] / cerca) * gl_Position.w; }`,
      fragmentShader: `${RECETA} varying vec3 vC, vP; const int T = ${TINTAS.indexOf('techo')}, H = ${TINTAS.indexOf('hito')};
        void main(){ vec3 c = vC; float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(vec3(l), c, 1.18); c = mix(c, uTintas[T], uNoche > .5 ? .62 : .3); c = mix(c, uTintas[H], .16);
          vec3 n = cross(dFdx(vP), dFdy(vP)); n = dot(n, n) > 0. ? normalize(n) : vec3(0., 1., 0.); float luz = clamp(relieve(n) * .5 + .5, 0., 1.); c *= mix(.66, 1.08, luz); gl_FragColor = papel(c); }` });
  }

  private trazos() {
    const { plan } = this, t = plan.terrain, verdes = new Drape(t), bordes = [new Drape(t), new Drape(t)], vias = Array.from({ length: 7 }, () => new Drape(t));
    const VERDE: Record<string, Tinta> = { parque: 'verde', humedal: 'verde', jardin: 'verde', ladera: 'monte', plaza: 'plaza', pista: 'verde', asfalto: 'pista', cultivo: 'huerta' };
    for (const c of plan.orla.caminos) verdes.ribbon(c.line, -c.ancho * 0.8, c.ancho * 0.8, this.clase('tierra'), 0.04);
    for (const l of plan.orla.lotes) verdes.polygon([l.ring], this.clase(l.tipo === 'barro' || l.tipo === 'cancha' ? 'tierra' : 'huerta'), 0.05);
    for (const g of plan.greens) if (VERDE[g.tipo]) verdes.polygon([g.ring], this.clase(VERDE[g.tipo]), g.tipo === 'asfalto' ? 0.1 : 0.06);
    // El campus: bosque oscuro alrededor, prado claro adentro y las canchas por ojos. Así el búho se lee desde lejos.
    const recinto = recintoDe(plan.greens), w = (r: Ring) => r.map(alMundo), eje = w([...ANILLO, ANILLO[0]]); if (recinto) {
      verdes.polygon([recinto], this.clase('monte'), 0.06); verdes.polygon([w(ANILLO)], this.clase('prado'), 0.09); for (const p of PASEOS) verdes.ribbon(w(p.linea), -Math.max(2, p.ancho / 2), Math.max(2, p.ancho / 2), this.clase('peatonal'), 0.12); verdes.polygon([w(PLAZAS[0])], this.clase('plaza'), 0.13); verdes.polygon([w(PICO)], this.clase('pico'), 0.15);
      for (const o of OJOS) { verdes.polygon([w(o.borde)], this.clase('ojo'), 0.14); verdes.polygon([w(o.prado)], this.clase('verde'), 0.17); verdes.polygon([w(o.pupila)], this.clase('hondo'), 0.2); }
      for (const a of ACCESOS) { bordes[0].ribbon(w(a.linea), -6, 6, this.clase('orilla'), 0.2); vias[2].ribbon(w(a.linea), -4, 4, this.clase('via'), 0.24); } bordes[0].ribbon(eje, -7, 7, this.clase('orilla'), 0.2); vias[2].ribbon(eje, -4.8, 4.8, this.clase('via'), 0.24);
    }
    for (const p of plan.places) if (p.planta && !['cerro', 'mirador'].includes(p.categoria)) {
      const a = (p.giro * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a), w = p.planta[0] / 2 + 3, h = p.planta[1] / 2 + 3;
      verdes.polygon([([[-w, -h], [w, -h], [w, h], [-w, h]] as Point[]).map(([x, y]): Point => [p.pos[0] + x * c + y * s, p.pos[1] - x * s + y * c])], this.clase(p.categoria === 'plaza' ? 'plaza' : p.nivel === 'A' ? 'hito' : 'predio'), 0.12);
    }
    // Las vías se dibujan de menor a mayor, para que la principal siempre quede encima en el cruce.
    const PESO: Record<string, [number, Tinta, Tinta, number]> = { sendero: [0, 'tierra', 'tierra', 5], rural: [1, 'via', 'orilla', 12], secundaria: [2, 'via', 'orilla', 14], avenida: [3, 'via', 'orilla', 18], peatonal: [4, 'peatonal', 'orilla', 12], arteria: [5, 'arteria', 'filo', 24], troncal: [6, 'troncal', 'filo', 26] };
    for (const v of [...plan.avenues].sort((a, b) => (PESO[a.tipo]?.[0] ?? 0) - (PESO[b.tipo]?.[0] ?? 0))) {
      const [peso, color, filo, minimo] = PESO[v.tipo] ?? PESO.secundaria, w = Math.max(minimo, v.ancho) / 2;
      if (v.tipo !== 'sendero') bordes[filo === 'filo' ? 1 : 0].ribbon(v.line, -w - 2.2, w + 2.2, this.clase(filo), 0.2); vias[peso].ribbon(v.line, -w, w, this.clase(color), 0.24);
    }
    return { verdes: verdes.geometry(), bordes: bordes.map((d) => d.geometry()), vias: vias.map((d) => d.geometry()) };
  }

  /** Todas las casas como cajas lisas, en baldosas de 900 m. */
  private casas() {
    const baldosas = new Map<string, Plan['buildings']>();
    for (const b of this.plan.buildings) { const k = `${Math.floor(b.ring[0][0] / 900)},${Math.floor(b.ring[0][1] / 900)}`; (baldosas.get(k) ?? baldosas.set(k, []).get(k)!).push(b); }
    return [...baldosas.values()].map((lista) => {
      let nv = 0, ni = 0; for (const { ring } of lista) { nv += ring.length * 5; ni += ring.length * 6 + (ring.length - 2) * 3; }
      const p = new Float32Array(nv * 3), dato = new Uint8Array(nv * 4), index = new Uint32Array(ni); let v = 0, i = 0;
      const punto = ([x, y]: Point, z: number, luz: number, sube: number, tinte: number, techo: number) => { p.set([x, z, -y], v * 3); dato.set([luz * 255, sube * 255, tinte * 255, techo * 255], v * 4); return v++; };
      for (const b of lista) {
        const ring: Ring = area(b.ring) < 0 ? [...b.ring].reverse() : b.ring, z0 = b.base - 0.8, z1 = b.base + b.height, tinte = ((Math.abs(centroid(ring)[0] * 13 + ring[0][1] * 7) | 0) % 10) / 10;
        ring.forEach((a, k) => { const c = ring[(k + 1) % ring.length], s = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, nx = (c[1] - a[1]) / s, ny = -(c[0] - a[0]) / s, luz = Math.max(0, Math.min(1, 0.5 + (-nx * 0.62 + ny * 0.5) * 0.62)); const q = punto(a, z0, luz, 0, tinte, 0); punto(c, z0, luz, 0, tinte, 0); punto(c, z1, luz, 1, tinte, 0); punto(a, z1, luz, 1, tinte, 0); index.set([q, q + 1, q + 2, q, q + 2, q + 3], i); i += 6; });
        const base = v; for (const a of ring) punto(a, z1, 1, 1, tinte, 1); for (const k of earcut(ring.flat())) index[i++] = base + k;
      }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('dato', new THREE.BufferAttribute(dato, 4, true)); g.setIndex(new THREE.BufferAttribute(index.slice(0, i), 1)); return g;
    });
  }
}
