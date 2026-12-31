// Comercio popular de San Victorino, el Restrepo o el Policarpa: locales abiertos a la calle, avisos de caja, bodegas y oficinas arriba.
// Aquí solo se decide; quien dibuja es `piezas/tendero.ts`.
import { alLadrillo, type Suelta } from './antejardin.ts';
import { asiento, clasesDe, en, HUECOS, largo, SALTO, type Lado, type Muro, type Planta } from './barrio.ts';
import { limpiar, type Manzana } from './colonial.ts';
import { dado, dentro, type Point, type Ring } from './lote.ts';
import type { Building } from './plano.ts';
import { traits } from './rasgos.ts';

export type Oficio = 'ropa' | 'zapatos' | 'telas' | 'ferreteria' | 'panaderia' | 'cafeteria' | 'pasaje' | 'otros';
/** A qué se dedica cada barrio. */
const GREMIOS: Record<string, Partial<Record<Oficio, number>>> = {
  'san-victorino': { ropa: 6, telas: 1, zapatos: 2, pasaje: 2, otros: 2, cafeteria: 1, panaderia: 1 }, policarpa: { telas: 8, ropa: 1, cafeteria: 1, otros: 1 }, restrepo: { zapatos: 7, ropa: 2, panaderia: 1, cafeteria: 1, pasaje: 1, otros: 2 }, ricaurte: { otros: 6, ferreteria: 2, cafeteria: 1, panaderia: 1 }, paloquemao: { ferreteria: 3, otros: 3, cafeteria: 2, panaderia: 1 },
  martires: { ferreteria: 6, otros: 3, ropa: 1, cafeteria: 1 }, talleres: { ferreteria: 6, otros: 3, cafeteria: 1 }, galerias: { ropa: 3, cafeteria: 3, panaderia: 1, zapatos: 1, otros: 2, pasaje: 1 }, techo: { otros: 3, ferreteria: 2, ropa: 2, cafeteria: 2, panaderia: 1 }, venecia: { ropa: 3, zapatos: 2, otros: 3, cafeteria: 2, panaderia: 1, pasaje: 1 },
};
const LOCAL: Record<Exclude<Oficio, 'otros'>, string> = { ropa: 'com_local_ropa', zapatos: 'com_local_zapatos', telas: 'com_local_telas', ferreteria: 'com_ferreteria', panaderia: 'com_panaderia', cafeteria: 'com_cafeteria', pasaje: 'com_pasaje' };
const HUECO: Record<string, [number, number, number]> = { com_ventana_bodega: [2.4, 1.6, 0.58], com_ventana_oficina: [1.5, 1.5, 0.58] };
export type Local = { l: Lado; x: number; z: number; oficio: Oficio; pieza: string; /** Número del aviso dentro de los de su oficio. */ aviso: number; abierto: boolean; toldo: boolean; tinte: string };
export type Negocio = { id: string; piso: number; pisos: number; alto: number; plantas: Planta[]; principal: number; clases: Lado['clase'][]; locales: Local[]; cosas: Suelta[]; bandera: { l: Lado; x: number; z: number; de: Local }[]; anden: { pieza: string; p: Point; mira: Point; tinte?: string; radio: number }[]; encima: { pieza: string; p: Point }[]; alero: string; bajo: string; semilla: number };
const TINTES = ['#087c83', '#a94525', '#a23143', '#2f5d8c', '#3f7a3f', '#c98a1e', '#33373d', '#7a3f8c'], ENCHAPES = ['#efd5a4', '#f2ead8', '#cfdcd6', '#e3b9a0', '#c9d3dc', '#d8c9a8'];
/** Alto del primer piso, hasta la placa. */
export const BAJOS = 3.74;

export function negocioDe(id: string, b: Building, m: Manzana, otros: Ring[], suelo: (x: number, y: number) => number): Negocio | undefined {
  const anillo = limpiar(b.ring), n = anillo.length; if (n < 3) return undefined; const rasgos = traits(b, 'comercio'), azar = dado(`negocio ${id} ${b.tint}`), uno = <T,>(l: readonly T[]) => l[Math.floor(azar() * l.length)], semilla = azar();
  const { calles, principal } = asiento(anillo, m.ring, suelo, SALTO.comercio), clases = clasesDe(anillo, otros, calles), piso = b.base, pisos = Math.max(1, Math.round(b.height / 3.2)), alto = b.height, h = pisos > 1 ? (alto - BAJOS) / (pisos - 1) : 0, z0 = (j: number) => (j ? BAJOS + (j - 1) * h : 0);
  const visto: Muro = rasgos.plaster ? { mat: semilla < 0.6 ? 'estuco' : 'panete', tinte: rasgos.wall as [number, number, number] } : { mat: 'ladrillo', tinte: alLadrillo(rasgos.wall) }, bajo = uno(ENCHAPES), plantas: Planta[] = Array.from({ length: pisos }, (_, j) => ({ nivel: j, z0: z0(j), z1: j === pisos - 1 ? alto : z0(j + 1), anillo, lados: anillo.map((a, i): Lado => { const c = anillo[(i + 1) % n]; return { a, b: c, largo: largo(a, c), clase: clases[i], vanos: [] }; }), muro: j ? visto : { mat: 'enchape', tinte: bajo } }));
  const alz = (l: Lado, x: number, w: number) => Math.max(...[-w / 2, 0, w / 2].map((d) => suelo(...en(l.a, l.b, Math.max(0, Math.min(l.largo, x + d)), 0.4)) - piso)), gremio = GREMIOS[m.barrio] ?? GREMIOS.techo, total = Object.values(gremio).reduce((s, v) => s + v, 0), toca = (): Oficio => { let r = azar() * total; for (const [k, v] of Object.entries(gremio)) if ((r -= v) < 0) return k as Oficio; return 'otros'; };
  const locales: Local[] = [], cosas: Suelta[] = [], bandera: Negocio['bandera'] = [], anden: Negocio['anden'] = [], puertas: string[] = ['bar_puerta', 'bar_puerta_reja'];

  // Primer piso: un local tras otro y la puerta angosta que sube.
  calles.forEach((i) => {
    const l = plantas[0].lados[i], sube = i === principal && pisos > 1 && l.largo > 4.7, cabe = (x: number) => dentro(en(l.a, l.b, x, -1.24), anillo), borde = (desde: number, paso: number) => { let x = desde; for (let k = 0; k < 14 && !cabe(x + paso); k++) x += paso; return x; }, x0 = borde(0.12, 0.2), x1 = borde(l.largo - 0.12, -0.2), W = x1 - x0 - (sube ? 1.35 : 0), c = Math.floor(W / 3.16); if (c < 1) { if (i === principal) { const [w, a, f] = HUECOS.bar_puerta, x = l.largo / 2; if (l.largo > w + 0.3) l.vanos.push({ x, z: Math.max(0.01, alz(l, x, 1)), ancho: w, alto: a, hondo: f, pieza: 'bar_puerta' }); } return; }
    const w = W / c, donde = sube ? Math.floor(azar() * (c + 1)) : -1; let x = x0;
    for (let k = 0; k <= c; k++) {
      if (k === donde) { const pieza = uno(puertas), [a, t, f] = HUECOS[pieza], px = x + 0.675; l.vanos.push({ x: px, z: Math.max(0.01, alz(l, px, 1)), ancho: a, alto: t, hondo: f, pieza }); x += 1.35; } if (k === c) break;
      const px = x + w / 2, oficio = toca(), cerrado = oficio === 'otros' ? azar() < 0.45 : azar() < 0.07, pieza = oficio === 'otros' || cerrado ? (cerrado ? 'com_persiana' : 'com_persiana_media') : LOCAL[oficio], z = Math.min(0.45, Math.max(-0.7, alz(l, px, 2.6))) + 0.012, t = pieza === 'com_pasaje' ? 3.2 : 3; l.vanos.push({ x: px, z, ancho: 3, alto: t, hondo: 0, pieza, hueco: true });
      const de: Local = { l, x: px, z, oficio, pieza, aviso: Math.floor(azar() * 1000), abierto: !cerrado, toldo: !cerrado && oficio !== 'pasaje' && azar() < 0.34, tinte: uno(TINTES) }; locales.push(de); if (k && k !== donde && azar() < 0.3) bandera.push({ l, x: x, z: z + 2.62, de }); x += w;
      if (cerrado) continue; const saca = (que: string, dx: number, f: number, radio: number, tinte?: string) => anden.push({ pieza: que, p: en(l.a, l.b, px + dx, f), mira: en(l.a, l.b, px + dx + (azar() - 0.5) * 2, f + 5), tinte, radio });
      if (oficio === 'ropa' || (oficio === 'telas' && azar() < 0.3)) { for (const dx of [-1.15, -0.55]) if (azar() < 0.62) saca(azar() < 0.6 ? 'com_maniqui' : 'com_maniqui_media', dx, 0.42 + azar() * 0.16, 0.26, uno(['#d83944', '#ebae24', '#279b92', '#3b5fa8', '#e8e2d2', '#7a3f8c'])); if (azar() < 0.4) saca('com_perchero', 0.72, 0.62, 0.42, uno(['#279b92', '#d83944', '#ebae24'])); }
      else if (oficio === 'cafeteria' && azar() < 0.5) { const s = azar() < 0.5 ? -0.75 : 0.75; saca('ofi_mesa', s, 0.47, 0.42); const color = uno(['#c23a2b', '#1f6f8c', '#e8e4da', '#2f7a4a']); for (const g of [-1, 1]) if (azar() < 0.85) { const p = en(l.a, l.b, px + s + g * 0.62, 0.47); anden.push({ pieza: 'ofi_silla', p, mira: en(l.a, l.b, px + s, 0.47), tinte: color, radio: 0.24 }); } }
      else if ((oficio === 'ferreteria' || oficio === 'otros') && azar() < 0.24) saca(azar() < 0.5 ? 'ofi_bultos' : 'ofi_guacales', azar() < 0.5 ? -0.95 : 0.95, 0.46, 0.42);
    }
  });

  // Pisos altos: bodegas, oficinas o una piel de vidrio espejo.
  const vidrio = pisos > 1 && azar() < 0.17, bodegas = azar();
  for (const p of plantas) if (p.nivel) p.lados.forEach((l, i) => {
    if (l.clase === 'medianera' || l.largo < 1.9) return; if (l.clase === 'patio') { const [w, a, f] = HUECOS.bar_ventana_corrediza, c = Math.floor(l.largo / 3.8); for (let k = 0; k < c; k++) if (azar() < 0.6) { const x = ((k + 0.5) * l.largo) / c; if (alz(l, x, w) < p.z0 + 0.7) l.vanos.push({ x, z: p.z0 + 0.95, ancho: w, alto: a, hondo: f, pieza: 'bar_ventana_corrediza' }); } return; }
    if (vidrio) { const c = Math.max(1, Math.round(l.largo / 3)), w = l.largo / c; for (let k = 0; k < c; k++) cosas.push({ pieza: 'com_vidrio_espejo', l, x: (k + 0.5) * w, z: p.z0, f: 0.02, escala: [w / 3, (p.z1 - p.z0) / 3.2, 1] }); return; }
    const c = Math.max(1, Math.floor(l.largo / 3.1)), w = l.largo / c, e = Math.min(1, h / 2.9); for (let k = 0; k < c; k++) { const x = (k + 0.5) * w, grande = w > 2.75 && (k * 7 + i * 3 + Math.floor(bodegas * 5) + (bodegas < 0.5 ? p.nivel : 0)) % 3 !== 0, pieza = grande ? 'com_ventana_bodega' : 'com_ventana_oficina', [a, t, f] = HUECO[pieza]; l.vanos.push({ x, z: p.z0 + 0.88 * e, ancho: a, alto: t * e, hondo: f, pieza }); if (!grande && x + 1.75 < l.largo && w > 3.1 && azar() < 0.45) cosas.push({ pieza: 'com_aire', l, x: x + 1.206, z: p.z0 + 0.6, f: 0 }); }
  });
  for (const p of plantas) if (p.nivel || pisos === 1) p.lados.forEach((l) => { if (l.clase !== 'calle' || (vidrio && p.nivel) || l.largo < 1) return; const c = Math.max(1, Math.round(l.largo / 3)), w = l.largo / c; for (let k = 0; k < c; k++) cosas.push({ pieza: 'com_losa', l, x: (k + 0.5) * w, z: p.z1 - 0.256, f: 0, escala: [w / 3, 1, 1] }); });

  const cx = anillo.reduce((s, p) => s + p[0], 0) / n, cy = anillo.reduce((s, p) => s + p[1], 0) / n, encima: Negocio['encima'] = []; for (const [pieza, ganas] of [['bar_tanque', 0.85], ['bar_antena', 0.5], ['bar_tanque', 0.35]] as const) if (azar() < ganas) { const p = anillo[Math.floor(azar() * n)], u = 0.35 + azar() * 0.25; encima.push({ pieza, p: [cx + (p[0] - cx) * u, cy + (p[1] - cy) * u] }); }
  return { id, piso, pisos, alto, plantas, principal, clases, locales, cosas, bandera, anden, encima, alero: uno(['#d8cfbd', '#c9bfae', '#b8a88f']), bajo, semilla };
}
/** Los edificios de una manzana comercial, de a uno. */
export function* negocios(m: Manzana, edificios: Building[], suelo: (x: number, y: number) => number): Generator<Negocio> { const anillos = m.edificios.map((i) => limpiar(edificios[i].ring)); for (const [n, i] of m.edificios.entries()) { const q = negocioDe(`${m.id}-${n}`, edificios[i], m, anillos.filter((_, k) => k !== n), suelo); if (q) yield q; } }
