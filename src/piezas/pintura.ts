// Pintura: el material único de las cuadras de autor. Luz física con acabado de pincel: borde de sombra
// saturado, sombra de color, cantos encendidos, humedad y vidrio con cuarto detrás.
import * as THREE from 'three';
import { air, dress, skyDome } from '../arte/aire.ts';
import { HEAD } from '../arte/materia.ts';

export const CAPAS = ['panete', 'pintada', 'madera', 'teja', 'piedra', 'empedrado', 'laja', 'tablon', 'adobe', 'hierro', 'tela', 'tierra', 'ladrillo', 'bloque', 'concreto', 'enchape', 'lamina'] as const;
export const MATERIAL = { panete: 0, pintada: 1, madera: 2, teja: 3, piedra: 4, empedrado: 5, laja: 6, tablon: 7, adobe: 8, hierro: 9, tela: 10, tierra: 11, vidrio: 12, hoja: 13, luz: 14, liso: 15, agua: 16, impreso: 17, ladrillo: 18, bloque: 19, concreto: 20, enchape: 21, lamina: 22, /* Lámina pintada: usa la textura de la pintura y al gastarse deja ver óxido, no madera. */ esmalte: 23, /* Piedra labrada clara: molduras de una sola tinta, con la veta apenas insinuada. */ canteria: 24, /* Pañete liso y encalado de la ciudad moderna: parejo, con apenas lluvia bajo las cornisas. */ estuco: 25, /* Ladrillo que toma el tono del edificio, en muros y en piezas. */ cocido: 26, /* Lona de toldo: la franja de color sale del tinte de la copia. */ lona: 27, /* Arena apisonada: pareja y seca, sin charcos. */ arena: 28, /* Vidrio de oficina o de vitrina grande: sin cortinas, con pisos y lámparas al fondo y cada hoja un poco torcida. */ ventanal: 29, /* Lámina pintada que se mantiene: toma el tinte A y apenas se ensucia. */ metal: 30, /* Perfiles de aluminio y acero al natural. */ aluminio: 31, /* Vidrio de color visto desde adentro: de día lo prende el cielo, de noche apenas se adivina. */ vitral: 32, /* Oro repujado bajo la luz de una vitrina. */ oro: 33, /* El mismo oro en la sala que se enciende: cada pieza espera su turno. */ ofrenda: 34, /* Luz de sala: igual de día que de noche. */ lumbre: 35 } as const;
export type Material = keyof typeof MATERIAL;
/** Lado de la baldosa en metros, brillo base y cuánto se marca el relieve. */
const LADO = [3, 1.6, 1.6, 1.2, 2, 2.2, 2.9, 2, 2.4, 0.8, 1, 2, 2.04, 2.04, 3, 1.6, 1.52], ASPERO = [0.93, 0.5, 0.68, 0.8, 0.84, 0.74, 0.7, 0.5, 0.96, 0.44, 0.96, 1, 0.9, 0.94, 0.88, 0.24, 0.46], HONDO = [0.7, 0.9, 1, 0.9, 1.15, 1.35, 1.1, 0.9, 1, 0.5, 0.8, 1.1, 1, 1, 0.9, 0.8, 1];

async function arreglo(clase: 'color' | 'relieve', lado: number) {
  const datos = new Uint8Array(lado * lado * 4 * CAPAS.length), lienzo = new OffscreenCanvas(lado, lado), g = lienzo.getContext('2d', { willReadFrequently: true })!;
  const fotos = await Promise.all(CAPAS.map(async (n) => { const r = await fetch(`${import.meta.env.BASE_URL}arte/materiales/${n}_${clase}.webp`); if (!r.ok) throw new Error(`Falta el material ${n}`); return createImageBitmap(await r.blob(), { resizeWidth: lado, resizeHeight: lado, resizeQuality: 'high', colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); }));
  fotos.forEach((f, i) => { g.drawImage(f, 0, 0); datos.set(g.getImageData(0, 0, lado, lado).data, i * lado * lado * 4); f.close(); });
  const t = new THREE.DataArrayTexture(datos, lado, lado, CAPAS.length); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; if (clase === 'color') t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t;
}

const lista = (v: number[]) => `float[${CAPAS.length}](${v.map((x) => x.toFixed(3)).join(',')})`;
const CABEZA = `
  precision highp sampler2DArray;
  uniform float uOfrenda; uniform sampler2DArray tColor, tRelieve; uniform sampler2D tImpreso; varying vec4 vDato, vPropio, vA, vB; varying vec2 vMt; varying vec3 vCara;
  const float LADO[${CAPAS.length}] = ${lista(LADO)}; const float ASPERO[${CAPAS.length}] = ${lista(ASPERO)}; const float HONDO[${CAPAS.length}] = ${lista(HONDO)};
  vec3 pRelieve = vec3(0., 0., 1.), pLuz = vec3(0.); float pAspero = .9, pMetal = 0., pHoja = 0., pPlano = 0.; int pM = 0, pT = 0;
  vec3 encima(vec3 a, vec3 b, float k){ return mix(a, b, clamp(k, 0., 1.)); }`;
const CUERPO = `
  { pM = int(vDato.a * 255. + .5); vec3 V = normalize(cameraPosition - vWorld), N = normalize(vCara + V * 1e-4); if (!gl_FrontFacing) N = -N; vec4 D = clamp(vDato, 0., 1.); float canto = D.g, suerte = fract(D.b * 3.7 + vB.a); vec3 c = max(vPropio.rgb, 0.); /* Ladrillo cocido: el tono viene guardado a escala para poder aclarar la textura. */ if (pM == 26) { pM = 18; c *= vB.rgb * 2.6; } else if (pM == 27) { pM = 10; c *= vA.rgb; } bool seca = pM == 28; if (seca) pM = 25;
    vec3 T = normalize(cross(vec3(0., 1., 0.), N) + vec3(1e-4, 0., 0.)); vec2 pared = vMt; vec4 G = grano(pared * .037 + suerte * .3), F = grano(pared * .31); float brocha = grano(vec2(pared.x * .9 + pared.y * .25, pared.y * .16 - pared.x * .05)).g;
    // Los materiales con textura son los doce primeros y los que siguen al impreso.
    pT = pM < 12 ? pM : pM > 28 ? -1 : pM == 23 ? 1 : pM == 24 ? 4 : pM == 25 ? 0 : pM >= 18 ? pM - 6 : -1;
    if (pT >= 0) {
      vec2 q = vMt / LADO[pT], qx = dFdx(q), qy = dFdy(q);
      // Ladrillo, bloque y baldosa: cada hilada toma otra hilada de la textura, corrida piezas enteras, para que ninguna mancha se repita en columna.
      if (pM == 18 || pM == 19 || pM == 21) { vec2 n = pM == 18 ? vec2(8., 30.) : pM == 19 ? vec2(6., 8.) : vec2(8.); float fila = floor(q.y * n.y); q += floor(vec2(azar(vec2(fila, 7.)), azar(vec2(fila, 19.))) * n * vec2(1., .5)) * vec2(1., 2.) / n; }
      vec3 r = textureGrad(tRelieve, vec3(q, float(pT)), qx, qy).xyz; vec3 t = textureGrad(tColor, vec3(q, float(pT)), qx, qy).rgb; float alto = r.z; vec2 nm = r.xy * 2. - 1.;
      // Con suerte de 1 en adelante la pintada es madera barnizada de interior: veta pareja, sin desconchones.
      if (pM == 1 && vB.a >= 1.) { float media = max(dot(textureLod(tColor, vec3(.5, .5, 2.), 12.).rgb, vec3(.333)), .03); c *= vA.rgb * mix(1., dot(textureGrad(tColor, vec3(q, 2.), qx, qy).rgb, vec3(.333)) / media, .42); nm *= .15; }
      else if (pM == 0 || pM == 1 || pM == 10) { vec3 media = textureLod(tColor, vec3(.5, .5, float(pM)), 12.).rgb; t = t / max(dot(media, vec3(.333)), .05); c *= pM == 1 ? vA.rgb : pM == 0 ? vB.rgb : vec3(1.); c *= mix(vec3(1.), t, .9); }
      else if (pM == 23) { vec3 media = textureLod(tColor, vec3(.5, .5, 1.), 12.).rgb; c *= vA.rgb * mix(1., dot(t, vec3(.333)) / max(dot(media, vec3(.333)), .05), .3); nm *= .22; }
      else if (pM == 25) { vec3 media = textureLod(tColor, vec3(.5, .5, 0.), 12.).rgb; c *= mix(1., dot(t, vec3(.333)) / max(dot(media, vec3(.333)), .05), .1); nm *= .22; float lava = grano(vec2(pared.x * .31 + suerte, pared.y * .023)).g; c = mix(c, c * vec3(.8, .78, .76), smoothstep(.6, .88, lava) * .28); c *= 1.17 - .3 * G.r; }
      // Cantería de un emblema (suerte de 1 en adelante): manda el color del edificio y la veta queda apenas insinuada.
      else if (pM == 24 || (pM == 4 && vB.a >= 1.)) { float media = max(dot(textureLod(tColor, vec3(.5, .5, 4.), 12.).rgb, vec3(.333)), .05), veta = dot(t, vec3(.333)) / media; c *= (vB.a >= 1. ? mix(vB.rgb, vec3(dot(vB.rgb, vec3(.3, .5, .2))) * vec3(1.06, 1., .9), .5) : vec3(1.)) * (.74 + .26 * veta) * (.9 + .2 * fract(D.b * 5.3)); nm *= .32; }
      else c *= t;
      c *= .82 + .36 * G.r; pAspero = clamp(ASPERO[pT] + (.5 - alto) * .3 + (F.g - .5) * .2, .06, 1.);
      if (pM == 0) {
        // Pañete viejo: manchas de humedad, chorreones, y donde se cayó se ve el adobe.
        float chorro = grano(vec2(pared.x * .23 + suerte, pared.y * .017)).g; c = mix(c, c * vec3(.62, .6, .66), smoothstep(.54, .82, chorro) * .5); c = mix(c, c * vec3(1.1, 1.04, .9), smoothstep(.45, .75, G.g) * .5);
        float lejos = smoothstep(.012, .05, max(fwidth(pared.x), fwidth(pared.y))); float roto = G.r * .5 + mix(F.r, .47, lejos) * .28 + G.g * .22, corte = .735 - canto * .24, w = .006 + fwidth(roto) * .7; float cae = smoothstep(corte - w, corte + w, roto), filo = smoothstep(corte - .03, corte, roto) - cae;
        vec2 qa = vMt / LADO[8]; vec3 ra = texture(tRelieve, vec3(qa, 8.)).xyz; vec3 adobe = texture(tColor, vec3(qa, 8.)).rgb * (.8 + .3 * F.g); c = mix(c * (1. + filo * .5), adobe * mix(.62, 1., smoothstep(corte + .012, corte + .06, roto)), cae); nm = mix(nm, (ra.xy * 2. - 1.) * 1.3, cae); pAspero = mix(pAspero, .97, cae);
      } else if (pM == 1) { float gasta = smoothstep(.62, .5, F.g + (1. - canto) * .42) * (1. - step(1., vB.a)); vec3 madera = texture(tColor, vec3(vMt / LADO[2], 2.)).rgb; c = mix(c, madera * 1.15, gasta * .8); pAspero = mix(pAspero, .8, gasta); }
      else if (pM == 23) { float pica = F.r * .5 + G.g * .24 + canto * .3, salta = smoothstep(.62, .66, pica), aro = smoothstep(.56, .62, pica) - salta; c = mix(c, c * 1.35 + .02, aro * .5); c = mix(c, vec3(.15, .062, .03) * (.5 + F.g), salta * .92); pMetal = mix(.12, .3, salta); pAspero = mix(.34 + (F.g - .5) * .16, .88, salta); }
      else if (pM == 3) { c *= .66 + .62 * D.b; c *= vB.a > 0. ? .72 + .56 * fract(vB.a) : 1.; float musgo = smoothstep(.55, .75, grano(vWorld.xz * .06).r); c = mix(c, vec3(.11, .115, .05), musgo * .55 * (.4 + F.g)); }
      else if (pM == 2) c *= vec3(1.2, 1., .82) * (.84 + .3 * D.b);
      else if (pM == 9) { pMetal = .55; c = mix(c, vec3(.19, .075, .03), smoothstep(.58, .72, F.g) * .5); }
      else if (pM == 18 || pM == 19) {
        // Ladrillo y bloque: hollín que baja, humedad al pie de los chorreones y parches lavados.
        c *= .9 + .2 * D.b; float baja = grano(vec2(pared.x * .19 + suerte, pared.y * .021)).g; c = mix(c, c * vec3(.6, .56, .6), smoothstep(.55, .84, baja) * .5); c = mix(c, c * vec3(1.16, 1.06, .94), smoothstep(.5, .78, G.g) * .4);
      }
      else if (pM == 20) { c *= .88 + .24 * D.b; float baja = grano(vec2(pared.x * .27 + suerte, pared.y * .019)).g; c = mix(c, c * vec3(.55, .54, .56), smoothstep(.52, .8, baja) * .6); }
      else if (pM == 22) { pMetal = .5; c *= .86 + .28 * D.b; /* El cinc de una mansarda se pone gris, no se oxida. */ if (vB.a >= 1.) c = mix(c, vec3(dot(c, vec3(.333))) * vec3(.9, 1., 1.14), .82); }
      else if (pM != 24 && (pM != 4 || vB.a < 1.)) c *= .84 + .3 * D.b;
      // Mojado: el agua se queda en lo hondo y en los charcos, que en cuesta no se forman.
      if (N.y > .8 && ((pM > 3 && pM < 8) || (pM == 25 && !seca))) { float moja = uWet * smoothstep(.35, .7, grano(vWorld.xz * .037).r + (.5 - alto) * .5), charco = smoothstep(.6, .68, grano(vWorld.xz * .013 + .4).r + (.5 - alto) * .12 - (1. - uWet) * .16) * smoothstep(.985, .997, N.y); c *= 1. - .42 * moja - .3 * charco; pAspero = mix(pAspero, .3, moja * .8); pAspero = mix(pAspero, .045, charco); nm *= 1. - charco * .96; pPlano = charco; }
      pRelieve = normalize(vec3(nm * HONDO[pT] * vec2(1., -1.), 1.));
      // Pincelada: trazos anchos de valor y canto encendido, como repasado a mano.
      c *= pM == 25 ? .985 + .03 * smoothstep(.3, .7, brocha) : .92 + .17 * smoothstep(.3, .7, brocha); c = mix(c, c * 1.5 + .035, canto * (pM == 0 ? 0. : .85) * smoothstep(.25, .6, F.r)); c = mix(c * vec3(.78, .74, .86), c, smoothstep(.1, .55, alto + .25));
    } else if (pM == 13) { c *= .72 + .5 * suerte; c = mix(c, c * vec3(1.25, 1.12, .6), F.g * .4); pAspero = .62; pHoja = 1.; }
    else if (pM == 32) { pLuz += c * mix(.44, .16, uNight); c *= .4; pAspero = .24; }
    else if (pM == 35) { pLuz += c * 1.5; c *= .2; pAspero = .5; }
    else if (pM == 33 || pM == 34) {
      // El reflejo del oro es el de una sala oscura con focos arriba, no el del cielo: así brilla igual a cualquier hora.
      vec3 n = normalize(N + (vec3(F.r, F.g, G.g) - .5) * .2); float nv = max(dot(n, V), 0.); vec3 R = reflect(-V, n); float sala = smoothstep(-.7, .95, R.y + (grano(vec2(atan(R.x, R.z) * .7, R.y * .8)).r - .5) * 1.1), foco = pow(max(dot(R, normalize(vec3(.35, .86, .3))), 0.), 22.) + .7 * pow(max(dot(R, normalize(vec3(-.6, .7, -.35))), 0.), 12.) + .35 * pow(max(dot(R, normalize(vec3(.1, .25, -.95))), 0.), 9.);
      vec3 oro = c * mix(vec3(.2, .115, .05), vec3(1.12, .98, .8), sala) + vec3(1., .84, .5) * foco * .95 + c * pow(1. - nv, 3.) * .4; float prende = 1.;
      if (pM == 34) { float turno = D.b, sube = smoothstep(turno, turno + .07, uOfrenda * 1.09); prende = .012 + sube * (.92 + .5 * smoothstep(.12, .0, abs(uOfrenda * 1.09 - turno - .05)) + .13 * sin(uTime * 1.7 + turno * 90.)); }
      pLuz += oro * prende * mix(.3, 1., D.r); c *= .1; pAspero = .36; pMetal = .3;
    }
    else if (pM == 14) { pLuz += c * mix(.3, 3.6, uNight); c *= .5; pAspero = .3; }
    else if (pM == 16) { vec2 w = vWorld.xz; pRelieve = normalize(vec3((grano(w * .21 + uTime * .021).g - .5) * .5 + (grano(w * .5 - uTime * .05).g - .5) * .3, (grano(w * .19 - uTime * .017).g - .5) * .5 + (grano(w * .47 + uTime * .04).g - .5) * .3, 1.)); c = mix(vec3(.035, .075, .07), vec3(.75, .85, .86), canto * smoothstep(.35, .7, grano(w * .6 + uTime * .09).g)); pAspero = .04; }
    else if (pM == 17) { vec4 t = texture2D(tImpreso, vMt);
    #ifdef RECORTA
      if (t.a < .5) discard;
    #endif
      c *= t.rgb * (.86 + .28 * F.g); c = mix(c, vec3(.42, .39, .34), smoothstep(.66, .74, F.r * .6 + G.g * .4) * canto); pAspero = .8; }
    else if (pM == 12) {
      // Vidrio: refleja la acera de enfrente y deja ver un cuarto oscuro; de noche, luz de casa.
      vec3 n = N; float nv = max(dot(V, n), .05); vec3 R = reflect(-V, n); float techo = .2 + .3 * grano(vec2(atan(R.x, R.z) * .5, .3)).r; vec3 calle = mix(vec3(.17, .125, .1), vec3(.3, .25, .2), grano(vec2(atan(R.x, R.z) * 1.3, R.y * .6)).g) * (1. - uNight * .9); vec3 espejo = mix(calle, cielo(vec3(R.x, max(R.y, .02), R.z)) * .8, smoothstep(techo, techo + .04, R.y));
      vec2 p = vMt - vec2(dot(V, T), V.y) / nv * .28; vec3 cuarto = mix(vec3(.014, .012, .016), vec3(.075, .05, .034), grano(p * .11 + suerte).r); float cortina = suerte < .5 ? step(.32, abs(p.x - .5)) : step(.86, suerte); cuarto = mix(cuarto, vec3(.3, .25, .19) * (.7 + .3 * sin(p.x * 60.)), cortina * .7);
      float prende = step(.42, suerte) * uNight, hogar = fract(suerte * 23.7); vec3 bombillo = mix(vec3(1., .44, .14), vec3(1., .62, .3), fract(suerte * 61.3)); if (hogar > .93) bombillo = vec3(.34, .52, .9); cuarto += bombillo * prende * mix(.28, .95, hogar) * (.3 + .95 * smoothstep(.95, .08, length(p - vec2(.5, .78)))) * mix(1., .55, cortina); float roce = .07 + .8 * pow(1. - nv, 3.4); float raya = smoothstep(.02, .0, abs(fract(vMt.x * .7 + vMt.y * .45 + suerte) - .5) - .1) * .12;
      // Desde adentro se ve la claridad de la calle: cielo arriba, verde abajo y un velo a los lados.
      if (gl_FrontFacing) pLuz += mix(cuarto, espejo, roce) + espejo * raya * .4;
      else { vec3 M = -V; float copa = .1 + .34 * grano(vec2(atan(M.x, M.z) * .9, .6)).r; vec3 mata = mix(vec3(.05, .075, .03), vec3(.2, .24, .1), grano(vec2(atan(M.x, M.z) * 3.1, M.y * 2.3)).g) * mix(vec3(1.), uSunTone, .5) * (1. - uNight * .93); vec3 afuera = mix(mata, cielo(vec3(M.x, max(M.y, .02), M.z)), smoothstep(copa, copa + .05, M.y)); float velo = smoothstep(.26, .34, abs(vMt.x - .5)); pLuz += mix(afuera, vec3(.62, .55, .44) * (.82 + .18 * sin(vMt.x * 90.)) * (1. - uNight * .9), velo * .8) * .8; }
      c = vec3(.01); pAspero = 1.;
    } else if (pM == 29) {
      vec2 q = vec2(dot(vWorld, T), vWorld.y), hoja = floor(q / vec2(1.45, 1.7)); vec4 tuerce = grano(hoja * .1373 + .21); vec3 n = normalize(N + T * (tuerce.r - .5) * .07 + vec3(0., (tuerce.g - .5) * .06, 0.)); float nv = max(dot(V, n), .06); vec3 R = reflect(-V, n);
      float perfil = .02 + .16 * grano(vec2(atan(R.x, R.z) * .9, .3)).r; vec3 calle = mix(vec3(.075, .08, .09), vec3(.24, .215, .19), grano(vec2(atan(R.x, R.z) * 2.1, R.y * 1.7)).g) * (1. - uNight * .82); vec3 espejo = mix(calle, cielo(vec3(R.x, max(R.y, .02), R.z)), smoothstep(perfil, perfil + .035, R.y));
      vec2 p = q - vec2(dot(V, T), V.y) / nv * 2.4, sala = floor(q / vec2(5.8, 3.4)); vec4 suya = grano(sala * .0917 + suerte); float alto = fract(p.y / 3.4), lampara = smoothstep(.9, .94, alto) * smoothstep(.62, .55, abs(fract(p.x / 1.9) - .5) * 1.6), cerca = 1. - smoothstep(.25, 1.1, fwidth(q.y));
      vec3 cuarto = mix(vec3(.02, .024, .028), vec3(.06, .058, .052), smoothstep(.1, .8, alto)) * (.6 + .9 * suya.r); float persiana = step(.62, suya.b) * step(1. - .75 * suya.g, fract(q.y / 3.4)); cuarto = mix(cuarto, vec3(.2, .2, .185) * (.75 + .25 * sin(q.y * 70.) * cerca), persiana * .8);
      float prende = step(.54, fract(suya.a * 9.7 + suya.g * 5.3)) * uNight; vec3 foco = mix(vec3(1., .74, .42), vec3(.8, .92, 1.), step(.5, suya.r)); cuarto += foco * prende * (.2 + .22 * alto + 1.5 * lampara * cerca) * mix(1., .6, persiana) + foco * lampara * cerca * .12 * (1. - uNight);
      float roce = .3 + .62 * pow(1. - nv, 2.6); pLuz += mix(cuarto, espejo * mix(vec3(1.), min(c * 2.2, vec3(1.15)), .55), roce); c = vec3(.008); pAspero = 1.;
    } else if (pM == 30 || pM == 31) {
      if (pM == 30) c *= vA.rgb; float chorro = grano(vec2(pared.x * .37 + suerte, pared.y * .021)).g; c *= .93 + .12 * F.g; c = mix(c, c * vec3(.62, .6, .58), smoothstep(.55, .86, chorro) * .45); c = mix(c, c * 1.35 + .03, canto * smoothstep(.35, .7, F.r) * .6); pMetal = pM == 31 ? .45 : .1; pAspero = (pM == 31 ? .38 : .44) + (F.r - .5) * .2;
    } else { c *= .86 + .26 * G.r; pAspero = .72; }
    diffuseColor.rgb = c; }`;
/** Base tangente sacada de la pantalla: sirve para piezas giradas sin guardar tangentes. */
const RELIEVE = `#include <normal_fragment_maps>
  if (pT >= 0 || pM == 16) { vec3 e = -vViewPosition, q0 = dFdx(e), q1 = dFdy(e); vec2 s0 = dFdx(vMt), s1 = dFdy(vMt); vec3 p1 = cross(q1, normal), p0 = cross(normal, q0), t = p1 * s0.x + p0 * s1.x, b = p1 * s0.y + p0 * s1.y; float d = max(dot(t, t), dot(b, b)), k = d > 1e-24 && d < 1e24 ? inversesqrt(d) : 0.; normal = normalize(t * k * pRelieve.x + b * k * pRelieve.y + normal * pRelieve.z); }`;
/** Luz pintada: pide `vDato.r` (sombra del rincón), `vA.a`, `vPropio.a` y `pHoja`. La comparten los vehículos. */
export const LUZ = `
  { float ao = clamp(vDato.r, 0., 1.), sol = dot(normal, normalize((viewMatrix * vec4(uSun, 0.)).xyz)); vec3 base = diffuseColor.rgb; float claro = dot(reflectedLight.directDiffuse, vec3(.333)) / max(dot(base, vec3(.333)), .01);
    // Sombra de color: fría hacia el cielo, cálida en los rincones donde rebota la calle.
    vec3 frio = mix(vec3(1.), mix(vec3(.8, .84, 1.22), vec3(.94, .9, 1.06), uNight), smoothstep(.9, .1, claro)); reflectedLight.indirectDiffuse *= frio * mix(vec3(.34, .24, .22), vec3(1.), pow(ao, 1.25)) ; reflectedLight.directDiffuse *= mix(.5, 1., ao); reflectedLight.indirectSpecular *= ao * ao; reflectedLight.directSpecular *= ao;
    // Franja saturada donde la luz se vuelve sombra, y filo de luz a contraluz.
    float franja = smoothstep(-.02, .2, sol) * smoothstep(.62, .2, sol) * smoothstep(.02, .3, claro); reflectedLight.directDiffuse += base * vec3(.62, .2, .07) * franja * .55 * (1. - uNight);
    vec3 ojo = normalize(vViewPosition); float filo = pow(1. - max(dot(normal, ojo), 0.), 3.2) * smoothstep(-.3, .5, dot(-ojo, normalize((viewMatrix * vec4(uSun, 0.)).xyz)) * .6 + sol * .4) * ao; reflectedLight.directDiffuse += (base * .8 + .06) * uGlow * filo * .5 * (1. - uNight * .7) * smoothstep(.0, .25, claro + .1);
    if (pHoja > 0.) reflectedLight.directDiffuse += base * uSunTone * vec3(.9, 1., .4) * smoothstep(.1, -.6, sol) * .5 * (1. - uNight) * ao;
    totalEmissiveRadiance += base * vec3(1., .56, .24) * max(vA.a, 1. - vPropio.a) * 1.5;
    // Reflector al pie de una fachada: enciende por debajo las cornisas y se va perdiendo hacia arriba.
    float reflector = max(-vA.a, 0.) * uNight; if (reflector > 0.) totalEmissiveRadiance += base * vec3(1., .69, .36) * reflector * (.45 + 1.1 * smoothstep(.25, -.8, dot(normal, (viewMatrix * vec4(0., 1., 0., 0.)).xyz))) * mix(.35, 1., ao); }`;

/** Qué tan prendida está la hinchada: sube con cada gol y se va apagando. */
export const fiesta = { value: 0 };
/** `suelo` es el mismo material, pero siempre gana sobre las capas de piso de la ciudad. */
export type Pintura = { material: THREE.MeshStandardMaterial; suelo: THREE.MeshStandardMaterial; impreso: { value: THREE.Texture | null }; cielo: () => void; /** Otro material que también refleja el cielo de la hora. */ reflejar: (m: THREE.MeshStandardMaterial) => void; /** El mismo material con otro lienzo de impresos, que además se recorta por su silueta. */ con: (lienzo: { value: THREE.Texture | null }) => THREE.MeshStandardMaterial };
export async function pintura(renderer: THREE.WebGLRenderer, lados: { color: number; relieve: number }): Promise<Pintura> {
  const [color, relieve] = await Promise.all([arreglo('color', lados.color), arreglo('relieve', lados.relieve)]), impreso = { value: new THREE.Texture() as THREE.Texture | null };
  const material = new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, envMapIntensity: 0.8 });
  material.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, air, { tColor: { value: color }, tRelieve: { value: relieve }, tImpreso: impreso, uFiesta: fiesta });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      attribute vec4 dato, propio; varying vec4 vDato, vPropio, vA, vB; varying vec2 vMt; varying vec3 vCara; uniform float uTime, uFiesta;
      #ifdef USE_INSTANCING
        attribute vec4 tinteA, tinteB;
      #endif`).replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>
      /* Tela al viento: la que se pone con suerte de 1 en adelante nace en el asta y corre hacia +x. */
      float ondea = 0., quiebra = 0.;
      #ifdef USE_INSTANCING
        if (int(dato.a * 255. + .5) == 10 && tinteB.a >= 1. && tinteB.a < 3.) {
          float s = fract(tinteB.a) * 37., racha = .72 + .28 * sin(uTime * .37 + s), e = clamp(position.x / 3.6, 0., 1.), h = .34 * racha * (1. - exp(-e * 3.2));
          float u = position.x * 2.3 - uTime * 4.6 + position.y * .55 + s, v = position.x * 4.1 - uTime * 7.3 - position.y * .8 + s * 1.7;
          ondea = h * (sin(u) + .32 * sin(v)); quiebra = h * (2.3 * cos(u) + 1.31 * cos(v)) + .3 * racha * exp(-e * 3.2) * (sin(u) + .32 * sin(v));
          objectNormal = normalize(objectNormal + vec3(-quiebra * objectNormal.z, 0., 0.));
        }
      #endif`).replace('#include <begin_vertex>', `#include <begin_vertex>
      transformed.z += ondea; transformed.x -= abs(ondea) * .28; transformed.y -= abs(quiebra) * .03;
      vDato = dato; vPropio = vec4(pow(propio.rgb, vec3(2.2)), propio.a); vMt = uv; vCara = mat3(modelMatrix) * objectNormal; vA = vec4(1., 1., 1., 0.); vB = vec4(1., 1., 1., 0.);
      #ifdef USE_INSTANCING
        vA = tinteA; vB = tinteB; vCara = mat3(modelMatrix) * mat3(instanceMatrix) * objectNormal;
        /* Hinchada: con suerte de 4 en adelante brinca sin parar; de 3 a 4, solo cuando hay gol. Cada puesto de la fila lleva su compás. */
        if (tinteB.a >= 3.) { float puesto = floor(position.x / .52 + 8.), brio = tinteB.a >= 4. ? 1. : uFiesta, s = fract(tinteB.a) * 1.9 + fract(puesto * .37) * .9; transformed.y += pow(abs(sin(uTime * 4.1 + s)), .8) * .2 * brio * (.6 + .4 * sin(uTime * .31 + s * 9.)); transformed.x += sin(uTime * 2.05 + s) * .05 * brio; }
      #endif
      if (int(dato.a * 255. + .5) == 13) { vec3 s = position * 1.7; transformed += vec3(sin(uTime * 1.4 + s.x + s.y * 2.), sin(uTime * 1.9 + s.z * 2.) * .4, cos(uTime * 1.2 + s.x * 1.5 + s.z)) * .012; }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${HEAD}\n${CABEZA}`).replace('#include <color_fragment>', `#include <color_fragment>\n${CUERPO}`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = pAspero;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = pMetal;').replace('#include <normal_fragment_maps>', RELIEVE)
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += pLuz;').replace('#include <lights_fragment_maps>', 'vec3 sinCielo = irradiance;\n#include <lights_fragment_maps>\n irradiance = sinCielo; if (pM == 12) radiance = vec3(0.); radiance *= mix(1., .42, pPlano);').replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n${LUZ}`);
  };
  material.customProgramCacheKey = () => 'pintura'; material.defines = { ...material.defines, USE_UV: '' }; dress(material);
  const suelo = material.clone(); suelo.onBeforeCompile = material.onBeforeCompile; suelo.customProgramCacheKey = material.customProgramCacheKey; suelo.polygonOffset = true; suelo.polygonOffsetFactor = -5; suelo.polygonOffsetUnits = -34;
  // El cielo de cada hora se vuelve reflejo para metal, piedra mojada y agua.
  const pmrem = new THREE.PMREMGenerator(renderer), sala = new THREE.Scene(), domo = skyDome(), piso = new THREE.Mesh(new THREE.SphereGeometry(9000, 16, 8, 0, Math.PI * 2, Math.PI * 0.52, Math.PI * 0.48), new THREE.MeshBasicMaterial({ color: '#4a3d33', side: THREE.BackSide })); sala.add(domo, piso); let antes: THREE.WebGLRenderTarget | undefined; const espejos = [material, suelo];
  const cielo = () => { const luz = new THREE.Color('#5a4a3e').multiplyScalar(1 - air.uNight.value * 0.92); (piso.material as THREE.MeshBasicMaterial).color.copy(luz); const r = pmrem.fromScene(sala, 0.02, 1, 20000); for (const m of espejos) { if (!m.envMap) m.needsUpdate = true; m.envMap = r.texture; } antes?.dispose(); antes = r; };
  const con = (lienzo: { value: THREE.Texture | null }) => { const m = material.clone(); m.onBeforeCompile = (s, r) => { material.onBeforeCompile(s, r); s.uniforms.tImpreso = lienzo; }; m.defines = { ...material.defines, RECORTA: '' }; m.customProgramCacheKey = () => 'pintura recorta'; espejos.push(m); m.envMap = antes?.texture ?? null; return m; };
  return { material, suelo, impreso, cielo, con, reflejar: (m) => { espejos.push(m); m.envMap = antes?.texture ?? null; } };
}
