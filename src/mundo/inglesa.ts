// Casas inglesas de Teusaquillo, La Soledad o El Polo: cuerpo de ladrillo, ala con hastial, mirador, porche y antejardín con verja.
// Aquí solo se decide; quien dibuja es `piezas/quinta.ts`.
import { asiento, clasesDe, desplazar, en, largo, SALTO, type Lado, type Muro, type Planta } from './barrio.ts';
import { limpiar, type Manzana } from './colonial.ts';
import { cubierta, type Cubierta } from './cubierta.ts';
import { alBorde, dado, dentro, type Point, type Ring } from './lote.ts';
import type { Building } from './plano.ts';
import { traits } from './rasgos.ts';

/** Hueco que pide cada pieza en el muro: ancho, alto y fondo. */
const HUECO: Record<string, [number, number, number]> = { ing_ventana: [1.2, 1.5, 0.16], ing_ventana_triple: [2.4, 1.5, 0.16], ing_puerta: [1.1, 2.4, 0.2], ing_garaje: [2.6, 2.3, 0.26] };
/** Ancho que ocupa por fuera, con su marco de piedra. */
const OCUPA: Record<string, number> = { ing_ventana: 1.76, ing_ventana_triple: 2.96, ing_puerta: 1.5, ing_garaje: 3.04, ing_ventana_redonda: 1.1 };
export const PISO = 3.1, VERJA = 2.32, SALE = 0.55, PENDIENTE = 0.85, HASTIAL = 3.06;
export type Suelta = { pieza: string; l: Lado; x: number; z: number; f: number; giro?: number; escala?: [number, number, number] };
/** Ala que sale del frente y remata en hastial: `x` es su centro en el frente, `e` la talla del hastial. */
export type Ala = { x: number; w: number; e: number; plantas: Planta[] };
export type Tramo = { l: Lado; x0: number; x1: number };
export type Quinta = { id: string; piso: number; pisos: number; h: number; alto: number; plantas: Planta[]; principal: number; alas: Ala[]; techo: Cubierta; /** Alto del alero sobre el piso. */ alero: number; cosas: Suelta[]; madera: string; cal: string; muro: Muro; cerca: { lados: Lado[]; tramos: Tramo[]; muretes: Tramo[] }; caminos: { l: Lado; x: number; w: number; mat: 'laja' | 'concreto' }[]; farol?: { l: Lado; x: number }; chimenea: { p: Point; z: number; l: Lado }; semilla: number };

const MADERAS = ['#422c29', '#203b3b', '#3a2a20', '#33402f', '#4a2f25', '#2c3442'], CALES = ['#fff0cc', '#ffedd6', '#f6ead0', '#fbf3e2'];
/** Ladrillo visto: la textura trae su color y el tinte solo lo acerca al que se ve de lejos. */
export const alLadrillo = (c: number[]): [number, number, number] => { const base = [0.381, 0.115, 0.06], r = c.map((v, i) => v / base[i]), m = Math.max(...r); return r.map((v) => 0.55 + 0.45 * (v / m)) as [number, number, number]; };

export function quintaDe(id: string, b: Building, m: Manzana, otros: Ring[], suelo: (x: number, y: number) => number): Quinta | undefined {
  const anillo = limpiar(b.ring), n = anillo.length; if (n < 3) return undefined; const rasgos = traits(b, 'inglesa'), azar = dado(`quinta ${id} ${b.tint}`), uno = <T,>(l: readonly T[]) => l[Math.floor(azar() * l.length)], semilla = azar();
  const { calles, principal } = asiento(anillo, m.ring, suelo, SALTO.inglesa), clases = clasesDe(anillo, otros, calles), piso = b.base, pisos = Math.max(1, Math.round(b.height / PISO)), h = b.height / pisos, alto = b.height, techo = cubierta(anillo, PENDIENTE, b.culata ?? 0.8), alero = alto - 0.12, sube = techo.cima[0][2];
  const lado = (a: Point, c: Point, clase: Lado['clase']): Lado => ({ a, b: c, largo: largo(a, c), clase, vanos: [] }), lados = (): Lado[] => anillo.map((a, i) => lado(a, anillo[(i + 1) % n], clases[i]));
  const visto: Muro = rasgos.plaster ? { mat: 'estuco', tinte: rasgos.wall as [number, number, number] } : { mat: 'ladrillo', tinte: alLadrillo(rasgos.wall) }, cal = uno(CALES), madera = uno(MADERAS), tudor = pisos > 1 && azar() < 0.42, encalado: Muro = { mat: 'estuco', tinte: cal };
  const plantas: Planta[] = Array.from({ length: pisos }, (_, j) => ({ nivel: j, z0: j * h, z1: (j + 1) * h, anillo, lados: lados(), muro: tudor && j === pisos - 1 ? encalado : visto })), cosas: Suelta[] = [], F = plantas[0].lados[principal], L = F.largo;
  const abrir = (l: Lado, pieza: string, x: number, z: number) => { const [ancho, alto, hondo] = HUECO[pieza]; l.vanos.push({ x, z, ancho, alto, hondo, pieza }); }, alzada = (l: Lado, x: number, w: number) => Math.max(...[-w / 2, 0, w / 2].map((d) => suelo(...en(l.a, l.b, x + d, 0.4)) - piso));

  // Alas: una a un costado, o dos cuando el frente da. El hastial nunca pasa de la cumbrera.
  const alas: Ala[] = [], eMax = Math.min(1, (sube - 0.45) / HASTIAL), poner = (izq: boolean, w: number) => {
    const x = izq ? w / 2 : L - w / 2, A = en(F.a, F.b, x - w / 2, 0), B = en(F.a, F.b, x + w / 2, 0), A2 = en(F.a, F.b, x - w / 2, SALE), B2 = en(F.a, F.b, x + w / 2, SALE);
    alas.push({ x, w, e: w / 5, plantas: Array.from({ length: pisos }, (_, j) => ({ nivel: j, z0: j * h, z1: (j + 1) * h, anillo: [A, A2, B2, B], lados: [lado(A, A2, 'calle'), lado(A2, B2, 'calle'), lado(B2, B, 'calle')], muro: plantas[j].muro })) });
  };
  if (pisos > 1 && eMax > 0.7 && L > 6.4 && techo.faldon(principal, en(F.a, F.b, L / 2, SALE - 0.1)) < 0.6 && techo.faldon(principal, en(F.a, F.b, L / 2, -1)) < 2.4) { const w = Math.min(5 * eMax, L - 2.9), izq = azar() < 0.5; if (w > 3.5) { poner(izq, w); if (L > 2 * w + 3.4 && azar() < 0.6) poner(!izq, w); } }
  const libres: [number, number][] = [[0, L]]; const quitar = (p: number, q: number) => { for (let i = libres.length - 1; i >= 0; i--) { const [a, c] = libres[i]; if (q <= a || p >= c) continue; libres.splice(i, 1, ...([[a, p], [q, c]].filter(([u, v]) => v - u > 0.3) as [number, number][])); } }; for (const a of alas) quitar(a.x - a.w / 2 - 0.05, a.x + a.w / 2 + 0.05);
  const mayor = () => [...libres].sort((p, q) => q[1] - q[0] - p[1] + p[0])[0];

  // Entrada: puerta con porche en el paño libre más grande, y el garaje donde quepa.
  const [p0, p1] = mayor(), hueco = p1 - p0, puerta = hueco < 4.2 ? (p0 + p1) / 2 : azar() < 0.5 ? p0 + 1.55 : p1 - 1.55, caminos: Quinta['caminos'] = [{ l: F, x: puerta, w: 1.15, mat: 'laja' }], accesos: [number, number, 'puerta' | 'carro'][] = [[puerta, 1.12, 'puerta']]; abrir(F, 'ing_puerta', puerta, Math.max(0.01, alzada(F, puerta, 1.1)));
  if (pisos > 1) cosas.push({ pieza: 'ing_porche', l: F, x: puerta, z: F.vanos[0].z, f: 0 }); const media = pisos > 1 ? 1.34 : 0.85; quitar(puerta - media, puerta + media); if (azar() < 0.7) cosas.push({ pieza: 'ing_farol', l: F, x: puerta + (puerta > L / 2 ? -1 : 1) * 0.92, z: F.vanos[0].z + 1.72, f: 0 });
  let garaje = azar() < 0.55; if (garaje) { const [q0, q1] = mayor() ?? [0, 0]; const ala = alas.find((a) => a.w > 3.7); if (q1 - q0 > 3.2) { const x = Math.abs(q0 - puerta) < Math.abs(q1 - puerta) ? q1 - 1.6 : q0 + 1.6; abrir(F, 'ing_garaje', x, Math.max(0.01, alzada(F, x, 2.6))); quitar(x - 1.6, x + 1.6); caminos.push({ l: F, x, w: 2.7, mat: 'concreto' }); accesos.push([x, 2.8, 'carro']); } else if (ala) { const l = ala.plantas[0].lados[1]; abrir(l, 'ing_garaje', ala.w / 2, Math.max(0.01, alzada(l, ala.w / 2, 2.6))); caminos.push({ l: F, x: ala.x, w: 2.7, mat: 'concreto' }); accesos.push([ala.x, 2.8, 'carro']); } else garaje = false; }

  /** Reparte ventanas en un paño libre. Las casas de madera a la vista llenan lo demás con entramado. */
  const llenar = (l: Lado, j: number, q0: number, q1: number, ganas: number, vigas: boolean) => {
    const w = q1 - q0, z = j * h + 0.88, c = w < 1.9 ? 0 : Math.max(1, Math.floor(w / 3.3)), usados: [number, number][] = [];
    for (let i = 0; i < c; i++) { if (azar() > ganas) continue; const x = q0 + ((i + 0.5) * w) / c, pieza = w / c > 3.15 && azar() < 0.5 ? 'ing_ventana_triple' : 'ing_ventana'; if (alzada(l, x, 1.6) > z - 0.25) continue; abrir(l, pieza, x, z); usados.push([x - OCUPA[pieza] / 2, x + OCUPA[pieza] / 2]); }
    if (!c && w > 1.2 && j && ganas > 0.8 && !vigas) cosas.push({ pieza: 'ing_ventana_redonda', l, x: (q0 + q1) / 2, z: j * h + 1.27, f: 0.071 });
    if (vigas) { let x = q0; for (const [p, q] of [...usados, [q1, q1] as [number, number]]) { const v = p - x; if (v > 0.8) { const k = Math.max(1, Math.round(v / 1.5)); for (let i = 0; i < k; i++) cosas.push({ pieza: (i + Math.round(semilla * 9)) % 2 ? 'ing_entramado' : 'ing_entramado_aspa', l, x: x + ((i + 0.5) * v) / k, z: j * h, f: 0.012, escala: [v / k / 1.5, h / PISO, 1] }); } x = q; } }
  };
  const vigas = (j: number) => tudor && j === pisos - 1;
  for (const [q0, q1] of [...libres]) llenar(F, 0, q0, q1, 0.95, false);
  for (let j = 1; j < pisos; j++) { let x = 0; for (const a of [...alas].sort((p, q) => p.x - q.x)) { if (a.x - a.w / 2 - x > 0.8) llenar(plantas[j].lados[principal], j, x, a.x - a.w / 2 - 0.05, 0.92, vigas(j)); x = a.x + a.w / 2 + 0.05; } if (L - x > 0.8) llenar(plantas[j].lados[principal], j, x, L, 0.92, vigas(j)); }
  for (const a of alas) { const conCarro = a.plantas[0].lados[1].vanos.length > 0, mirador = !conCarro && a.w > 3.4 && azar() < 0.62; a.plantas.forEach((p, j) => { const l = p.lados[1]; if (l.vanos.length) return; if (mirador || (conCarro && j === 1 && azar() < 0.3)) cosas.push({ pieza: 'ing_mirador', l, x: a.w / 2, z: j * h, f: 0, escala: [1, h / PISO, 1] }); else if (a.w > 4.72 && (vigas(j) || (j && azar() < 0.4))) { abrir(l, 'ing_ventana', a.w / 2, j * h + 0.88); for (const s of [-1, 1]) cosas.push({ pieza: s < 0 ? 'ing_entramado' : 'ing_entramado_aspa', l, x: a.w / 2 + s * 1.62, z: j * h, f: 0.012, escala: [1, h / PISO, 1] }); } else abrir(l, a.w > 3.3 ? 'ing_ventana_triple' : 'ing_ventana', a.w / 2, j * h + 0.88); }); }
  for (const p of plantas) p.lados.forEach((l, i) => { if (i === principal || l.clase === 'medianera' || l.largo < 1.9) return; llenar(l, p.nivel, 0.15, l.largo - 0.15, l.clase === 'calle' ? 0.9 : 0.55, vigas(p.nivel) && l.clase === 'calle'); });

  // Techo: buhardillas en el faldón del frente, chimenea contra la cumbrera.
  const pend = (() => { const p = en(F.a, F.b, L / 2, 0), q = en(F.a, F.b, L / 2, -1); return techo.faldon(principal, q) - techo.faldon(principal, p); })(), sobre = (x: number, f: number) => alero + techo.faldon(principal, en(F.a, F.b, x, f));
  if (pend < 1.3 && sube > 2.7) { const huecos: [number, number][] = []; let x = 0; for (const a of [...alas].sort((p, q) => p.x - q.x)) { huecos.push([x, a.x - a.w / 2 - 0.3]); x = a.x + a.w / 2 + 0.3; } huecos.push([x, L]); for (const [q0, q1] of huecos) { const w = q1 - q0 - (q0 ? 0 : 0.6) - (q1 === L ? 0.6 : 0), c = Math.min(2, Math.floor(w / 2.7)); for (let i = 0; i < c; i++) if (azar() < 0.72) { const x = q0 + (q0 ? 0 : 0.6) + ((i + 0.5) * w) / c; cosas.push({ pieza: 'ing_buhardilla', l: F, x, z: sobre(x, -0.55) - 0.02, f: -0.55 }); } } }
  const [c0, c1] = techo.cima, u = 0.2 + azar() * 0.6, chimenea = { p: [c0[0] + (c1[0] - c0[0]) * u, c0[1] + (c1[1] - c0[1]) * u] as Point, z: alero + sube - 2.2, l: F };

  // Antejardín: verja con portillo frente a la puerta, setos detrás y muretes contra los vecinos.
  const medio = (i: number) => { const a = anillo[i], c = anillo[(i + 1) % n], q = en(a, c, largo(a, c) / 2, 0); let d = 9; for (const o of otros) d = Math.min(d, dentro(q, o) ? 0 : alBorde(q, o).d); return Math.min(0.7, Math.max(0, d / 2 - 0.12)); }, fuera = desplazar(anillo, clases.map((c, i) => (calles.includes(i) ? VERJA : c === 'medianera' ? 0 : medio(i)))), cercas = fuera.map((a, i) => lado(a, fuera[(i + 1) % n], clases[i])), tramos: Tramo[] = [], muretes: Tramo[] = [];
  cercas.forEach((l, i) => {
    if (!calles.includes(i)) { for (const s of [-1, 1]) { const v = (i + s + n) % n; if (calles.includes(v)) muretes.push({ l, x0: s < 0 ? 0 : Math.max(0, l.largo - VERJA - 0.4), x1: s < 0 ? Math.min(l.largo, VERJA + 0.4) : l.largo }); } return; }
    let x = 0; if (i === principal) for (const [ax, w, que] of [...accesos].sort((p, q) => p[0] - q[0])) { const p = en(F.a, F.b, ax, VERJA), at = Math.hypot(p[0] - l.a[0], p[1] - l.a[1]); if (at - w / 2 - x > 0.25) tramos.push({ l, x0: x, x1: at - w / 2 }); x = at + w / 2; if (que === 'puerta') cosas.push({ pieza: 'ing_portillo', l, x: at, z: suelo(...en(l.a, l.b, at, 0)) - piso, f: 0 }); }
    if (l.largo - x > 0.25) tramos.push({ l, x0: x, x1: l.largo });
  });
  for (const t of tramos) { const c = Math.max(1, Math.round((t.x1 - t.x0) / 3)), w = (t.x1 - t.x0) / c, z = (x: number, f: number) => suelo(...en(t.l.a, t.l.b, x, f)) - piso; if (w > 0.9) for (let i = 0; i < c; i++) { const x = t.x0 + (i + 0.5) * w; cosas.push({ pieza: 'ing_verja', l: t.l, x, z: z(x, 0) - 0.02, f: 0, escala: [w / 3, 1, 1] }); const s = Math.max(1, Math.round(w / 1.6)); if (semilla < 0.8) for (let j = 0; j < s; j++) { const q = t.x0 + i * w + ((j + 0.5) * w) / s; cosas.push({ pieza: 'ing_seto', l: t.l, x: q, z: z(q, -0.56) - 0.02, f: -0.56, giro: azar() < 0.5 ? 0 : Math.PI, escala: [w / s / 1.6, 0.8 + azar() * 0.35, 0.9] }); } } }
  // Enredadera en un paño ciego.
  if (azar() < 0.55) { const huecos: [Lado, number][] = []; for (const l of plantas[0].lados) if (l.clase !== 'medianera') { let x = 0; for (const v of [...l.vanos, ...cosas.filter((c) => c.l === l && c.pieza === 'ing_porche').map((c) => ({ x: c.x, ancho: 2 }))].sort((p, q) => p.x - q.x)) { if (v.x - v.ancho / 2 - x > 2) huecos.push([l, (x + v.x - v.ancho / 2) / 2]); x = v.x + v.ancho / 2; } } if (huecos.length) { const [l, x] = uno(huecos); cosas.push({ pieza: 'ing_enredadera', l, x, z: alzada(l, x, 1), f: 0.033 }); } }
  return { id, piso, pisos, h, alto, plantas, principal, alas, techo, alero, cosas, madera, cal, muro: visto, cerca: { lados: cercas, tramos, muretes }, caminos, farol: cosas.filter((c) => c.pieza === 'ing_farol').map(({ l, x }) => ({ l, x }))[0], chimenea, semilla };
}
/** Las casas de una manzana, de a una. */
export function* quintas(m: Manzana, edificios: Building[], suelo: (x: number, y: number) => number): Generator<Quinta> { const anillos = m.edificios.map((i) => limpiar(edificios[i].ring)); for (const [n, i] of m.edificios.entries()) { const q = quintaDe(`${m.id}-${n}`, edificios[i], m, anillos.filter((_, k) => k !== n), suelo); if (q) yield q; } }
