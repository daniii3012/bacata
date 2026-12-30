// Un automóvil contado por sus medidas: siluetas de lado, planta y costado. De aquí sale el volumen y las piezas que todos comparten.
import * as THREE from 'three';
import type { Letrero, Rueda } from '../../src/vehiculos/formato.ts';
import { vacia, type Malla } from './malla.ts';
import { adentro, bloque, bulto, contorno, corta, linea, mezcla, paso, pelar, pieza, Piel, suave, une, type Campo, type P2, type Plano, type Punto, type Zona } from './taller.ts';

export const MATE = 0, PINTURA = 1, VIDRIO = 2, FAROLA = 3, STOP = 4, METAL = 5, PLASTICO = 7, DIRECCIONAL = 8, PROPIA = 10, CAUCHO = 11, LENTE = 13;
export type Medidas = {
  largo: number; ancho: number; alto: number; ejes: P2; via: number; llanta: { r: number; ancho: number; rin: number };
  /** Siluetas (z, y): el cuerpo hasta la cintura y la cabina del parabrisas al vidrio trasero. */
  cuerpo: P2[]; cabina: P2[];
  /** Medio ancho a lo largo (z, x) del cuerpo y de la cabina a la altura de la cintura. */
  planta: P2[]; plantaCabina: P2[];
  /** Cuánto se sale o se mete el costado según la altura (y, dx), y cuánto se cierra la cabina hacia el techo. */
  costado: P2[]; cierre: P2[];
  /** Cuánto se devuelven las esquinas de la trompa y de la cola, y a qué altura sube el centro del capó y el techo. */
  proa: number; popa: number; comba: number; combaTecho: number; panoramico: number; luneta: number;
  redondo: { cuerpo: number; cabina: number; union: number }; arco: { r: number; labio: number; alto?: number };
  /** Relieves del costado: líneas de carácter y hombros. */ relieve?: (z: number, y: number) => number;
};
export function volumen(m: Medidas): Campo {
  const cuerpo = adentro(m.cuerpo), cabina = adentro(m.cabina), planta = suave(m.planta), plantaC = suave(m.plantaCabina), costado = suave(m.costado), cierre = suave(m.cierre), W = m.ancho / 2, L = m.largo, [e1, e2] = m.ejes, R = m.llanta.r;
  return (x, y, z) => {
    const X = Math.abs(x), u = X / W, u2 = u * u, arco = Math.min(Math.hypot(z - e1, y - R), Math.hypot(z - e2, y - R)), labio = m.arco.labio * paso(m.arco.r + 0.13, m.arco.r + 0.045, arco) * paso(0.18, 0.3, y);
    const zb = z - m.proa * u2 * u2 * (0.35 + 0.65 * u2) * paso(1.3, 0.1, z) + m.popa * u2 * u2 * (0.35 + 0.65 * u2) * paso(L - 1.1, L - 0.1, z), yb = y + m.comba * u2 * paso(0.5, 0.8, y);
    const lado = X - planta(z) - costado(y) - (m.relieve?.(z, y) ?? 0) - labio, a = corta(cuerpo(zb, yb), lado, m.redondo.cuerpo);
    const v = X / (plantaC(z) || 1), zc = z - m.panoramico * v * v * paso(L * 0.62, L * 0.2, z) + m.luneta * v * v * paso(L * 0.55, L * 0.92, z), b = corta(cabina(zc, y + m.combaTecho * v * v), X - plantaC(z) - cierre(y), m.redondo.cabina);
    let d = une(a, b, m.redondo.union);
    // Paso de rueda: se vacía por fuera y deja el túnel por dentro.
    if (y < 1.1) d = corta(d, -Math.max(arco - m.arco.r, 0.52 - X), 0.006);
    return d;
  };
}
/** Desarrolla las esquinas: por delante y por detrás la distancia se cuenta doblando la curva. */
export const frente = (p: Punto) => Math.abs(p.x) + Math.max(0, p.z), cola = (L: number) => (p: Punto) => Math.abs(p.x) + Math.max(0, L - p.z);

export type Obra = { piel: Piel; zonas: Zona[]; opaca: Malla; vidrio: Malla; /** Piezas finas que solo se ven de cerca. */ adorno: Malla; letreros: { que: string; v: number[]; i: number[] }[]; m: Medidas };
export const lado = (f: Plano, min = 0.45) => (p: Punto) => (Math.abs(p.nx) > min ? f(p.z, p.y) : 0.5);
/** Vidrio lateral con su marco de caucho, y la zona que le toca. */
export function ventana(o: Obra, f: Plano, marco = 0.016, min = 0.5) {
  const c = lado(f, min); o.piel.cortar(c); o.piel.cortar((p) => (c(p) > 0.4 ? 0.5 : c(p) - marco));
  o.zonas.push({ en: (p) => c(p) < 0, fin: VIDRIO, color: '#12191c', hondo: 0.003, vidrio: true }, { en: (p) => c(p) < marco, fin: PLASTICO, color: '#141517' });
}
export function junta(o: Obra, c: (p: Punto) => number, ancho = 0.0028, hondo = 0.009) { o.piel.junta(c, ancho); o.zonas.push({ en: (p) => Math.abs(c(p)) < ancho, fin: MATE, color: '#08080a', hondo }); }

/** Cuadro para placa o letras: centro, normal hacia afuera y tamaño. */
export function cuadro(o: Obra, que: string, [x, y, z]: [number, number, number], [w, h]: P2, rumbo: number, cabeceo = 0) {
  const M = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(cabeceo, rumbo, 0, 'YXZ')).setPosition(x, y, z), v: number[] = [], n = new THREE.Vector3(0, 0, 1).transformDirection(M); for (const [a, b] of [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]]) { const p = new THREE.Vector3(a * w, b * h, 0).applyMatrix4(M); v.push(p.x, p.y, p.z, n.x, n.y, n.z, a + 0.5, b + 0.5); } o.letreros.push({ que, v, i: [0, 1, 2, 0, 2, 3] });
}
/** Placa con su portaplaca de plástico. */
export function placa(o: Obra, at: [number, number, number], rumbo: number, cabeceo = 0) { const s = Math.cos(rumbo) < 0 ? -1 : 1; pieza(o.adorno, new THREE.BoxGeometry(0.35, 0.175, 0.012), PLASTICO, '#17181a', at, [cabeceo, rumbo, 0]); cuadro(o, 'particular', [at[0], at[1], at[2] + s * 0.0085], [0.33, 0.155], rumbo, cabeceo); }

export type Rin = { /** Distancia al dibujo de los radios: negativa donde hay aluminio. */ dibujo: (r: number, a: number) => number; color: string; fondo?: string; plato?: number; tapa?: string };
/** Rueda completa: llanta con surcos y hombro, rin recortado, disco de freno y tuercas. Cara exterior hacia +x. */
export function rueda({ r, ancho: w, rin }: Medidas['llanta'], estilo: Rin): Malla {
  const d = vacia(), h = w / 2, perfil: P2[] = [[rin + 0.004, -h * 0.86], [rin + 0.018, -h * 0.98], [(rin + r) / 2, -h * 1.03], [r - 0.03, -h * 0.95], [r - 0.008, -h * 0.8]];
  for (const g of [-0.52, -0.17, 0.17, 0.52]) perfil.push([r, h * (g - 0.05)], [r - 0.009, h * (g - 0.035)], [r - 0.009, h * (g + 0.035)], [r, h * (g + 0.05)]);
  perfil.push([r - 0.008, h * 0.8], [r - 0.03, h * 0.95], [r - 0.05, h * 0.985], [r - 0.053, h * 1.012], [(rin + r) / 2, h * 1.035], [rin + 0.03, h * 1.0], [rin + 0.018, h * 0.98], [rin + 0.004, h * 0.86]);
  const torno = (p: P2[], n = 72) => new THREE.LatheGeometry(p.map(([a, b]) => new THREE.Vector2(a, b)), n).rotateZ(-Math.PI / 2);
  pieza(d, torno(perfil), CAUCHO, '#1d1d1f'); pieza(d, torno([[rin + 0.004, h * 0.86], [rin + 0.008, h * 0.9], [rin - 0.004, h * 0.92], [rin - 0.012, h * 0.8], [rin - 0.022, h * 0.2], [rin - 0.03, -h * 0.8]]), METAL, estilo.color);
  pieza(d, torno([[0.0, h * 0.12], [rin * 0.62, h * 0.12], [rin * 0.62, h * 0.02], [rin * 0.4, -h * 0.1]], 40), METAL, '#6d6a66'); pieza(d, torno([[0, -h * 0.3], [rin - 0.02, -h * 0.35]], 32), MATE, '#101113'); pieza(d, new THREE.BoxGeometry(0.07, 0.17, 0.09), METAL, '#4c4a48', [h * 0.12, 0.02, rin * 0.52]);
  // Cara del rin: malla polar que se recorta con el dibujo de los radios.
  const cara = new Piel(), nr = 26, na = 180, plato = estilo.plato ?? 0.03, alto = (q: number) => h * 0.86 - plato * (1 - (q / rin) ** 2) * 1.4 + (q < 0.045 ? 0.006 : 0);
  for (let i = 0; i <= nr; i++) for (let j = 0; j < na; j++) { const q = 0.001 + (i / nr) * (rin - 0.004), a = (j / na) * Math.PI * 2, s = (alto(q + 0.002) - alto(q - 0.002)) / 0.004; cara.vertice(alto(q), Math.cos(a) * q, Math.sin(a) * q, [1, -s * Math.cos(a), -s * Math.sin(a)]); }
  for (let i = 0; i < nr; i++) for (let j = 0; j < na; j++) { const a = i * na + j, b = i * na + ((j + 1) % na); cara.idx.push(a, a + na, b, b, a + na, b + na); }
  const f = (p: Punto) => Math.min(estilo.dibujo(Math.hypot(p.y, p.z), Math.atan2(p.z, p.y)), rin - 0.018 - Math.hypot(p.y, p.z)); cara.cortar(f); cara.cortar((p) => f(p) + 0.006);
  cara.vestir([{ en: (p) => f(p) > 0, fin: MATE, color: '#0d0e10', hondo: 0.03, quita: true, canto: estilo.fondo ?? estilo.color }, { en: (p) => f(p) > -0.006, fin: METAL, color: estilo.color, hondo: 0.003 }], { fin: METAL, color: estilo.color }, d, vacia());
  for (let k = 0; k < 5; k++) { const a = (k / 5) * Math.PI * 2 + 0.3; pieza(d, new THREE.CylinderGeometry(0.0095, 0.0105, 0.016, 6).rotateZ(-Math.PI / 2), METAL, '#8d8f92', [alto(0.056) + 0.004, Math.cos(a) * 0.056, Math.sin(a) * 0.056]); }
  pieza(d, torno([[0, alto(0) + 0.014], [0.022, alto(0) + 0.013], [0.031, alto(0) + 0.006], [0.033, alto(0) - 0.004]], 24), METAL, estilo.tapa ?? '#b9bcbe'); return d;
}
export const ruedas = (m: Medidas): Rueda[] => m.ejes.flatMap((z, k) => ([1, -1] as const).map((l): Rueda => ({ x: m.via * l, y: m.llanta.r, z, r: m.llanta.r, giro: !k, lado: l, modelo: 'rin' })));

/** Sillas, tablero, timón y piso. `filas` son las z del espaldar de cada fila. */
export function cabina(o: Obra, { filas, piso, cojin, tablero, timon, tela = '#2b2a2c', plastico = '#232427', ancho }: { filas: { z: number; ancha?: boolean }[]; piso: number; cojin: number; tablero: P2; timon: [number, number]; tela?: string; plastico?: string; ancho: number }) {
  const d = o.opaca, silla = (x: number, z: number, w: number) => {
    const f: Campo = (a, b, c) => { const q = bloque(x, cojin, z - 0.23, w, 0.075, 0.25, 0.06, 0.09)(a, b, c), e = bloque(x, cojin + 0.33, z + 0.05, w * 0.95, 0.3, 0.055, 0.05, 0.2)(a, b, c), aletas = Math.max(0, (Math.abs(a - x) / w - 0.72) * 0.06); return une(q, e, 0.04) - aletas; };
    bulto(d, f, [x - w - 0.05, cojin - 0.14, z - 0.56], [x + w + 0.05, cojin + 0.72, z + 0.26], 0.03, MATE, tela); for (const k of w > 0.4 ? [-0.55, 0.55] : [0]) { bulto(d, bloque(x + k * w, cojin + 0.75, z + 0.16, 0.12, 0.075, 0.045, 0.04, 0.15), [x + k * w - 0.15, cojin + 0.62, z + 0.06], [x + k * w + 0.15, cojin + 0.87, z + 0.26], 0.025, MATE, tela); pieza(d, new THREE.CylinderGeometry(0.007, 0.007, 0.12, 6), METAL, '#8f9295', [x + k * w, cojin + 0.65, z + 0.13]); }
  };
  for (const f of filas) if (f.ancha) silla(0, f.z, ancho * 0.86); else for (const s of [-1, 1]) silla(s * ancho * 0.5, f.z, 0.245);
  const [tz, ty] = tablero, T: Campo = (x, y, z) => une(bloque(0, ty - 0.11, tz, ancho * 0.98, 0.12, 0.2, 0.07)(x, y, z), bloque(-ancho * 0.5, ty + 0.01, tz + 0.08, 0.2, 0.05, 0.12, 0.045)(x, y, z), 0.05); bulto(d, T, [-ancho - 0.02, ty - 0.27, tz - 0.25], [ancho + 0.02, ty + 0.1, tz + 0.25], 0.03, PLASTICO, plastico);
  bulto(d, bloque(0, piso + 0.18, tz + 0.5, 0.11, 0.17, 0.45, 0.04), [-0.14, piso - 0.02, tz], [0.14, piso + 0.4, tz + 1], 0.035, PLASTICO, plastico); pieza(d, new THREE.PlaneGeometry(0.17, 0.1), PLASTICO, '#0b1a20', [0, ty - 0.03, tz + 0.206], [-0.25, 0, 0]);
  pieza(d, new THREE.BoxGeometry(ancho * 1.9, 0.03, filas.at(-1)!.z - tz + 0.55), MATE, '#1a1a1c', [0, piso, (filas.at(-1)!.z + tz + 0.35) / 2]);
  const [vz, vy] = timon, vx = -ancho * 0.5, inclina = -0.42; pieza(d, new THREE.TorusGeometry(0.185, 0.0145, 8, 36), PLASTICO, '#17181a', [vx, vy, vz], [inclina, 0, 0]); pieza(d, new THREE.CylinderGeometry(0.055, 0.065, 0.04, 16).rotateX(Math.PI / 2), PLASTICO, '#1d1e21', [vx, vy, vz], [inclina, 0, 0]); for (const a of [0, Math.PI, -Math.PI / 2]) pieza(d, new THREE.BoxGeometry(0.15, 0.03, 0.012).translate(0.1, 0, 0).rotateZ(a), PLASTICO, '#26272a', [vx, vy, vz], [inclina, 0, 0]);
  pieza(d, new THREE.CylinderGeometry(0.025, 0.03, 0.34, 8).rotateX(Math.PI / 2), PLASTICO, '#17181a', [vx, vy - 0.07, vz - 0.17], [inclina, 0, 0]);
}
/** Espejo lateral: carcasa del color del carro, pie y luna. */
export function espejo(o: Obra, [x, y, z]: [number, number, number], [w, h, l]: [number, number, number] = [0.115, 0.075, 0.07], fin = PROPIA, color = '#ffffff') {
  const c: Campo = (a, b, e) => { const u = a - x, k = 1 - 0.18 * (u / w); return Math.max((Math.hypot(Math.max(Math.abs(u) - w + 0.05, 0), Math.max(Math.abs(b - y) - h * k + 0.045, 0), Math.max(Math.abs(e - z) - l + 0.045, 0)) - 0.045 - 0.0) , e - z - l * 0.72); };
  bulto(o.opaca, c, [x - w - 0.03, y - h - 0.03, z - l - 0.03], [x + w + 0.03, y + h + 0.03, z + l + 0.03], 0.012, fin, color, 'dos'); pieza(o.opaca, new THREE.PlaneGeometry(w * 1.7, h * 1.5), METAL, '#aab6bd', [x, y, z + l * 0.72 + 0.002], [0, 0, 0], 'dos');
  bulto(o.opaca, bloque(x - w - 0.015, y - h * 0.62, z + 0.01, 0.06, 0.02, 0.035, 0.015), [x - w - 0.09, y - h - 0.02, z - 0.04], [x - w + 0.06, y, z + 0.06], 0.012, PLASTICO, '#151618', 'dos');
}
/** Manija de puerta: cuenco hundido y barra. */
export function manija(o: Obra, forma: Campo, z: number, y: number, fin = PROPIA, color = '#ffffff', w = 0.095) {
  let x = 1.2; while (forma(x, y, z) > 0 && x > 0.3) x -= 0.004; bulto(o.opaca, bloque(x + 0.012, y + 0.006, z, 0.011, 0.013, w, 0.0105), [x - 0.01, y - 0.02, z - w - 0.01], [x + 0.035, y + 0.035, z + w + 0.01], 0.0065, fin, color, 'dos');
  const c = lado((u, v) => Math.hypot((u - z) / 1.7, v - y) - 0.028); o.piel.cortar(c); o.zonas.push({ en: (p) => c(p) < 0, fin, color, hondo: (p) => 0.012 * paso(0, -0.02, c(p)) });
}
/** Barra que sigue la piel por fuera; sirve para rieles, molduras y limpiabrisas. */
export function tubo(o: Obra, puntos: [number, number, number][], r: number, fin: number, color: string, lados: 'uno' | 'dos' = 'uno', gordo = 6, tramos = puntos.length * 4) { pieza(r < 0.01 ? o.adorno : o.opaca, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(puntos.map((p) => new THREE.Vector3(...p))), tramos, r, gordo), fin, color, [0, 0, 0], [0, 0, 0], lados); }
/** Hacia dónde mira la piel en un punto del frente. */
export const mirada = (f: Campo, x: number, y: number, z: number) => { const e = 0.01, n = [f(x + e, y, z) - f(x - e, y, z), f(x, y + e, z) - f(x, y - e, z), f(x, y, z + e) - f(x, y, z - e)], l = Math.hypot(...n) || 1; return n.map((v) => v / l) as [number, number, number]; };
/** Reflector con su bombillo, metido `hondo` metros detrás de la piel y mirando casi al frente. */
export function reflector(o: Obra, f: Campo, x: number, y: number, z: number, r: number, hondo: number, fin = FAROLA, color = '#a9adac') {
  const n = mirada(f, x, y, z), rumbo = -Math.atan2(n[0], -n[2]) * 0.62, at: [number, number, number] = [x - n[0] * hondo, y - n[1] * hondo, z - n[2] * hondo], d = [-Math.sin(rumbo), 0, -Math.cos(rumbo)], en = (k: number): [number, number, number] => [at[0] + d[0] * k, at[1], at[2] + d[2] * k];
  const g = new THREE.LatheGeometry([[0.0, 0], [r * 0.35, 0.002], [r * 0.7, r * 0.2], [r * 0.93, r * 0.52], [r, r * 0.56], [r * 1.04, r * 0.5]].map(([a, b]) => new THREE.Vector2(a, b)), 24).rotateX(-Math.PI / 2); pieza(o.adorno, g, METAL, '#c3c9cd', at, [0, rumbo, 0], 'dos'); pieza(o.adorno, new THREE.SphereGeometry(r * 0.5, 12, 8).scale(1, 1, 0.55), fin, color, en(r * 0.2), [0, rumbo, 0], 'dos'); pieza(o.adorno, new THREE.TorusGeometry(r * 0.52, r * 0.07, 5, 20), METAL, '#d6dadd', en(r * 0.2), [0, rumbo, 0], 'dos');
}
/** Con `BORRADOR=1` la piel sale gruesa y rápida, para mirar proporciones. */
export const BORRADOR = !!process.env.BORRADOR;
export function obra(m: Medidas, h = (m.largo > 6 ? 1.4 : 1) * (BORRADOR ? 0.022 : 0.0135)): { o: Obra; forma: Campo } { const forma = volumen(m), W = m.ancho / 2 + 0.06; return { forma, o: { m, piel: pelar(forma, [0, 0.05, -0.08], [W, m.alto + 0.08, m.largo + 0.08], h, true), zonas: [], opaca: vacia(), vidrio: vacia(), adorno: vacia(), letreros: [] } }; }
/** Dónde está la piel mirando desde adelante, desde atrás, desde arriba o desde el costado. */
export const tocar = (f: Campo, m: Medidas) => { const busca = (g: (t: number) => number, a: number, b: number) => { const n = 260; for (let i = 0; i <= n; i++) { let t = mezcla(a, b, i / n); if (g(t) < 0) { let c = mezcla(a, b, (i - 1) / n); for (let k = 0; k < 12; k++) { const q = (t + c) / 2; if (g(q) < 0) t = q; else c = q; } return t; } } return b; }; return { frente: (x: number, y: number) => busca((z) => f(x, y, z), -0.1, m.largo * 0.6), atras: (x: number, y: number) => busca((z) => f(x, y, z), m.largo + 0.1, m.largo * 0.4), arriba: (x: number, z: number) => busca((y) => f(x, y, z), m.alto + 0.15, 0.3), costado: (y: number, z: number) => busca((x) => f(x, y, z), m.ancho / 2 + 0.15, 0.2) }; };
/** Rejilla de barras que sigue la curva de la trompa por dentro de `campo`. */
export function rejilla(o: Obra, z: (x: number, y: number) => number, campo: Plano, x1: number, ys: number[], xs: number[], hondo: number, r = 0.0038, color = '#35363a') {
  const tramo = (p: P2[]) => { let fila: [number, number, number][] = []; const cierra = () => { if (fila.length > 1) tubo(o, fila, r, PLASTICO, color, 'uno', 3, Math.max(2, Math.ceil(fila.length / 3))); fila = []; }; for (const [x, y] of p) if (campo(Math.abs(x), y) < 0.002) fila.push([x, y, z(x, y) + hondo]); else cierra(); cierra(); };
  for (const y of ys) tramo(Array.from({ length: 25 }, (_, i): P2 => [mezcla(-x1, x1, i / 24), y])); for (const x of xs) for (const s of x ? [-1, 1] : [1]) tramo(Array.from({ length: 9 }, (_, i): P2 => [x * s, mezcla(Math.min(...ys), Math.max(...ys), i / 8)]));
}
export const serie = (a: number, b: number, cada: number) => Array.from({ length: Math.floor((b - a) / cada + 1e-6) + 1 }, (_, i) => a + i * cada);

export type Puntas = [number, number, number?][];
/** Un carro en el elevador: guarda la piel y las zonas, y sabe poner las piezas que todos tienen. Las medidas de frente van en (x, y); las de farolas y stops, en metros contados sobre la esquina. */
export class Carro {
  readonly m: Medidas; readonly o: Obra; readonly forma: Campo; readonly toca: ReturnType<typeof tocar>; readonly L: number; private tapa: ((p: Punto) => boolean)[] = [];
  constructor(m: Medidas) { this.m = m; const { o, forma } = obra(m); this.o = o; this.forma = forma; this.L = m.largo; this.toca = tocar(forma, m); }
  delante = (p: Punto) => p.nz < -0.12 && p.z < 1.1 && p.y < 1.05;
  detras = (p: Punto) => p.nz > 0.12 && p.z > this.L - 0.8;
  ver = (f: Plano, d: (p: Punto) => boolean) => (p: Punto) => (d(p) ? f(Math.abs(p.x), p.y) : 0.5);
  planta = (f: Plano, min = 0.3) => (p: Punto) => (p.ny > min ? f(Math.abs(p.x), p.z) : 0.5);
  /** Corta la piel y le asigna material. */
  parche(c: (p: Punto) => number, z: Omit<Zona, 'en'>) { this.o.piel.cortar(c); this.o.zonas.push({ en: (p) => c(p) < 0, ...z }); return c; }
  vidrio(c: (p: Punto) => number, marco = 0.024, color = '#0c0d0f') { this.o.piel.cortar(c); this.o.piel.cortar((p) => (c(p) > 0.4 ? 0.5 : c(p) + marco)); this.o.zonas.push({ en: (p) => c(p) < -marco, fin: VIDRIO, color: '#12191c', hondo: 0.003, vidrio: true }, { en: (p) => c(p) < 0, fin: PINTURA, color }); }
  /** Vidrios de un costado, con la franja negra que los une. */
  costados(ventanas: Puntas[], franja?: Puntas) { for (const v of ventanas) ventana(this.o, adentro(contorno(v))); if (franja) { const c = this.parche(lado(adentro(contorno(franja)), 0.5), { fin: PINTURA, color: '#0d0e10' }); this.tapa.push((p) => c(p) < 0); } }
  /** Boca de la parrilla: hueco oscuro, marco y barras. */
  boca(p: Puntas, [y0, y1]: P2, x1: number, { marco, hondo = 0.045, dy = 0.0165, dx = 0.0235, color }: { marco?: [number, string]; hondo?: number; dy?: number; dx?: number; color?: string } = {}) {
    const f = adentro(contorno(p)), c = this.ver(f, this.delante); this.o.piel.cortar(c); if (marco) this.o.piel.cortar((q) => (c(q) > 0.4 ? 0.5 : c(q) - marco[0])); this.o.zonas.push({ en: (q) => c(q) < 0, fin: PLASTICO, color: '#0a0a0c', hondo, canto: '#1a1b1e' }); if (marco) this.o.zonas.push({ en: (q) => c(q) < marco[0], fin: METAL, color: marco[1], hondo: -0.004 });
    rejilla(this.o, this.toca.frente, f, x1, serie(y0, y1, dy), dx ? serie(0, x1, dx) : [], Math.min(0.018, hondo * 0.4), 0.0038, color);
  }
  /** Farola: fondo cromado, reflectores, direccional y vidrio claro por encima. */
  farola(p: Puntas, focos: [number, number, number][], { dir, hondo = 0.036, fondo = '#a7adb1', borde = '#101113' }: { dir?: (p: Punto) => number; hondo?: number; fondo?: string; borde?: string } = {}) {
    const f = adentro(contorno(p)), c = (q: Punto) => (q.z < 1.2 && q.nz < 0.2 ? f(frente(q), q.y) : 0.5), { piel, zonas } = this.o; piel.cortar(c); piel.cortar((q) => (c(q) > 0.4 ? 0.5 : c(q) + 0.008));
    if (dir) { const d = (q: Punto) => (c(q) < 0.2 ? Math.max(c(q) + 0.008, dir(q)) : 0.5); piel.cortar(d); zonas.push({ en: (q) => d(q) < 0, fin: DIRECCIONAL, color: '#c8a27c', hondo: hondo * 0.8, lente: '#f4f7f8' }); }
    zonas.push({ en: (q) => c(q) < -0.008, fin: METAL, color: fondo, hondo: (q) => hondo * (0.75 + paso(-0.008, -0.05, c(q))), lente: '#f4f7f8' }, { en: (q) => c(q) < 0, fin: PLASTICO, color: borde, hondo: 0.0035 }); this.tapa.push((q) => c(q) < 0);
    for (const [x, y, r] of focos) reflector(this.o, this.forma, x, y, this.toca.frente(x, y), r, hondo * 1.6); return c;
  }
  /** Stop: rojo con relieves, franja clara arriba o abajo y borde negro. */
  stop(p: Puntas, { clara, cada = 0.034, ambar }: { clara?: (p: Punto) => number; cada?: number; ambar?: (p: Punto) => number } = {}) {
    const f = adentro(contorno(p)), atras = cola(this.L), c = (q: Punto) => (q.z > this.L - 1.1 && q.nz > -0.2 ? f(atras(q), q.y) : 0.5), { piel, zonas } = this.o, ys = p.map((q) => q[1]), y0 = Math.min(...ys), y1 = Math.max(...ys); piel.cortar(c); piel.cortar((q) => (c(q) > 0.4 ? 0.5 : c(q) + 0.007));
    for (const [g, fin, color] of [[clara, METAL, '#cfd4d6'], [ambar, DIRECCIONAL, '#d9822a']] as const) if (g) { const d = (q: Punto) => (c(q) < 0.2 ? Math.max(c(q) + 0.007, g(q)) : 0.5); piel.cortar(d); zonas.push({ en: (q) => d(q) < 0, fin, color, hondo: 0.02, lente: fin === METAL ? '#f0f4f5' : '#f3b26a' }); }
    const lineas = serie(y0 + cada * 0.7, y1 - 0.01, cada); for (const y of lineas) piel.junta((q) => (c(q) < -0.012 ? q.y - y : 0.5), 0.0028);
    zonas.push({ en: (q) => c(q) < -0.007 && lineas.some((y) => Math.abs(q.y - y) < 0.0028), fin: STOP, color: '#5c0c0b', hondo: 0.009 }, { en: (q) => c(q) < -0.007, fin: STOP, color: '#b3150f', hondo: 0.0035 }, { en: (q) => c(q) < 0, fin: PLASTICO, color: '#101113', hondo: 0.0035 }); this.tapa.push((q) => c(q) < 0); return c;
  }
  /** Plástico negro de los bajos; las juntas no lo cruzan. */
  bajos(c: (p: Punto) => number, color = '#1c1d1f', sale = 0.004) { this.parche(c, { fin: PLASTICO, color, hondo: (p) => -sale * paso(0, -0.012, c(p)) }); this.tapa.push((p) => c(p) < 0); }
  arcos = (p: Punto) => { const [a, b] = this.m.ejes, r = this.m.llanta.r; return Math.min(Math.hypot(p.z - a, p.y - r), Math.hypot(p.z - b, p.y - r)); };
  puerta(...lineas: P2[][]) { for (const l of lineas) { const c = lado(linea(l), 0.3); junta(this.o, (p) => (this.tapa.some((t) => t(p)) ? 0.5 : c(p))); } }
  junta(c: (p: Punto) => number, ancho?: number, hondo?: number) { junta(this.o, (p) => (this.tapa.some((t) => t(p)) ? 0.5 : c(p)), ancho, hondo); }
  capo(l: P2[], y = 0.62) { const f = linea(l); this.junta((p) => (p.ny > 0.12 && p.z < 1.4 && p.y > y ? f(Math.abs(p.x), p.z) : 0.5)); }
  porton(l: P2[]) { const f = linea(l); this.junta((p) => (this.detras(p) ? f(Math.abs(p.x), p.y) : 0.5)); }
  plumilla(a: P2, b: P2, atras = false) { const s = atras ? 1 : -1, z = atras ? this.toca.atras : this.toca.frente, p = Array.from({ length: 6 }, (_, i): [number, number, number] => { const x = mezcla(a[0], b[0], i / 5), y = mezcla(a[1], b[1], i / 5); return [x, y, z(x, y) + s * 0.013]; }); tubo(this.o, p, 0.0055, PLASTICO, '#0d0e10', 'uno', 5); tubo(this.o, p.slice(1).map(([x, y, q]): [number, number, number] => [x, y + 0.012, q + s * -0.004]), 0.0042, CAUCHO, '#111214', 'uno', 4); }
  /** Espeja el lado derecho y viste todo. */
  cerrar(fin = PROPIA, color = '#ffffff') { this.o.piel.espejo(); this.o.piel.vestir(this.o.zonas, { fin, color }, this.o.opaca, this.o.vidrio); return this; }
}
export type { Letrero }; export { mezcla };
