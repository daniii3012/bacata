// Cuadra: arma una cuadra de autor completa en su propio espacio (u oriente, v norte) y decide qué tan cerca se ve.
import earcut from 'earcut';
import * as THREE from 'three';
import type { Farol } from '../arte/detalle.ts';
import type { Quien, Quieto, Hacer } from '../arte/gente.ts';
import type { Bulto } from '../calle/bultos.ts';
import type { SolidWorld } from '../calle/mundo-solido.ts';
import type { Foco } from '../sonido/ambiente.ts';
import type { Collider } from '../mundo/ciudad.ts';
import { raise } from '../mundo/ciudad.ts';
import { alBorde, capilla, dentro, local, mundo, trazarCasa, type Casa, type Point, type Ring } from '../mundo/lote.ts';
import { enCeldas, Solid } from '../mundo/malla.ts';
import { seeded, type CuadraViva, type Plan } from '../mundo/plano.ts';
import { cortar, levantar } from './casa.ts';
import { color, Marco, Masa, Tanda, type Color, type Kit, type Reparto } from './kit.ts';
import { adornar } from './lugar.ts';
import type { Lamina } from './pintadas.ts';
import type { Material, Pintura } from './pintura.ts';

/** Lo que se va levantando: muros en `masa`, piezas en `reparto` y lo que estorba, alumbra o vive ahí. */
export type Taller = { casas: Casa[]; masa: Masa; reparto: Tanda; suelo: (u: number, v: number) => number; fijos: [number, number, number][]; /** Lo que frena con su forma: verjas, setos y portones. */ cajas?: Bulto[]; faroles: Farol[]; laminas: Map<string, Lamina>; gente: Vecino[] };
export type Obra = Taller & { q: CuadraViva; choques: Collider[]; kit: Kit; techos: { anillo: Ring; z: number }[]; techos0: Map<string, (p: Point) => number>; sonidos: { tipo: Foco['tipo']; p: Point; z: number; alcance: number; fuerza?: number }[] };
/** Alguien en su sitio: planta, hacia dónde mira, qué hace y a qué altura si no pisa el suelo. */
export type Vecino = { p: Point; mira: Point; quien: Quien; pose: number; z?: number; hace?: Hacer; /** Asiento bajo: cuánto sube el piso bajo los pies. */ pies?: number };
const PIEDRA = color('#e8dfcf'), CANTO = color('#cfc4b2');

/** Quita de un polígono la parte que cae dentro de otro convexo. */
function restar(poly: Ring, hueco: Ring): Ring[] {
  const out: Ring[] = []; let resto = poly;
  for (let i = 0; i < hueco.length && resto.length > 2; i++) { const a = hueco[i], b = hueco[(i + 1) % hueco.length], f = (p: Point) => (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]); const fuera = cortar(resto, (p) => -f(p)); if (fuera.length > 2) out.push(fuera); resto = cortar(resto, f); }
  return out;
}

/** Tiende un piso sobre el relieve fino, en celdas de `paso`. */
export function tender(o: Pick<Taller, 'masa' | 'suelo'>, anillos: Ring[], mat: Material, c: Color, { paso = 1, u0 = 0, v0 = 0, alza = 0, huecos = [] as Ring[], ao = (_u: number, _v: number) => 1, suerte = 0.5, uv = (p: Point): number[] => p }) {
  const plano = anillos.flat(2) as number[], cortes: number[] = []; let n = 0; anillos.forEach((r, i) => { if (i) cortes.push(n); n += r.length; }); const ind = earcut(plano, cortes.length ? cortes : undefined, 2);
  for (let i = 0; i < ind.length; i += 3) enCeldas([0, 1, 2].flatMap((k) => [plano[ind[i + k] * 2], plano[ind[i + k] * 2 + 1]]), u0, v0, paso, (cel) => {
    let trozos: Ring[] = [Array.from({ length: cel.length / 2 }, (_, k) => [cel[k * 2], cel[k * 2 + 1]] as Point)]; for (const h of huecos) trozos = trozos.flatMap((t) => (t.some((p) => dentro(p, h)) || h.some((p) => dentro(p, t)) || t.some((p, k) => { const s = t[(k + 1) % t.length]; return dentro([(p[0] + s[0]) / 2, (p[1] + s[1]) / 2], h); }) ? restar(t, h) : [t]));
    for (let t of trozos) {
      let area = 0; t.forEach((p, k) => { const s = t[(k + 1) % t.length]; area += p[0] * s[1] - s[0] * p[1]; }); if (Math.abs(area) < 1e-4) continue; if (area < 0) t = [...t].reverse();
      const e = 0.35, [cx, cy] = t.reduce((s, p) => [s[0] + p[0] / t.length, s[1] + p[1] / t.length], [0, 0]), gx = (o.suelo(cx + e, cy) - o.suelo(cx - e, cy)) / (2 * e), gy = (o.suelo(cx, cy + e) - o.suelo(cx, cy - e)) / (2 * e), l = Math.hypot(gx, gy, 1);
      o.masa.cara(t.map((p) => [p[0], o.suelo(...p) + alza, -p[1]]), mat, c, { uv: t.map(uv), ao: t.map((p) => ao(...p)), suerte, normal: [-gx / l, 1 / l, gy / l] });
    }
  });
}
/** Franja a lo largo de una línea, de `f0` a `f1` metros a su derecha. */
export function franja(o: Pick<Taller, 'masa' | 'suelo'>, linea: Ring, f0: number, f1: number, mat: Material, c: Color, { paso = 1, alza = 0.015, ao = [1, 1] as [number, number], suerte = 0.5 } = {}) {
  for (let i = 1; i < linea.length; i++) { const k = new Marco(linea[i - 1], linea[i]), n = Math.max(1, Math.round(k.largo / paso)); for (let s = 0; s < n; s++) { const a = (s * k.largo) / n, b = ((s + 1) * k.largo) / n, P = (x: number, f: number): [number, number, number] => { const p = k.planta(x, f); return [p[0], o.suelo(...p) + alza, -p[1]]; }; o.masa.cara([P(a, f1), P(b, f1), P(b, f0), P(a, f0)], mat, c, { uv: [[a, f1], [b, f1], [b, f0], [a, f0]], ao: [ao[1], ao[1], ao[0], ao[0]], suerte: (suerte + s * 0.137) % 1 }); } }
}

function piso(o: Obra) {
  const { q, suelo } = o, { plaza, gradas } = { plaza: q.plaza, gradas: q.plaza.gradas }, abiertas = [...o.casas.filter((c) => c.lote.entrar).map((c) => c.anillo), capilla(q)], [cx, cy] = gradas.centro, fin = gradas.desde + gradas.escalones * gradas.huella, rad = Math.PI / 180;
  const cerca = (p: Point) => { let d = 9; for (const m of q.manzanas) d = Math.min(d, alBorde(p, m).d); return 0.5 + 0.5 * Math.min(1, d / 0.9); }, enGradas = ([u, v]: Point) => { const r = Math.hypot(u - cx, v - cy), a = Math.atan2(v - cy, u - cx) / rad; return r > gradas.desde + 0.02 && r < fin - 0.02 && a > gradas.angulos[0] && a < gradas.angulos[1]; };
  const bajoGradas = ([u, v]: Point) => { const r = Math.hypot(u - cx, v - cy), a = Math.atan2(v - cy, u - cx) / rad; return r > gradas.desde - 1.3 && r < fin - 0.02 && a > gradas.angulos[0] && a < gradas.angulos[1]; };
  // Bajo la gradería el piso sigue derecho y queda tapado por el primer escalón.
  const visto = { masa: o.masa, suelo: (u: number, v: number) => (bajoGradas([u, v]) ? plaza.nivel + plaza.cae * u : suelo(u, v)) }, ao = (u: number, v: number) => cerca([u, v]);
  // Calles de piedra; la plaza y las manzanas quedan aparte.
  tender({ masa: o.masa, suelo: (u, v) => visto.suelo(u, v) - (dentro([u, v], plaza.contorno) && alBorde([u, v], plaza.contorno).d > 0.9 ? 0.25 : 0) }, [q.region, ...q.manzanas], 'empedrado', PIEDRA, { paso: 1, ao, suerte: 0.3 });
  for (const m of q.manzanas) tender(visto, [m], 'tierra', color('#cdbda0'), { paso: 2, alza: -0.06, huecos: abiertas });
  tender(visto, [plaza.contorno], 'laja', color('#e6dccb'), { paso: 0.7, alza: 0.012, ao, suerte: 0.6 });
  // Bandas de ladrillo que salen de la fuente.
  const [fu, fv] = plaza.fuente, P = (r: number, a: number, z: number): [number, number, number] => { const u = fu + r * Math.cos(a), v = fv + r * Math.sin(a); return [u, visto.suelo(u, v) + z, -v]; }, libre = (r: number, a: number) => { const p: Point = [fu + r * Math.cos(a), fv + r * Math.sin(a)]; return dentro(p, plaza.contorno) && !enGradas(p) && alBorde(p, plaza.contorno).d > 0.3; };
  for (const [r0, r1] of [[3.6, 3.95], [6.7, 7.05], [10.1, 10.8]]) { const n = Math.round(r1 * 5); for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2, b = ((i + 1) / n) * Math.PI * 2; if (libre(r1, a) && libre(r1, b)) o.masa.cara([P(r0, a, 0.026), P(r1, a, 0.026), P(r1, b, 0.026), P(r0, b, 0.026)], 'adobe', color('#d98a66'), { uv: [[a * r0 * 1.6, 0], [a * r0 * 1.6, (r1 - r0) * 1.6], [b * r0 * 1.6, (r1 - r0) * 1.6], [b * r0 * 1.6, 0]], suerte: (i * 0.37) % 1 }); } }
  for (let k = 0; k < 12; k++) { const a = (k / 12) * Math.PI * 2 + 0.13; for (let r = 3.95; r < 15; r += 0.75) { const w = 0.14 / r; if (libre(r + 0.75, a) && libre(r, a)) o.masa.cara([P(r, a - w, 0.022), P(r + 0.75, a - w, 0.022), P(r + 0.75, a + w, 0.022), P(r, a + w, 0.022)], 'piedra', CANTO, { uv: [[r, 0], [r + 0.75, 0], [r + 0.75, 0.3], [r, 0.3]], suerte: (k * 0.21) % 1 }); } }
  // Gradería de los cuenteros: huellas de laja con el canto boleado.
  const [a0, a1] = gradas.angulos.map((a) => a * rad), pie = plaza.nivel + plaza.cae * (cx + gradas.desde), G = (r: number, a: number, z: number): [number, number, number] => [cx + r * Math.cos(a), z, -(cy + r * Math.sin(a))], n = 34;
  for (let e = 0; e < gradas.escalones; e++) for (let i = 0; i < n; i++) {
    const a = a0 + ((a1 - a0) * i) / n, b = a0 + ((a1 - a0) * (i + 1)) / n, r = gradas.desde + e * gradas.huella, s = r + gradas.huella + 0.02, z = pie + gradas.contrahuella * (e + 0.62), bajo = e ? z - gradas.contrahuella : pie - 0.5, su = (Math.floor(i / 2) * 0.31 + e * 0.17) % 1, R = r - 0.03;
    o.masa.cara([G(R, b, z - 0.03), G(R, a, z - 0.03), G(R + 0.025, a, z), G(R + 0.025, b, z)], 'piedra', PIEDRA, { suerte: su, canto: 0.8, ao: 1 }).cara([G(R + 0.025, a, z), G(s, a, z), G(s, b, z), G(R + 0.025, b, z)], 'piedra', PIEDRA, { suerte: su, ao: [1, 0.55, 0.55, 1], normal: [0, 1, 0], uv: [[a * r, 0], [a * r, gradas.huella], [b * r, gradas.huella], [b * r, 0]] }).cara([G(R, b, z - 0.09), G(R, a, z - 0.09), G(R, a, z - 0.03), G(R, b, z - 0.03)], 'piedra', PIEDRA, { suerte: su, ao: 0.9 }).cara([G(r + 0.02, b, bajo), G(r + 0.02, a, bajo), G(r + 0.02, a, z - 0.09), G(r + 0.02, b, z - 0.09)], 'piedra', CANTO, { suerte: su, ao: [0.4, 0.4, 0.55, 0.55], uv: [[b * r, 0], [a * r, 0], [a * r, 0.2], [b * r, 0.2]] });
  }
  for (const [a, lado] of [[a0, 1], [a1, -1]] as const) for (let i = 0; i < 9; i++) { const r = gradas.desde - 0.25 + ((fin - gradas.desde + 0.5) * i) / 9, s = r + (fin - gradas.desde + 0.5) / 9, k = new Marco([cx + r * Math.cos(a), cy + r * Math.sin(a)], [cx + s * Math.cos(a), cy + s * Math.sin(a)]), techo = pie + (i / 9) * gradas.escalones * gradas.contrahuella + 0.5, fondo = Math.min(suelo(...k.planta(0, lado * 0.4)), suelo(...k.planta(k.largo, lado * 0.4))) - 0.3; o.masa.caja(k, [k.largo / 2, (techo + fondo) / 2, 0], [k.largo + 0.01, techo - fondo, 0.34], 'piedra', CANTO, { suerte: (i * 0.29) % 1, ao: 0.85 }).caja(k, [k.largo / 2, techo + 0.045, 0], [k.largo + 0.01, 0.09, 0.46], 'piedra', PIEDRA, { suerte: (i * 0.43) % 1, canto: 0.5 }); o.choques.push({ ring: [k.planta(0, -0.2), k.planta(k.largo, -0.2), k.planta(k.largo, 0.2), k.planta(0, 0.2)], top: techo + 0.09 }); }
  // Andén a ras contra cada fachada, y caño central en el callejón.
  for (const c of o.casas) for (const l of c.lados) if (l.clase === 'calle') { const m: Point = [(l.a[0] + l.b[0]) / 2, (l.a[1] + l.b[1]) / 2]; if (alBorde(m, q.callejon, false).d > 2.6 || m[1] < 13) franja(o, [l.a, l.b], 0, 0.95, 'laja', color('#f0e7d8'), { ao: [0.45, 1], alza: 0.03, suerte: c.semilla }); }
  franja(o, q.callejon, -0.28, 0.28, 'laja', color('#c9bda9'), { alza: 0.02 }); for (const f of [-0.34, 0.28]) franja(o, q.callejon, f, f + 0.06, 'piedra', CANTO, { alza: 0.03 });
  // Peldaños largos de las calles empinadas.
  const { eje, ancho } = q.escalera, k = new Marco(eje[0], eje[1]); for (let x = 0.4; x < k.largo; x += 1.5) franja(o, [k.planta(x, -ancho / 2 + 0.8), k.planta(x, ancho / 2 - 0.8)], -0.1, 0.1, 'piedra', PIEDRA, { alza: 0.05, paso: 1.3, suerte: x % 1 });
  const oeste = new Marco([-17.4, 2], [-46, 2]); for (let x = 0.6; x < 22; x += 1.5) franja(o, [oeste.planta(x, -2.4), oeste.planta(x, 2.4)], -0.1, 0.1, 'piedra', PIEDRA, { alza: 0.05, paso: 1.2, suerte: x % 1 });
}

export class Barrio {
  readonly grupo = new THREE.Group(); private cerca = new THREE.Group(); private lejos = new THREE.Group(); readonly obra: Obra;
  constructor(plan: Plan, readonly q: CuadraViva, kit: Kit, private pintura: Pintura, fachadas: THREE.Material, laminas: Map<string, Lamina>, private piezas: Reparto) {
    const material = pintura.material, reparto = new Tanda(kit);
    const suelo = q.suelo, o: Obra = (this.obra = { q, kit, reparto, masa: new Masa(), suelo, casas: q.lotes.map((l) => trazarCasa(q, l, suelo)), choques: [], fijos: [], faroles: [], laminas, techos: [], techos0: new Map(), gente: [], sonidos: [] });
    piso(o); for (const c of o.casas) o.techos0.set(c.lote.id, levantar(c, q, suelo, o.masa, reparto).techo.alto);
    adornar(o); const m = o.masa.malla(material); m.name = `cuadra ${q.id}`; this.cerca.add(m);
    // De lejos basta el volumen, el mismo del resto de la ciudad.
    const s = new Solid(); for (const b of plan.buildings) if (b.autor && plan.cuadras[b.autor[0]] === q) raise(s, b, plan.districts[b.district].tipologia); const bulto = new THREE.Mesh(s.geometry(), fachadas); bulto.castShadow = bulto.receiveShadow = true; this.lejos.add(bulto);
    // Donde se puede entrar, chocan los muros y no la casa entera.
    for (const c of o.casas) if (c.lote.entrar) for (const l of c.lados) {
      const k = new Marco(l.a, l.b), puertas = l.vanos.filter((v) => v.pieza === 'puerta_abierta').map((v) => [v.x - v.ancho / 2 + 0.05, v.x + v.ancho / 2 - 0.05]); let desde = 0;
      for (const [a, b] of [...puertas, [l.largo, l.largo]]) { if (a - desde > 0.1) o.choques.push({ ring: [k.planta(desde, 0), k.planta(a, 0), k.planta(a, -0.42), k.planta(desde, -0.42)], top: c.piso + c.alto }); desde = b; }
    }
    // Todo lo cercano vive en el espacio de la cuadra.
    this.cerca.position.set(q.origen[0], 0, -q.origen[1]); this.cerca.rotation.y = (-q.giro * Math.PI) / 180; this.grupo.add(this.cerca, this.lejos);
    this.cerca.updateMatrix(); piezas.sumar(q.id, reparto, this.cerca.matrix);
  }
  /** `x`, `y` del mundo desde donde se mira. */
  actualizar(x: number, y: number, distancia: number) {
    const p = local(this.q, [x, y]), d = Math.hypot(p[0], p[1] - 6), ver = d < 210 && distancia < 420; this.cerca.visible = ver; this.lejos.visible = !ver; this.piezas.encender(this.q.id, ver);
  }
  /** Lo que estorba el paso, ya en coordenadas del mundo. */
  choques() { return this.obra.choques.map((c) => ({ ring: c.ring.map((p) => mundo(this.q, p)), top: c.top })); }
  fijos() { return this.obra.fijos.map(([u, v, r]): [number, number, number] => [...mundo(this.q, [u, v]), r]); }
  gente() { return this.obra.gente.map((g): Quieto => { const [x, y] = mundo(this.q, g.p), [a, b] = mundo(this.q, g.mira); return { x, y, turn: -Math.atan2(a - x, b - y), quien: g.quien, pose: g.pose, z: g.z, hace: g.hace, pies: g.pies, adentro: this.obra.techos.some((t) => dentro(g.p, t.anillo)) }; }); }
  focos() { return this.obra.sonidos.map((s): Foco => { const [x, y] = mundo(this.q, s.p); return { ...s, x, y }; }); }
  /** Vueltas por la cuadra que no atraviesan muros, muebles ni la gradería. */
  rutas(world: SolidWorld, cuantas = 24): Ring[] {
    const { q } = this, { gradas } = q.plaza, next = seeded(77), us = q.region.map((p) => p[0]), vs = q.region.map((p) => p[1]), [u0, u1, v0, v1] = [Math.min(...us), Math.max(...us), Math.min(...vs), Math.max(...vs)];
    const libre = (p: Point) => { const r = Math.hypot(p[0] - gradas.centro[0], p[1] - gradas.centro[1]), a = (Math.atan2(p[1] - gradas.centro[1], p[0] - gradas.centro[0]) * 180) / Math.PI; if (!dentro(p, q.region) || (r > gradas.desde - 7 && r < gradas.desde + gradas.escalones * gradas.huella + 1 && a > gradas.angulos[0] - 4 && a < gradas.angulos[1] + 4)) return false; const m = mundo(q, p); return world.raso(...m) === undefined && !world.resolve(m[0], m[1], 0.55, this.obra.suelo(...p)).hit; };
    const claro = (a: Point, b: Point) => { const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.4); for (let i = 1; i <= n; i++) if (!libre([a[0] + ((b[0] - a[0]) * i) / n, a[1] + ((b[1] - a[1]) * i) / n])) return false; return true; }, puntos: Point[] = []; for (let i = 0; i < 4000 && puntos.length < 170; i++) { const p: Point = [u0 + next() * (u1 - u0), v0 + next() * (v1 - v0)]; if (libre(p)) puntos.push(p); }
    const rutas: Ring[] = []; for (let k = 0; k < 160 && rutas.length < cuantas; k++) { const ida = [puntos[Math.floor(next() * puntos.length)]]; for (let i = 0; i < 90 && ida.length < 6; i++) { const p = puntos[Math.floor(next() * puntos.length)], a = ida[ida.length - 1], d = Math.hypot(p[0] - a[0], p[1] - a[1]); if (d > 5 && d < 26 && claro(a, p)) ida.push(p); } if (ida.length > 2) rutas.push([...ida, ...(claro(ida[ida.length - 1], ida[0]) ? [] : ida.slice(1, -1).reverse())].map((p) => mundo(q, p))); }
    return rutas;
  }
  techos() { return this.obra.techos.map((t) => ({ ring: t.anillo.map((p) => mundo(this.q, p)), z: t.z })); }
  faroles() { return this.obra.faroles.map(([u, z, v, fuerza, dentro]): Farol => { const p = mundo(this.q, [u, v]); return [p[0], z, -p[1], fuerza, dentro]; }); }
}
