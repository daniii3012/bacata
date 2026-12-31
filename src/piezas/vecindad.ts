// Vecindad: levanta las casas de barrio con muro de verdad, placa volada, rejas, tienda y terraza vivida.
import earcut from 'earcut';
import { DE_PIE, type Quien } from '../arte/gente.ts';
import { desplazar, HUECOS, PLACA, type Casa, type Lado, type Muro, type Vano } from '../mundo/barrio.ts';
import { dado, type Point, type Ring } from '../mundo/lote.ts';
import { boxOf } from '../mundo/malla.ts';
import type { Taller } from './cuadra.ts';
import { color, Marco, type Color, type Masa } from './kit.ts';
import { lamina } from './lugar.ts';

type P3 = [number, number, number];
const BLANCO: Color = [1, 1, 1], CEMENTO = color('#ddd2bc'), PISO_TERRAZA = color('#cbbfa9'), MADERO = color('#8a6a4a'), CREMA = color('#efe3c8'), TEJAS = ['#d9a184', '#c98f74', '#e0ad8c'], TOLDOS = ['#b23c2c', '#2b6b52', '#d09a34', '#2f5f8f', '#e8dcc0'];
const tinteDe = (m: Muro): Color => (typeof m.tinte === 'string' ? color(m.tinte) : m.tinte), por = (c: Color, k: number): Color => [c[0] * k, c[1] * k, c[2] * k];
/** Alcance de cada pieza: las rejas menudas se sueltan pronto y lo que hace silueta aguanta más. */
export const ALCANCES: Record<string, { cerca: number; lejos: number; sombra?: boolean }> = {
  ...Object.fromEntries(['ventana', 'ventana_corrediza', 'ventana_larga', 'puerta', 'puerta_reja', 'garaje', 'persiana'].map((n) => [`bar_${n}`, { cerca: 17, lejos: 95, sombra: false }])),
  ...Object.fromEntries(['reja_rombos', 'reja_volutas', 'reja_sol', 'reja_volada', 'reja_larga'].map((n) => [`bar_${n}`, { cerca: 15, lejos: 62 }])),
  bar_tienda: { cerca: 20, lejos: 95 }, bar_zocalo: { cerca: 14, lejos: 70, sombra: false }, bar_contadores: { cerca: 13, lejos: 48, sombra: false }, bar_umbral: { cerca: 14, lejos: 70 }, bar_bajante: { cerca: 13, lejos: 60, sombra: false }, bar_acometida: { cerca: 13, lejos: 70, sombra: false }, bar_balcon: { cerca: 18, lejos: 110 }, bar_calado: { cerca: 20, lejos: 105 }, bar_varillas: { cerca: 15, lejos: 85, sombra: false }, bar_tanque: { cerca: 18, lejos: 150 }, bar_ropa: { cerca: 16, lejos: 90 }, bar_cubierta: { cerca: 18, lejos: 130 }, bar_antena: { cerca: 14, lejos: 75, sombra: false }, bar_lavadero: { cerca: 14, lejos: 60 }, bar_toldo: { cerca: 18, lejos: 100 },
};

/** Un piso de muro entre `z0` y `z1` con sus huecos. Detrás de cada pieza queda un fondo para cuando ella se apaga. */
function pared(m: Masa, k: Marco, z0: number, z1: number, vanos: Vano[], ao: (x: number, z: number) => number, muro: Muro, suerte: number, pintura: Color) {
  const c = tinteDe(muro), mat = muro.mat, quiebre = z0 + 0.95 < z1 - 0.5 ? z0 + 0.95 : z1, su = mat === 'panete' ? 0.3 : 0.5, canto = mat === 'panete' ? 0.06 : 0.08;
  const pon = (x: number, y: number, s: number, t: number) => { if (y - x < 0.01 || t - s < 0.01) return; const n = Math.max(1, Math.ceil((y - x) / 4.5)); for (let i = 0; i < n; i++) { const a = x + ((y - x) * i) / n, b = x + ((y - x) * (i + 1)) / n; m.cara([k.p(a, s), k.p(b, s), k.p(b, t), k.p(a, t)], mat, c, { uv: [[a, s], [b, s], [b, t], [a, t]].map(([u, v]) => [u + suerte * 9, v]), ao: [ao(a, s), ao(b, s), ao(b, t), ao(a, t)], canto, suerte: su }); } };
  const P = (x: number, y: number, s: number, t: number) => { if (s < quiebre && t > quiebre) { pon(x, y, s, quiebre); pon(x, y, quiebre, t); } else pon(x, y, s, t); };
  let x = 0; for (const v of [...vanos].sort((p, q) => p.x - q.x)) {
    const a = v.x - v.ancho / 2, b = v.x + v.ancho / 2, s = v.z, t = v.z + v.alto, h = -v.hondo, tienda = v.pieza === 'bar_tienda', jamba = tienda ? CREMA : mat === 'panete' ? por(c, 0.9) : CEMENTO, o = { ao: [0.85, 0.45, 0.45, 0.85], suerte: 0.3, ...(tienda ? { luz: 0.1 } : {}) }; P(x, a, z0, z1); P(a, b, z0, s); P(a, b, t, z1); x = b;
    m.cara([k.p(a, s), k.p(a, s, h), k.p(a, t, h), k.p(a, t)], 'panete', jamba, o).cara([k.p(b, s, h), k.p(b, s), k.p(b, t), k.p(b, t, h)], 'panete', jamba, { ...o, ao: [0.45, 0.85, 0.85, 0.45] }).cara([k.p(a, t), k.p(a, t, h), k.p(b, t, h), k.p(b, t)], 'panete', jamba, { ...o, ao: 0.45 }).cara([k.p(a, s, h), k.p(a, s), k.p(b, s), k.p(b, s, h)], tienda ? 'laja' : 'concreto', jamba, { ...o, ao: 0.75 });
    const fondo: P3[] = [k.p(a, s, h), k.p(b, s, h), k.p(b, t, h), k.p(a, t, h)];
    if (v.pieza.startsWith('bar_ventana')) { const w = v.ancho * 0.5; m.cara(fondo, 'vidrio', BLANCO, { uv: [[0.5 - w * 0.64, 0], [0.5 + w * 0.64, 0], [0.5 + w * 0.64, v.alto], [0.5 - w * 0.64, v.alto]], suerte: ((v.x * 0.37 + v.z * 0.29 + suerte) % 1) / 3.7 }); } else m.cara(fondo, tienda ? 'panete' : 'esmalte', tienda ? CREMA : por(pintura, 0.8), { ao: tienda ? 0.6 : 0.7, luz: tienda ? 0.12 : 0, suerte });
  }
  P(x, k.largo, z0, z1);
}

/** Un faldón de teja: hileras acanaladas que suben del alero y se cortan contra las limatesas. */
function canales(m: Masa, f: P3[], tono: Color) {
  const [a, b] = f, dx = b[0] - a[0], dz = b[2] - a[2], l = Math.hypot(dx, dz), U = [dx / l, 0, dz / l], resta = (p: P3): P3 => [p[0] - a[0], p[1] - a[1], p[2] - a[2]], c = resta(f[2]), cu = c[0] * U[0] + c[2] * U[2], V0 = [c[0] - U[0] * cu, c[1], c[2] - U[2] * cu], h = Math.hypot(...V0), V = V0.map((v) => v / h), N = [U[1] * V[2] - U[2] * V[1], U[2] * V[0] - U[0] * V[2], U[0] * V[1] - U[1] * V[0]], s = N[1] < 0 ? -1 : 1;
  const corte = [[0, 0], ...f.slice(2).reverse().map((p) => { const q = resta(p); return [q[0] * U[0] + q[2] * U[2], q[0] * V[0] + q[1] * V[1] + q[2] * V[2]]; }), [l, 0]]; if (corte.some((p, i) => i && p[0] < corte[i - 1][0] - 1e-6)) { m.cara(f, 'teja', tono, { ao: 0.95, suerte: 0.45 }); return; }
  const tope = (u: number) => { for (let i = 1; i < corte.length; i++) if (u <= corte[i][0] || i === corte.length - 1) { const [p, q] = [corte[i - 1], corte[i]], w = q[0] - p[0]; return w < 1e-6 ? q[1] : p[1] + ((q[1] - p[1]) * Math.max(0, Math.min(w, u - p[0]))) / w; } return 0; }, P = (u: number, v: number, d: number): P3 => [0, 1, 2].map((i) => a[i] + U[i] * u + V[i] * v + N[i] * s * d) as P3;
  const n = Math.max(2, Math.round(l / 0.27)), w = l / n; for (let i = 0; i < n; i++) { const x = i * w, y = x + w / 2, z = x + w, k = 0.9 + ((i * 0.618) % 1) * 0.2, c2: Color = [tono[0] * k, tono[1] * k, tono[2] * k], o = { suerte: 0.35 + ((i * 0.37) % 1) * 0.25, canto: 0.12 }; m.cara([P(x, 0, 0), P(y, 0, 0.085), P(y, tope(y), 0.085), P(x, tope(x), 0)], 'teja', c2, { ...o, ao: [0.6, 1, 1, 0.6] }).cara([P(y, 0, 0.085), P(z, 0, 0), P(z, tope(z), 0), P(y, tope(y), 0.085)], 'teja', c2, { ...o, ao: [1, 0.6, 0.6, 1] }); }
}
/** Techo de teja a cuatro aguas con el mismo quiebre del volumen lejano, alero de madera y caballete. */
function tejado(m: Masa, ring: Ring, z: number, tono: Color) {
  const cx = ring.reduce((s, p) => s + p[0], 0) / ring.length, cy = ring.reduce((s, p) => s + p[1], 0) / ring.length, alcance = Math.min(...ring.map((p) => Math.hypot(p[0] - cx, p[1] - cy))), e = 1 + 0.62 / alcance, r = ring.map((p): Point => [cx + (p[0] - cx) * e, cy + (p[1] - cy) * e]), b = boxOf(r), sube = (b.width / 2) * 0.42, medio = Math.max(0, (b.length - b.width * 0.8) / 2);
  const cima = [-medio, medio].map((d): P3 => [b.center[0] + b.long[0] * d, z + sube, -(b.center[1] + b.long[1] * d)]), lado = (p: Point) => ((p[0] - b.center[0]) * b.long[0] + (p[1] - b.center[1]) * b.long[1] < 0 ? 0 : 1);
  r.forEach((p, i) => { const q = r[(i + 1) % r.length], u = lado(p), v = lado(q), P = (s: Point, y: number): P3 => [s[0], y, -s[1]]; canales(m, u === v ? [P(p, z), P(q, z), cima[u]] : [P(p, z), P(q, z), cima[v], cima[u]], tono); m.cara([P(p, z - 0.13), P(q, z - 0.13), P(q, z), P(p, z)], 'madera', MADERO, { ao: 0.8, canto: 0.4 });
    // Limatesas y caballete: un lomo de teja boca abajo.
    const w = 0.1, sobre = (s: P3, t: P3) => { const dx = t[0] - s[0], dz = t[2] - s[2], l = Math.hypot(dx, dz) || 1, nx = (-dz / l) * w, nz = (dx / l) * w; for (const g of [-1, 1]) m.cara([[s[0] + nx * g, s[1] - 0.01, s[2] + nz * g], [t[0] + nx * g, t[1] - 0.01, t[2] + nz * g], [t[0], t[1] + 0.09, t[2]], [s[0], s[1] + 0.09, s[2]]], 'teja', por(tono, 0.86), { ao: 1, suerte: 0.2, canto: 0.5 }); }; sobre(P(p, z), cima[u]); if (!i && medio > 0) sobre(cima[0], cima[1]); });
  cara(m, r, z - 0.13, 'madera', por(MADERO, 0.7), 0.5, -1);
}
function cara(m: Masa, r: Ring, z: number, mat: Parameters<Masa['cara']>[1], c: Color, ao: number, arriba = 1) { const plano = r.flat(), ind = earcut(plano); for (let i = 0; i < ind.length; i += 3) m.cara([0, 1, 2].map((q): P3 => [plano[ind[i + q] * 2], z, -plano[ind[i + q] * 2 + 1]]), mat, c, { ao, normal: [0, arriba, 0] }); }

const COMPRAN: Quien[] = ['senora', 'abuelo', 'estudiante', 'universitaria'];
export function* levantarBarrio(o: Taller, c: Casa): Generator<void> {
  const { masa: m } = o, azar = dado(`vecindad ${c.id}`), pintura = color(c.pintura), tono = { a: pintura }, marco = (l: Lado) => new Marco(l.a, l.b, c.piso), arriba = c.plantas[c.plantas.length - 1], n = arriba.anillo.length, terraza = c.remate !== 'teja' && c.remate !== 'lamina';
  for (const p of c.plantas) {
    for (const l of p.lados) {
      if (l.largo < 0.05) continue; const k = marco(l), bajo = (x: number) => o.suelo(...k.planta(x, 0.4)) - c.piso, pie = Math.min(...[0, 0.25, 0.5, 0.75, 1].map((u) => bajo(u * l.largo))) - 0.35, z0 = p === c.plantas[0] ? pie : Math.max(p.z0, pie); if (l.clase === 'medianera') { /* La culata va de un solo paño, sin vanos. */ if (p.nivel === 0 || (p.nivel === 1 && c.plantas.length > 1)) pared(m, k, p.nivel ? p.z0 - PLACA : pie, p.nivel ? c.alto : p.z1, [], () => 0.9, c.culata, c.semilla, pintura); continue; } if (p.z1 - z0 < 0.05) continue;
      const cubre = p.nivel === 0 && l.clase === 'calle' ? c.vuelo * 0.7 : 0.08; pared(m, k, z0, p.z1, l.vanos.filter((v) => v.z > z0 - 0.02), (x, z) => Math.min(1, 0.5 + Math.max(0, z - bajo(x)) * 0.42) * (1 - cubre * Math.max(0, Math.min(1, (z - p.z1 + 1.1) / 1.1))), l.clase === 'patio' ? c.culata : p.muro, c.semilla, pintura);
      for (const v of l.vanos) { if (v.z <= z0 - 0.02) continue; o.reparto.poner(v.pieza, k.m(v.x, v.z), { ...tono, suerte: azar(), luz: v.pieza === 'bar_tienda' ? 0.5 : 0 }); if (v.reja) o.reparto.poner(v.reja, k.m(v.x, v.z), { ...tono, suerte: azar() }); }
    }
    yield;
  }
  // Placas de concreto: sobresalen un poco del muro y la primera carga el voladizo.
  const abajo = c.plantas.find((p) => !p.nivel)!.anillo, sale = (r: Ring, d: number) => desplazar(r, arriba.lados.map((l) => (l.clase === 'calle' ? d : l.clase === 'patio' ? 0.03 : 0)));
  const borde = sale(arriba.anillo, 0.07); for (let j = 1; j <= c.pisos; j++) {
    if (j === c.pisos && !terraza) break; const z = c.piso + j * c.h, t = z - PLACA, debajo = j === 1 ? abajo : arriba.anillo, P = (q: Point, y: number): P3 => [q[0], y, -q[1]], su = (c.semilla * 7 + j * 0.31) % 1;
    arriba.lados.forEach((l, i) => { if (l.clase === 'medianera') return; const h = (i + 1) % n, a = borde[i], b = borde[h]; m.cara([P(a, t), P(b, t), P(b, z), P(a, z)], 'concreto', CEMENTO, { ao: [0.75, 0.75, 1, 1], canto: 0.45, suerte: su }).cara([P(debajo[i], t), P(debajo[h], t), P(b, t), P(a, t)], 'concreto', CEMENTO, { ao: j === 1 && c.vuelo ? [0.35, 0.35, 0.7, 0.7] : 0.5, suerte: su }); if (j < c.pisos) m.cara([P(a, z), P(b, z), P(arriba.anillo[h], z), P(arriba.anillo[i], z)], 'concreto', CEMENTO, { ao: 0.8, suerte: su }); });
  }
  yield;
  if (terraza) {
    cara(m, borde, c.piso + c.alto, 'concreto', PISO_TERRAZA, 0.92);
    for (const [i, l] of arriba.lados.entries()) {
      if (l.largo < 0.6) continue; const k = marco(l), bloque = c.remate === 'varillas' || l.clase === 'medianera', mat = bloque ? c.culata.mat : arriba.muro.mat, tinte = tinteDe(bloque ? c.culata : arriba.muro), H = l.clase === 'medianera' ? 0.5 : c.remate === 'varillas' ? ((c.semilla * 13 + i * 0.37) % 1 < 0.45 ? 0.42 : 0) : c.remate === 'calado' && l.clase === 'calle' && l.largo > 1.6 ? 0 : 0.88;
      if (H) { m.caja(k, [l.largo / 2, c.alto + H / 2, -0.08], [l.largo, H, 0.15], mat, tinte, { ao: 0.95, canto: 0.05, suerte: 0.5 }); if (H > 0.6) m.caja(k, [l.largo / 2, c.alto + H + 0.035, -0.08], [l.largo + 0.06, 0.07, 0.22], 'concreto', CEMENTO, { canto: 0.4, suerte: c.semilla }); }
      else if (c.remate === 'calado') { const c2 = Math.max(1, Math.round((l.largo - 0.24) / 1.5)), w = (l.largo - 0.24) / c2; for (let j = 0; j < c2; j++) o.reparto.poner('bar_calado', k.m(0.12 + (j + 0.5) * w, c.alto, 0, { escala: [w / 1.5, 1, 1] }), { suerte: azar() }); for (const x of [0.07, l.largo - 0.07]) m.caja(k, [x, c.alto + 0.48, -0.08], [0.16, 0.96, 0.2], 'concreto', CEMENTO, { canto: 0.5 }); }
    }
    if (c.cuarto) { const f = arriba.lados[c.principal], u = [(f.b[0] - f.a[0]) / f.largo, (f.b[1] - f.a[1]) / f.largo], { p, r } = c.cuarto, k = new Marco([p[0] - u[0] * r, p[1] - u[1] * r], [p[0] + u[0] * r, p[1] + u[1] * r], c.piso + c.alto); m.caja(k, [r, 1.12, 0], [r * 2, 2.24, r * 2], c.culata.mat, tinteDe(c.culata), { ao: 0.92, canto: 0.06, suerte: 0.5 }).caja(k, [r, 2.29, 0], [r * 2 + 0.3, 0.1, r * 2 + 0.3], 'concreto', CEMENTO, { canto: 0.4 }).cara([k.p(r - 0.4, 0.02, r + 0.02), k.p(r + 0.4, 0.02, r + 0.02), k.p(r + 0.4, 1.98, r + 0.02), k.p(r - 0.4, 1.98, r + 0.02)], 'esmalte', por(pintura, 0.8), { ao: 0.85, canto: 0.2 }); }
  } else if (c.remate === 'teja') tejado(m, arriba.anillo, c.piso + c.alto - 0.12, color(TEJAS[Math.floor(azar() * 3)]));
  else {
    // Tejas de zinc a un agua, pisadas con bloques, y el muro que las alcanza.
    const f = arriba.lados[c.principal], u = [(f.b[0] - f.a[0]) / f.largo, (f.b[1] - f.a[1]) / f.largo], hondo = (p: Point) => -((p[0] - f.a[0]) * u[1] - (p[1] - f.a[1]) * u[0]), total = Math.max(...arriba.anillo.map(hondo)), z = (p: Point) => c.piso + c.alto + 0.62 - 0.46 * (hondo(p) / total), r = desplazar(arriba.anillo, arriba.lados.map((l) => (l.clase === 'calle' ? 0.38 : l.clase === 'patio' ? 0.24 : 0))), P = (p: Point, d = 0): P3 => [p[0], z(p) + d, -p[1]], muro = c.culata;
    m.cara(r.map((p) => P(p)), 'lamina', color(azar() < 0.5 ? '#e4e2dc' : '#cbb8a4'), { ao: 0.95, suerte: azar() }); arriba.anillo.forEach((p, i) => { const q = arriba.anillo[(i + 1) % n], base = c.piso + c.alto; m.cara([[p[0], base, -p[1]], [q[0], base, -q[1]], P(q, -0.03), P(p, -0.03)], muro.mat, tinteDe(muro), { ao: [0.9, 0.9, 0.55, 0.55], canto: 0.06, suerte: 0.5 }); });
    const k = marco(f); for (let i = 0; i < 5; i++) { const x = (0.12 + azar() * 0.76) * f.largo, d = -(0.1 + azar() * 0.8) * total, p = k.planta(x, d); m.caja(k, [x, z(p) - c.piso + 0.07, d], [0.33, 0.13, 0.2], 'bloque', CREMA, { canto: 0.4 }); }
  }
  yield;
  if (c.patio) { const { lado, hondo, z0, z1, suelo } = c.patio, l = c.plantas.find((p) => !p.nivel)!.lados[lado], k = marco(l), medio = (z0 + z1) / 2, alto = z1 - z0, t = tinteDe(c.culata), op = { ao: 0.9, canto: 0.05, suerte: 0.5 }; for (const [x, f, w, d] of [[0.075, hondo / 2, 0.14, hondo], [l.largo - 0.075, hondo / 2, 0.14, hondo], [l.largo / 2, hondo - 0.075, l.largo - 0.3, 0.14]]) m.caja(k, [x, medio, f], [w, alto, d], c.culata.mat, t, op);
    const q = (i: number, j: number) => k.p((l.largo * i) / 3, suelo[j][i] + 0.045, (hondo * j) / 3); for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) m.cara([q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)], 'concreto', PISO_TERRAZA, { ao: 0.85, suerte: 0.5 }); }
  for (const q of c.cosas) { const l = c.plantas.find((p) => p.nivel === q.nivel)!.lados[q.lado]; o.reparto.poner(q.pieza, marco(l).m(q.x, q.z, q.f, { giro: q.giro ?? 0, escala: q.escala }), { a: q.pieza === 'bar_toldo' ? color(TOLDOS[Math.floor(azar() * TOLDOS.length)]) : q.pieza.startsWith('bar_') ? pintura : BLANCO, suerte: azar() }); }
  const frente = c.plantas.find((p) => !p.nivel)!.lados[c.principal];
  if (c.aviso) { const k = marco(c.pisos > 1 ? c.plantas.find((p) => p.nivel === 1)!.lados[c.principal] : frente), { x, z, n: cual } = c.aviso; m.caja(k, [x, z, 0.035], [2.36, 0.68, 0.07], 'esmalte', pintura, { canto: 0.2 }); lamina(o, k, `barrio-${cual}`, [x, z, 0.075], 2.26, 0.625, 0.3); }
  if (c.tienda) {
    const k = marco(frente), { x, z } = c.tienda, p = k.planta(x, -0.58), q = k.planta(x + (azar() - 0.5) * 0.9, 1.05); o.faroles.push([p[0], c.piso + z + 2.06, p[1], 0.62, false]);
    if (azar() < 0.75) o.gente.push({ p: q, mira: k.planta(x, 0), quien: COMPRAN[Math.floor(azar() * COMPRAN.length)], pose: DE_PIE });
  }
  yield;
}
export const piezasDeBarrio = Object.keys(HUECOS);
