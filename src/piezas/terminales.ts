// Portales de TransMilenio, estaciones elevadas del metro y estaciones del cable, armados con las piezas de estación.
import * as THREE from 'three';
import type { Farol } from '../arte/detalle.ts';
import { CONVERSA, DE_PIE, type Quien, type Quieto } from '../arte/gente.ts';
import { COLGADO, HUELLA, transmicable } from '../mundo/cable.ts';
import type { Collider } from '../mundo/ciudad.ts';
import { dado } from '../mundo/lote.ts';
import { HALF, viaduct } from '../mundo/metro.ts';
import type { Place, Plan, Point, Ring } from '../mundo/plano.ts';
import { color, Marco, Masa, Tanda, type Kit, type Reparto } from './kit.ts';
import type { Pintura } from './pintura.ts';
import { torniquetes, type Hojas, type Rotulos } from './transmi.ts';
import { losa, plano, type P3 } from './trazos.ts';

const CEMENTO = color('#b3b6b0'), PERFIL = color('#918f88'), OSCURO = color('#4f5354'), CAL = color('#dfe1db'), ACERO = color('#b9b9b2'), LOSETA = color('#c6c4bc'), AMARILLO = color('#e6b23a'), ROJO = color('#b8261f'), GRIS = color('#5f7684');
const EN_FILA: Quien[] = ['oficinista', 'ejecutiva', 'estudiante', 'universitaria', 'senora', 'abuelo', 'obrero', 'colegiala', 'colegial', 'rapera', 'madre', 'domiciliario', 'hincha', 'roquero', 'abuela', 'artista', 'vendedora', 'campesino'];
export type Quietud = { modelo: string; x: number; y: number; rumbo: number };
export type Terminales = { grupo: THREE.Group; faroles: Farol[]; gente: Quieto[]; choques: Collider[]; rutas: Ring[]; techos: { ring: Ring; z: number }[]; /** Buses esperando pasajeros en los portales. */ buses: Quietud[] };

/** Matriz de un módulo de `largo` metros tendido entre dos puntos, con `ladeo` metros de caída por metro hacia la derecha y los postes a plomo. */
export function tendido(p: P3, q: P3, largo: number, ladeo = 0) { const l = Math.hypot(q[0] - p[0], q[2] - p[2]) || 1, ux = (q[0] - p[0]) / l, uz = (q[2] - p[2]) / l, e = l / largo; return new THREE.Matrix4().set(ux * e, 0, -uz, (p[0] + q[0]) / 2, (q[1] - p[1]) / largo, 1, ladeo, (p[1] + q[1]) / 2, uz * e, 0, ux, (p[2] + q[2]) / 2, 0, 0, 0, 1); }

/** Reja de cuatro metros con zócalo de concreto. */
function reja(m: Masa, fino: boolean) {
  const k = new Marco([-2, 0], [2, 0]); m.caja(k, [2, 0.1, 0], [4, 1, 0.22], 'concreto', CEMENTO, { canto: 0.4 }); for (const x of [0.04, 3.96]) m.caja(k, [x, 1.4, 0], [0.09, 2.2, 0.09], 'aluminio', OSCURO, { canto: 0.4 }); for (const z of [0.86, 2.3]) m.caja(k, [2, z, 0], [4, 0.06, 0.05], 'aluminio', OSCURO, { canto: 0.3 });
  if (fino) for (let i = 1; i < 27; i++) m.caja(k, [i * 0.148, 1.62, 0], [0.026, 1.6, 0.026], 'aluminio', OSCURO, { canto: 0.3 });
}
/** Boca de paso: la estación de cable abierta por los dos lados para que las cabinas sigan derecho. */
function abrirAtras(g: THREE.BufferGeometry) {
  const p = g.getAttribute('position'), i = g.getIndex(), n = i ? i.count : p.count, en = (k: number) => (i ? i.getX(k) : k), queda: number[] = []; for (let k = 0; k < n; k += 3) { const v = [en(k), en(k + 1), en(k + 2)]; if (!v.every((a) => p.getZ(a) < -13.4 && Math.abs(p.getX(a)) < 6.4 && p.getY(a) < 9.6)) queda.push(...v); } const o = g.clone(); o.setIndex(queda); return o;
}
export const ALCANCES_TERMINALES = { ter_reja: { cerca: 24, lejos: 190, sombra: true }, est_nave: { cerca: 40, lejos: 1500, sombra: true }, est_nave_cabo: { cerca: 40, lejos: 1500, sombra: true }, est_columna: { cerca: 34, lejos: 520, sombra: true }, est_anden_portal: { cerca: 26, lejos: 420, sombra: false }, est_reloj: { cerca: 24, lejos: 160, sombra: false }, est_metro_cubierta: { cerca: 46, lejos: 1500, sombra: true }, est_metro_anden: { cerca: 34, lejos: 900, sombra: true }, est_metro_puertas: { cerca: 34, lejos: 420, sombra: false }, est_metro_fachada: { cerca: 40, lejos: 1500, sombra: true }, est_metro_cabo: { cerca: 40, lejos: 1100, sombra: true }, est_cable_techo: { cerca: 60, lejos: 1700, sombra: true }, est_cable_paso: { cerca: 60, lejos: 1700, sombra: true }, est_cable_rueda: { cerca: 40, lejos: 300, sombra: true }, est_cable_pilona: { cerca: 60, lejos: 1700, sombra: true } };

export function terminales(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto, letras: Rotulos, avisos: Hojas): Terminales {
  const o: Terminales = { grupo: new THREE.Group(), faroles: [], gente: [], choques: [], rutas: [], techos: [], buses: [] }, tanda = new Tanda(kit), masa = new Masa(), pisos: { x: number; y: number; r: number; en: (x: number, y: number) => number | undefined }[] = [];
  { const a = new Masa(), b = new Masa(); reja(a, true); reja(b, false); kit.formas.set('ter_reja', { a: a.geometria(), b: b.geometria() }); const t = kit.formas.get('est_cable_techo')!; kit.formas.set('est_cable_paso', { a: abrirAtras(t.a), b: abrirAtras(t.b) }); }
  const taller: Taller = { plan, tanda, masa, letras, avisos, pisos, ...o }; portales(taller); metro(taller); cable(taller);
  plan.terrain.parches.push({ alza: 0, en(x, y) { for (const p of pisos) if (Math.abs(x - p.x) < p.r && Math.abs(y - p.y) < p.r) { const z = p.en(x, y); if (z !== undefined) return z; } return undefined; } });
  reparto.sumar('terminales', tanda); const fijo = masa.malla(pinta.material); fijo.name = 'terminales'; o.grupo.name = 'terminales'; o.grupo.add(fijo); return o;
}
type Taller = Omit<Terminales, 'grupo'> & { plan: Plan; tanda: Tanda; masa: Masa; letras: Rotulos; avisos: Hojas; pisos: { x: number; y: number; r: number; en: (x: number, y: number) => number | undefined }[] };
const mirando = (a: Point, b: Point) => -Math.atan2(b[0] - a[0], b[1] - a[1]);

/** Un portal: naves en fila sobre pares de andenes, buses cuadrados a los lados, rampas y torniquetes en la punta que da a la avenida. */
function portales({ plan, tanda, masa, letras, avisos, pisos, faroles, gente, choques, rutas, techos, buses }: Taller) {
  const t = plan.terrain, paradas = plan.lines.flatMap((l) => l.paradas.filter((p) => p.tipo === 'portal' && !['cable', 'viaducto', 'tren'].includes(l.modo ?? '')).map((p) => ({ ...p, linea: l.id, tinta: l.color }))), cables = transmicable(plan).estaciones;
  for (const p of plan.places as Place[]) {
    if (!p.id.startsWith('portal-') || !p.planta) continue; const azar = dado(p.id), parada = paradas.map((q) => ({ q, d: Math.hypot(q.pos[0] - p.pos[0], q.pos[1] - p.pos[1]) })).sort((a, b) => a.d - b.d)[0].q, tinta = color(parada.tinta), g = (p.giro * Math.PI) / 180, ex: Point = [Math.cos(g), -Math.sin(g)], ey: Point = [Math.sin(g), Math.cos(g)], largo = Math.max(...p.planta), fondo = Math.min(...p.planta);
    // `u` va por el eje largo hacia la avenida; `v`, a la derecha.
    let U = p.planta[0] >= p.planta[1] ? ex : ey; if (U[0] * (parada.pos[0] - p.pos[0]) + U[1] * (parada.pos[1] - p.pos[1]) < 0) U = [-U[0], -U[1]]; const V: Point = [U[1], -U[0]], en = (u: number, v: number): Point => [p.pos[0] + U[0] * u + V[0] * v, p.pos[1] + U[1] * u + V[1] * v], alto = (u: number, v: number) => t.crudo(...en(u, v)) + 0.16;
    const suave = (u: number, v: number) => (alto(u - 7, v) + alto(u, v) * 2 + alto(u + 7, v)) / 4, filas = Math.max(1, Math.min(3, Math.floor((fondo - 4) / 27))), paso = Math.min(31, (fondo - 2) / filas), modulos = Math.min(11, Math.floor((largo - 32) / 12)), u1 = largo / 2 - 22, u0 = u1 - modulos * 12;
    const libre = (u: number, v: number) => !cables.some((c) => Math.hypot(en(u, v)[0] - c.pos[0], en(u, v)[1] - c.pos[1]) < 31);
    for (let f = 0; f < filas; f++) {
      const v = (f - (filas - 1) / 2) * paso, ladeo = (() => { let s = 0; for (let i = 0; i <= modulos; i++) s += suave(u0 + i * 12, v + 10) - suave(u0 + i * 12, v - 10); return s / (modulos + 1) / 20; })(), pt = (u: number, z = 0): P3 => { const q = en(u, v); return [q[0], suave(u, v) + z, -q[1]]; };
      const puestos = Array.from({ length: modulos }, (_, i) => u0 + i * 12).filter((u) => libre(u, v) && libre(u + 12, v)); if (!puestos.length) continue; const a = Math.min(...puestos), b = Math.max(...puestos) + 12;
      for (const u of puestos) {
        const m = tendido(pt(u), pt(u + 12), 12, ladeo), pon = (n: string, x: number, y: number, z: number, giro = 0, extra = {}) => tanda.poner(n, m.clone().multiply(new THREE.Matrix4().makeTranslation(x, y, z)).multiply(new THREE.Matrix4().makeRotationY(giro)), { a: tinta, suerte: azar(), ...extra });
        pon('est_nave', 0, 0, 0, 0, { luz: 0.05 }); for (const s of [-1, 1]) { for (const x of [-3, 3]) pon('est_anden_portal', x, 0, 7.28 * s); pon('est_columna', -5.85, 0.95, 7.28 * s, s > 0 ? 0 : Math.PI); if (u + 12 >= b) pon('est_columna', 5.85, 0.95, 7.28 * s, s > 0 ? 0 : Math.PI); }
        const q = pt(u + 6, 5.3); faroles.push([q[0], q[1], q[2], 0.95, false]); techos.push({ ring: [en(u, v - 12), en(u + 12, v - 12), en(u + 12, v + 12), en(u, v + 12)], z: q[1] });
      }
      for (const [u, w] of [[b, 1], [a, -1]] as const) { tanda.poner('est_nave_cabo', tendido(pt(u - 0.5), pt(u + 0.5), 1, ladeo).multiply(new THREE.Matrix4().makeRotationY((Math.PI / 2) * w)), { a: tinta, suerte: azar() }); const h = 3.6, z = 7.0, alto2 = 0.225, e = u + w * 0.26, P = (lat: number, y: number): P3 => { const q = en(e, v + lat); return [q[0], pt(u)[1] + ladeo * lat + y, -q[1]]; }; masa.cara([P(h * w + 0.1 * w, z - 0.3), P(-h * w - 0.1 * w, z - 0.3), P(-h * w - 0.1 * w, z + 0.3), P(h * w + 0.1 * w, z + 0.3)], 'aluminio', OSCURO); const e2 = u + w * 0.28, Q = (lat: number, y: number): P3 => { const q = en(e2, v + lat); return [q[0], pt(u)[1] + ladeo * lat + y, -q[1]]; }; avisos.letrero([Q(h * w, z - alto2), Q(-h * w, z - alto2), Q(-h * w, z + alto2), Q(h * w, z + alto2)], letras.sitio.get(`n:${parada.linea}:${parada.nombre}`)!); }
      for (const s of [-1, 1]) {
        const lat = v + 7.28 * s, piso = (u: number) => (u > b ? suave(b, v) + ladeo * 7.28 * s + 0.95 + ((suave(b + 9.3, lat) - suave(b, v) - ladeo * 7.28 * s - 0.95) * (u - b)) / 9.3 : suave(u, v) + ladeo * 7.28 * s + 0.95), P = (u: number): P3 => { const q = en(u, lat); return [q[0], piso(u), -q[1]]; };
        // Rampa hacia la avenida, tableros colgados y gente en fila.
        for (let i = 0; i < 3; i++) tanda.poner('tm_rampa', tendido(P(b + i * 3.1), P(b + (i + 1) * 3.1), 3.1), { a: tinta, suerte: azar() }); for (const w of [1, -1]) { const r = [en(b, lat + w * 1.4), en(b + 9.3, lat + w * 1.4), en(b + 9.3, lat + w * 1.58), en(b, lat + w * 1.58)]; choques.push({ ring: r, top: piso(b) + 1.1 }); }
        const c = en((a + b + 9.3) / 2, lat), medio = (b + 9.3 - a) / 2; pisos.push({ x: c[0], y: c[1], r: medio + 2, en: (x, y) => { const dx = x - p.pos[0], dy = y - p.pos[1], u = dx * U[0] + dy * U[1], w = dx * V[0] + dy * V[1] - lat; return u < a || u > b + 9.3 || Math.abs(w) > (u > b ? 1.55 : 1.8) ? undefined : piso(u); } });
        for (let u = a + 6; u < b; u += 24) for (const w of [1, -1]) { const h = 1.35, e = u + w * 0.07, Q = (l: number, y: number): P3 => { const q = en(e, lat + l); return [q[0], piso(u) + y, -q[1]]; }; avisos.letrero([Q(h * w, 2.62), Q(-h * w, 2.62), Q(-h * w, 2.79), Q(h * w, 2.79)], letras.sitio.get(`d:${Math.floor(azar() * 6)}`)!); if (w > 0) { const k = new Marco(en(u, lat - 1.4), en(u, lat + 1.4), piso(u)); masa.caja(k, [1.4, 2.7, 0], [2.8, 0.27, 0.13], 'liso', color('#23282b'), { canto: 0.4 }); for (const x of [0.5, 2.3]) masa.caja(k, [x, 4.3, 0], [0.035, 3, 0.035], 'aluminio', PERFIL); } }
        for (let u = a + 3; u < b - 2; u += 2.2 + azar() * 5) { if (Math.abs(((u - a + 1) % 12) - 1.1) < 1.3) continue; const w = azar() < 0.5 ? 1 : -1, cola = 1 + Math.floor(azar() * 2); for (let j = 0; j < cola; j++) { const q = en(u + (azar() - 0.5) * 0.6, lat + w * (1.3 - j * 0.6)); gente.push({ x: q[0], y: q[1], z: piso(u) + 0.01, turn: mirando(q, en(u, lat + w * 9)), quien: EN_FILA[Math.floor(azar() * EN_FILA.length)], pose: azar() < 0.12 ? CONVERSA : DE_PIE, hace: 'bus' }); } }
        { const r: Ring = []; for (let u = a + 1; u < b - 1; u += 5) r.push(en(u, lat + 0.95)); for (let u = b - 1; u > a + 1; u -= 5) r.push(en(u, lat - 0.95)); rutas.push(r); }
        // Buses arrimados, con la trompa hacia donde van a salir.
        for (const w of [1, -1]) for (let u = a + 14; u < b - 12; u += 30) if (azar() < 0.55) { const q = en(u, lat + w * 3.42), ida = w * s > 0; buses.push({ modelo: ['articulado', 'biarticulado', 'electrico', 'dual'][Math.floor(azar() * 4)], x: q[0], y: q[1], rumbo: Math.atan2(U[0], U[1]) + (ida ? Math.PI : 0) }); }
      }
      // Torniquetes y taquilla al pie de las dos rampas.
      { const u = b + 13.2, z = Math.max(alto(u, v - 5), alto(u, v), alto(u, v + 5)) - 0.02, k = new Marco(en(u, v - 11), en(u, v + 11), z); for (const x of [3.7, 7.3, 14.7, 18.3]) { tanda.poner('est_torniquetes', k.m(x, 0, 0), { suerte: azar() }); choques.push(...torniquetes(k, x, z)); } tanda.poner('est_taquilla', k.m(11, 0, 0, {}), { a: tinta, luz: 0.05, suerte: azar() }); choques.push({ ring: [k.planta(9.75, -1.1), k.planta(12.25, -1.1), k.planta(12.25, 1.3), k.planta(9.75, 1.3)], top: z + 2.7 }); const q = k.p(11, 3.2, 1.6); faroles.push([q[0], q[1], q[2], 0.7, false]); const c = k.planta(5.5, 1.4); gente.push({ x: c[0], y: c[1], turn: mirando(c, k.planta(5.5, 9)), quien: 'celador', pose: DE_PIE }); }
    }
    // Cerramiento: reja por todo el lote, con las puertas de buses en la culata y la entrada abierta a la avenida.
    const L = largo / 2 + 1.5, F = fondo / 2 + 1.5, esquinas: [number, number][] = [[-L, -F], [L, -F], [L, F], [-L, F]]; esquinas.forEach(([x, y], i) => { const [z, w] = esquinas[(i + 1) % 4], l = Math.hypot(z - x, w - y), n = Math.max(1, Math.round(l / 4)), en2 = (s: number): [number, number] => [x + (z - x) * s, y + (w - y) * s], h = ([a, b]: [number, number]): P3 => { const q = en(a, b); return [q[0], alto(a, b) - 0.05, -q[1]]; }; for (let j = 0; j < n; j++) { const a = en2(j / n), b = en2((j + 1) / n), m: [number, number] = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; if ((i === 1 && Math.abs(m[1]) < F - 7) || (i === 3 && Math.abs(Math.abs(m[1]) - F * 0.5) < 7) || !libre(...m)) continue; tanda.poner('ter_reja', tendido(h(a), h(b), 4), { suerte: azar() }); choques.push({ ring: [en(a[0], a[1]), en(b[0], b[1]), en(b[0] + (i % 2 ? 0.2 : 0), b[1] + (i % 2 ? 0 : 0.2)), en(a[0] + (i % 2 ? 0.2 : 0), a[1] + (i % 2 ? 0 : 0.2))], top: h(a)[1] + 2.5 }); } });
  }
}

/** Estaciones elevadas del metro: ocho módulos de doce metros sobre el tablero del viaducto. */
function metro({ plan, tanda, letras, avisos, faroles, gente }: Taller) {
  const v = viaduct(plan), at = (d: number): P3 => { const p = v.path.sample(d); return [p.x, v.height(d), -p.y]; }, linea = plan.lines.find((l) => l.modo === 'viaducto')!;
  for (const s of plan.stations) {
    if (s.tipo !== 'metro') continue; const c = v.path.nearest(...s.pos).where; if (c + HALF >= v.built) continue; const azar = dado(`metro ${s.nombre}`), punto = (d: number, lat: number, h: number): P3 => { const p = v.path.sample(d); return [p.x + p.dy * lat, v.height(d) + h, -(p.y - p.dx * lat)]; };
    for (let i = 0; i < 8; i++) {
      const a = c - HALF + i * 12, m = tendido(at(a), at(a + 12), 12); tanda.poner('est_metro_cubierta', m, { a: GRIS, luz: 0.05, suerte: azar() });
      for (const s of [1, -1]) for (const n of ['anden', 'puertas', 'fachada']) tanda.poner(`est_metro_${n}`, m.clone().multiply(new THREE.Matrix4().makeTranslation(0, 0, 6.6 * s)).multiply(new THREE.Matrix4().makeRotationY(s > 0 ? 0 : Math.PI)), { a: GRIS, luz: n === 'anden' ? 0.05 : 0.02, suerte: azar() });
      for (const s of [1, -1]) { const q = punto(a + 6, 6.6 * s, 3.9); if (i % 2 === (s > 0 ? 0 : 1)) faroles.push([q[0], q[1], q[2], 0.7, false]); }
      for (const s of [1, -1]) for (let d = a + 1; d < a + 11; d += 2.4) if (azar() < 0.4) { const q = punto(d + azar(), s * (5.5 + azar() * 1.6), 1.13), p = v.path.sample(d); gente.push({ x: q[0], y: -q[2], z: q[1], turn: -Math.atan2(-p.dy * s, p.dx * s) + (azar() - 0.5) * 0.7, quien: EN_FILA[Math.floor(azar() * EN_FILA.length)], pose: azar() < 0.15 ? CONVERSA : DE_PIE, hace: 'bus' }); }
    }
    for (const [d, w] of [[c + HALF, 1], [c - HALF, -1]] as const) tanda.poner('est_metro_cabo', tendido(at(d - 0.5), at(d + 0.5), 1).multiply(new THREE.Matrix4().makeRotationY((Math.PI / 2) * w)), { a: GRIS, suerte: azar() });
    const letrero = letras.sitio.get(`n:${linea.id}:${s.nombre}`)!; for (const l of [1, -1]) for (const d of [c - 24, c + 24]) { const h = 4.4 * l, f = 8.98 * l; avisos.letrero([punto(d - h, f, 4.55), punto(d + h, f, 4.55), punto(d + h, f, 5.1), punto(d - h, f, 5.1)], letrero); }
    for (const l of [1, -1]) for (const d of [c - 30, c, c + 30]) for (const q of [1, -1]) { const h = 1.5 * q, z = 3.5; avisos.letrero([punto(d + q * 0.03, 6.4 * l + h, z), punto(d + q * 0.03, 6.4 * l - h, z), punto(d + q * 0.03, 6.4 * l - h, z + 0.188), punto(d + q * 0.03, 6.4 * l + h, z + 0.188)], letrero); }
  }
}

/** Estaciones del cable: cáscara roja sobre una terraza, rueda en las puntas y pilonas por la loma. */
function cable({ plan, tanda, masa, letras, avisos, pisos, faroles, gente, choques, techos }: Taller) {
  const t = plan.terrain, red = transmicable(plan);
  for (const d of red.pilonas) { const p = red.path.sample(d), z = t.crudo(p.x, p.y) - 0.2, k = new Marco([p.x, p.y], [p.x - p.dy, p.y + p.dx], z); tanda.poner('est_cable_pilona', k.m(0, 0, 0), { suerte: 0.4 }); choques.push({ ring: Array.from({ length: 8 }, (_, i): Point => [p.x + Math.cos((i * Math.PI) / 4) * 1.15, p.y + Math.sin((i * Math.PI) / 4) * 1.15]), top: z + 20 }); }
  for (const s of red.estaciones) {
    const azar = dado(`cable ${s.nombre}`), m = s.dir, ancho = HUELLA[0] / 2, fondo = HUELLA[1] / 2, en = (x: number, f: number): Point => [s.pos[0] - m[1] * x + m[0] * f, s.pos[1] + m[0] * x + m[1] * f], k = new Marco(s.pos, en(1, 0), s.piso);
    tanda.poner(s.punta ? 'est_cable_techo' : 'est_cable_paso', k.m(0, 0, 0), { a: ROJO, luz: 0.05, suerte: azar() }); if (s.punta) tanda.poner('est_cable_rueda', k.m(0, COLGADO, 0), { a: ROJO, suerte: azar() });
    // Terraza: losa, muro de contención, foso de las cabinas y franja de precaución.
    const N = 9; for (let i = 0; i < N * 2; i++) for (let j = 0; j < N; j++) { const w = (ancho * 2) / (N * 2), h = (fondo * 2) / N, g = 0.92 + (((i * 0.618 + j * 0.382) * 7.3) % 1) * 0.13; losa(masa, k, -ancho + i * w, -ancho + (i + 1) * w - 0.02, -fondo + j * h, -fondo + (j + 1) * h - 0.02, 0, 'concreto', [LOSETA[0] * g, LOSETA[1] * g, LOSETA[2] * g], { ao: 0.95, suerte: (i * 0.37 + j * 0.61) % 1 }); }
    const borde: Ring = [en(-ancho, fondo), en(ancho, fondo), en(ancho, -fondo), en(-ancho, -fondo)]; borde.forEach((a, i) => { const b = borde[(i + 1) % 4], q = new Marco(a, b, s.piso), l = Math.hypot(b[0] - a[0], b[1] - a[1]); plano(masa, q, 0, l, -5, 0, 0, 'concreto', CEMENTO, { ao: [0.5, 0.5, 0.95, 0.95] }); });
    for (const x of [-1, 1]) { losa(masa, k, x * 4.35 - 0.16, x * 4.35 + 0.16, s.punta ? -6 : -fondo + 1, fondo - 1, 0.012, 'liso', AMARILLO, { canto: 0.2 }); const q = new Marco(en(x * 4.75, s.punta ? -6 : -fondo + 4), en(x * 4.75, fondo - 4), s.piso), l = fondo - 4 - (s.punta ? -6 : -fondo + 4); for (const [a, b] of [[0, l * 0.36], [l * 0.64, l]]) { for (const z of [0.55, 1.05]) masa.caja(q, [(a + b) / 2, z, 0], [b - a, 0.05, 0.05], 'aluminio', z > 1 ? CAL : PERFIL, { canto: 0.6 }); for (let y = a; y <= b + 0.01; y += (b - a) / 3) masa.caja(q, [y, 0.53, 0], [0.06, 1.06, 0.06], 'aluminio', OSCURO, { canto: 0.4 }); choques.push({ ring: [q.planta(a, -0.08), q.planta(b, -0.08), q.planta(b, 0.08), q.planta(a, 0.08)], top: s.piso + 1.1 }); } }
    // Lo que frena: vidrieras de los lados de la boca, espalda y patas.
    const muro = (x0: number, x1: number, f: number) => choques.push({ ring: [en(x0, f - 0.12), en(x1, f - 0.12), en(x1, f + 0.12), en(x0, f + 0.12)], top: s.piso + 7 }); for (const x of [-1, 1]) { muro(x * 4.6, x * 17.3, 13.6); if (!s.punta) muro(x * 4.6, x * 17, -13.78); for (let j = 0; j < 4; j++) { const f = (j - 1.5) * 8.426; choques.push({ ring: [en(x * 13 - 0.5, f - 0.5), en(x * 13 + 0.5, f - 0.5), en(x * 13 + 0.5, f + 0.5), en(x * 13 - 0.5, f + 0.5)], top: s.piso + 7 }); } } if (s.punta) muro(-17, 17, -13.78);
    for (const x of [-9, 9]) { const paso = new Marco(en(x * 1.62, 1), en(x * 1.62, 2), s.piso); tanda.poner('est_torniquetes', paso.m(0, 0, 0), { suerte: azar() }); choques.push(...torniquetes(paso, 0, s.piso)); const q = k.p(x, 5.2, 0); faroles.push([q[0], q[1], q[2], 0.95, false]); }
    { const x = 11, f = -9; tanda.poner('est_taquilla', k.m(x, 0, f), { a: ROJO, luz: 0.05, suerte: azar() }); choques.push({ ring: [en(x - 1.2, f - 1.1), en(x + 1.2, f - 1.1), en(x + 1.2, f + 1.3), en(x - 1.2, f + 1.3)], top: s.piso + 2.7 }); }
    const nombre = letras.sitio.get(`n:T:${s.nombre}`)!, letrero = (f: number, z: number, h: number, w: number) => avisos.letrero([k.p(-h * w, z - h / 16, f), k.p(h * w, z - h / 16, f), k.p(h * w, z + h / 16, f), k.p(-h * w, z + h / 16, f)], nombre); letrero(13.975, 8.95, 3.5, 1); letrero(-14.05, 8.4, 3.5, -1); masa.caja(k, [0, 8.4, -13.95], [7.3, 0.62, 0.16], 'aluminio', OSCURO, { canto: 0.4 });
    { const lat = -12, f = -13.5, a = [k.p(lat - 0.75, 0.75, f), k.p(lat + 0.75, 0.75, f), k.p(lat + 0.75, 2.55, f), k.p(lat - 0.75, 2.55, f)] as P3[]; avisos.letrero(a, letras.sitio.get('mapa')!); masa.caja(k, [lat, 1.65, f - 0.05], [1.6, 1.9, 0.06], 'aluminio', OSCURO, { canto: 0.4 }); }
    for (let i = 0; i < 16; i++) { const x = (azar() < 0.5 ? -1 : 1) * (5.6 + azar() * 6), f = -4 + azar() * 12, q = en(x, f); gente.push({ x: q[0], y: q[1], z: s.piso + 0.01, turn: mirando(q, en(0, f + 2)), quien: EN_FILA[Math.floor(azar() * EN_FILA.length)], pose: azar() < 0.2 ? CONVERSA : DE_PIE }); }
    techos.push({ ring: borde, z: s.piso + 7 }); pisos.push({ x: s.pos[0], y: s.pos[1], r: 24, en: (x, y) => { const dx = x - s.pos[0], dy = y - s.pos[1], a = -m[1] * dx + m[0] * dy, b = m[0] * dx + m[1] * dy; return Math.abs(a) > ancho || Math.abs(b) > fondo ? undefined : s.piso; } });
  }
}
