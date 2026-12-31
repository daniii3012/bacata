// Quinta: levanta las casas inglesas con sus alas, hastiales, miradores, buhardillas y antejardín.
import { DE_PIE } from '../arte/gente.ts';
import { en, type Lado, type Muro } from '../mundo/barrio.ts';
import { HASTIAL, PISO, VERJA, type Quinta } from '../mundo/inglesa.ts';
import { dado } from '../mundo/lote.ts';
import type { Taller } from './cuadra.ts';
import { color, Marco } from './kit.ts';
import { CEMENTO, hileras, lomo, pared, por, tejado, tinteDe, type P3 } from './muros.ts';

const TEJAS = ['#d58d74', '#c67d64', '#dc9c80', '#b9735e'], LADRILLO = color('#f3dccb'), PIEDRA = color('#eadcc0'), LAJA = color('#d9ccb6');
const alcance = (nombres: string[], cerca: number, lejos: number, sombra = true) => Object.fromEntries(nombres.map((n) => [`ing_${n}`, { cerca, lejos, sombra }]));
export const ALCANCES_INGLESA = { ...alcance(['ventana', 'ventana_triple', 'ventana_redonda', 'puerta', 'garaje'], 17, 95, false), ...alcance(['mirador', 'porche', 'hastial'], 20, 130), ...alcance(['buhardilla', 'chimenea'], 20, 165), ...alcance(['borde', 'cumbrera', 'entramado', 'entramado_aspa'], 15, 95, false), ...alcance(['verja', 'portillo'], 11, 75), ...alcance(['seto', 'enredadera'], 11, 80), ...alcance(['farol'], 13, 45, false) };
const resta = (p: P3, q: P3) => [p[0] - q[0], p[1] - q[1], p[2] - q[2]];

export function* levantarQuinta(o: Taller, q: Quinta): Generator<void> {
  const { masa: m } = o, azar = dado(`jardin ${q.id}`), tono = { a: color(q.madera), b: color(q.cal) }, marco = (l: Lado) => new Marco(l.a, l.b, q.piso), teja = color(TEJAS[Math.floor(azar() * TEJAS.length)]), F = q.plantas[0].lados[q.principal], kF = marco(F), alto = q.alto;
  const muro = (l: Lado, z0: number, z1: number, mat: Muro, nivel: number) => { if (l.largo < 0.05) return; const k = marco(l), bajo = (x: number) => o.suelo(...k.planta(x, 0.4)) - q.piso, pie = nivel ? z0 : Math.min(...[0, 0.5, 1].map((u) => bajo(u * l.largo))) - 0.35; pared(m, k, pie, z1, l.vanos, (x, z) => Math.min(1, 0.55 + Math.max(0, z - bajo(x)) * 0.4) * (1 - 0.3 * Math.max(0, Math.min(1, (z - alto + 0.8) / 0.8))), mat, q.semilla, tono.a); for (const v of l.vanos) o.reparto.poner(v.pieza, k.m(v.x, v.z), { ...tono, suerte: azar() }); };
  /** Hilada de piedra que separa los pisos y zócalo al pie. */
  const imposta = (l: Lado, z: number) => { if (l.largo > 0.3) m.caja(marco(l), [l.largo / 2, z, 0.015], [l.largo + 0.06, 0.15, 0.09], 'canteria', PIEDRA, { canto: 0.5, suerte: q.semilla }); };
  for (const p of q.plantas) { for (const l of p.lados) { muro(l, p.z0, p.z1, p.muro, p.nivel); if (p.nivel && l.clase !== 'medianera') imposta(l, p.z0); } yield; }
  for (const a of q.alas) { for (const p of a.plantas) for (const l of p.lados) { muro(l, p.z0, p.z1, p.muro, p.nivel); if (p.nivel) imposta(l, p.z0); } yield; }

  // Techo principal con cumbrera de piezas.
  const cumbrera = (p: P3, r: P3) => { const d = Math.hypot(r[0] - p[0], r[2] - p[2]), n = Math.max(1, Math.round(d / 3)), k = new Marco([p[0], -p[2]], [r[0], -r[2]], p[1]); if (d < 0.4) return; for (let i = 0; i < n; i++) o.reparto.poner('ing_cumbrera', k.m(((i + 0.5) * d) / n, 0.02, 0, { escala: [d / n / 3, 1, 1] }), { ...tono, suerte: azar() }); };
  tejado(m, q.techo, q.piso + q.alero, teja, false); { const [c, d] = q.techo.cima.map((p): P3 => [p[0], q.piso + q.alero + p[2], -p[1]]); cumbrera(c, d); } yield;
  const z0 = (k: Marco, x: number, f: number) => q.alero + q.techo.faldon(q.principal, k.planta(x, f));
  /** Techito a dos aguas que sale del faldón grande y se pierde en él. */
  const techito = (k: Marco, x: number, cima: number, medio: number, baja: number, desde: number, tapa: boolean) => {
    const pend = baja / medio, c = Math.cos(Math.atan(pend)), s = Math.sin(Math.atan(pend)); let hasta = desde; while (hasta > desde - 9 && z0(k, x, hasta) < cima) hasta -= 0.1; const l = desde - hasta, a = k.p(x, cima, desde), U = resta(k.p(x, cima, desde - 1), a);
    for (const g of [-1, 1]) { const tope = (u: number) => Math.max(0, Math.min(medio, (cima - z0(k, x, desde - u)) / pend)) / c; hileras(m, a, U, resta(k.p(x + g * c, cima - s, desde), a), resta(k.p(x + g * s, cima + c, desde), a), l, tope, teja); let fin = 0; while (fin < l && tope(fin) > medio / c - 0.05) fin += 0.1; if (tapa && fin > 0.2) { const q0: P3[] = [k.p(x + g * medio, cima - baja - 0.12, desde), k.p(x + g * medio, cima - baja - 0.12, desde - fin), k.p(x + g * medio, cima - baja + 0.02, desde - fin), k.p(x + g * medio, cima - baja + 0.02, desde)]; m.cara(g > 0 ? q0 : q0.reverse(), 'madera', tono.a, { ao: 0.8, canto: 0.4 }); const b: P3[] = [k.p(x + g * medio, cima - baja - 0.1, desde), k.p(x, cima - 0.1, desde), k.p(x, cima - 0.1, desde - 0.3), k.p(x + g * medio, cima - baja - 0.1, desde - 0.3)]; m.cara(g > 0 ? b : b.reverse(), 'madera', por(tono.a, 0.8), { ao: 0.5 }); } }
    return l;
  };
  for (const a of q.alas) {
    const l = a.plantas[0].lados[1], k = marco(l), x = a.w / 2, e = a.e, cima = alto + HASTIAL * e, r = techito(k, x, cima, 2.5 * e + 0.15, (HASTIAL + 0.1) * e, 0.32, true);
    o.reparto.poner('ing_hastial', k.m(x, alto, 0, { escala: [e, e, 1] }), { ...tono, suerte: azar() }); for (const g of [-1, 1]) o.reparto.poner('ing_borde', k.m(x + g * 1.249 * e, alto + 1.434 * e, 0.166, { giro: g > 0 ? Math.PI : 0, escala: [1.293 * e, 1.293 * e, 1] }), { ...tono, suerte: azar() });
    cumbrera(k.p(x, cima, 0.34), k.p(x, cima, 0.32 - r)); yield;
  }
  for (const c of q.cosas) {
    if (c.pieza === 'ing_buhardilla') { techito(kF, c.x, c.z + 2.08, 0.97, 0.98, c.f - 1.3, false); for (const g of [-1, 1]) { const x = c.x + g * 0.74, t: P3[] = [kF.p(x, z0(kF, x, c.f - 1.2) - 0.05, c.f - 1.2), kF.p(x, c.z + 1.3, c.f - 2.1), kF.p(x, c.z + 1.3, c.f - 1.2)]; m.cara(g > 0 ? t : t.reverse(), 'estuco', tono.b, { ao: 0.75 }); } }
    o.reparto.poner(c.pieza, marco(c.l).m(c.x, c.z, c.f, { giro: c.giro ?? 0, escala: c.escala }), { ...tono, suerte: azar() });
  }
  { const { p, z } = q.chimenea, d = [p[0] - F.a[0], p[1] - F.a[1]], x = d[0] * kF.ux + d[1] * kF.uy, f = d[0] * kF.uy - d[1] * kF.ux; o.reparto.poner('ing_chimenea', kF.m(x, z, f + 0.4), { ...tono, suerte: azar() }); }
  yield;

  // Antejardín: caminos a la puerta y al garaje, muretes de vecino y lo que frena a quien camina.
  for (const c of q.caminos) { const k = marco(c.l), f0 = VERJA + 0.14, n = 4, P = (x: number, f: number): P3 => { const p = k.planta(x, f); return [p[0], o.suelo(...p) + 0.045, -p[1]]; }; for (let i = 0; i < n; i++) { const s = (f0 * i) / n, t = (f0 * (i + 1)) / n; m.cara([P(c.x - c.w / 2, t), P(c.x + c.w / 2, t), P(c.x + c.w / 2, s), P(c.x - c.w / 2, s)], c.mat, c.mat === 'laja' ? LAJA : CEMENTO, { ao: 0.92, suerte: q.semilla }); } }
  for (const t of q.cerca.muretes) { const k = marco(t.l), w = t.x1 - t.x0, x = (t.x0 + t.x1) / 2, z = Math.min(...[t.x0, x, t.x1].map((v) => o.suelo(...en(t.l.a, t.l.b, v, 0)))) - q.piso; if (w < 0.3) continue; m.caja(k, [x, z + 0.42, -0.08], [w, 1.04, 0.16], 'ladrillo', LADRILLO, { ao: 0.9, canto: 0.05, suerte: 0.5 }).caja(k, [x, z + 0.97, -0.08], [w + 0.04, 0.07, 0.24], 'canteria', PIEDRA, { canto: 0.5 }); }
  for (const t of [...q.cerca.tramos, ...q.cerca.muretes]) { const n = Math.max(1, Math.round((t.x1 - t.x0) / 0.8)); for (let i = 0; i < n; i++) o.fijos.push([...en(t.l.a, t.l.b, t.x0 + ((i + 0.5) * (t.x1 - t.x0)) / n, 0), 0.3]); }
  if (q.farol) { const p = kF.planta(q.farol.x, 0.34); o.faroles.push([p[0], q.piso + 1.98, p[1], 0.34, false]); }
  if (azar() < 0.07) { const x = q.caminos[0].x; o.gente.push({ p: kF.planta(x + 0.3, 1.75), mira: kF.planta(x, 5), quien: azar() < 0.5 ? 'senora' : 'abuelo', pose: DE_PIE }); }
  yield;
}
