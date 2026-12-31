// Edificios de ladrillo de Chicó, Cedritos, Rosales o La Macarena: portería, balcones, celosías, esquinas de vidrio y último piso retirado.
// Aquí solo se decide; quien dibuja es `piezas/ladrillera.ts`.
import { cercar, cocido, type Acceso, type Camino, type Cerca, type Suelta } from './antejardin.ts';
import { area, asiento, aticoDe, clasesDe, en, largo, RETIRO, SALTO, type Lado, type Muro, type Planta, type Vano } from './barrio.ts';
import { limpiar, type Manzana } from './colonial.ts';
import { alBorde, dado, dentro, type Point, type Ring } from './lote.ts';
import type { Building } from './plano.ts';
import { traits } from './rasgos.ts';

export const PISO = 3, LOSA = 0.151;
/** Hasta dónde llega el antejardín desde el muro. */
export const HONDO: Record<string, number> = { ladrillo: 1.78, 'ladrillo-ladera': 3.75 };
const HUECO: Record<string, [number, number, number]> = { lad_ventana: [1.8, 1.5, 0.2], lad_ventanal: [3, 2.2, 0.2], lad_ventana_corrida: [3, 1.4, 0.2], lad_ventana_bano: [0.6, 0.6, 0.2], lad_porteria: [3.6, 2.6, 0], lad_garaje: [5, 2.3, 4.2], lad_ventana_esquina: [1.5, 1.5, 0] };
type Que = 'sala' | 'alcoba' | 'celosia' | 'bano' | 'corrida'; type Eje = { x: number; que: Que };
const ANCHO: Record<Que, number> = { sala: 3.5, alcoba: 2.5, celosia: 2, bano: 1.2, corrida: 3 };
export type Edificio = { id: string; piso: number; pisos: number; h: number; alto: number; /** Alto al que queda la terraza del último piso, si se retira. */ terraza?: number; plantas: Planta[]; principal: number; clases: Lado['clase'][]; atico?: { anillo: Ring; lados: Lado[]; /** Tramo del frente que toman las terrazas escalonadas. */ frente: [number, number] }; cosas: Suelta[]; encima: { pieza: string; p: Point }[]; madera: string; muro: Muro; porteria?: { l: Lado; x: number; z: number }; hondo: number; cerca: Cerca; caminos: Camino[]; semilla: number };

export function edificioDe(id: string, b: Building, m: Manzana, otros: Ring[], suelo: (x: number, y: number) => number): Edificio | undefined {
  const anillo = limpiar(b.ring), n = anillo.length; if (n < 3) return undefined; const rasgos = traits(b, m.tipologia), azar = dado(`ladrillo ${id} ${b.tint}`), uno = <T,>(l: readonly T[]) => l[Math.floor(azar() * l.length)], semilla = azar(), hondo = HONDO[m.tipologia];
  const { calles, principal } = asiento(anillo, m.ring, suelo, SALTO[m.tipologia]), clases = clasesDe(anillo, otros, calles), piso = b.base, pisos = Math.max(2, Math.round(b.height / PISO)), h = b.height / pisos, e = h / PISO, alto = b.height;
  const lado = (a: Point, c: Point, clase: Lado['clase']): Lado => ({ a, b: c, largo: largo(a, c), clase, vanos: [] }), alz = (l: Lado, x: number, w: number) => Math.max(...[-w / 2, 0, w / 2].map((d) => suelo(...en(l.a, l.b, Math.max(0, Math.min(l.largo, x + d)), 0.4)) - piso));
  const muro: Muro = rasgos.plaster ? { mat: 'estuco', tinte: rasgos.wall as [number, number, number] } : { mat: 'cocido', tinte: cocido(rasgos.wall) }, madera = uno(['#39464d', '#39464d', '#2f3a35', '#4a3b32', '#55302a', '#d9d4c6']);
  const bajo = Math.min(...anillo.flatMap((a, i) => { const c = anillo[(i + 1) % n]; return [0, 0.25, 0.5, 0.75].map((u) => suelo(...en(a, c, u * largo(a, c), 0.4)) - piso); })), sotanos = Math.max(0, Math.ceil((-bajo - 0.2) / h)), anilloAtico = aticoDe(anillo, calles, b.height), cuerpo = anilloAtico ? pisos - 1 : pisos;
  const plantas: Planta[] = Array.from({ length: cuerpo + sotanos }, (_, k) => { const j = k - sotanos; return { nivel: j, z0: j * h, z1: (j + 1) * h, anillo, lados: anillo.map((a, i) => lado(a, anillo[(i + 1) % n], clases[i])), muro }; }), planta = (j: number) => plantas[j + sotanos], cosas: Suelta[] = [], F = planta(0).lados[principal];
  const poner = (pieza: string, l: Lado, x: number, z: number, f = 0, escala?: [number, number, number]) => { cosas.push({ pieza, l, x, z, f, escala }); }, libre = (l: Lado, x: number, w: number, z: number, t: number) => l.vanos.every((v) => Math.abs(v.x - x) >= (v.ancho + w) / 2 - 0.002 || v.z >= t || v.z + v.alto <= z);
  const abrir = (l: Lado, j: number, pieza: string, x: number, z: number, mas: Partial<Vano> = {}) => { const [ancho, a, hondo] = HUECO[pieza], y = z * e, t = a * e; if (x - ancho / 2 < -0.002 || x + ancho / 2 > l.largo + 0.002 || alz(l, x, ancho) > j * h + y - 0.2 || !libre(l, x, ancho, j * h + y, j * h + y + t)) return false; l.vanos.push({ x, z: j * h + y, ancho, alto: t, hondo, pieza, ...mas }); return true; };

  // Primer piso: portería y garaje donde el andén quede a nivel.
  const donde = (l: Lado, w: number, prefiere: number, tapado: [number, number][]) => { let mejor: [number, number] | undefined; for (let x = w / 2 + 0.25; x <= l.largo - w / 2 - 0.25; x += 0.4) { if (tapado.some(([p, q]) => x + w / 2 > p && x - w / 2 < q)) continue; const z = alz(l, x, w * 0.8), pena = Math.max(0, Math.abs(z) - 0.18) * 14 + Math.abs(x - prefiere); if (!mejor || pena < mejor[1]) mejor = [x, pena]; } return mejor?.[0]; };
  const accesos: Acceso[] = [], caminos: Camino[] = [], tapado: [number, number][] = [], L = F.largo, izq = azar() < 0.5; let porteria: Edificio['porteria'];
  { const x = donde(F, 3.6, L > 9.6 ? (izq ? 0.3 * L : 0.7 * L) : L / 2, []) ?? L / 2, k = Math.min(1, (L - 0.3) / 3.6), z = Math.min(h - LOSA - 2.6 * e - 0.02, Math.max(-0.3, alz(F, x, 2.6)) + 0.012); F.vanos.push({ x, z, ancho: 3.6 * k, alto: 2.6 * e, hondo: 0, pieza: 'lad_porteria', hueco: true }); poner('lad_porteria', F, x, z, 0, [k, e, 1]); porteria = { l: F, x, z }; accesos.push({ i: principal, x, w: 2.2, que: 'puerta' }); caminos.push({ l: F, x, w: 2.6, mat: 'laja' }); tapado.push([x - 1.95, x + 1.95]); }
  const cochera = (i: number) => { const l = planta(0).lados[i]; if (l.largo < 5.7) return false; const x = donde(l, 5.1, l === F ? (izq ? 0.78 * L : 0.22 * L) : l.largo / 2, l === F ? tapado : []); if (x === undefined) return false; const z = alz(l, x, 4.4) + 0.012; if (z > 0.35 || z < -0.75) return false; l.vanos.push({ x, z, ancho: 5, alto: 2.3 * e, hondo: 4.2, pieza: 'lad_garaje' }); accesos.push({ i, x, w: 3.6, que: 'carro' }); caminos.push({ l, x, w: 3.8, mat: 'concreto' }); return true; };
  if (azar() < 0.86) [principal, ...calles.filter((i) => i !== principal)].some(cochera);

  // Esquinas de vidrio, donde dos fachadas a la vista se encuentran a escuadra.
  const escuadra = (i: number) => { const a = anillo[i], p = anillo[(i + 1) % n], q = anillo[(i + 2) % n], u = [p[0] - a[0], p[1] - a[1]], v = [q[0] - p[0], q[1] - p[1]], d = Math.hypot(...(u as Point)) * Math.hypot(...(v as Point)); return Math.abs((u[0] * v[0] + u[1] * v[1]) / d) < 0.09 && u[0] * v[1] - u[1] * v[0] > 0; }, conEsquina = azar() < 0.62, esquinas = anillo.map((_, i) => conEsquina && escuadra(i) && clases[i] !== 'medianera' && clases[(i + 1) % n] !== 'medianera' && (clases[i] === 'calle' || clases[(i + 1) % n] === 'calle') && largo(anillo[i], anillo[(i + 1) % n]) > 5 && largo(anillo[(i + 1) % n], anillo[(i + 2) % n]) > 5);
  for (const p of plantas) if (p.nivel > 0) for (let i = 0; i < n; i++) if (esquinas[i]) { const l = p.lados[i], s = p.lados[(i + 1) % n], z = p.z0 + 0.768 * e; if (Math.max(alz(l, l.largo - 0.7, 1.4), alz(s, 0.7, 1.4)) > z - 0.2) continue; const v = { z, ancho: 1.5, alto: 1.5 * e, hondo: 0, pieza: 'lad_ventana_esquina', hueco: true }; l.vanos.push({ ...v, x: l.largo - 0.75 }); s.vanos.push({ ...v, x: 0.75 }); poner('lad_ventana_esquina', l, l.largo, z, 0, [1, e, 1]); }

  // Cada fachada tiene sus ejes, y cada piso los repite con variaciones.
  const estilo = rasgos.kind === 2 ? 'franjas' : uno(['alterno', 'alterno', 'balcones', 'hierro'] as const), torres: { i: number; x: number }[] = [];
  const llenar = (w: number, atras: boolean): Que[] => { const l: Que[] = []; let r = w, cel = 0, ban = 0; if (r >= ANCHO.sala && !atras) { l.push('sala'); r -= ANCHO.sala; } for (;;) { const o: Que[] = []; if (r >= ANCHO.alcoba) o.push('alcoba', 'alcoba', 'alcoba'); if (r >= ANCHO.sala && !atras) o.push('sala', 'sala'); if (r >= ANCHO.celosia && !cel && w > 6) o.push('celosia'); if (r >= ANCHO.bano && ban < (atras ? 3 : 1)) o.push('bano'); if (!o.length) return l; const q = uno(o); if (q === 'celosia') cel++; if (q === 'bano') ban++; l.push(q); r -= ANCHO[q]; } };
  const ejesDe = (i: number, l: Lado): Eje[] => {
    const x0 = esquinas[(i + n - 1) % n] ? 1.75 : 0.35, x1 = l.largo - (esquinas[i] ? 1.75 : 0.35), W = x1 - x0; if (W < 1.3) return []; const atras = clases[i] !== 'calle';
    if (estilo === 'franjas' && !atras) { const c = Math.floor(W / 3); if (c > 0) return Array.from({ length: c }, (_, k) => ({ x: (x0 + x1) / 2 + (k - (c - 1) / 2) * 3, que: 'corrida' as const })); }
    let s: Que[]; if (W > 9 && azar() < 0.55) { const medio = azar() < 0.6, c = medio ? ANCHO.celosia : 0, mitad = llenar((W - c) / 2, atras).filter((q) => q !== 'celosia'); s = [...mitad].reverse(); if (medio) s.push('celosia'); s.push(...mitad); } else { s = llenar(W, atras); for (let k = s.length - 1; k > 0; k--) { const j = Math.floor(azar() * (k + 1)); [s[k], s[j]] = [s[j], s[k]]; } }
    const aire = (W - s.reduce((t, q) => t + ANCHO[q], 0)) / Math.max(1, s.length); let x = x0; return s.map((que) => { const w = ANCHO[que] + aire, e = { x: x + w / 2, que }; x += w; return e; });
  };
  const vestir = (l: Lado, j: number, ejes: Eje[], corta: number) => {
    for (const { x, que } of ejes) {
      if (x > corta) continue; const z = j * h, atras = l.clase !== 'calle', par = (j + 40) % 2 === 0;
      if (que === 'alcoba') abrir(l, j, 'lad_ventana', x, 0.8); else if (que === 'bano') abrir(l, j, 'lad_ventana_bano', x, 1.573);
      else if (que === 'celosia') { const t = h - LOSA; if (alz(l, x, 1.5) < z + 0.1 && libre(l, x, 1.5, z, z + t)) { l.vanos.push({ x, z, ancho: 1.5, alto: t, hondo: 0.3, pieza: 'lad_celosia' }); for (const k of [0, 0.5]) poner('lad_celosia', l, x, z + t * k, 0, [1, t / 3, 1]); } }
      else if (que === 'corrida') { if (abrir(l, j, 'lad_ventana_corrida', x, 0.84) && j > 0 && par) poner('lad_jardinera', l, x, z + 0.436 * e); }
      else if (j < 1 || atras || (estilo === 'alterno' && par)) { if (abrir(l, j, 'lad_ventana_corrida', x, 0.84) && j > 0 && !atras) poner('lad_jardinera', l, x, z + 0.436 * e); }
      else if (abrir(l, j, 'lad_ventanal', x, 0.06)) poner(estilo === 'hierro' ? 'lad_balcon_hierro' : 'lad_balcon', l, x, z + 0.02);
    }
  };
  // Torre de escaleras pegada a un costado con aire.
  if (pisos > 4 && azar() < 0.7) for (let i = 0; i < n && !torres.length; i++) { const l = F.a && planta(0).lados[i]; if (clases[i] !== 'patio' || l.largo < 6.5) continue; const x = l.largo * (0.35 + azar() * 0.3), roza = [-1.5, 0, 1.5].some((d) => { const p = en(l.a, l.b, x + d, 2.3); return !dentro(p, m.ring) || otros.some((r) => dentro(p, r) || alBorde(p, r).d < 0.7); }); if (!roza) torres.push({ i, x }); }
  for (const { i, x } of torres) { const l = planta(0).lados[i], z0 = Math.min(0, ...[-1.5, 1.5].map((d) => suelo(...en(l.a, l.b, x + d, 2)) - piso)) - 0.15, t = cuerpo * h + 0.4 - z0, c = Math.max(1, Math.round(t / 2.8)); for (let k = 0; k < c; k++) poner('lad_torre_escalera', l, x, z0 + (k * t) / c, RETIRO, [1, t / c / 2.8, 1]); }
  const ejes = anillo.map((_, i) => (clases[i] === 'medianera' ? [] : ejesDe(i, planta(0).lados[i]).filter((e) => !torres.some((t) => t.i === i && Math.abs(t.x - e.x) < 1.6 + ANCHO[e.que] / 2))));
  for (const p of plantas) p.lados.forEach((l, i) => vestir(l, p.nivel, ejes[i], Infinity));

  // Último piso retirado: terrazas escalonadas al frente y ventanas en los demás costados.
  let atico: Edificio['atico']; const terraza = anilloAtico ? cuerpo * h : undefined;
  if (anilloAtico && terraza !== undefined) {
    const lados = anilloAtico.map((a, i) => lado(a, anilloAtico[(i + 1) % n], clases[i])), en0 = (p: Point) => ((p[0] - F.a[0]) * (F.b[0] - F.a[0]) + (p[1] - F.a[1]) * (F.b[1] - F.a[1])) / L, frente: [number, number] = [Math.max(0, en0(anilloAtico[principal])), Math.min(L, en0(anilloAtico[(principal + 1) % n]))], c = Math.max(1, Math.round((frente[1] - frente[0]) / 3)), w = (frente[1] - frente[0]) / c;
    for (let k = 0; k < c; k++) poner('lad_escalonado', F, frente[0] + (k + 0.5) * w, terraza, 0, [w / 3, e, 1]);
    lados.forEach((l, i) => { if (i === principal || clases[i] === 'medianera') return; const c = Math.floor((l.largo - 0.5) / (clases[i] === 'calle' ? 3.6 : 4.2)); for (let k = 0; k < c; k++) { const x = ((k + 0.5) * l.largo) / c; if (torres.some((t) => t.i === i) && Math.abs(x - l.largo / 2) < 4) continue; if (clases[i] === 'calle' && azar() < 0.6) abrir(l, cuerpo, 'lad_ventanal', x, 0.06); else abrir(l, cuerpo, 'lad_ventana', x, 0.8); } }); atico = { anillo: anilloAtico, lados, frente };
  }

  // Azotea: cuarto de máquinas con tanques, chimeneas, claraboyas y ductos donde quepan.
  const techo = anilloAtico ?? anillo, encima: Edificio['encima'] = [], cx = techo.reduce((s, p) => s + p[0], 0) / n, cy = techo.reduce((s, p) => s + p[1], 0) / n, ux = (F.b[0] - F.a[0]) / L, uy = (F.b[1] - F.a[1]) / L, cabe = (p: Point, r: number) => dentro(p, techo) && alBorde(p, techo).d > r && encima.every((o) => Math.hypot(o.p[0] - p[0], o.p[1] - p[1]) > r + (o.pieza === 'lad_cuarto' ? 3 : 0.9));
  if (cabe([cx, cy], 3.1)) encima.push({ pieza: 'lad_cuarto', p: [cx, cy] });
  for (const pieza of ['lad_chimenea', 'lad_claraboya', 'lad_ductos', 'lad_chimenea', 'lad_claraboya']) for (let k = 0; k < 4; k++) { const s = (azar() - 0.5) * 2, t = (azar() - 0.5) * 2, r = Math.sqrt(area(techo)) * 0.5, p: Point = [cx + ux * s * r + uy * t * r, cy + uy * s * r - ux * t * r]; if (!cabe(p, 1.1)) continue; encima.push({ pieza, p }); break; }

  // Antejardín: reja con portón, o abierto con jardineras de ladrillo.
  const cerca = cercar(anillo, clases, calles, otros, hondo, accesos), conReja = azar() < 0.52, z = (l: Lado, x: number, w: number, f = 0) => Math.min(...[-w / 2, 0, w / 2].map((d) => suelo(...en(l.a, l.b, x + d, f)))) - piso;
  if (conReja) for (const { l, x, w, que } of cerca.pasos) poner(que === 'carro' ? 'lad_reja_portal' : 'ing_portillo', l, x, z(l, x, w), 0, que === 'carro' ? undefined : [2, 1.5, 1]);
  for (const t of cerca.tramos) { const w0 = t.x1 - t.x0, c = Math.max(1, Math.round(w0 / 3)), w = w0 / c; if (w0 < 1) continue; for (let k = 0; k < c; k++) { const x = t.x0 + (k + 0.5) * w; if (conReja) poner('lad_reja', t.l, x, z(t.l, x, w) + 0.12, 0, [w / 3, 1, 1]); else poner('lad_muro_bajo', t.l, x, z(t.l, x, w) - 0.02, -0.17, [w / 3, 0.72, 1]); if (conReja && semilla < 0.7) { const s = Math.max(1, Math.round(w / 1.6)); for (let q = 0; q < s; q++) { const u = x - w / 2 + ((q + 0.5) * w) / s; poner('ing_seto', t.l, u, z(t.l, u, 1, -0.6) - 0.02, -0.6, [w / s / 1.6, 0.8 + azar() * 0.35, 0.9]); } } } }
  if (hondo > 3) { const g = cerca.pasos.find((p) => p.que === 'carro'); if (g && g.x > 5.2 && !cerca.pasos.some((p) => p.que === 'puerta' && p.l === g.l && p.x < g.x && p.x + p.w / 2 > g.x - 4.6) && azar() < 0.6) poner('lad_caseta', g.l, g.x - 3.2, z(g.l, g.x - 3.2, 2.6, -1), -0.5); }
  return { id, piso, pisos, h, alto, terraza, plantas, principal, clases, atico, cosas, encima, madera, muro, porteria, hondo, cerca, caminos, semilla };
}
/** Los edificios de una manzana, de a uno. */
export function* ladrillos(m: Manzana, edificios: Building[], suelo: (x: number, y: number) => number): Generator<Edificio> { const anillos = m.edificios.map((i) => limpiar(edificios[i].ring)); for (const [n, i] of m.edificios.entries()) { const q = edificioDe(`${m.id}-${n}`, edificios[i], m, anillos.filter((_, k) => k !== n), suelo); if (q) yield q; } }
