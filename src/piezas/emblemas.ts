// Los emblemas del Centro de cerca: tramos modelados por sus cuatro caras, esquinas cerradas, plataforma y luces.
import * as THREE from 'three';
import type { Farol } from '../arte/detalle.ts';
import { emblemasDe, type Emblema } from '../mundo/emblemas.ts';
import type { Plan, Point } from '../mundo/plano.ts';
import { color, Marco, Masa, Tanda, type Color, type Kit, type Reparto } from './kit.ts';
import { HUECOS } from '../mundo/republicano.ts';
import { pano } from './edificio.ts';
import type { Pintura } from './pintura.ts';
import { CLARA, corrida, HONDA, inglete, MIEL, type Perfil } from './suplentes.ts';

const LAJA = color('#dabf9f'), HIERRO = color('#3b444c'), RAD = Math.PI / 180, BLANCO: Color = [1, 1, 1];
/** Perfiles de las cornisas horneadas, para que las esquinas empalmen. */
const LIEVANO: [number, Perfil][] = [
  [6.051, [[0, 0], [0.131, 0], [0.181, 0.041], [0.209, 0.118], [0.209, 0.179], [0.306, 0.239], [0.347, 0.294], [0.347, 0.409], [0.318, 0.429], [0, 0.429]]],
  [6.48, [[0, 0], [0.532, 0], [0.76, 0.083], [0.76, 0.184], [0.734, 0.207], [0, 0.207]]],
  [11.098, [[0, 0], [0.09, 0], [0.151, 0.038], [0.184, 0.127], [0.243, 0.149], [0.243, 0.228], [0.192, 0.262], [0, 0.262]]],
  [15.705, [[0, 0], [0.163, 0], [0.186, 0.034], [0.186, 0.107], [0.318, 0.163], [0.318, 0.233], [0.198, 0.287], [0.198, 0.458], [0.574, 0.458], [0.654, 0.528], [0.654, 0.631], [0.742, 0.695], [0.742, 0.795], [0, 0.795]]],
], BANDA: Perfil = [[0, 0], [0.352, 0], [0.412, 0.076], [0.412, 0.257], [0.292, 0.365], [0, 0.365]], CAPITOLIO: [number, Perfil][] = [[1.088, BANDA], [9.636, BANDA],
  [18.4, [[0, 0], [0.124, 0], [0.153, 0.054], [0.153, 0.326], [0.209, 0.378], [0.209, 0.69], [0.297, 0.727], [0.297, 0.988], [0.358, 1.047], [0.358, 1.178], [0.289, 1.248], [0.034, 1.25], [0.034, 2.312], [0.187, 2.312], [0.242, 2.383], [0.242, 2.454], [0.389, 2.503], [0.389, 2.568], [0.215, 2.634], [0.215, 3.056], [0.714, 3.056], [0.802, 3.145], [0.814, 3.301], [0.921, 3.405], [1.038, 3.428], [1.038, 3.583], [0.862, 3.668], [0.981, 3.768], [0.981, 3.896], [0.909, 4], [0.129, 4], [0.129, 4.837], [0.26, 4.868], [0.26, 5.035], [0.194, 5.1], [0, 5.1]]]];
/** Cuánta luz de reflector recibe cada pieza de noche: va negativa para distinguirla de la lámpara propia. */
const BANO: Record<string, number> = { cen_lievano_galeria: -0.16, cen_lievano_fondo: -0.42, cen_lievano_cuerpo: -0.2, cen_lievano_pabellon: -0.16, cen_lievano_mansarda: -0.08, cen_capitolio_columna: -0.62, cen_capitolio_entablamento: -0.4, cen_capitolio_ala: -0.24, cen_capitolio_patio: -0.42, cen_capitolio_salon: -0.3, cen_colon_portada: -0.34, cen_colon_salon: -0.4, cen_colon_lateral: -0.24, cen_colon_remate: -0.36, cen_colon_balcon: -0.2 };

/** Color de cada edificio: el pañete lo lleva puro y la cantería, más pálido. */
const TINTE: Record<string, Color> = { 'palacio-lievano': color('#e8bf7c'), capitolio: color('#ddc08a'), 'teatro-colon': color('#e6c188') };

/** Las cuatro caras, cada una de izquierda a derecha para quien la mira. */
const marcos = (e: Emblema) => { const W = e.ancho / 2, D = -e.fondo, q: Point[] = [e.punto(-W, 0), e.punto(W, 0), e.punto(W, D), e.punto(-W, D)]; return q.map((a, i) => new Marco(a, q[(i + 1) % 4], e.z)); };

function plataforma(m: Masa, e: Emblema, suelo: (x: number, y: number) => number) {
  // Andén de losa alrededor del Liévano, con su bordillo hasta donde baje la calle.
  const s = 0.9, W = e.ancho / 2 + s, q: Point[] = [e.punto(-W, s), e.punto(W, s), e.punto(W, -e.fondo - s), e.punto(-W, -e.fondo - s)];
  q.forEach((a, i) => { const b = q[(i + 1) % 4], k = new Marco(a, b, e.z), n = Math.round(k.largo / 1.34), w = k.largo / n, h = i % 2 ? -0.005 : 0; for (let j = 0; j < n; j++) { const x = (j + 0.5) * w, t = (j * 0.37 + i * 0.21) % 1, bajo = Math.min(suelo(...k.planta(x - w / 2, 0.1)), suelo(...k.planta(x + w / 2, 0.1))) - e.z - 0.2; m.cara([k.p(j * w + 0.006, h, 0), k.p((j + 1) * w - 0.006, h, 0), k.p((j + 1) * w - 0.006, h, -s - 0.02), k.p(j * w + 0.006, h, -s - 0.02)], 'laja', LAJA, { normal: [0, 1, 0], suerte: t, canto: 0.12, ao: [1, 1, 0.75, 0.75] }); if (i) m.cara([k.p(j * w, h - 0.004, -s), k.p((j + 1) * w, h - 0.004, -s), k.p((j + 1) * w, h - 0.004, -s - 0.95), k.p(j * w, h - 0.004, -s - 0.95)], 'laja', LAJA, { normal: [0, 1, 0], suerte: t, canto: 0, ao: [0.7, 0.7, 0.45, 0.45] }); m.cara([k.p(j * w, bajo, 0), k.p((j + 1) * w, bajo, 0), k.p((j + 1) * w, 0, 0), k.p(j * w, 0, 0)], 'piedra', MIEL, { suerte: t, canto: 0.5, ao: [0.6, 0.6, 1, 1] }); } });
}

/** Muro de cantería a soga con pilastras, para los costados del pórtico que no trae ninguna pieza. */
function canteria(m: Masa, k: Marco, z0: number, z1: number, ejes: number[]) {
  const filas = Math.round((z1 - z0) / 0.94), h = (z1 - z0) / filas; m.cara([k.p(0, z0, 0), k.p(k.largo, z0, 0), k.p(k.largo, z1, 0), k.p(0, z1, 0)], 'piedra', HONDA, { ao: [0.35, 0.35, 0.5, 0.5], canto: 0, suerte: 0.4 });
  for (let j = 0; j < filas; j++) for (let x = j % 2 ? -0.85 : 0, i = 0; x < k.largo - 0.02; x += 1.7, i++) { const a = Math.max(0, x) + 0.012, b = Math.min(k.largo, x + 1.7) - 0.012, z = z0 + j * h, t = (i * 0.37 + j * 0.61) % 1, rincon = j < 2 ? 0.72 + j * 0.1 : 0.94; if (b - a > 0.1) m.caja(k, [(a + b) / 2, z + h / 2, 0.02], [b - a, h - 0.024, 0.05], 'piedra', HONDA, { ao: rincon, canto: 0.3, suerte: t }); }
  for (const x of ejes) { m.caja(k, [x, (z0 + z1) / 2, 0.17], [2.1, z1 - z0, 0.34], 'piedra', MIEL, { ao: 0.92, canto: 0.45, suerte: 0.3 }).caja(k, [x, z0 + 0.42, 0.25], [2.44, 0.84, 0.5], 'piedra', MIEL, { ao: 0.85, canto: 0.5, suerte: 0.6 }).caja(k, [x, z0 + 0.95, 0.22], [2.3, 0.22, 0.44], 'piedra', CLARA, { ao: 0.9, canto: 0.6 }); [[1.7, 2.24, 0.42, 0.16], [1.0, 2.3, 0.46, 0.7], [0.32, 2.6, 0.58, 0.64]].forEach(([baja, w, d, alto]) => m.caja(k, [x, z1 - baja, d / 2], [w, alto, d], 'piedra', CLARA, { ao: 0.88, canto: 0.55 })); }
}

const REMATES: Record<string, (e: Emblema, caras: Marco[], m: Masa, faroles: Farol[], suelo: (x: number, y: number) => number, t: Tanda) => void> = {
  'palacio-lievano': (e, caras, m, faroles, suelo) => {
    plataforma(m, e, suelo); caras.forEach((a, i) => {
      const b = caras[(i + 1) % 4]; for (const [z, p] of LIEVANO) inglete(m, a, b, z, p, CLARA);
      // La baranda del balcón corrido da la vuelta con un paral en la esquina.
      const L = a.largo, f = 0.646; for (const z of [0.321, 0.432, 1.149, 1.239]) { m.caja(a, [L + f / 2, 6.48 + z, f], [f, 0.047, 0.073], 'hierro', HIERRO).caja(b, [-f / 2, 6.48 + z, f], [f, 0.047, 0.073], 'hierro', HIERRO); } m.caja(a, [L + f, 7.12, f], [0.09, 1.28, 0.09], 'hierro', HIERRO); for (const x of [0.16, 0.4]) m.caja(a, [L + x, 7.1, f], [0.035, 1.05, 0.035], 'hierro', HIERRO).caja(b, [-x, 7.1, f], [0.035, 1.05, 0.035], 'hierro', HIERRO);
      // Fondo de los arcos ciegos: pañete entre machones, con el hueco de su ventana.
      if (i) { const n = Math.round(a.largo / 5.34), w = a.largo / n; for (let j = 0; j < n; j++) { if ((i === 1 && !j) || (i === 3 && j === n - 1)) continue; const x = (j + 0.5) * w, k = new Marco(a.planta(x - 2.4, -0.9), a.planta(x + 2.4, -0.9), e.z); pano(m, k, 0, 5.95, [{ x: 2.4, z: 1.05, ancho: 1.2, alto: 2.3, pieza: 'rep_ventana_arco', piso: 1 }], (_, z) => 0.5 + 0.06 * Math.min(4, z), ['panete', BLANCO, 1], (j * 0.31) % 1); } }
    });
    // Un farol colgado en cada arco: adentro alumbran todos y desde la plaza se ve el piso encendido.
    for (let i = -12; i <= 12; i++) { const p = e.punto(5.36 * i, -2.35); faroles.push([p[0], e.z + 3.9, -p[1], 0.4, false]); }
  },
  capitolio: (e, caras, m, faroles) => {
    caras.forEach((a, i) => { for (const [z, p] of CAPITOLIO) inglete(m, a, caras[(i + 1) % 4], z, p, CLARA); });
    canteria(m, new Marco(e.punto(24, -17), e.punto(24, 0), e.z), 1.44, 18.4, [3, 9, 15]); canteria(m, new Marco(e.punto(-24, 0), e.punto(-24, -17), e.z), 1.44, 18.4, [2, 8, 14]);
    for (const x of [-20, -12, -4, 4, 12, 20]) for (const f of [-5, -11]) { const p = e.punto(x + 4 * (x > 12 ? -1 : 1), f); faroles.push([p[0], e.z + 4.4, -p[1], 0.7, false]); } for (const [x, f] of [[-20, -30], [20, -30], [0, -37]]) { const p = e.punto(x, f); faroles.push([p[0], e.z + 4.6, -p[1], 0.8, false]); }
  },
  'teatro-colon': (e, caras, m, faroles, suelo, t) => {
    // La calle baja casi cuatro metros de punta a punta: un basamento de sillares recibe el edificio.
    caras.forEach((k, i) => { const n = Math.round(k.largo / 1.6), w = k.largo / n, f = i ? 0.12 : 0.5; for (let j = 0; j < n; j++) { const x = (j + 0.5) * w; if (!i && Math.abs(x - k.largo / 2) < 9.6 - w / 2) continue; const baja = Math.min(suelo(...k.planta(x - w / 2, f)), suelo(...k.planta(x + w / 2, f))) - e.z - 0.2; for (let z = 0, q = 0; z > baja; z -= 0.62, q++) m.caja(k, [x, z - 0.31, f / 2 - 0.4], [w - 0.02, 0.6, f + 0.8], 'piedra', HONDA, { ao: Math.max(0.6, 0.95 - q * 0.08), canto: 0.35, suerte: (j * 0.37 + q * 0.61) % 1 }); } });
    // Costados y espalda: pañete, zócalo, dos filas de ventanas y las cornisas del frente que dan la vuelta.
    for (const i of [1, 2, 3]) {
      const k = caras[i], L = k.largo, n = Math.round(L / 6), G = 1.4, filas: [string, number][] = [['rep_ventana_recta', 1.7], ['rep_ventana_fronton', 9]], x0 = i === 1 ? -0.8 : 0, x1 = i === 3 ? L + 0.8 : L;
      filas.forEach(([pieza, z], piso) => { const [ancho, alto] = HUECOS[pieza], ejes = Array.from({ length: n }, (_, j) => ((j + 0.5) * L) / n); pano(m, k, piso ? 7.3 : 0, piso ? 16.1 : 7.3, ejes.map((x) => ({ x, z, ancho: ancho * G, alto: alto * G, pieza, piso: 1 })), (_, h) => 0.72 + 0.28 * Math.min(1, (piso ? 16.1 - h : h) / 2.5), ['panete', BLANCO, 1], 0.3 * i); ejes.forEach((x, j) => t.poner(pieza, k.m(x, z, 0, { escala: [G, G, 1.15] }), { a: color('#5d4433'), b: TINTE[e.id], suerte: 1 + ((j * 0.37 + piso * 0.21 + i * 0.13) % 1) })); });
      corrida(m, k, [[0, 0], [0.12, 0], [0.12, 0.85], [0, 0.96]], 0, 0, L, 'piedra', MIEL); corrida(m, k, [[0, 0], [0.3, 0.04], [0.3, 0.2], [0, 0.34]], 7.04, x0, x1, 'piedra', CLARA); corrida(m, k, [[0, 0], [0.2, 0.04], [0.2, 0.32], [0.52, 0.46], [0.52, 0.56], [0.78, 0.66], [0.78, 0.9], [0, 0.98]], 15.26, x0, x1, 'piedra', CLARA);
    }
 for (const x of [-9, -3.2, 3.2, 9]) { const p = e.punto(x, 1.6); faroles.push([p[0], e.z + 3.4, -p[1], 0.6, false]); } },
};

export function emblemas(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto) {
  const grupo = new THREE.Group(), faroles: Farol[] = []; grupo.name = 'emblemas';
  for (const e of emblemasDe(plan)) {
    const caras = marcos(e), m = new Masa(), t = new Tanda(kit), tinte = TINTE[e.id]; let n = 0;
    e.caras.forEach((lista, i) => { const k = caras[i]; for (const [pieza, x, z, sale, giro = 0, ancho = 1] of lista) t.poner(pieza, k.m(k.largo / 2 + x, z, sale, { giro: giro * RAD, escala: [ancho, 1, 1] }), { a: pieza.startsWith('rep_') ? color('#6a4a34') : undefined, b: tinte, luz: BANO[pieza] ?? 0, suerte: 1 + ((n++ * 0.61803) % 1) }); });
    REMATES[e.id]?.(e, caras, m, faroles, (x, y) => plan.terrain.crudo(x, y), t); reparto.sumar(`emblema ${e.id}`, t); if (!m.vacia) { const suelta = m.malla(pinta.material), malla = new THREE.InstancedMesh(suelta.geometry, pinta.material, 1); malla.setMatrixAt(0, new THREE.Matrix4()); malla.frustumCulled = false; malla.castShadow = malla.receiveShadow = true;
      malla.geometry.setAttribute('tinteA', new THREE.InstancedBufferAttribute(new Float32Array([1, 1, 1, e.id === 'capitolio' ? -0.42 : -0.16]), 4)); malla.geometry.setAttribute('tinteB', new THREE.InstancedBufferAttribute(new Float32Array([...tinte, 1]), 4)); malla.name = `emblema ${e.id}`; grupo.add(malla); }
  }
  return { grupo, faroles };
}
