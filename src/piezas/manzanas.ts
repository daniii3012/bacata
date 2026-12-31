// Manzanas: los barrios de teja, el Centro republicano y las casas de barrio con el detalle del Chorro. Cada manzana se levanta por ratos cuando alguien se acerca y se suelta al alejarse.
import { huecoDe, ID as CATEDRAL } from '../mundo/catedral.ts';
import { hitoDe, huecosDeHitos } from '../mundo/hitos.ts';
import * as THREE from 'three';
import type { Farol } from '../arte/detalle.ts';
import { CONVERSA, DE_PIE, type Quien, type Quieto } from '../arte/gente.ts';
import type { Bulto } from '../calle/bultos.ts';
import type { SolidWorld } from '../calle/mundo-solido.ts';
import { ambulantes } from '../mundo/ambulantes.ts';
import { casasDeBarrio, esDeBarrio, vecindario } from '../mundo/barrio.ts';
import { raise } from '../mundo/ciudad.ts';
import { agrupar, ANDEN, casasDe, casona, CASONAS, encoger, esDeTeja, vecino, type Manzana } from '../mundo/colonial.ts';
import { alBorde, dado, dentro, type Casa, type Point, type Ring } from '../mundo/lote.ts';
import { negocios } from '../mundo/comercio.ts';
import { quintas } from '../mundo/inglesa.ts';
import { ladrillos } from '../mundo/ladrillo.ts';
import { Solid, tone, type Casco } from '../mundo/malla.ts';
import { edificiosDe, esRepublicano, type Edificio } from '../mundo/republicano.ts';
import type { Plan } from '../mundo/plano.ts';
import { esDeTorres, torres } from '../mundo/torres.ts';
import { levantar } from './casa.ts';
import { franja, tender, type Taller } from './cuadra.ts';
import { deLejos, levantarEdificio, remateLejano } from './edificio.ts';
import { color, Marco, Masa, Tanda, type Kit, type Lista, type Reparto } from './kit.ts';
import { cuerda, fachada, hueco, lamina, plantar } from './lugar.ts';
import { PLACAS, type Lamina } from './pintadas.ts';
import type { Material, Pintura } from './pintura.ts';
import { levantarLadrillo } from './ladrillera.ts';
import { levantarQuinta } from './quinta.ts';
import { levantarNegocio, montarPuestos } from './tendero.ts';
import { levantarTorre } from './torres.ts';
import { levantarBarrio } from './vecindad.ts';

const CERCA = 105, LEJOS = 165, ALZA = 0.15, CALZADA = 0.03;
/** Piso de la calle, andén y ganas de fiesta de cada barrio. */
const TRAZA: Record<string, { calle: string; andenes: [Material, string][]; cuerdas: number }> = {
  candelaria: { calle: '#e8dfcf', andenes: [['laja', '#e6dccb'], ['laja', '#dccfba'], ['tablon', '#d9a588']], cuerdas: 0.16 },
  egipto: { calle: '#d6c8b2', andenes: [['tablon', '#cf9a7c'], ['laja', '#d3c6b2']], cuerdas: 0.2 },
  usaquen: { calle: '#dcd2c2', andenes: [['tablon', '#d3a284'], ['laja', '#e4dccd']], cuerdas: 0.12 },
  'usme-pueblo': { calle: '#cdbfa8', andenes: [['tablon', '#c99474']], cuerdas: 0.1 }, 'la-calera': { calle: '#d8ccb9', andenes: [['laja', '#d9cfbe'], ['tablon', '#cf9f80']], cuerdas: 0.1 },
};
const VECINOS: Quien[] = ['senora', 'abuelo', 'abuela', 'estudiante', 'universitaria', 'madre', 'artista', 'rapera', 'oficinista', 'hincha', 'ejecutiva', 'roquero'];
type Viva = { m: Manzana; /** Piso de un lugar suelto: sin solares ni tierra. */ atrio?: boolean; casas: Casa[]; /** Fachadas del Centro: su andén y su calle los pone la ciudad. */ edificios?: Edificio[]; /** Casas de barrio: se deciden al llegar y de lejos las dibuja la ciudad. */ barrio?: boolean; lejos?: THREE.Mesh; cerca?: THREE.Group; /** Tandas de piezas entregadas al reparto. */ partes?: string[]; taller?: Taller; obra?: Generator<void>; gente: Quieto[] };

export class Manzanas {
  readonly grupo = new THREE.Group(); /** Obstáculos, luces y vecinos de lo que está levantado. */ fijos: [number, number, number][] = []; cajas: Bulto[] = []; faroles: Farol[] = []; gente: Quieto[] = [];
  private vivas: Viva[]; private ultimo = new THREE.Vector2(1e9, 1e9); private apuro = true; private mundo?: SolidWorld;
  constructor(private plan: Plan, private kit: Kit, private pinta: Pintura, fachadas: THREE.Material, private laminas: Map<string, Lamina>, private piezas: Reparto, private casco: Casco) {
    const D = plan.districts, edificios = plan.buildings.map((b) => ({ ...b, barrio: D[b.district].id })), t = plan.terrain, suelo = (x: number, y: number) => t.calle(x, y) + ALZA;
    this.vivas = agrupar(plan.blocks.map((b) => ({ ring: b.rings[0], barrio: D[b.district].id, tipologia: D[b.district].tipologia, autor: b.autor })), edificios).map((m) => {
      const casas = casasDe(m, edificios, suelo), s = new Solid(); for (const i of m.edificios) { const b = plan.buildings[i], suya = casas.find((c) => dentro(c.anillo.reduce((q, p) => [q[0] + p[0] / c.anillo.length, q[1] + p[1] / c.anillo.length] as Point, [0, 0] as Point), b.ring)); raise(s, b, m.tipologia, suya && tone(suya.lote.muro)); }
      const lejos = new THREE.Mesh(s.geometry(), fachadas); lejos.castShadow = lejos.receiveShadow = true; lejos.name = 'edificios'; this.grupo.add(lejos); return { m, casas, lejos, gente: [] };
    });
    // Centro republicano: mismas reglas de cercanía, otra manera de construir.
    this.vivas.push(...agrupar(plan.blocks.map((b) => ({ ring: b.rings[0], barrio: D[b.district].id, tipologia: D[b.district].tipologia, autor: b.autor })), edificios, esRepublicano).map((m): Viva => {
      const obras = edificiosDe(m, edificios, suelo), s = new Solid(); for (const e of obras) raise(s, { ...plan.buildings[0], ring: e.anillo, base: e.piso, height: e.alto, roof: 'plana', tint: e.semilla }, m.tipologia, tone(deLejos(e)), e.muro !== 'ladrillo'), remateLejano(s, e);
      const lejos = new THREE.Mesh(s.empty ? new THREE.BufferGeometry() : s.geometry(), fachadas); lejos.castShadow = lejos.receiveShadow = true; lejos.name = 'edificios'; if (obras.length) this.grupo.add(lejos); return { m, casas: [], edificios: obras, lejos, gente: [] };
    }));
    for (const m of vecindario(plan).manzanas) this.vivas.push({ m, casas: [], barrio: true, gente: [] });
    // Los edificios de oficinas: de lejos los dibuja la ciudad y de cerca van por módulos.
    for (const m of agrupar(plan.blocks.map((b) => ({ ring: b.rings[0], barrio: D[b.district].id, tipologia: D[b.district].tipologia, autor: b.autor })), edificios, esDeTorres)) this.vivas.push({ m, casas: [], barrio: true, gente: [] });
    // Los lugares sueltos del barrio llevan el mismo andén, y los que son casonas se levantan igual que las casas.
    plan.places.forEach((l, i) => {
      if (!l.planta || l.id === CATEDRAL || (hitoDe(l.id) && !hitoDe(l.id)!.anden) || l.categoria === 'plaza' || plan.cuadras.some((q) => dentro(l.pos, q.contorno))) return; const barrio = D[vecino(l.pos, plan.blocks).district]; if (!esDeTeja(barrio.tipologia)) return;
      const a = (l.giro * Math.PI) / 180, c = Math.cos(a), n = Math.sin(a), rect = (m: number): Ring => ([[-1, -1], [1, -1], [1, 1], [-1, 1]] as Point[]).map(([u, v]) => { const x = u * (l.planta![0] / 2 + m), y = v * (l.planta![1] / 2 + m); return [l.pos[0] + x * c + y * n, l.pos[1] - x * n + y * c]; }), ring = rect(1.4), ficha = CASONAS[l.id], s = new Solid();
      const casas = ficha ? [casona({ ...ficha, id: l.id, contorno: rect(0) }, suelo)] : []; for (const k of casas) raise(s, { ...plan.buildings[0], ring: k.anillo, base: k.piso - 0.1, height: k.alto }, 'colonial', tone(k.lote.muro));
      const lejos = new THREE.Mesh(s.empty ? new THREE.BufferGeometry() : s.geometry(), fachadas); lejos.castShadow = lejos.receiveShadow = true; lejos.name = 'edificios'; if (casas.length) this.grupo.add(lejos);
      this.vivas.push({ m: { id: 100000 + i, barrio: barrio.id, tipologia: barrio.tipologia, ring, edificios: [], centro: l.pos, radio: Math.hypot(...l.planta) / 2 }, atrio: true, casas, lejos, gente: [] });
    });
    // Calles de piedra: van siempre, porque de lejos pesan casi nada.
    const bajoIglesia = [...huecoDe(plan), ...huecosDeHitos(plan)];
    for (const [i, d] of D.entries()) { const suyos = plan.floors.filter((f) => f.district === i); if (!suyos.length) continue; const masa = new Masa(), a = d.giro * (Math.PI / 180), c = Math.cos(a), n = Math.sin(a), traza = TRAZA[d.id] ?? TRAZA.candelaria; for (const f of suyos) tender({ masa, suelo: (x, y) => t.calle(x, y) }, f.rings, 'empedrado', color(traza.calle), { paso: t.step, u0: t.x0, v0: t.y0, alza: CALZADA, suerte: 0.3, huecos: bajoIglesia, uv: ([x, y]) => [x * c - y * n, x * n + y * c] }); const m = masa.malla(pinta.suelo); m.castShadow = false; m.name = `calles ${d.id}`; this.grupo.add(m); }
  }
  /** Para saber qué hay al otro lado de la calle y dónde se puede parar una zorra. */
  conocer(mundo: SolidWorld, calle: (x: number, y: number) => boolean) { this.mundo = mundo; this.deBarrioLaCalle = calle; } private deBarrioLaCalle = (_x: number, _y: number) => false;

  /** Levanta y suelta manzanas alrededor de un punto. Trabaja unos milisegundos por cuadro. */
  actualizar(x: number, y: number, activo: boolean, ms = 4) {
    if (this.ultimo.distanceTo(new THREE.Vector2(x, y)) > 60) this.apuro = true; this.ultimo.set(x, y); let cambio = false; const faltan: [number, Viva][] = [];
    for (const v of this.vivas) {
      const [cx, cy] = v.m.centro, d = activo ? Math.max(0, Math.hypot(cx - x, cy - y) - v.m.radio) : 1e9; if (d > LEJOS) { if (v.cerca || v.obra) { this.soltar(v); cambio = true; } continue; }
      if (!v.cerca && (v.obra || d < CERCA)) faltan.push([dentro([x, y], v.m.ring) ? -1 : alBorde([x, y], v.m.ring).d, v]);
    }
    if (faltan.length) { faltan.sort((a, b) => a[0] - b[0]); // Recién llegado, primero lo de alrededor.
      this.apuro &&= faltan[0][0] < 55; const hasta = performance.now() + (this.apuro ? ms * 7 : ms); let i = 0; do { const v = faltan[i][1]; v.obra ??= this.levantar(v); if (v.obra.next().done) { v.obra = undefined; cambio = true; i++; } } while (i < faltan.length && performance.now() < hasta); } else this.apuro = false;
    if (cambio) { this.fijos = []; this.cajas = []; this.faroles = []; this.gente = []; for (const v of this.vivas) if (v.cerca && v.taller) { this.fijos.push(...v.taller.fijos); this.cajas.push(...(v.taller.cajas ?? [])); this.faroles.push(...v.taller.faroles.map(([a, z, b, f, d]): Farol => [a, z, -b, f, d])); this.gente.push(...v.gente); } }
    return cambio;
  }
  /** Cuántas manzanas cercanas faltan por levantar. */
  pendientes(x: number, y: number) { return this.vivas.filter((v) => !v.cerca && Math.hypot(v.m.centro[0] - x, v.m.centro[1] - y) - v.m.radio < CERCA).length; }
  get listas() { return this.vivas.filter((v) => v.cerca).length; }
  /** Muestra u oculta la versión lejana de una manzana. */
  private lejana(v: Viva, si: boolean) { if (v.lejos) v.lejos.visible = si; else this.casco.ver(v.m.edificios, si); }
  private soltar(v: Viva) { v.obra = undefined; this.lejana(v, true); if (v.cerca) { this.grupo.remove(v.cerca); for (const m of v.cerca.children) (m as THREE.Mesh).geometry.dispose(); for (const id of v.partes ?? []) this.piezas.quitar(id); } v.partes = v.cerca = v.taller = undefined; v.gente = []; }

  /** Cada tipo de casa con su manera de construirse. */
  private *deBarrio(m: Manzana, o: Taller): Generator<Generator<void>> {
    const B = this.plan.buildings; if (esDeBarrio(m.tipologia)) for (const c of casasDeBarrio(m, B, o.suelo)) yield levantarBarrio(o, c); else if (esDeTorres(m.tipologia)) for (const q of torres(m, B, m.tipologia, o.suelo)) yield levantarTorre(o, q, m.ring); else if (m.tipologia === 'comercio') for (const q of negocios(m, B, o.suelo)) yield levantarNegocio(o, q); else if (m.tipologia.startsWith('ladrillo')) for (const q of ladrillos(m, B, o.suelo)) yield levantarLadrillo(o, q); else for (const q of quintas(m, B, o.suelo)) yield levantarQuinta(o, q);
  }
  private *levantar(v: Viva): Generator<void> {
    const { m, casas } = v, t = this.plan.terrain, suelo = (x: number, y: number) => t.calle(x, y) + ALZA, o: Taller = { casas, masa: new Masa(), reparto: new Tanda(this.kit), suelo, fijos: [], faroles: [], laminas: this.laminas, gente: [] }, piso = new Masa();
    // Se entrega por pedazos: una manzana entera de un golpe se siente como un tirón.
    const cerca = new THREE.Group(), tandas: Tanda[] = [], cierra = () => { if (!o.masa.vacia) { const x = o.masa.malla(this.pinta.material); x.name = `manzana ${m.id}`; cerca.add(x); } o.masa = new Masa(); };
    for (const c of casas) { levantar(c, { id: `m${m.id}` }, suelo, o.masa, o.reparto); yield; fachada(o, c); yield; if (o.masa.tamano > 9000) { cierra(); yield; } if (o.reparto.copias > 5000) { tandas.push(o.reparto); o.reparto = new Tanda(this.kit); } }
    for (const e of v.edificios ?? []) { yield* levantarEdificio(o, e); if (o.masa.tamano > 9000) { cierra(); yield; } }
    if (v.barrio) for (const obra of this.deBarrio(m, o)) { yield* obra; if (o.masa.tamano > 9000) { cierra(); yield; } if (o.reparto.copias > 5000) { tandas.push(o.reparto); o.reparto = new Tanda(this.kit); } }
    if ((v.edificios || v.barrio) && m.id < this.plan.blocks.length) { montarPuestos(o, ambulantes(this.plan, m.id, this.deBarrioLaCalle)); yield; }
    if (!v.edificios && !v.barrio) { /* Bajo un atrio el andén sigue el terreno y queda tapado. */ this.andenes(v, { masa: piso, suelo: (x, y) => (v.atrio ? t.crudo(x, y) : t.calle(x, y)) }); yield; if (!v.atrio) this.solares(m, o); yield; this.calle(m, o); yield; }
    cierra(); yield; if (!piso.vacia) { const bajo = piso.malla(this.pinta.suelo); bajo.castShadow = false; cerca.add(bajo); } tandas.push(o.reparto); o.reparto = new Tanda(this.kit); yield;
    const lotes: [string, Lista][] = []; for (const [i, q] of tandas.entries()) { lotes.push([`m${m.id}-${i}`, this.piezas.preparar(q)]); yield; }
    v.partes = lotes.map(([id, l]) => (this.piezas.poner(id, l), id)); v.taller = o; v.cerca = cerca; this.lejana(v, false); this.grupo.add(cerca);
    v.gente = o.gente.map((g): Quieto => ({ x: g.p[0], y: g.p[1], turn: -Math.atan2(g.mira[0] - g.p[0], g.mira[1] - g.p[1]), quien: g.quien, pose: g.pose, z: g.z, hace: g.hace }));
  }

  /** Andén de losa o de gres contra las casas, sardinel de piedra y cuneta. */
  private andenes({ m, atrio }: Viva, o: Pick<Taller, 'masa' | 'suelo'>) {
    const t = this.plan.terrain, azar = dado(`anden ${m.id}`), traza = TRAZA[m.barrio] ?? TRAZA.candelaria, [mat, tono] = traza.andenes[Math.floor(azar() * traza.andenes.length)], r = m.ring, d = encoger(r, ANDEN[m.tipologia] + 0.4), rejilla = { paso: t.step, u0: t.x0, v0: t.y0 }, piedra = color('#d8cfbf');
    if (atrio) tender(o, [d], 'laja', color('#d8ccb8'), { ...rejilla, alza: ALZA - 0.005, suerte: 0.7 }); else tender(o, [d], 'tierra', color('#cdbda0'), { ...rejilla, alza: ALZA - 0.03 });
    r.forEach((a, i) => {
      const j = (i + 1) % r.length, b = r[j], k = new Marco(a, b); if (k.largo < 0.5) return; const q: Ring = [a, b, d[j], d[i]]; tender(o, [q], mat, color(tono), { ...rejilla, alza: ALZA, suerte: azar(), uv: (p) => [(p[0] - a[0]) * k.ux + (p[1] - a[1]) * k.uy, (p[0] - a[0]) * -k.uy + (p[1] - a[1]) * k.ux] });
      // Sardinel: piedras largas, cada una con su tono; al pie, una cuneta de laja.
      const n = Math.max(1, Math.round(k.largo / 1.1)), P = (x: number, f: number, z: number): [number, number, number] => { const p = k.planta(x, f); return [p[0], o.suelo(...p) + z, -p[1]]; }; for (let s = 0; s < n; s++) { const x = (s * k.largo) / n + 0.008, y = ((s + 1) * k.largo) / n - 0.008, su = (s * 0.37 + i * 0.21) % 1, z = ALZA + 0.012 + (azar() - 0.5) * 0.014; o.masa.cara([P(x, 0.02, z - 0.02), P(y, 0.02, z - 0.02), P(y, -0.02, z), P(x, -0.02, z)], 'piedra', piedra, { suerte: su, canto: 0.8 }).cara([P(x, -0.02, z), P(y, -0.02, z), P(y, -0.2, z), P(x, -0.2, z)], 'piedra', piedra, { suerte: su, canto: 0.25 }).cara([P(x, 0.02, CALZADA - 0.12), P(y, 0.02, CALZADA - 0.12), P(y, 0.02, z - 0.02), P(x, 0.02, z - 0.02)], 'piedra', piedra, { suerte: su, ao: [0.45, 0.45, 0.9, 0.9] }); }
      franja(o, [a, b], 0.02, 0.4, 'laja', color('#c9bda9'), { alza: CALZADA + 0.012, ao: [0.5, 1], paso: 2.5, suerte: azar() });
    });
  }
  /** Matas y árboles en los solares del corazón de la manzana. */
  private solares(m: Manzana, o: Taller) {
    const azar = dado(`solar ${m.id}`), xs = m.ring.map((p) => p[0]), ys = m.ring.map((p) => p[1]), x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.max(...xs) - x0, h = Math.max(...ys) - y0, puestos: Point[] = [];
    for (let i = 0; i < 90 && puestos.length < 5; i++) { const p: Point = [x0 + azar() * w, y0 + azar() * h]; if (!dentro(p, m.ring) || alBorde(p, m.ring).d < 3.4 || o.casas.some((c) => dentro(p, c.anillo) || alBorde(p, c.anillo).d < 1.2) || puestos.some((q) => Math.hypot(q[0] - p[0], q[1] - p[1]) < 3.4)) continue; puestos.push(p); const grande = o.casas.every((c) => alBorde(p, c.anillo).d > 1.9); plantar(o, grande ? 'arbol' : 'macetas', p, azar() * 6, { escala: grande ? 0.8 + azar() * 0.5 : 1.2, suerte: azar(), radio: 0.3 }); }
  }
  /** Lo que pasa de una casa a otra y lo que se queda en el andén. */
  private calle(m: Manzana, o: Taller) {
    const azar = dado(`calle ${m.id}`), traza = TRAZA[m.barrio] ?? TRAZA.candelaria, anden = ANDEN[m.tipologia], placas = PLACAS[m.barrio] ?? PLACAS.candelaria, papel = ['#d8432f', '#f0b93e', '#2f7f8f', '#f3e7cd', '#7a3fa0', '#3f8f5a'];
    const frente = (p: Point, u: Point) => { for (let f = anden + 3; f < 13; f += 0.25) { const q: Point = [p[0] + u[0] * f, p[1] + u[1] * f], top = this.mundo?.roof(...q) ?? -Infinity, h = top - o.suelo(...q); if (h > 3.7) return { p: q, top }; if (h > 0.5) return undefined; } return undefined; };
    for (const c of o.casas) c.lados.forEach((l, i) => {
      if (l.clase !== 'calle' || l.largo < 3) return; const k = new Marco(l.a, l.b, c.piso), fuera: Point = [k.uy, -k.ux], bajo = (x: number) => o.suelo(...k.planta(x, 0.4)) - c.piso, alto = c.piso + c.alto;
      // Cable tendido a lo largo del alero, y a veces uno que cruza a la acera de enfrente.
      for (const d of [0, 0.13]) { const a = k.p(0.1, c.alto - 0.62 - d, 0.13 + d * 0.4), b = k.p(l.largo - 0.1, c.alto - 0.6 - d, 0.13 + d * 0.4); cuerda(o, a, b, 0.06 + azar() * 0.16, { grueso: 0.02 }); }
      const x = l.largo * (0.25 + azar() * 0.5), tira = azar(); if (tira < 0.34 + traza.cuerdas * 2) { const q = frente(k.planta(x), fuera); if (q) { const z = Math.min(alto, q.top) - 0.5; if (z - Math.max(o.suelo(...k.planta(x)), o.suelo(...q.p)) < 3.1) return; const a = k.p(x, z - c.piso, 0.05), b: [number, number, number] = [q.p[0], z + 0.05, -q.p[1]], cuanto = 0.25 + azar() * 0.35; if (tira < traza.cuerdas) cuerda(o, a, b, cuanto + 0.2, { bombillos: 0.55 }); else if (tira < traza.cuerdas * 1.7) cuerda(o, a, b, cuanto + 0.25, { banderines: papel }); else for (const d of [0, 0.18]) cuerda(o, [a[0], a[1] - d, a[2]], [b[0], b[1] - d * 1.3, b[2]], cuanto + d, { grueso: 0.022 }); } }
      // Placa de la calle en las esquinas: la misma calle lleva siempre el mismo nombre.
      const j = (i + 1) % c.lados.length, h = (i + c.lados.length - 1) % c.lados.length; for (const [hay, px] of [[c.lados[j].clase === 'calle', l.largo - 0.95], [c.lados[h].clase === 'calle', 0.95]] as const) { if (!hay || l.largo < 5) continue; const z = Math.max(2.7, bajo(px) + 2.75); if (hueco(l, px, 1.1, z - 0.3, z + 0.3) || z > c.alto - 0.5) continue; const medio = k.planta(l.largo / 2), linea = Math.abs(k.ux) > Math.abs(k.uy) ? `e${Math.round((medio[1] + medio[0] * 0.364) / 30)}` : `n${Math.round((medio[0] - medio[1] * 0.364) / 26)}`, n = placas[Math.floor(dado(`placa ${m.barrio} ${linea}`)() * placas.length)]; o.masa.caja(k, [px, z, 0.012], [0.98, 0.42, 0.024], 'liso', color('#d8cfbb')); lamina(o, k, n, [px, z, 0.026], 0.94, 0.388, 0.2); }
      // En el andén: bicicletas, canecas, cajas, un perro echado y gente en la puerta.
      const libre = (s: number, w: number) => !l.vanos.some((v) => v.clase === 'puerta' && Math.abs(v.x - s) < v.ancho / 2 + w) && s > w && s < l.largo - w, giro = Math.atan2(k.uy, k.ux), en = () => 0.8 + azar() * (l.largo - 1.6);
      { const s = en(); if (azar() < 0.09 && libre(s, 1)) { plantar(o, 'bicicleta', k.planta(s, 0.02), giro, { a: color(['#2f6f8f', '#a83a2c', '#3f7a52', '#c98f36'][Math.floor(azar() * 4)]) }); for (const d of [-0.5, 0, 0.5]) o.fijos.push([...k.planta(s + d, 0.3), 0.3]); } }
      { const s = en(); if (azar() < 0.08 && libre(s, 0.5)) plantar(o, 'caneca', k.planta(s, 0.32), giro, { radio: 0.27 }); } { const s = en(); if (azar() < 0.1 && libre(s, 0.6)) plantar(o, c.lote.aviso ? 'guacales' : 'canasto', k.planta(s, 0.42), giro, { radio: 0.4, suerte: azar() }); }
      { const s = en(); if (azar() < 0.05) plantar(o, azar() < 0.6 ? 'perro' : 'gato', k.planta(s, 0.8), giro + azar() * 6); } if (azar() < 0.1) plantar(o, 'tapa', k.planta(l.largo / 2, anden + 2 + azar()), azar() * 6, { z: -0.1 });
      for (const v of l.vanos) if (v.clase === 'puerta') { const s = v.x + (azar() < 0.5 ? -1 : 1) * (v.ancho / 2 + 0.45), q = azar(), quien = VECINOS[Math.floor(azar() * VECINOS.length)]; if (s < 0.4 || s > l.largo - 0.4) continue; if (q < 0.1) o.gente.push({ p: k.planta(s, 0.42), mira: k.planta(s + (azar() - 0.5) * 4, 5), quien, pose: DE_PIE }); else if (q < 0.17) { const p = k.planta(s, 0.36), r = k.planta(s + (s + 1.2 < l.largo ? 0.78 : -0.78), 0.4); o.gente.push({ p, mira: r, quien, pose: CONVERSA }, { p: r, mira: p, quien: VECINOS[Math.floor(azar() * VECINOS.length)], pose: DE_PIE }); } }
    });
  }
}
