// Materia: ladrillo, pañete, vidrio con fondo, teja, asfalto, andén, pasto y monte. Todo se pinta por cálculo, sin bajar texturas.
import * as THREE from 'three';
import { air, dress, NOISE, SKY } from './aire.ts';

/** Vanos por clase de fachada, en fracción de su módulo: x0, y0, x1, y1. Lo leen el material y el relieve cercano. */
export const OPENINGS: Record<number, [number, number, number, number]> = { 1: [0.24, 0.31, 0.76, 0.8], 2: [0.04, 0.32, 0.96, 0.82], 3: [0.05, 0.08, 0.95, 0.94], 4: [0.2, 0.66, 0.8, 0.84], 5: [0.18, 0.3, 0.82, 0.8], 6: [0.03, 0.05, 0.97, 0.96] };
const rect = (k: number) => `vec4(${OPENINGS[k].map((v) => v.toFixed(3)).join(',')})`;

export const HEAD = `${NOISE} uniform vec3 uSky; uniform float uTime, uNight, uWet; vec3 relieve = vec3(0.), brillo = vec3(0.);
  float azar(vec2 p){ p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
  ${SKY}
  vec3 frente(){ vec3 n = normalize(cross(dFdx(vWorld), dFdy(vWorld))); return dot(n, cameraPosition - vWorld) < 0. ? -n : n; }`;
const BUMP = '#include <normal_fragment_maps>\nnormal = normalize(normal + (viewMatrix * vec4(relieve, 0.)).xyz);';

export function paint(material: THREE.MeshLambertMaterial, vertex: [string, string], head: string, body: string) {
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, air);
    shader.vertexShader = shader.vertexShader.replace('#include <common>', `#include <common>\n${vertex[0]}`).replace('#include <begin_vertex>', `#include <begin_vertex>\n${vertex[1]}`);
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', `#include <common>\n${HEAD}\n${head}`).replace('#include <color_fragment>', `#include <color_fragment>\n${body}`).replace('#include <normal_fragment_maps>', BUMP).replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += brillo;');
  };
  material.customProgramCacheKey = () => head + body; dress(material); return material;
}

export const facadeMaterial = () => paint(new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, side: THREE.DoubleSide }), ['attribute vec4 facade; varying vec4 vFacade;', 'vFacade = facade;'], `varying vec4 vFacade;
  vec3 ladrillo(vec2 m, vec3 c, float s){ vec2 b = vec2(.27, .09); float row = floor(m.y / b.y), sh = .5 * mod(row, 2.); vec2 k = vec2(m.x / b.x + sh, m.y / b.y), q = fract(k), i = floor(k); float lod = smoothstep(.16, .62, fwidth(m.y / b.y));
    float h = azar(i + s * 31.); vec3 t = c * (.8 + .4 * h); t = mix(t, c * vec3(.62, .5, .5), step(.9, h)); float junta = 1. - step(.05, q.x) * step(.15, q.y); t = mix(t, vec3(.36, .31, .26), junta * .7); return mix(t, c * .95, lod); }`, `
  { bool liso = vFacade.z > 9.9; float kind = floor(mod(vFacade.z, 10.)), seed = fract(vFacade.z); vec2 m = vFacade.xy; vec3 N = frente(), V = normalize(cameraPosition - vWorld), base = diffuseColor.rgb; bool rojo = !liso && base.r > base.b * 2.1;
    float away = length(cameraPosition - vWorld);
    if (abs(N.y) < .35) {
      vec3 T = normalize(cross(vec3(0., 1., 0.), N)); vec2 along = kind < .5 ? vec2(dot(vWorld, T), vWorld.y) : m;
      vec3 c = base;
      if (rojo && kind != 3.) c = ladrillo(along, base, seed);
      else if (kind < .5) { vec2 b = vec2(1.1, .55); float row = floor(along.y / b.y); vec2 q = fract(vec2(along.x / b.x + .5 * mod(row, 2.), along.y / b.y)); float lod = smoothstep(.04, .3, fwidth(along.y / b.y)); float j = (1. - step(.018, q.x) * step(.036, q.y)) * (1. - lod); c *= 1. - .2 * j; c *= .94 + .12 * azar(floor(vec2(along.x / b.x + .5 * mod(row, 2.), row))); }
      // Clima: manchas grandes, chorreones y salpicadura al pie.
      float mancha = grano(along * .021 + seed * 7.).r, chorro = grano(vec2(along.x * .19 + seed * 3., along.y * .011)).g, fino = grano(along * .34).b;
      c *= .8 + .42 * mancha; c = mix(c, c * vec3(.6, .6, .62), smoothstep(.52, .8, chorro) * .5); c *= .955 + .09 * fino;
      float pie = kind < .5 ? 1. : smoothstep(0., 1.5, m.y + (mancha - .5) * 1.4); c = mix(c * vec3(.56, .55, .54), c, pie);
      if (kind > .5) {
        vec2 cell = vec2(floor(vFacade.w) / 100., fract(vFacade.w) * 10.), id = floor(m / cell), f = m - id * cell; vec4 o = kind < 1.5 ? ${rect(1)} : kind < 2.5 ? ${rect(2)} : kind < 3.5 ? ${rect(3)} : kind < 4.5 ? ${rect(4)} : kind < 5.5 ? ${rect(5)} : ${rect(6)}; bool claro = kind > 5.5; o *= cell.xyxy;
        bool abajo = id.y < .5; float hondo = kind < 2.5 ? .24 : kind < 3.5 ? .07 : .16;
        if (abajo && kind == 5.) { o = vec4(cell.x * .07, .12, cell.x * .93, min(2.65, cell.y * .86)); hondo = .3; }
        vec2 w = fwidth(m) * .8 + .004; float cerca = 1. - smoothstep(.12, .75, max(w.x, w.y)); float pick = azar(id + seed * 57.), pick2 = azar(id * 3.1 + seed * 11.);
        float hueco = smoothstep(o.x - w.x, o.x + w.x, f.x) * smoothstep(o.z + w.x, o.z - w.x, f.x) * smoothstep(o.y - w.y, o.y + w.y, f.y) * smoothstep(o.w + w.y, o.w - w.y, f.y);
        // Lo que escurre de cada repisa.
        c *= 1. - .2 * cerca * smoothstep(o.x - .1, o.x + .1, f.x) * smoothstep(o.z + .1, o.z - .1, f.x) * smoothstep(o.y - 1.1, o.y, f.y) * step(f.y, o.y) * grano(vec2(m.x * .9, seed)).g * 1.6;
        if (kind != 3. && !claro) { float marco = smoothstep(.17, .13, max(max(o.x - f.x, f.x - o.z), max(o.y - f.y, f.y - o.w))) * cerca; c = mix(c, mix(base * 1.22, vec3(.62, .57, .48), .5), marco * (rojo ? .75 : .4)); }
        vec3 vt = vec3(dot(V, T), V.y, max(dot(V, N), .1)); vec2 p = f - vt.xy / vt.z * hondo * cerca; bool adentro = p.x > o.x && p.x < o.z && p.y > o.y && p.y < o.w;
        vec3 R = reflect(-V, N); float roce = .09 + .75 * pow(1. - vt.z, 3.); vec3 espejo = cielo(vec3(R.x, max(R.y, .02), R.z)); float skyline = smoothstep(.0, .05, R.y - .1 - .22 * grano(vec2(atan(R.x, R.z) * .6 + seed, .3)).r); espejo = mix(vec3(.09, .1, .12) * (1. - uNight * .7), espejo * .72, skyline);
        vec3 vidrio = vec3(0.), luz = vec3(0.); vec2 g = (p - o.xy) / (o.zw - o.xy);
        float prende = step(.55, pick2) * uNight; if (abajo && kind == 5.) prende = step(.3, pick2) * uNight; if (claro) prende = uNight; vec3 bombillo = mix(vec3(1., .58, .24), vec3(.72, .85, 1.), claro ? .75 : step(.86, pick)) * .72;
        if (adentro || cerca < .05) {
          vec2 p3 = f - vt.xy / vt.z * (hondo + 1.5); vec3 cuarto = mix(vec3(.028, .026, .03), vec3(.1, .078, .055), grano(p3 * .13 + id * .37).r); cuarto += bombillo * prende * (.55 + .5 * smoothstep(1.7, .2, length(p3 - vec2((o.x + o.z) * .5, o.w - .2))));
          float tela = kind < 3. || kind > 4.5 ? (pick < .3 ? 1. : pick < .72 ? step(.26, abs(g.x - .5)) : 0.) : step(g.y, 0.) + step(.62, pick) * step(1. - pick2 * .6, g.y); if (abajo && kind == 5.) tela = step(.8, pick); if (claro) tela = 0.;
          vec3 trapo = mix(mix(vec3(.56, .5, .4), vec3(.5, .3, .25), step(.55, pick2)), vec3(.32, .4, .42), step(.82, pick2)) * (.72 + .28 * sin(p.x * 34. + pick * 9.)); cuarto = mix(cuarto, trapo * (.42 + 1.5 * prende * bombillo), tela * .92);
          float t = .045; float perfil = 1. - smoothstep(t - w.x, t + w.x, min(min(p.x - o.x, o.z - p.x), min(p.y - o.y, o.w - p.y))); float medio = kind < 3.5 ? (o.x + o.z) * .5 : -9.; perfil = max(perfil, 1. - smoothstep(.02, .035 + w.x, abs(p.x - medio))); if (kind > 1.5 && kind < 2.5) perfil = max(perfil, 1. - smoothstep(.02, .04 + w.x, abs(fract(p.x / 1.35) - .5) * 1.35)); perfil *= cerca;
          vec3 metal = mix(vec3(.62, .6, .55), vec3(.16, .15, .15), step(.45, seed));
          luz = mix(cuarto, espejo, roce); vidrio = metal * perfil * .9; luz *= 1. - perfil;
        } else { float techo = step(o.w, p.y); vidrio = base * (techo > .5 ? .34 : p.y < o.y ? .95 : .62); }
        if (cerca < 1.) { vec3 lejos = mix(mix(vec3(.05, .06, .075), espejo, .26 + roce * .4), bombillo * .9, prende * .8); luz = mix(lejos, luz, cerca); vidrio *= cerca; float area = (o.z - o.x) * (o.w - o.y) / (cell.x * cell.y); hueco = mix(area, hueco, smoothstep(0., .22, cerca)); }
        c = mix(c, vidrio, hueco); brillo += luz * hueco;
      }
      diffuseColor.rgb = c;
    } else if (rojo && N.y < .985) {
      // Teja de barro: canales que bajan por la pendiente e hiladas montadas.
      vec2 D = normalize(N.xz + 1e-5); float x = dot(vWorld.xz, vec2(-D.y, D.x)) / .27, s = vWorld.y / max(.2, sqrt(1. - N.y * N.y)) / .44; float lod = smoothstep(.14, .6, fwidth(x)); float ola = fract(x) - .5; float h = azar(floor(vec2(x, s)));
      vec3 c = base * (.74 + .5 * h) * mix(1., .55 + .75 * smoothstep(.5, .05, abs(ola)), 1. - lod); c *= 1. - .32 * step(fract(s), .13) * (1. - lod); float musgo = smoothstep(.5, .74, grano(vWorld.xz * .045).r); c = mix(c, vec3(.13, .13, .085), musgo * .5); diffuseColor.rgb = c * (.86 + .28 * grano(vWorld.xz * .17).g);
      relieve = vec3(-D.y, 0., D.x) * ola * 1.5 * (1. - lod);
    } else { float a = grano(vWorld.xz * .031).r, b = grano(vWorld.xz * .21).g; diffuseColor.rgb = base * (.68 + .5 * a) * (.86 + .26 * b); float charco = smoothstep(.6, .66, a) * uWet * smoothstep(.985, .997, N.y); if (kind < .5 && charco > 0.) { diffuseColor.rgb *= 1. - .5 * charco; brillo += cielo(reflect(-V, vec3(0., 1., 0.))) * charco * .22; } }
  }`);

/**
 * Las capas del suelo se separan empujándolas hacia la cámara. Vistas de canto ese empuje crecía metros y la calle de atrás se colaba por los muros:
 * aquí se le pone tope, proporcional a cada capa para que conserven su orden.
 */
export function topeDelSuelo(renderer: THREE.WebGLRenderer, tope = 1.2e-5) {
  const gl = renderer.getContext() as WebGL2RenderingContext, ext = gl.getExtension('EXT_polygon_offset_clamp') as { polygonOffsetClampEXT(f: number, u: number, c: number): void } | null;
  if (ext) gl.polygonOffset = (f, u) => ext.polygonOffsetClampEXT(f, u, f * tope);
}
export const groundMaterial = (layer: number) => paint(new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: layer > 0, polygonOffsetFactor: -layer, polygonOffsetUnits: -layer * 6 }), ['', ''], '', `
  { vec3 base = diffuseColor.rgb, V = normalize(cameraPosition - vWorld); vec2 g = vWorld.xz; vec3 suelo = frente(); suelo *= sign(suelo.y); float llano = smoothstep(.985, .997, suelo.y), lum = dot(base, vec3(.33)); bool pasto = base.g > base.r * 1.04 && base.g > base.b * 1.3; bool gris = !pasto && base.r < base.b * 1.25 && lum < .24, tierra = !pasto && base.r > base.b * 2.7 && base.r < base.g * 1.9;
    float A = grano(g * .011).r, B = grano(g * .083).g, C = grano(g * .61).b; vec3 c = base;
    if (gris) {
      // Asfalto: remiendos, grietas, grano y espejos de agua, que solo se quedan en lo llano: en la loma el agua corre.
      c *= .74 + .5 * A; vec2 r = vec2(g.x * .96 + g.y * .28, g.y * .96 - g.x * .28); float parche = step(.8, azar(floor(r / vec2(5.3, 3.4)))) * step(.5, grano(floor(r / vec2(5.3, 3.4)) * .37).g); c = mix(c, c * .66, parche * .75);
      float grieta = smoothstep(.13, .02, grano(g * .017).a) * smoothstep(.42, .6, B); c *= 1. - .48 * grieta; c *= .86 + .28 * C; float agua = smoothstep(.7 - uWet * .26, .76 - uWet * .26, grano(g * .0135 + .31).g * .6 + A * .4) * smoothstep(0., .1, uWet) * llano;
      vec3 n = normalize(suelo + vec3((grano(g * .4 + uTime * .02).g - .5) * .05, 0., (grano(g * .37 - uTime * .017).g - .5) * .05)); float f = .05 + .8 * pow(1. - max(dot(V, n), 0.), 4.); vec3 espejo = cielo(reflect(-V, n)); espejo = mix(vec3(dot(espejo, vec3(.3, .55, .15))), espejo, .45); brillo += espejo * f * (agua * .7 + uWet * .1); c *= 1. - agua * .55 - uWet * .16;
    } else if (pasto) {
      float a = grano(g * .19).g, b = grano(g * 1.3).b; c = mix(c * vec3(.62, .74, .5), c * vec3(1.22, 1.12, .82), smoothstep(.25, .75, A * .5 + a * .5)); c *= .74 + .5 * b; c = mix(vec3(dot(c, vec3(.3, .59, .11))), c, .84) * mix(vec3(.78, .86, .9), vec3(1.1, 1., .86), smoothstep(.35, .65, grano(g * .017 + .3).g)); c = mix(c, vec3(.3, .22, .13), smoothstep(.66, .8, B) * .42); relieve = vec3(a - .5, 0., B - .5) * .7;
    } else if (tierra) {
      // Tierra suelta: terrones, piedra menuda y matas que vuelven.
      float D = grano(g * 2.3).b, seca = grano(g * .045 + .4).g; c *= mix(.62, 1.24, A * .5 + seca * .5) * (.74 + .5 * C); c = mix(c, vec3(.34, .31, .26) * (.6 + .7 * D), smoothstep(.74, .84, grano(g * 1.4).b) * .5); c = mix(c, vec3(.17, .21, .06) * (.6 + .8 * C), smoothstep(.58, .74, B * .6 + seca * .45) * .75); relieve = vec3(C - .5, 0., B - .5) * .8;
    } else {
      // Loseta de andén, girada con la trama de la ciudad.
      vec2 r = vec2(g.x * .955 + g.y * .296, g.y * .955 - g.x * .296) / .4, q = fract(r); float lod = smoothstep(.1, .55, max(fwidth(r.x), fwidth(r.y))); float j = (1. - step(.035, q.x) * step(.035, q.y)) * (1. - lod); c *= mix(.86 + .24 * azar(floor(r)), .97, lod) * (1. - .42 * j); c *= .74 + .46 * A; c *= .88 + .24 * B; c = mix(c, c * .55, smoothstep(.72, .9, grano(g * .047).b * .4 + B * .6) * .6);
      float moja = smoothstep(.62, .7, A) * uWet * (.35 + .65 * llano); brillo += cielo(reflect(-V, suelo)) * moja * (.03 + .5 * pow(1. - max(dot(V, suelo), 0.), 5.)); c *= 1. - moja * .35;
    }
    diffuseColor.rgb = c; }`);

/** Tierra pisada: huellas de llanta, lomo de pasto, piedra suelta y charcos. En el color vienen los metros al eje y el medio ancho. */
export const dirtMaterial = () => paint(new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -26 }), ['', ''], '', `
  { float l = abs(diffuseColor.r), w = diffuseColor.g; vec2 g = vWorld.xz; vec3 V = normalize(cameraPosition - vWorld); float A = grano(g * .023).r, B = grano(g * .17).g, C = grano(g * .9).b, D = grano(g * 2.7).b;
    float orilla = l + (B - .5) * 1.5 + (C - .5) * .5; if (orilla > w + .3) discard;
    vec3 c = mix(vec3(.17, .108, .058), vec3(.4, .285, .165), clamp(A * .75 + B * .55 - .12, 0., 1.)); c *= .8 + .34 * C;
    float carro = step(1.55, w), surco = abs(l - .78 - (B - .5) * .16), huella = smoothstep(.34, .08, surco) * carro; c *= 1. - .34 * huella; c *= 1. + .16 * smoothstep(.16, .02, abs(surco - .36)) * carro;
    float piedra = smoothstep(.72, .82, grano(g * 1.63).b) * (1. - huella); c = mix(c, vec3(.36, .33, .28) * (.55 + .8 * D), piedra * .6);
    float lomo = smoothstep(.36, .1, l + (B - .5) * .6) * smoothstep(.4, .54, grano(g * .071).r) * carro, borde = smoothstep(w - .75, w + .1, orilla), verde = max(lomo * .8, borde) * smoothstep(.2, .55, C * .6 + D * .5); c = mix(c, mix(vec3(.12, .17, .045), vec3(.27, .31, .09), C), verde * .9);
    float agua = smoothstep(.6, .66, grano(g * .041 + .27).r * .75 + uWet * .1) * smoothstep(.42, .12, surco) * carro; c = mix(c, vec3(.085, .062, .042), agua * .75); vec3 n = normalize(vec3((grano(g * .4 + uTime * .02).g - .5) * .04, 1., 0.)); brillo += cielo(reflect(-V, n)) * agua * (.07 + .7 * pow(1. - max(dot(V, n), 0.), 4.));
    relieve = vec3(C - .5 + (l - .78) * huella * 1.4, 0., B - .5) * .8 * (1. - agua); diffuseColor.rgb = c; }`);

export const landMaterial = () => paint(new THREE.MeshLambertMaterial({ vertexColors: true }), ['', ''], '', `
  { vec3 base = diffuseColor.rgb; vec2 g = vWorld.xz; vec3 N = frente(); float steep = 1. - N.y, A = grano(g * .0041).r, B = grano(g * .031).g, C = grano(g * .24).g, D = grano(g * 1.1).b;
    vec3 c = base * mix(vec3(.66, .76, .6), vec3(1.14, 1.08, .88), smoothstep(.28, .72, A * .6 + B * .4)); c *= .72 + .34 * C + .24 * D;
    // Monte visto de lejos: copas de seis metros, cada una con su lado al sol, su sombra al pie y su propio verde.
    float monte = smoothstep(.0, .11, .235 - base.r + (A - .5) * .16 + (B - .5) * .1) * step(base.r, base.g * 1.02) * smoothstep(260., 640., distance(vWorld, cameraPosition));
    vec2 k = g * .0118, haciaSol = normalize(uSun.xz + 1e-4) * .017; float copa = grano(k).a, otra = grano(k * 2.3 + .37).a, talla = max(copa, otra * .72), luz = clamp(.42 + (talla - max(grano(k + haciaSol).a, grano((k + haciaSol) * 2.3 + .37).a * .72)) * .85, 0., 1.);
    vec3 hoja = mix(vec3(.038, .068, .026), vec3(.135, .175, .06), luz) * mix(.35, 1.15, smoothstep(.02, .5, talla)); hoja *= mix(vec3(.72, .92, .95), vec3(1.25, 1.06, .72), grano(k * .43).g); hoja = mix(hoja, hoja.ggr * vec3(.9, .82, 1.), smoothstep(.62, .7, grano(k * .8 + .6).g) * .3); c = mix(c, hoja, monte * .94);
    float roca = smoothstep(.5, .72, steep + (B - .5) * .34) * .75 * (1. - monte * .55); float veta = grano(vec2(g.x * .02 + g.y * .02, vWorld.y * .06)).g; c = mix(c, vec3(.2, .18, .145) * (.6 + .9 * veta), roca * .8);
    relieve = vec3(C - .5, 0., B - .5) * .9 * (1. - monte * .7); diffuseColor.rgb = c; }`);

/** Agua quieta o de río: fondo oscuro, ondas menudas y el cielo con sus nubes reflejado según el ángulo. `empuje` la saca del suelo. */
export const waterMaterial = (empuje: number) => paint(new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -empuje, polygonOffsetUnits: -empuje * 6 }), ['', ''], '', `
  { vec3 base = diffuseColor.rgb, V = normalize(cameraPosition - vWorld); vec2 g = vWorld.xz; float lejos = length(cameraPosition - vWorld), t = uTime * .02;
    vec2 onda = vec2(grano(g * .021 + vec2(t, t * .6)).g + grano(g * .083 - vec2(t * 1.7, t)).g * .5, grano(g * .021 + vec2(-t, t * .8) + .4).g + grano(g * .083 + vec2(t, -t * 1.9) + .7).g * .5) - .75;
    vec3 n = normalize(vec3(onda.x, 1. / mix(.34, .05, smoothstep(10., 260., lejos)), onda.y)), R = reflect(-V, n); R.y = max(R.y, .015); float espejo = .035 + .965 * pow(1. - max(dot(V, n), 0.), 5.);
    vec3 techo = cielo(R); float nube = smoothstep(.47, .6, nubes(R.xz / (R.y + .13) * 1.25)) * smoothstep(.015, .16, R.y); techo = mix(techo, mix(uHaze, vec3(1.), .25) * (1. - uNight * .8), nube * .6);
    // El fondo se adivina a ratos: lama verdosa y manchas de lenteja de agua en lo quieto.
    float lama = grano(g * .009).r; vec3 fondo = base * mix(vec3(.2, .26, .2), vec3(.38, .42, .3), lama); diffuseColor.rgb = fondo * (1. - espejo); brillo += techo * min(espejo * 1.15, .92); }`);

/** Vidrio de verdad para lo que se mira de lado a lado: estaciones, barandas, ventanales. De frente deja ver, de canto refleja el cielo y siempre tiene algo de mugre. */
export const cristal = () => paint(new THREE.MeshLambertMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, color: '#8fb0b4' }), ['varying vec2 vPano;', 'vPano = uv;'], 'varying vec2 vPano;', `
  { vec3 N = frente(), V = normalize(cameraPosition - vWorld), R = reflect(-V, N); float canto = pow(1. - max(dot(N, V), 0.), 3.); vec3 espejo = cielo(vec3(R.x, max(R.y, .03), R.z)) * (1. - uNight * .45);
    float mugre = grano(vPano * vec2(.23, .05)).g * .6 + grano(vPano * .9).r * .4, raya = smoothstep(.05, .0, abs(fract((vPano.x + vPano.y * .55) * .21) - .5)) * .5, pie = smoothstep(.5, 0., vPano.y);
    diffuseColor.rgb = mix(vec3(.2, .27, .27), vec3(.55, .52, .46), smoothstep(.55, .85, mugre) * .5 + pie * .3); diffuseColor.a = clamp(.1 + .62 * canto + .1 * smoothstep(.5, .9, mugre) + .1 * pie + .05 * raya, 0., .9);
    brillo += espejo * (.05 + .8 * canto + .05 * raya) * .9; }`);
