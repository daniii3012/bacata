// Vecindad: levanta las casas de barrio con muro de verdad, placa volada, rejas, tienda y terraza vivida.
import { cajaEn } from '../calle/bultos.ts';
import { DE_PIE, type Quien } from '../arte/gente.ts';
import { desplazar, HUECOS, PLACA, type Casa, type Lado } from '../mundo/barrio.ts';
import { cubierta } from '../mundo/cubierta.ts';
import { dado, type Point, type Ring } from '../mundo/lote.ts';
import type { Taller } from './cuadra.ts';
import { color, Marco, type Color } from './kit.ts';
import { lamina } from './lugar.ts';
import { cara, CEMENTO, pared, por, tejado, tinteDe } from './muros.ts';

type P3 = [number, number, number];
const BLANCO: Color = [1, 1, 1], PISO_TERRAZA = color('#cbbfa9'), CREMA = color('#efe3c8'), TEJAS = ['#d9a184', '#c98f74', '#e0ad8c'], TOLDOS = ['#b23c2c', '#2b6b52', '#d09a34', '#2f5f8f', '#e8dcc0'];
/** Alcance de cada pieza: las rejas menudas se sueltan pronto y lo que hace silueta aguanta más. */
export const ALCANCES: Record<string, { cerca: number; lejos: number; sombra?: boolean }> = {
  ...Object.fromEntries(['ventana', 'ventana_corrediza', 'ventana_larga', 'puerta', 'puerta_reja', 'garaje', 'persiana'].map((n) => [`bar_${n}`, { cerca: 17, lejos: 95, sombra: false }])),
  ...Object.fromEntries(['reja_rombos', 'reja_volutas', 'reja_sol', 'reja_volada', 'reja_larga'].map((n) => [`bar_${n}`, { cerca: 15, lejos: 62 }])),
  bar_tienda: { cerca: 20, lejos: 95 }, bar_zocalo: { cerca: 14, lejos: 70, sombra: false }, bar_contadores: { cerca: 13, lejos: 48, sombra: false }, bar_umbral: { cerca: 14, lejos: 70 }, bar_bajante: { cerca: 13, lejos: 60, sombra: false }, bar_acometida: { cerca: 13, lejos: 70, sombra: false }, bar_balcon: { cerca: 18, lejos: 110 }, bar_calado: { cerca: 20, lejos: 105 }, bar_varillas: { cerca: 15, lejos: 85, sombra: false }, bar_tanque: { cerca: 18, lejos: 150 }, bar_ropa: { cerca: 16, lejos: 90 }, bar_cubierta: { cerca: 18, lejos: 130 }, bar_antena: { cerca: 14, lejos: 75, sombra: false }, bar_lavadero: { cerca: 14, lejos: 60 }, bar_toldo: { cerca: 18, lejos: 100 },
};


const COMPRAN: Quien[] = ['senora', 'abuelo', 'abuela', 'madre', 'estudiante', 'universitaria', 'colegial', 'colegiala', 'obrero', 'hincha'];
export function* levantarBarrio(o: Taller, c: Casa): Generator<void> {
  const { masa: m } = o, azar = dado(`vecindad ${c.id}`), pintura = color(c.pintura), tono = { a: pintura }, marco = (l: Lado) => new Marco(l.a, l.b, c.piso), arriba = c.plantas[c.plantas.length - 1], n = arriba.anillo.length, terraza = c.remate !== 'teja' && c.remate !== 'lamina';
  for (const p of c.plantas) {
    for (const l of p.lados) {
      if (l.largo < 0.05) continue; const k = marco(l), bajo = (x: number) => o.suelo(...k.planta(x, 0.4)) - c.piso, pie = Math.min(...[0, 0.25, 0.5, 0.75, 1].map((u) => bajo(u * l.largo))) - 0.35, z0 = p === c.plantas[0] ? pie : Math.max(p.z0, pie); if (l.clase === 'medianera') { /* La culata va de un solo paño, sin vanos. */ if (p.nivel === 0 || (p.nivel === 1 && c.plantas.length > 1)) pared(m, k, p.nivel ? p.z0 - PLACA : pie, p.nivel ? c.alto : p.z1, [], () => 0.9, c.culata, c.semilla, pintura); continue; } if (p.z1 - z0 < 0.05) continue;
      const cubre = p.nivel === 0 && l.clase === 'calle' ? c.vuelo * 0.7 : 0.08; pared(m, k, z0, p.z1, l.vanos.filter((v) => v.z > z0 - 0.02), (x, z) => Math.min(1, 0.5 + Math.max(0, z - bajo(x)) * 0.42) * (1 - cubre * Math.max(0, Math.min(1, (z - p.z1 + 1.1) / 1.1))), l.clase === 'patio' ? c.culata : p.muro, c.semilla, pintura);
      for (const v of l.vanos) { if (v.z <= z0 - 0.02) continue; o.reparto.poner(v.pieza, k.m(v.x, v.z), { ...tono, suerte: azar(), luz: v.pieza === 'bar_tienda' ? 0.5 : 0 }); if (v.reja) o.reparto.poner(v.reja, k.m(v.x, v.z), { ...tono, suerte: azar() }); if (v.reja === 'bar_reja_volada' && k.piso + v.z < o.suelo(...k.planta(v.x, 0.3)) + 1.6) (o.cajas ??= []).push(cajaEn(k.planta(v.x), Math.atan2(k.uy, k.ux), [-0.75, 0.75, 0, 0.46], k.piso + v.z, 1.2)); }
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
  } else if (c.remate === 'teja') tejado(m, cubierta(arriba.anillo, 0.42, 0.2), c.piso + c.alto - 0.12, color(TEJAS[Math.floor(azar() * 3)]));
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
