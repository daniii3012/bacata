// Edificio: levanta una fachada del Centro con muro de verdad, piezas en cada vano y remate cerrado en las esquinas.
import earcut from 'earcut';
import { dado, type Point } from '../mundo/lote.ts';
import { ALTURA, ANTETECHO, PRIMERO, type Edificio, type Lado, type Vano } from '../mundo/republicano.ts';
import type { Taller } from './cuadra.ts';
import * as THREE from 'three';
import { color, Marco, type Color, type Masa } from './kit.ts';
import { lamina } from './lugar.ts';
import type { Material } from './pintura.ts';
import { azotea, CLARA, corrida, CORTE_IMPOSTA, FILETE, FONDO, FONDO_IMPOSTA, HONDA, IMPOSTA, inglete, MIEL, REMATE, toldo } from './suplentes.ts';

const oscuro = (c: Color, k: number): Color => [c[0] * k, c[1] * k, c[2] * k], BLANCO: Color = [1, 1, 1];
/** Material, tinte y escala de la textura de cada clase de muro. */
const MUROS: Record<Edificio['muro'], [Material, number]> = { panete: ['panete', 1], ladrillo: ['ladrillo', 1], /* La piedra de los muros es pañete labrado: más claro que la de las molduras. */ piedra: ['panete', 1] };
/** Color del edificio visto de lejos, cuando no hay textura. */
export const deLejos = (e: Edificio) => (e.muro === 'ladrillo' ? '#a65f45' : e.color);

/** Un piso de muro entre z0 y z1, con sus huecos, jambas y el vidrio del fondo que se ve cuando la pieza se apaga. */
export function pano(m: Masa, k: Marco, z0: number, z1: number, vanos: Vano[], ao: (x: number, z: number) => number, [mat, tinte, escala]: [Material, Color, number], suerte: number) {
  const orden = [...vanos].sort((a, b) => a.x - b.x), P = (x: number, y: number, s: number, t: number) => { if (y - x < 0.01 || t - s < 0.01) return; const n = Math.max(1, Math.ceil((y - x) / 4)); for (let i = 0; i < n; i++) { const a = x + ((y - x) * i) / n, b = x + ((y - x) * (i + 1)) / n; m.cara([k.p(a, s), k.p(b, s), k.p(b, t), k.p(a, t)], mat, tinte, { uv: [[a, s], [b, s], [b, t], [a, t]].map(([u, v]) => [u * escala + suerte * 9, v * escala]), ao: [ao(a, s), ao(b, s), ao(b, t), ao(a, t)], canto: 0.08, suerte: mat === 'ladrillo' ? 0.5 : 0.3 }); } };
  let x = 0; for (const v of orden) {
    const a = v.x - v.ancho / 2, b = v.x + v.ancho / 2, s = v.z, t = v.z + v.alto, ciego = v.pieza === 'respaldo', h = ciego ? -0.13 : -0.36, dentro = oscuro(mat === 'ladrillo' ? MIEL : tinte, 0.85), o = { ao: [0.8, 0.35, 0.35, 0.8], suerte: 0.3 }; P(x, a, z0, z1); P(a, b, z0, s); P(a, b, t, z1); x = b;
    m.cara([k.p(a, s, 0), k.p(a, s, h), k.p(a, t, h), k.p(a, t, 0)], 'panete', dentro, o).cara([k.p(b, s, h), k.p(b, s, 0), k.p(b, t, 0), k.p(b, t, h)], 'panete', dentro, { ...o, ao: [0.35, 0.8, 0.8, 0.35] }).cara([k.p(a, t, 0), k.p(a, t, h), k.p(b, t, h), k.p(b, t, 0)], 'panete', dentro, { ...o, ao: 0.4 }).cara([k.p(a, s, h), k.p(a, s, 0), k.p(b, s, 0), k.p(b, s, h)], 'panete', dentro, { ...o, ao: 0.7 });
    const u = 0.6 / v.ancho, su = ((v.x * 0.37 + v.piso * 0.29 + suerte) % 1) / 3.7; m.cara([k.p(a, s, h + 0.01), k.p(b, s, h + 0.01), k.p(b, t, h + 0.01), k.p(a, t, h + 0.01)], 'vidrio', BLANCO, { uv: [[0.5 - (v.ancho / 2) * u * 1.6, 0], [0.5 + (v.ancho / 2) * u * 1.6, 0], [0.5 + (v.ancho / 2) * u * 1.6, v.alto], [0.5 - (v.ancho / 2) * u * 1.6, v.alto]], suerte: su });
    const c = (s + t) / 2, w = 0.05, tono = CLARA; m.cara([k.p(v.x - w, s, h + 0.02), k.p(v.x + w, s, h + 0.02), k.p(v.x + w, t, h + 0.02), k.p(v.x - w, t, h + 0.02)], 'liso', HONDA, { ao: 0.7 }).cara([k.p(a, c + 0.3, h + 0.02), k.p(b, c + 0.3, h + 0.02), k.p(b, c + 0.38, h + 0.02), k.p(a, c + 0.38, h + 0.02)], 'liso', HONDA, { ao: 0.7 });
    if (ciego) { m.caja(k, [v.x, s - 0.04, 0.03], [v.ancho + 0.2, 0.08, 0.14], 'piedra', MIEL, { ao: 0.8, canto: 0.4 }); continue; }
    const alto = v.pieza === 'rep_ventana_arco' ? s + 1.7 : t; if (v.piso) for (const [p, q, r, y] of [[a - 0.14, a, s, alto], [b, b + 0.14, s, alto], ...(alto < t ? [] : [[a - 0.14, b + 0.14, t, t + 0.2]]), [a - 0.14, b + 0.14, s - 0.1, s]]) m.cara([k.p(p, r, 0.012), k.p(q, r, 0.012), k.p(q, y, 0.012), k.p(p, y, 0.012)], 'piedra', tono, { ao: 0.9, suerte: 0.2 });
  }
  P(x, k.largo, z0, z1);
}

const ventana = (v: Vano) => v.pieza.startsWith('rep_ventana');
/** Tramos de muro que quedan entre los vanos del primer piso. `cuales` dice qué vanos estorban. */
const libres = (l: Lado, cuales: (v: Vano) => boolean = () => true): Point[] => { const out: Point[] = []; let x = 0; for (const v of l.vanos.filter((q) => !q.piso && cuales(q)).sort((a, b) => a.x - b.x)) { const borde = v.pieza === 'rep_portada' ? 0.5 : ventana(v) ? 0.31 : 0; if (v.x - v.ancho / 2 - borde - x > 0.12) out.push([x, v.x - v.ancho / 2 - borde]); x = v.x + v.ancho / 2 + borde; } if (l.largo - x > 0.12) out.push([x, l.largo]); return out; };

/** Piezas de tres metros que cubren un muro sin deformarse más de la cuenta. */
const tramos = (largo: number) => { const n = Math.max(1, Math.floor(largo / 3)); return largo / n > 3.6 ? n + 1 : n; };
/** Esquina saliente a noventa grados, con cuatro de tolerancia. */
const recta = (a: Marco, b: Marco) => a.ux * b.uy - a.uy * b.ux > 0 && Math.abs(a.ux * b.ux + a.uy * b.uy) < 0.07;
/** La vuelta de la cornisa se apoya en las dos fachadas: cada eje sale por la normal de una. */
const enEsquina = (a: Marco, b: Marco, z: number) => new THREE.Matrix4().makeBasis(new THREE.Vector3(b.uy, 0, b.ux), new THREE.Vector3(0, 1, 0), new THREE.Vector3(a.uy, 0, a.ux)).setPosition(...a.p(a.largo, z));

export function* levantarEdificio(o: Taller, e: Edificio): Generator<void> {
  const { masa: m, reparto: r } = o, azar = dado(`fachada ${e.id}`), [mat, escala] = MUROS[e.muro], cuerpo: [Material, Color, number] = [mat, color(e.color), escala], piedra: [Material, Color, number] = ['panete', color(e.zocalo), 1], claro = color(e.muro === 'panete' && e.estilo === 'moderno' ? '#f1e9d8' : '#efe4cc'), madera = color(e.madera), pinta = { a: madera, b: color(deLejos(e)) }, tope = e.alto + ANTETECHO, cornisa = e.alto + 0.05;
  const marcos = e.lados.map((l) => { const mete = l.clase === 'medianera' ? 0.015 / l.largo : 0, nx = -(l.b[1] - l.a[1]) * mete, ny = (l.b[0] - l.a[0]) * mete; return new Marco([l.a[0] + nx, l.a[1] + ny], [l.b[0] + nx, l.b[1] + ny], e.piso); });
  for (const [i, l] of e.lados.entries()) {
    const k = marcos[i], bajo = (x: number) => o.suelo(...k.planta(x, 0.4)) - e.piso, hondo = Math.min(...[0, 0.25, 0.5, 0.75, 1].map((t) => bajo(t * l.largo))) - 0.4, calle = l.clase === 'calle', vuelo = calle ? 0.55 : 0.12;
    const ao = (x: number, z: number) => Math.min(1, 0.45 + Math.max(0, z - bajo(x)) * 0.35) * (1 - vuelo * Math.max(0, Math.min(1, (z - e.alto + 1.4) / 1.4)));
    if (!calle) { for (let z = hondo, j = 0; z < tope - 0.01; j++) { const y = Math.min(tope, PRIMERO + ALTURA * j); pano(m, k, z, y, l.vanos.filter((v) => v.piso === j && v.z >= z), ao, cuerpo, e.semilla); z = y; } yield; continue; }
    // Muro piso por piso: el primero de piedra, los demás del material del edificio.
    pano(m, k, hondo, PRIMERO, l.vanos.filter((v) => !v.piso), ao, piedra, e.semilla); for (let j = 1; j < e.pisos; j++) pano(m, k, PRIMERO + ALTURA * (j - 1), PRIMERO + ALTURA * j, l.vanos.filter((v) => v.piso === j), ao, cuerpo, e.semilla); pano(m, k, e.alto, tope, [], ao, cuerpo, e.semilla); yield;
    // Zócalo y sillares del primer piso, cada hilada con la junta corrida.
    // Bajo las ventanas el zócalo sigue derecho si la calle no sube demasiado.
    for (const [a, b] of libres(l, (v) => !ventana(v) || v.z - (v.pieza === 'rep_ventana_arco' ? 0.13 : 0.45) < Math.max(bajo(v.x - 0.9), bajo(v.x + 0.9)) + 0.84)) {
      const n = Math.max(1, Math.round((b - a) / 1.5)), w = (b - a) / n; for (let s = 0; s < n; s++) { const x = a + (s + 0.5) * w; r.poner('rep_zocalo', k.m(x, Math.min(bajo(x - w / 2), bajo(x + w / 2)) - 0.03, 0, { escala: [w / 1.5, 1, 1] }), { suerte: azar() }); }
    }
    if (e.estilo !== 'moderno') for (const [a, b] of libres(l)) {
      for (let h = 0, z = 0.9; z < PRIMERO - 0.7; h++, z += 0.42) { const corte = h % 2 ? 0.5 : 1, medio = (a + b) / 2; if (z < Math.max(bajo(a), bajo(b)) + 0.8) continue; for (const [p, q] of b - a > 1.1 ? (corte === 1 ? [[a, medio], [medio, b]] : [[a, a + (b - a) * 0.25], [a + (b - a) * 0.25, a + (b - a) * 0.75], [a + (b - a) * 0.75, b]]) : [[a, b]]) { const x = (p + q) / 2, t = [q - p - 0.03, 0.385]; m.caja(k, [x, z + 0.2, 0.012], [t[0], t[1], 0.07], 'panete', oscuro(color(e.zocalo), 0.92 + azar() * 0.14), { ao: 0.95, canto: 0.02, suerte: azar() }); } }
    }
    if (e.estilo === 'moderno' || l.largo < 1.8) corrida(m, k, IMPOSTA, PRIMERO - 0.32, 0, l.largo, 'piedra', CLARA); else { corrida(m, k, FONDO_IMPOSTA, PRIMERO - 0.32, 0, l.largo, 'piedra', CLARA); const n = tramos(l.largo), w = l.largo / n; for (let j = 0; j < n; j++) r.poner('rep_imposta', k.m((j + 0.5) * w, PRIMERO - 0.32, 0, { escala: [w / 3, 1, 1] }), { suerte: 0.5 }); } if (e.pisos > 3 && e.estilo !== 'banco') corrida(m, k, FILETE, e.alto - ALTURA - 0.09, 0, l.largo, 'piedra', CLARA); if (e.estilo === 'moderno') for (let j = 2; j < e.pisos - 1; j++) corrida(m, k, [[0, 0], [0.05, 0.02], [0.05, 0.12], [0, 0.14]], PRIMERO + ALTURA * (j - 1) - 0.07, 0, l.largo, 'piedra', CLARA);
    yield;
    for (const v of l.vanos) r.poner(v.pieza, k.m(v.x, v.z, 0, v.escala ? { escala: [1, v.escala, 1] } : {}), { ...pinta, suerte: azar() }); for (const [x, z] of l.balcones) { r.poner('rep_balcon', k.m(x, z), { suerte: azar() }); if (azar() < 0.3) r.poner('maceta_balcon', k.m(x + (azar() - 0.5) * 0.8, z + 0.98, 0.42), { suerte: azar() }); }
    for (const { x, n, z } of l.corridos) { for (let j = 0; j < n; j++) { const c = x + (j + 0.5) * l.paso; r.poner('rep_balcon_tramo', k.m(c, z, 0, { escala: [l.paso / 3, 1, 1] }), { suerte: azar() }); if (azar() < 0.45) r.poner('maceta_balcon', k.m(c + (azar() - 0.5) * 1.8, z + 0.9, 0.42), { suerte: azar() }); } for (const s of [x + 0.03, x + n * l.paso - 0.03]) r.poner('rep_balcon_cabo', k.m(s, z), { suerte: 0.5 }); }
    // Pilastras del banco y aletas del edificio moderno, en los ejes entre módulos.
    if (e.estilo !== 'clasico' && l.ejes.length > 1) { const cortes = [l.ejes[0] - l.paso / 2, ...l.ejes.map((x) => x + l.paso / 2)], c = (cortes.length - 1) / 2; for (const [j, x] of cortes.entries()) { if (x < 0.24 || x > l.largo - 0.24) continue; if (e.estilo === 'banco') { m.caja(k, [x, (PRIMERO + e.alto) / 2, 0.06], [0.52, e.alto - PRIMERO, 0.18], 'panete', claro, { ao: 0.96, canto: 0.04, suerte: 0.2 }).caja(k, [x, PRIMERO + 0.24, 0.09], [0.64, 0.48, 0.24], 'piedra', MIEL, { ao: 0.85, canto: 0.55, suerte: 0.22 }); corrida(m, k, [[0.15, 0], [0.2, 0.05], [0.2, 0.12], [0.16, 0.16], [0.18, 0.36], [0.3, 0.52], [0.3, 0.62], [0, 0.64]], e.alto - 0.62, x - 0.34, x + 0.34, 'piedra', CLARA, { canto: 0.6 }); } else { const sube = Math.max(0, 1.5 - Math.abs(j - c) * 0.5); m.caja(k, [x, (PRIMERO + tope + sube) / 2, 0.08], [0.34, tope + sube - PRIMERO, 0.26], 'panete', claro, { ao: 0.96, canto: 0.04, suerte: 0.2 }); } } } yield;
    // Comercio: tablero pintado sobre la vitrina y, a veces, toldo.
    for (const t of l.avisos) { const z = 3.33; m.caja(k, [t.x, z, 0.07], [2.36, 0.7, 0.1], 'pintada', madera, { canto: 0.15 }); lamina(o, k, `centro-${t.negocio}`, [t.x, z, 0.125], 2.22, 0.616, 0.25); { const p = k.planta(t.x, 1.1); o.faroles.push([p[0], e.piso + 3.1, p[1], 0.42, false]); } if (t.toldo) toldo(m, k, t.x, 2.97, color(t.toldo)); }
    const portada = l.vanos.find((v) => v.pieza === 'rep_portada'); if (portada) for (const s of [-1, 1]) { const x = portada.x + s * 1.85; if (x < 0.3 || x > l.largo - 0.3 || l.avisos.some((t) => Math.abs(t.x - x) < 1.3)) continue; r.poner('farol_pared', k.m(x, portada.z + 2.7, 0.05), { suerte: azar() }); const p = k.planta(x, 0.7); o.faroles.push([p[0], e.piso + portada.z + 2.3, p[1], 0.4, false]); }
    // Remate: cornisa de esquina a esquina. Un muro muy corto lleva el perfil liso.
    if (e.remate === 'moldura') corrida(m, k, REMATE, tope - 0.76, 0, l.largo, 'piedra', CLARA); else { corrida(m, k, l.largo < 1.8 ? FONDO.map(([f, z]): [number, number] => [f * 1.05, z + (z > 0.7 ? 0.02 : 0)]) : FONDO, cornisa, 0, l.largo, 'piedra', CLARA); if (l.largo >= 1.8) { const n = tramos(l.largo), w = l.largo / n; for (let j = 0; j < n; j++) r.poner('rep_cornisa', k.m((j + 0.5) * w, cornisa, 0, { escala: [w / 3, 1, 1] }), { suerte: 0.5 }); } }
    if (e.corona === 'balaustrada') { const n = Math.max(1, Math.round(l.largo / 1.5)), w = l.largo / n; for (let j = 0; j < n; j++) r.poner('rep_balaustrada', k.m((j + 0.5) * w, tope, 0, { escala: [w / 1.5, 1, 1] }), { suerte: azar() }); }
    if (e.corona === 'atico' && i === e.principal && l.ejes.length > 2) { const w = Math.min(l.largo - 1, l.paso * (l.ejes.length > 4 ? 3 : 1.6)), x = l.largo / 2; m.caja(k, [x, tope + 0.55, -0.14], [w, 1.1, 0.3], mat, cuerpo[1], { ao: 0.95, canto: 0.05 }).caja(k, [x, tope + 0.62, 0.03], [w * 0.5, 0.6, 0.06], 'piedra', MIEL, { canto: 0.6, suerte: 0.2 }); corrida(m, k, FILETE, tope + 1.02, x - w / 2 - 0.08, x + w / 2 + 0.08, 'piedra', CLARA); m.caja(k, [x, tope + 1.36, -0.1], [w * 0.5, 0.32, 0.26], 'piedra', CLARA, { canto: 0.6, suerte: 0.2 }); for (const s of [-1, 1]) r.poner('rep_copa', k.m(x + s * (w / 2 - 0.26), tope + 1.18, -0.14), { suerte: azar() }); }
    if (e.copas) for (const x of [0.3, l.largo - 0.3]) r.poner('rep_copa', k.m(x, tope + (e.corona === 'balaustrada' ? 0.9 : 0), -0.24), { suerte: azar() }); yield;
  }
  // Esquinas a inglete y azotea.
  e.lados.forEach((l, i) => { const j = (i + 1) % e.lados.length; if (l.clase !== 'calle' || e.lados[j].clase !== 'calle') return; const [a, b] = [marcos[i], marcos[j]]; inglete(m, a, b, PRIMERO - 0.32, e.estilo === 'moderno' ? IMPOSTA : CORTE_IMPOSTA, CLARA); if (e.remate === 'moldura') inglete(m, a, b, tope - 0.76, REMATE, CLARA); else if (recta(a, b)) { r.poner('rep_cornisa_esquina', enEsquina(a, b, cornisa), { suerte: 0.5 }); inglete(m, a, b, cornisa, FONDO, CLARA); } else inglete(m, a, b, cornisa); if (e.pisos > 3 && e.estilo !== 'banco') inglete(m, a, b, e.alto - ALTURA - 0.09, FILETE, CLARA); });
  const plano = e.anillo.flat(), ind = earcut(plano), z = e.piso + e.alto + 0.25; for (let i = 0; i < ind.length; i += 3) m.cara([0, 1, 2].map((q): [number, number, number] => [plano[ind[i + q] * 2], z, -plano[ind[i + q] * 2 + 1]]), 'panete', color('#b3a998'), { ao: 0.85, normal: [0, 1, 0] });
  const k = marcos[e.principal]; if (k.largo > 7) azotea(m, new Marco(k.a, k.b, z), k.largo * (0.3 + azar() * 0.4), -4 - azar() * 2, 0, azar); yield;
}
