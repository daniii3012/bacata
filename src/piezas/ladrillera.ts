// Ladrillera: levanta los edificios de ladrillo piso a piso, con placa vista, último piso retirado, azotea y antejardín.
import { DE_PIE } from '../arte/gente.ts';
import { RETIRO, type Lado } from '../mundo/barrio.ts';
import { LOSA, PISO, type Edificio } from '../mundo/ladrillo.ts';
import { dado, type Point } from '../mundo/lote.ts';
import type { Taller } from './cuadra.ts';
import { cerrarJardin } from './jardin.ts';
import { color, Marco, type Color } from './kit.ts';
import { cara, pared, tinteDe } from './muros.ts';

const PLACA = color('#eddbbc'), COCIDO: Color = [1 / 2.6, 1 / 2.6, 1 / 2.6], AZOTEA = color('#c9bfae'), TERRAZA = color('#d9ccb6');
const alcance = (nombres: string[], cerca: number, lejos: number, sombra = true) => Object.fromEntries(nombres.map((n) => [`lad_${n}`, { cerca, lejos, sombra }]));
export const ALCANCES_LADRILLO = { ...alcance(['ventana', 'ventanal', 'ventana_corrida', 'ventana_bano', 'ventana_esquina'], 15, 150, false), ...alcance(['balcon', 'balcon_hierro', 'jardinera'], 17, 130), ...alcance(['celosia'], 14, 120, false), ...alcance(['porteria', 'garaje', 'caseta'], 20, 95), ...alcance(['escalonado', 'torre_escalera', 'cuarto', 'chimenea'], 20, 170), ...alcance(['remate', 'claraboya', 'ductos'], 16, 130, false), ...alcance(['reja', 'reja_portal', 'muro_bajo'], 13, 85) };

export function* levantarLadrillo(o: Taller, q: Edificio): Generator<void> {
  const { masa: m } = o, azar = dado(`azotea ${q.id}`), tono = { a: color(q.madera), b: q.muro.mat === 'cocido' ? tinteDe(q.muro) : COCIDO }, marco = (l: Lado) => new Marco(l.a, l.b, q.piso), e = q.h / PISO, F = q.plantas.find((p) => !p.nivel)!.lados[q.principal], kF = marco(F), alto = q.alto, techo = q.atico?.anillo ?? q.plantas[0].anillo;
  const bajo = (l: Lado, x: number) => o.suelo(...marco(l).planta(x, 0.4)) - q.piso, muro = (l: Lado, z0: number, z1: number) => {
    if (l.largo < 0.05) return; const k = marco(l), pie = Math.max(z0, Math.min(...[0, 0.25, 0.5, 0.75, 1].map((u) => bajo(l, u * l.largo))) - 0.35); if (pie > z1 - 0.02) return;
    pared(m, k, pie, z1, l.vanos, (x, z) => Math.min(1, 0.55 + Math.max(0, z - bajo(l, x)) * 0.4), q.muro, q.semilla, tono.a); for (const v of l.vanos) if (!v.hueco && v.pieza !== 'lad_celosia') o.reparto.poner(v.pieza, k.m(v.x, v.z, 0, { escala: [1, e, 1] }), { ...tono, suerte: azar() });
    m.caja(k, [l.largo / 2, z1 - LOSA / 2, -0.02], [l.largo + 0.1, LOSA, 0.14], 'concreto', PLACA, { canto: 0.3, suerte: q.semilla });
  };
  const remate = (l: Lado, x0: number, x1: number, z: number) => { const c = Math.max(1, Math.round((x1 - x0) / 3)), w = (x1 - x0) / c; if (w > 0.4) for (let i = 0; i < c; i++) o.reparto.poner('lad_remate', marco(l).m(x0 + (i + 0.5) * w, z, 0, { escala: [w / 3, 0.92, 1] }), { ...tono, suerte: azar() }); };
  for (const p of q.plantas) { for (const l of p.lados) muro(l, p.z0, p.z1); yield; }
  if (q.atico && q.terraza !== undefined) {
    const { lados, frente } = q.atico, z = q.terraza; cara(m, q.plantas[0].anillo, q.piso + z - 0.01, 'laja', TERRAZA, 0.95, 1); lados.forEach((l, i) => { if (i !== q.principal) muro(l, z, alto); else m.caja(marco(l), [l.largo / 2, alto - LOSA / 2, 0.02], [l.largo + 0.1, LOSA, 0.16], 'concreto', PLACA, { canto: 0.3 }); });
    q.plantas[0].lados.forEach((l, i) => { if (q.clases[i] !== 'calle') return; if (i !== q.principal) remate(l, 0, l.largo, z); else { remate(l, 0, frente[0], z); remate(l, frente[1], l.largo, z); } }); yield;
  }
  cara(m, techo, q.piso + alto - 0.02, 'concreto', AZOTEA, 0.95, 1); { const lados = q.atico?.lados ?? q.plantas[q.plantas.length - 1].lados; for (const l of lados) remate(l, 0, l.largo, alto); }
  for (const c of q.cosas) o.reparto.poner(c.pieza, marco(c.l).m(c.x, c.z, c.f, { giro: c.giro ?? 0, escala: c.escala }), { ...tono, suerte: azar() });
  { const enF = (p: Point): [number, number] => { const d = [p[0] - F.a[0], p[1] - F.a[1]]; return [d[0] * kF.ux + d[1] * kF.uy, d[0] * kF.uy - d[1] * kF.ux]; }; for (const { pieza, p } of q.encima) { const [x, f] = enF(p); o.reparto.poner(pieza, kF.m(x, alto - 0.02, f + (pieza === 'lad_cuarto' ? 2 : pieza === 'lad_claraboya' ? 0.75 : 0.3)), { ...tono, suerte: azar() }); } }
  yield;
  const torre = q.cosas.filter((c) => c.pieza === 'lad_torre_escalera').pop(); if (torre) { const k = marco(torre.l), z = torre.z + 2.8 * (torre.escala?.[1] ?? 1); m.caja(k, [torre.x, z + 0.1, RETIRO / 2 + 0.02], [3.26, 0.16, RETIRO + 0.2], 'concreto', PLACA, { canto: 0.3 }); for (const d of [-0.9, 0, 0.9]) o.fijos.push([...k.planta(torre.x + d, 1.15), 1]); }

  cerrarJardin(o, q, q.hondo);
  if (q.porteria) { const { l, x, z } = q.porteria, k = marco(l), p = k.planta(x, 0.55), r = k.planta(x - 0.8, -0.75); o.faroles.push([p[0], q.piso + z + 2.35, p[1], 0.5, false], [r[0], q.piso + z + 2.2, r[1], 0.4, false]); if (azar() < 0.22) o.gente.push({ p: k.planta(x + 1.1, 0.85), mira: k.planta(x + 1.1, 6), quien: azar() < 0.6 ? 'oficinista' : 'senora', pose: DE_PIE }); }
  yield;
}
