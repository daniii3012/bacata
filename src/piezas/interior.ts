// Interior: cuartos de verdad detrás de las puertas abiertas, con luz de lámpara horneada en cada pared.
import { CONVERSA, DE_PIE, SENTADO, type Quien } from '../arte/gente.ts';
import { alBorde, dado, PISO, type Casa, type Point, type Ring } from '../mundo/lote.ts';
import { enCeldas } from '../mundo/malla.ts';
import earcut from 'earcut';
import type { Obra } from './cuadra.ts';
import { color, Marco, type Color } from './kit.ts';
import type { Material } from './pintura.ts';

const HONDO = 0.4;
export type Cuarto = { anillo: Ring; piso: number; alto: number; lamparas: [number, number, number][]; paredes: Marco[]; huecos: number[][][] };

/** Luz de lámpara que llega a un punto; la guarda cada vértice. */
const lumbre = (c: Cuarto, u: number, z: number, v: number, fuerza = 1) => Math.min(0.95, c.lamparas.reduce((s, [a, h, b]) => s + (0.8 * fuerza) / (1 + ((u - a) ** 2 + (v - b) ** 2) * 0.42 + (z - h) ** 2 * 0.3), 0));
/** Encoge una planta convexa hacia adentro. */
export function encoger(r: Ring, d: number): Ring { return r.map((p, i) => { const a = r[(i + r.length - 1) % r.length], b = r[(i + 1) % r.length], n = (s: Point, t: Point): Point => { const l = Math.hypot(t[0] - s[0], t[1] - s[1]); return [-(t[1] - s[1]) / l, (t[0] - s[0]) / l]; }, m = n(a, p), k = n(p, b), q = 1 + m[0] * k[0] + m[1] * k[1]; return [p[0] + ((m[0] + k[0]) * d) / q, p[1] + ((m[1] + k[1]) * d) / q]; }); }

export function cuarto(o: Obra, casa: Pick<Casa, 'anillo' | 'piso' | 'lados'>, alto: number, op: { muro: Color; friso?: Color; suelo: Material; tinte: Color; lamparas: Point[]; colgar: number; vigas?: boolean }): Cuarto {
  const { masa } = o, { piso, lados } = casa, anillo = encoger(casa.anillo, HONDO), c: Cuarto = { anillo, piso, alto, lamparas: op.lamparas.map(([u, v]) => [u, piso + op.colgar, v]), paredes: [], huecos: [] };
  const rincon = (u: number, z: number, v: number) => { const d = Math.min(1, alBorde([u, v], anillo).d / 0.7 + 0.35); return (0.34 + 0.3 * Math.min(1, (z - piso) / 0.6)) * d; };
  lados.forEach((l, i) => {
    const k = new Marco(l.a, l.b, piso), a = anillo[i], b = anillo[(i + 1) % anillo.length], x0 = (a[0] - l.a[0]) * k.ux + (a[1] - l.a[1]) * k.uy, x1 = (b[0] - l.a[0]) * k.ux + (b[1] - l.a[1]) * k.uy, huecos = l.vanos.filter((v) => v.z < alto).map((v) => [v.x - v.ancho / 2, v.x + v.ancho / 2, v.z, Math.min(alto, v.z + v.alto)]), orden = (v: number[]) => [...new Set(v.map((x) => Math.round(x * 1000) / 1000))].sort((p, q) => p - q);
    const xs = orden([x0, x1, ...huecos.flatMap((h) => [h[0], h[1]]), ...Array.from({ length: Math.floor((x1 - x0) / 0.9) }, (_, n) => x0 + ((n + 1) * (x1 - x0)) / (Math.floor((x1 - x0) / 0.9) + 1))]).filter((x) => x >= x0 - 1e-3 && x <= x1 + 1e-3), zs = orden([0, 1.05, 1.9, 2.6, alto, ...huecos.flatMap((h) => [h[2], h[3]])]).filter((z) => z >= 0 && z <= alto + 0.002);
    for (let m = 1; m < xs.length; m++) for (let n = 1; n < zs.length; n++) {
      const cx = (xs[m] + xs[m - 1]) / 2, cz = (zs[n] + zs[n - 1]) / 2; if (huecos.some((h) => cx > h[0] && cx < h[1] && cz > h[2] && cz < h[3])) continue; const q = [[xs[m], zs[n - 1]], [xs[m - 1], zs[n - 1]], [xs[m - 1], zs[n]], [xs[m], zs[n]]], P = q.map(([x, z]) => k.p(x, z, -HONDO)); const bajo = op.friso && cz < 1.05;
      masa.cara(P, 'panete', bajo ? op.friso! : op.muro, { uv: q, ao: P.map((p) => rincon(p[0], p[1], -p[2]) + 0.12), luz: P.map((p) => lumbre(c, p[0], p[1], -p[2], 0.8)), canto: 0.12, suerte: 0.3 + i * 0.13 });
    }
    // Umbral y guardaescoba.
    for (const v of l.vanos) if (v.clase === 'puerta' && v.z < 0.3) masa.caja(k, [v.x, 0.012, -HONDO / 2], [v.ancho, 0.03, HONDO + 0.06], 'piedra', color('#d8cbb6'), { ao: 0.7 });
    c.paredes.push(k); c.huecos.push(huecos);
  });
  const plano = anillo.flat(), ind = earcut(plano, undefined, 2);
  for (const arriba of [false, true]) for (let i = 0; i < ind.length; i += 3) enCeldas([0, 1, 2].flatMap((t) => [plano[ind[i + t] * 2], plano[ind[i + t] * 2 + 1]]), 0, 0, 1, (cel) => {
    let t: Ring = Array.from({ length: cel.length / 2 }, (_, k) => [cel[k * 2], cel[k * 2 + 1]] as Point), area = 0; t.forEach((p, k) => { const s = t[(k + 1) % t.length]; area += p[0] * s[1] - s[0] * p[1]; }); if (Math.abs(area) < 1e-4) return; if (area > 0 === arriba) t = [...t].reverse(); const z = piso + (arriba ? alto : 0.03);
    masa.cara(t.map((p) => [p[0], z, -p[1]]), arriba ? 'madera' : op.suelo, arriba ? color('#d9b083') : op.tinte, { uv: t, normal: [0, arriba ? -1 : 1, 0], ao: t.map((p) => rincon(p[0], z + 0.5, p[1])), luz: t.map((p) => lumbre(c, p[0], z, p[1], arriba ? 0.6 : 0.85)) });
  });
  if (op.vigas !== false) { const us = anillo.map((p) => p[0]), vs = anillo.map((p) => p[1]), [u0, u1, v0, v1] = [Math.min(...us), Math.max(...us), Math.min(...vs), Math.max(...vs)], n = Math.round((u1 - u0) / 0.95); for (let i = 0; i < n; i++) { const u = u0 + ((i + 0.5) * (u1 - u0)) / n; masa.caja(new Marco([u, v0], [u, v1], piso), [(v1 - v0) / 2, alto - 0.09, 0], [v1 - v0, 0.18, 0.15], 'madera', color('#7a5a40'), { ao: 0.45, luz: 0.16, canto: 0.25 }); } }
  for (const [u, z, v] of c.lamparas) { if (piso + alto - z > 0.95) masa.caja(new Marco([u - 0.5, v], [u + 0.5, v], z), [0.5, (0.9 + piso + alto - z) / 2, 0], [0.012, piso + alto - z - 0.9, 0.012], 'liso', color('#241d18')); o.reparto.poner('lampara', new Marco([u - 0.5, v], [u + 0.5, v], z).m(0.5, 0.9), { luz: 0.55 }); o.faroles.push([u, z - 0.05, v, 0.34, true]); }
  o.techos.push({ anillo: casa.anillo, z: piso + alto }); return c;
}

/** Pone un mueble de pie dentro del cuarto. `mira` es el punto hacia el que da el frente. */
export function mueble(o: Obra, c: Cuarto, pieza: string, u: number, v: number, giro: number, { radio = 0, z = 0, a, luz, suerte = 0.5, escala = 1 }: { radio?: number; z?: number; a?: Color; luz?: number; suerte?: number; escala?: number } = {}) {
  o.reparto.poner(pieza, new Marco([u, v], [u + Math.cos(giro), v + Math.sin(giro)], c.piso + 0.03).m(0, z, 0, { escala: [escala, escala, escala] }), { a, luz: luz ?? lumbre(c, u, c.piso + z + 0.7, v) * 0.55, suerte }); if (radio) o.fijos.push([u, v, radio]);
}
/** Arrima piezas a una pared por dentro: `x` corre por la pared. */
export function arrimar(o: Obra, c: Cuarto, pared: number, pieza: string, x: number, { radio = 0, z = 0, a, f = 0 }: { radio?: number; z?: number; a?: Color; f?: number } = {}) {
  const k = c.paredes[pared], p = k.planta(x, -HONDO - 0.01 - f); mueble(o, c, pieza, p[0], p[1], Math.atan2(-k.uy, -k.ux), { z, a }); if (radio) { const q = k.planta(x, -HONDO - 0.2 - f); o.fijos.push([q[0], q[1], radio]); }
}
/** Lámina pegada a la pared por dentro. */
export function cuadro(o: Obra, c: Cuarto, pared: number, lamina: string, x: number, z: number, w: number, h: number, marco = true) {
  const k = c.paredes[pared], f = -HONDO - 0.035, [u0, v0, u1, v1] = o.laminas.get(lamina)!; o.masa.cara([k.p(x + w / 2, z, f), k.p(x - w / 2, z, f), k.p(x - w / 2, z + h, f), k.p(x + w / 2, z + h, f)], 'impreso', [1, 1, 1], { uv: [[u0, v0], [u1, v0], [u1, v1], [u0, v1]], ao: 0.6, luz: 0.4, canto: 0 });
  if (marco) for (const [cx, cz, a, b] of [[x, z - 0.02, w + 0.08, 0.045], [x, z + h + 0.02, w + 0.08, 0.045], [x - w / 2 - 0.02, z + h / 2, 0.045, h], [x + w / 2 + 0.02, z + h / 2, 0.045, h]]) o.masa.caja(k, [cx, cz, -HONDO - 0.02], [a, b, 0.045], 'madera', color('#8a6444'), { ao: 0.6, luz: 0.25 });
}

const libreDe = (c: Cuarto, pared: number, x: number, w: number, z0: number, z1: number) => !c.huecos[pared].some((h) => h[0] < x + w / 2 + 0.05 && h[1] > x - w / 2 - 0.05 && h[2] < z1 && h[3] > z0);
/** Llena una pared con estantes donde no haya puerta ni ventana. */
function estantes(o: Obra, c: Cuarto, pared: number, pieza: string) { const l = c.paredes[pared].largo; for (let x = HONDO + 0.86; x < l - HONDO - 0.8; x += 1.68) if (libreDe(c, pared, x, 1.6, 0, 2.2)) { arrimar(o, c, pared, pieza, x); for (const d of [-0.5, 0, 0.5]) { const q = c.paredes[pared].planta(x + d, -HONDO - 0.18); o.fijos.push([q[0], q[1], 0.26]); } } }
function mesita(o: Obra, c: Cuarto, u: number, v: number, asiento: string, n: number, azar: () => number) { mueble(o, c, 'mesa', u, v, azar() * 6, { radio: 0.42 }); const a0 = azar() * 6; for (let i = 0; i < n; i++) { const a = a0 + (i / n) * Math.PI * 2 + (azar() - 0.5) * 0.3, r = 0.72 + azar() * 0.1; mueble(o, c, asiento, u + Math.cos(a) * r, v + Math.sin(a) * r, a + Math.PI / 2 + Math.PI + (azar() - 0.5) * 0.4, { radio: 0.17 }); if (azar() < 0.5) o.gente.push({ p: [u + Math.cos(a) * r, v + Math.sin(a) * r], mira: [u, v], quien: (['estudiante', 'universitaria', 'artista', 'universitaria'] as Quien[])[Math.floor(azar() * 4)], pose: SENTADO, z: c.piso + 0.56 - 0.92 }); } }

/** Amuebla según el oficio de la casa. */
export function amoblar(o: Obra, casa: Casa) {
  const { lote } = casa, azar = dado(`adentro ${lote.id}`), alto = lote.pisos > 1 ? PISO - 0.22 : casa.alto - 0.12, us = casa.anillo.map((p) => p[0]), vs = casa.anillo.map((p) => p[1]), [u0, u1, v0, v1] = [Math.min(...us) + HONDO, Math.max(...us) - HONDO, Math.min(...vs) + HONDO, Math.max(...vs) - HONDO], w = u1 - u0, h = v1 - v0, en = (a: number, b: number): Point => [u0 + w * a, v0 + h * b];
  const atiende = (p: Point, mira: Point, quien: Quien, pose = CONVERSA) => o.gente.push({ p, mira, quien, pose, z: casa.piso + 0.02 }), suena = (tipo: 'voces' | 'tiple', p: Point, fuerza: number) => o.sonidos.push({ tipo, p, z: casa.piso + 1.4, alcance: 24, fuerza });
  if (lote.uso === 'chicheria') {
    atiende(en(0.13, 0.5), en(0.6, 0.5), 'abuelo'); atiende(en(0.4, 0.42), en(0.13, 0.5), 'artista', DE_PIE); suena('voces', en(0.6, 0.5), 0.75); suena('tiple', en(0.85, 0.85), 1.1);
    // La barra al fondo, las moyas de barro a la vista y mesas camino de la puerta.
    const c = cuarto(o, casa, alto, { muro: color('#e9c98f'), friso: color('#7c2a1d'), suelo: 'laja', tinte: color('#e8d8bf'), lamparas: [en(0.2, 0.5), en(0.52, 0.27), en(0.52, 0.75), en(0.84, 0.5)], colgar: 2.3 });
    for (const y of [0.32, 0.68]) mueble(o, c, 'mostrador', ...en(0.27, y), Math.PI / 2, { a: color('#1f5a50') }); for (let y = 0.1; y < 0.95; y += 0.09) o.fijos.push([...en(0.27, y), 0.36]);
    estantes(o, c, 3, 'estante'); for (let i = 0; i < 4; i++) mueble(o, c, 'moya', u1 - 0.75 - i * 0.92, v1 - 0.55, azar() * 6, { radio: 0.42, suerte: azar() }); mueble(o, c, 'barril', u0 + 2.9, v0 + 0.5, 0, { radio: 0.32 }); mueble(o, c, 'guacales', u0 + 4, v0 + 0.1, Math.PI, { radio: 0.4 });
    for (const [a, b] of [[0.5, 0.28], [0.52, 0.66], [0.76, 0.3], [0.77, 0.66]]) mesita(o, c, ...en(a, b), 'butaco', 4, azar); mueble(o, c, 'mucura', ...en(0.26, 0.5), 1, { z: 1.06 });
    cuadro(o, c, 3, 'menu-chicheria', h / 2 + HONDO, 2.3, 0.62, 0.62 * 1.34 * 0.6, false); cuadro(o, c, 2, 'cartel-chicha', 3.2, 1.35, 0.8, 1.08); cuadro(o, c, 2, 'cartel-cuentos', 4.5, 1.45, 0.7, 0.95);
  } else if (lote.uso === 'cafe') {
    atiende(en(0.5, 0.84), en(0.5, 0.2), 'universitaria'); atiende(en(0.45, 0.52), en(0.5, 0.84), 'oficinista', DE_PIE); suena('voces', en(0.5, 0.4), 0.55);
    const c = cuarto(o, casa, alto, { muro: color('#f0e2c4'), friso: color('#2d6b60'), suelo: 'tablon', tinte: color('#e6c9a4'), lamparas: [en(0.18, 0.35), en(0.5, 0.35), en(0.82, 0.35), en(0.35, 0.78), en(0.7, 0.78)], colgar: 2.25 });
    for (const x of [0.38, 0.62]) mueble(o, c, 'mostrador', ...en(x, 0.7), Math.PI, { a: color('#2f4a63') }); for (let x = 0.27; x < 0.75; x += 0.07) o.fijos.push([...en(x, 0.7), 0.36]);
    estantes(o, c, 2, 'estante'); for (const [a, b] of [[0.14, 0.3], [0.33, 0.22], [0.68, 0.22], [0.87, 0.3], [0.9, 0.72]]) mesita(o, c, ...en(a, b), 'silla', 3, azar); mueble(o, c, 'canasto', ...en(0.32, 0.7), 0.3, { z: 1.06 }); mueble(o, c, 'gato', ...en(0.68, 0.71), 2.6, { z: 1.06 }); mueble(o, c, 'macetas', u0 + 0.7, v1 - 0.6, 0, { radio: 0.4 });
    cuadro(o, c, 1, 'menu-cafe', h / 2, 1.3, 0.95, 1.28); cuadro(o, c, 3, 'cartel-cafe', h * 0.4, 1.4, 0.8, 1.08); cuadro(o, c, 3, 'copeton', h * 0.72, 1.6, 1.7, 0.74);
  } else {
    atiende(en(0.5, 0.72), en(0.5, 0.1), 'senora'); atiende(en(0.16, 0.6), en(0.05, 0.6), 'estudiante', CONVERSA);
    const c = cuarto(o, casa, alto, { muro: color('#dfe0cf'), friso: color('#28406b'), suelo: 'tablon', tinte: color('#c9a274'), lamparas: [en(0.2, 0.5), en(0.5, 0.5), en(0.8, 0.5)], colgar: 2.35 });
    for (const p of [0, 1, 3]) estantes(o, c, p, 'estante_libros'); for (const x of [0.3, 0.68]) { mueble(o, c, 'mostrador', ...en(x, 0.48), Math.PI, { a: color('#7c2a1d') }); mueble(o, c, 'libros', ...en(x, 0.48), 0.1, { z: 1.06 }); mueble(o, c, 'libros', ...en(x + 0.05, 0.46), 3.2, { z: 1.06, suerte: 0.8 }); for (const d of [-0.09, -0.03, 0.03, 0.09]) o.fijos.push([...en(x + d, 0.48), 0.36]); }
    mueble(o, c, 'silla', ...en(0.09, 0.3), 1.9, { radio: 0.25 }); mueble(o, c, 'silla', ...en(0.92, 0.4), 4.4, { radio: 0.25 }); mueble(o, c, 'gato', ...en(0.36, 0.46), 0.4, { z: 1.06 }); cuadro(o, c, 2, 'menu-libros', w * 0.13, 1.3, 0.75, 1.0); cuadro(o, c, 2, 'cartel-libros', w * 0.94, 1.35, 0.72, 0.97);
  }
}
