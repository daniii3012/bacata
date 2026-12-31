// Materia de los vehículos: latón pintado a mano, vidrio con salón detrás, polvo de la calle y luces. La luz es la misma de las casas.
import * as THREE from 'three';
import { air, dress } from '../arte/aire.ts';
import { HEAD } from '../arte/materia.ts';
import { LUZ, type Pintura } from '../piezas/pintura.ts';

const VERTICE: [string, string] = [`
  attribute vec4 dato; varying vec4 vToque, vTinte, vEstado; varying vec3 vTono, vCara, vSitio;
  #ifdef USE_INSTANCING
    attribute vec4 tinte, estado;
  #endif`, `
  if (int(dato.r * 255. + .5) == 12) {
    // El fuelle dobla: adelante sigue al tramo que jala y atrás al jalado.
    float dobla = 0., cabecea = 0.;
    #ifdef USE_INSTANCING
      dobla = estado.r; cabecea = estado.g;
    #endif
    float u = 1. - smoothstep(0., 1., dato.b), a = dobla * u, b = cabecea * u; transformed.yz = mat2(cos(b), sin(b), -sin(b), cos(b)) * transformed.yz; transformed.xz = mat2(cos(a), -sin(a), sin(a), cos(a)) * transformed.xz; }
  vToque = dato; vTono = pow(color.rgb, vec3(2.2)); vSitio = position; vCara = mat3(modelMatrix) * objectNormal; vTinte = vec4(.6, .6, .6, .4); vEstado = vec4(0., 0., 0., .5);
  #ifdef USE_INSTANCING
    vTinte = tinte; vEstado = estado; vCara = mat3(modelMatrix) * mat3(instanceMatrix) * objectNormal;
  #endif`];
const CABEZA = `
  varying vec4 vToque, vTinte, vEstado; varying vec3 vTono, vCara, vSitio;
  vec4 vDato = vec4(1.), vA = vec4(0.), vPropio = vec4(1.); float pHoja = 0., pAspero = .5, pMetal = 0., pGota = 0.; vec3 pLuz = vec3(0.);
  vec4 suertes(vec2 p) { return fract(sin(vec4(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)), dot(p, vec2(419.2, 371.9)), dot(p, vec2(71.7, 97.3)))) * 43758.5453); }
  /** Altura del agua en cada punto: gotas redondas de dos tamaños, sueltas y cada una en su celda. */
  float gotas(vec2 p, float celda, float cuantas) {
    vec2 q = p / celda, w = fract(q) - .5; float cerca = 1. - smoothstep(.16, .42, max(fwidth(q.x), fwidth(q.y))); if (cerca <= 0.) return 0.;
    vec4 r = suertes(floor(q)); float radio = mix(.16, .40, r.z * r.z) * step(r.w, cuantas); if (radio <= 0.) return 0.;
    float e = length(w - (r.xy - .5) * (1. - 2.2 * radio)) / radio; return e < 1. ? sqrt(1. - e * e) * radio * celda * .5 * cerca : 0.; }`;
/** `vTinte`: color de la pintura y mugre. `vEstado`: freno, direccional (−1, 0, 1), luces y suerte. */
const CUERPO = `
  { int f = int(vToque.r * 255. + .5); float ao = vToque.g, suerte = vEstado.a; vDato = vec4(ao, 0., 0., 0.); vec3 V = normalize(cameraPosition - vWorld), N = normalize(vCara + V * 1e-4); if (!gl_FrontFacing) N = -N;
    vec3 s = vSitio, c = f == 10 ? vTinte.rgb * vTono : vTono; vec2 lado = abs(N.y) > .7 ? s.xz : vec2(s.z + s.x * .6, s.y); vec4 G = grano(lado * .11 + suerte * 3.1), F = grano(lado * .83 + suerte); float brocha = grano(vec2(lado.x * .55 + lado.y * .1, lado.y * 1.9 - lado.x * .06) + suerte).g;
    if (f == 10 && !gl_FrontFacing) { f = 7; c = vec3(.035, .035, .038); } bool lata = f == 1 || f == 10; float mugre = clamp(vTinte.a, 0., 1.) * (vToque.b > .5 && f != 12 ? .22 : 1.);
    if (lata) { pAspero = f == 10 ? .17 : .3; pMetal = f == 10 ? .18 : 0.; float fuerza = f == 10 ? .35 : 1.; c *= 1. + (.2 * smoothstep(.28, .72, brocha) - .1) * fuerza; c = mix(c, c * vec3(.86, .84, .98), smoothstep(.45, .8, G.r) * .5 * fuerza); }
    else if (f == 5) { float cromo = smoothstep(.55, .82, c.r); pMetal = mix(.72, .92, cromo); pAspero = mix(.34 + .2 * F.g, .09 + .05 * F.g, cromo); c *= mix(.86 + .25 * brocha, .94 + .08 * brocha, cromo); }
    else if (f == 6) { pAspero = .18; pLuz += c * mix(.85, 2.2, uNight); }
    else if (f == 7) { pAspero = .58; c *= .88 + .24 * brocha; }
    else if (f == 11 || f == 12) { pAspero = .92; c = c * (.8 + .35 * F.g) + .006; }
    else if (f == 9) { pAspero = .6; float salon = uNight * (.25 + .75 * vEstado.b); pLuz += c * vec3(1., .93, .78) * salon * 1.5; }
    else if (f == 3) { pAspero = .14; pMetal = .85 * (1. - uNight * vEstado.b); pLuz += vec3(1., .9, .7) * c * (.03 + vEstado.b * mix(.3, 5., uNight)) * mix(.22, 1., smoothstep(.42, .8, vTono.r)); }
    if (f == 3) {
      // El reflector de la farola va acanalado: listones verticales que devuelven cielo, calle y sombra por turnos.
      vec2 q = vec2((s.x - s.z * sign(s.x)) / .013, s.y / .034); q.y += .5 * step(.5, fract(q.x * .5)); float u = fract(q.x), cerca = 1. - smoothstep(.25, .8, fwidth(q.x));
      float liston = mix(.34, 1.3, smoothstep(.05, .55, u)) * mix(1., .55, smoothstep(.7, .98, u)) * mix(1.12, .8, step(.5, fract(q.y))); c *= mix(.86, liston, cerca * .9); }
    if (f == 4 || f == 8) {
      // El plástico de los stops viene en pirámides de un centímetro: cada cara devuelve la luz distinto.
      vec2 q = vec2(s.x - s.z * sign(s.x), s.y) / .0095, w = fract(q) - .5; float cerca = 1. - smoothstep(.2, .7, max(fwidth(q.x), fwidth(q.y)));
      float cara = abs(w.x) > abs(w.y) ? (w.x > 0. ? .62 : 1.12) : (w.y > 0. ? 1.38 : .5); c *= mix(.86, cara, cerca * .8); }
    if (f == 4) { pAspero = .2; pLuz += c * vec3(1., .16, .1) * (.05 + vEstado.b * uNight * .9 + vEstado.r * 2.6); }
    else if (f == 8) { pAspero = .2; float pega = step(.05, vEstado.g * sign(s.x)) * step(.5, fract(uTime * 1.45 + suerte)); pLuz += c * vec3(1., .55, .08) * (.04 + pega * 3.2); }
    else if (f == 13) { pAspero = .05; mugre *= .35; }
    else if (f == 2) {
      // Vidrio: el cielo encima, el salón oscuro detrás, película sombreada arriba si viene teñida en verde y mugre en las esquinas.
      float banda = smoothstep(.015, .05, vTono.g - vTono.r);
      c = mix(mix(vec3(.018, .024, .027), vec3(.05, .046, .04), G.r), vec3(.006, .024, .016), banda); pAspero = .06 + .12 * smoothstep(.55, .8, F.r); pLuz += vec3(1., .82, .55) * uNight * vEstado.b * .1 * step(.3, vToque.b); }
    else pAspero = .85;
    // De noche el salón va prendido.
    if (vToque.b > .5 && f != 12) pLuz += c * vec3(1., .9, .72) * uNight * vEstado.b * (.2 + .9 * ao);
    if (f != 3 && f != 4 && f != 6 && f != 8 && f != 9) {
      // El barro sube desde las llantas; el polvo se queda en lo que mira al cielo; el agua escurre por debajo de las ventanas.
      float alto = s.y + (G.g - .5) * .55, barro = smoothstep(.95, .12, alto) * (.35 + .65 * F.r), polvo = smoothstep(.55, 1., N.y) * smoothstep(.35, .75, G.r), chorro = smoothstep(.56, .8, grano(vec2(lado.x * .9 + suerte, lado.y * .05)).g) * smoothstep(.2, 0., abs(N.y));
      float k = mugre * (barro * .85 + polvo * .3 + chorro * .28) * (f == 2 ? .5 : 1.); k = max(k, mugre * smoothstep(.55, .15, ao) * .35); c = mix(c, vec3(.17, .14, .11) * (.7 + .6 * F.g), clamp(k, 0., .82)); pAspero = mix(pAspero, .93, clamp(k * 1.25, 0., 1.)); pMetal *= 1. - k; }
    // Lluvia: gotas de relieve sobre la lata y el vidrio; de lejos solo queda la pintura más lustrosa.
    if (lata || f == 2 || f == 13) {
      float mira = smoothstep(-.35, .55, N.y), agua = uWet * mira; pAspero *= 1. - .25 * agua;
      pGota = max(gotas(lado, .013, agua * .62), gotas(lado + 3.7, .0062, agua * .5)); if (pGota > 0.) { pAspero = .24; c *= .93; } }
    diffuseColor.rgb = c * mix(vec3(.62, .55, .6), vec3(1.), smoothstep(.0, .7, ao)); }`;

export type Materia = { cuerpo: THREE.MeshStandardMaterial; vidrio: THREE.MeshStandardMaterial; letras: THREE.MeshStandardMaterial };
export function materia(pinta: Pintura, avisos: THREE.Texture): Materia {
  const hacer = (nombre: string, opciones: THREE.MeshStandardMaterialParameters, cola: string) => {
    const m = new THREE.MeshStandardMaterial({ vertexColors: true, envMapIntensity: 0.9, ...opciones });
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, air, { tAvisos: { value: avisos } });
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${VERTICE[0]}${nombre === 'letras' ? '\nattribute vec3 aviso; varying vec3 vAviso;' : ''}`).replace('#include <begin_vertex>', `#include <begin_vertex>\n${VERTICE[1]}${nombre === 'letras' ? '\nvAviso = aviso;' : ''}`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${HEAD}\n${CABEZA}${nombre === 'letras' ? '\nvarying vec3 vAviso; uniform sampler2D tAvisos;' : ''}`).replace('#include <color_fragment>', nombre === 'letras' ? cola : `${CUERPO}\n${cola}`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = pAspero;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = pMetal;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += pLuz;')
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
          { vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), r1 = cross(py, normal), r2 = cross(normal, px); float det = dot(px, r1), dx = dFdx(pGota), dy = dFdy(pGota);
            if (abs(dx) + abs(dy) > 0.) normal = normalize(abs(det) * normal - sign(det) * (dx * r1 + dy * r2)); }`)
        // La luz de los interiores no se toma del cielo: solo el reflejo.
        .replace('#include <lights_fragment_maps>', 'vec3 sinCielo = irradiance;\n#include <lights_fragment_maps>\n irradiance = sinCielo;').replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n${LUZ}`);
    };
    m.customProgramCacheKey = () => `vehiculo-${nombre}`; dress(m); pinta.reflejar(m); return m;
  };
  return {
    cuerpo: hacer('cuerpo', { side: THREE.DoubleSide }, ''),
    vidrio: hacer('vidrio', { transparent: true, depthWrite: false }, '{ float roce = pow(1. - abs(dot(normalize(cameraPosition - vWorld), normalize(vCara))), 2.2); float banda = smoothstep(.015, .05, vTono.g - vTono.r); diffuseColor.a = int(vToque.r * 255. + .5) == 13 ? mix(.1, .7, roce) : clamp(mix(.42, .96, roce) + banda * .34, 0., .97); }'),
    // Letreros: 32 casillas; los tableros de ruta prenden, lo impreso se recorta sobre la pintura.
    letras: hacer('letras', { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }, `
      { float k = floor(vAviso.z + .5), n = k < .5 ? floor(vEstado.a * 15.99) : k < 1.5 ? 16. : k < 2.5 ? 20. + floor(fract(vEstado.a * 5.7) * 5.99) : k < 3.5 ? 26. + floor(fract(vEstado.a * 9.1) * 4.99) : k < 4.5 ? 31. : k < 5.5 ? 32. + floor(fract(vEstado.a * 11.3) * 11.99) : k < 6.5 ? 44. + floor(fract(vEstado.a * 3.9) * 3.99) : k < 7.5 ? 48. + floor(fract(vEstado.a * 6.3) * 3.99) : k < 8.5 ? 52. + floor(fract(vEstado.a * 4.7) * 7.99) : k < 9.5 ? 60. + floor(fract(vEstado.a * 8.3) * 3.99) : k < 10.5 ? 17. : 18. + floor(fract(vEstado.a * 7.9) * 1.99); vec2 uv = clamp(vAviso.xy, .004, .996); vec4 t = texture2D(tAvisos, vec2((uv.x + mod(n, 2.)) * .5, 1. - (floor(n * .5) + 1. - uv.y) / 32.));
        vDato = vec4(1.); if (k > .5 && t.a < .45) discard; diffuseColor.rgb = t.rgb; pAspero = .5; if (k < .5 || abs(k - 8.) < .5) { pLuz += t.rgb * mix(.85, 2.1, uNight); diffuseColor.rgb = vec3(.01); pAspero = .25; } }`),
  };
}

/** Ancho sobre alto de cada letrero; el horno acomoda los cuadros con estas mismas cuentas. */
const FORMA = { ruta: 8, nombre: 6.4, numero: 2.8, placa: 2.3, metro: 3.6, particular: 2.13, taxi: 3.4, tabla: 2.2, visera: 8, urbano: 6.4, movil: 4 };
/** Casillas de 1024×128: 0–15 rutas, 16 nombre del sistema, 17 letras del zonal, 18–19 su número, 20–25 números de bus, 26–30 placas de servicio público, 31 metro, 32–43 placas particulares, 44–47 avisos de taxi, 48–51 tablas de buseta, 52–59 rutas de barrio, 60–63 letreros de visera. */
export function avisos(rutas: string[], barrio: string[]) {
  const c = document.createElement('canvas'); c.width = 2048; c.height = 4096; const g = c.getContext('2d')!; g.textBaseline = 'middle'; g.textAlign = 'center';
  // Cada casilla se dibuja a su forma y se estira al guardarla; el cuadro del vehículo la devuelve a su sitio.
  const casilla = (n: number, forma: number, dibujo: (ancho: number) => void) => { g.save(); g.translate((n % 2) * 1024, Math.floor(n / 2) * 128); g.beginPath(); g.rect(0, 0, 1024, 128); g.clip(); g.scale(8 / forma, 1); dibujo(128 * forma); g.restore(); };
  const texto = (s: string, tono: string, cuerpo: number, peso: number, ancho: number) => { g.fillStyle = tono; g.font = `${peso} ${cuerpo}px "Archivo Variable", "Archivo", sans-serif`; g.fillText(s, ancho / 2, 68, ancho * 0.95); };
  [...rutas.slice(0, 16), ...barrio.slice(0, 8)].forEach((r, i) => casilla(i < 16 ? i : 36 + i, FORMA.ruta, (w) => { g.fillStyle = '#060504'; g.fillRect(0, 0, w, 128); texto(r, '#ff9d1e', 100, 700, w); g.fillStyle = 'rgba(0,0,0,.5)'; for (let y = 0; y < 128; y += 8) g.fillRect(0, y, w, 2.6); for (let x = 0; x < w; x += 8) g.fillRect(x, 0, 2.6, 128); }));
  casilla(16, FORMA.nombre, (w) => texto('TransMilenio', '#fffaf0', 118, 640, w));
  casilla(17, FORMA.urbano, (w) => texto('U r b a n o', '#f4f6f7', 112, 760, w));
  for (let i = 0; i < 2; i++) casilla(18 + i, FORMA.movil, (w) => { texto(['Z30-4127', 'Z61-7058'][i], '#f4f6f7', 100, 800, w); g.fillRect(w * 0.05, 114, w * 0.9, 9); });
  for (let i = 0; i < 6; i++) casilla(20 + i, FORMA.numero, (w) => texto(`${'TMSAEK'[i]}${1018 + i * 137}`, '#fffaf0', 112, 700, w));
  for (let i = 0; i < 5; i++) casilla(26 + i, FORMA.placa, (w) => { g.fillStyle = '#efeee8'; g.fillRect(0, 0, w, 128); g.strokeStyle = '#26272b'; g.lineWidth = 5; g.strokeRect(5, 5, w - 10, 118); g.fillStyle = '#1d1e22'; g.font = '760 72px "Archivo Variable", "Archivo", sans-serif'; g.fillText(`${['FVK', 'GUW', 'WEX', 'JTP', 'QWX'][i]} ${204 + i * 131}`, w / 2, 56, w * 0.92); g.font = '600 18px "Archivo Variable", "Archivo", sans-serif'; g.fillText('BOGOTÁ D.C.', w / 2, 108); });
  casilla(31, FORMA.metro, (w) => texto('Línea 1', '#fffaf0', 108, 660, w));
  const letras = 'BCDFGHJKLMNRSTVWXZ'; for (let i = 0; i < 12; i++) casilla(32 + i, FORMA.particular, (w) => { g.fillStyle = '#f0bf27'; g.fillRect(0, 0, w, 128); g.strokeStyle = '#1b1b1d'; g.lineWidth = 4; g.strokeRect(5, 5, w - 10, 118); texto([0, 5, 11].map((k) => letras[(i * 7 + k * 3) % letras.length]).join('') + '·' + (137 + ((i * 271) % 860)), '#17171a', 78, 720, w); g.font = '600 17px "Archivo Variable", sans-serif'; g.fillText('BOGOTÁ D.C.', w / 2, 111); });
  for (let i = 0; i < 4; i++) casilla(44 + i, FORMA.taxi, (w) => { g.fillStyle = '#f7f3e6'; g.fillRect(0, 0, w, 128); texto('TAXI', '#1a1a1c', 108, 820, w); });
  // Tablas de buseta: tres renglones a pincel, cada uno con su color.
  [['GERMANIA', 'CRA 10 · LAS CRUCES', '20 DE JULIO'], ['UNICENTRO', 'CRA 7 · CHAPINERO', 'CENTRO'], ['BOSA', 'AV. SUR · BANDERAS', 'KENNEDY'], ['SUBA', 'CLL 80 · 7 DE AGOSTO', 'EGIPTO']].forEach((r, i) => casilla(48 + i, FORMA.tabla, (w) => { g.fillStyle = '#f6f1e0'; g.fillRect(0, 0, w, 128); r.forEach((x, k) => { g.fillStyle = ['#b3261c', '#1c1c1f', '#1d4f8f'][k]; g.font = `800 ${[42, 25, 40][k]}px "Archivo Variable", sans-serif`; g.fillText(x, w / 2, [27, 65, 101][k], w * 0.92); }); }));
  ['La Consentida', 'Mi Viejo', 'El Rey del Volante', 'Dios proveerá'].forEach((s, i) => casilla(60 + i, FORMA.visera, (w) => { g.font = 'italic 860 96px "Archivo Variable", "Archivo", sans-serif'; g.lineJoin = 'round'; g.lineWidth = 12; g.strokeStyle = '#2a0d0b'; g.strokeText(s, w / 2, 68, w * 0.9); g.fillStyle = ['#ffd84a', '#ffffff', '#ffd84a', '#ffffff'][i]; g.fillText(s, w / 2, 68, w * 0.9); }));
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
