// Tránsito de ambiente: cada carril es una fila que guarda distancia, los buses paran donde les piden y las motos se cuelan entre carriles.
import * as THREE from 'three';
import { air } from '../arte/aire.ts';
import { Path, seeded, type Plan } from '../mundo/plano.ts';
import { vestir } from '../vehiculos/catalogo.ts';
import type { Flota, Gesto, Traje } from '../vehiculos/flota.ts';
import { PARE } from '../mundo/cruces.ts';
import { desniveles } from '../mundo/desniveles.ts';
import { estacionesDeBus, VAGONES } from '../mundo/transmi.ts';
import type { Semaforos } from './semaforos.ts';
import { rodeo } from './glorieta.ts';
import { porLaVia, postura, vuelta } from '../vehiculos/pose.ts';

/** `u` es lo andado por la trompa desde donde empieza su sentido. */
type Carro = { modelo: string; traje: Traje; u: number; top: number; speed: number; freno: number; rodado: number; parada: number; espera: number; /** Última posición conocida, cuándo se movió y cuál cruce sigue. */ x: number; y: number; visto: number; sigue: number };
/** Un cruce visto desde la fila: dónde se para y dónde ya se salió. */
type Alto = { alto: number; salida: number; cruce: number; turno: number };
type Fila = { path: Path; way: 1 | -1; lane: number; carros: Carro[]; altos: Alto[]; /** Troncales: dónde queda cada vagón de estación, en metros de la fila. */ vagones?: number[]; /** Glorietas: entre qué metros va dando la vuelta. */ vueltas?: [number, number][]; /** Hasta dónde ocupa el anillo de cada glorieta, desde la raya de pare. */ anillos?: { cruce: number; turno: number; de: number; a: number }[]; /** Rasante de la zanja, donde la vía va hundida. */ bajo?: (d: number) => number | undefined };
/** De cada cien que pasan, cuántos son de cada uno. La buseta tradicional ya salió de servicio y el "amigo fiel" casi no se ve: encontrarse uno es de suerte. */
const CIUDAD: [string, number][] = [['compacto', 22], ['sedan', 18], ['campero', 14.9], ['zapatico', 16], ['motociclista', 12.5], ['domicilio', 6.5], ['zonal', 8], ['ye', 2], ['buseta', 0.04], ['amigo', 0.06]];
const CAMPO: [string, number][] = [['campero', 41], ['sedan', 20], ['compacto', 16.7], ['motociclista', 22], ['amigo', 0.3]];
const TRONCAL: [string, number][] = [['articulado', 42], ['biarticulado', 34], ['electrico', 24]];
/** Metros de carril por vehículo: entre menos, más trancón. */
const AIRE: Record<string, number> = { troncal: 25, arteria: 23, avenida: 25, secundaria: 36, rural: 170 };
const BUSES = new Set(['zonal', 'buseta', 'dual']), MOTOS = new Set(['motociclista', 'domicilio']);
const VELOZ: Record<string, number> = { zonal: 9.5, buseta: 10, dual: 10.5, articulado: 13, biarticulado: 12.5, electrico: 13, motociclista: 13.5, domicilio: 14, amigo: 9.5, zapatico: 12.5 };

export class Traffic {
  private filas: Fila[] = [];
  /** Quién va por cada anillo: cruce y turno de la vía. */
  private dando = new Set<string>();
  private next = seeded(77);
  private base = new THREE.Matrix4(); private tic = 0; private reloj = 0;
  constructor(private plan: Plan, private flota: Flota, private semaforos: Semaforos, amount: number) {
    const next = this.next, saca = (de: [string, number][]) => { let p = next() * de.reduce((s, [, n]) => s + n, 0); for (const [id, n] of de) if ((p -= n) < 0) return id; return de[0][0]; };
    for (const a of plan.avenues) {
      if (['peatonal', 'sendero'].includes(a.tipo)) continue;
      const path = new Path(a.line), rural = a.tipo === 'rural', half = a.ancho / 2, inner = a.tipo === 'troncal' ? 7.6 : a.ancho >= 20 ? 1.2 : 0, lanes = Math.max(1, Math.floor((half - inner - 1.6) / 3.3)), n = Math.round(((path.length * lanes) / (AIRE[a.tipo] ?? 26)) * amount);
      const primera = this.filas.length;
      for (const way of [1, -1] as const) {
        const L = path.length, altos = (semaforos.red.pasos.get(a.id) ?? []).map((q): Alto => ({ cruce: q.cruce, turno: q.turno, alto: (way > 0 ? q.de : L - q.a) - PARE, salida: (way > 0 ? q.a : L - q.de) + 1.5 })).filter((q) => q.alto > 6).sort((q, r) => q.alto - r.alto);
        const base = a.tipo === 'troncal' ? 4.3 : inner + 1.7;
        /** En una glorieta cada carril tiene su propio camino, y los altos y vagones se corren con él. */
        const fila = (lane: number, carros: Carro[], vagones?: number[]) => { const r = rodeo(a, way, lane, base); if (!r) this.formar(path, way, altos, lane, carros, vagones); else this.formar(r.path, 1, altos.map((q) => ({ ...q, alto: r.en(q.alto), salida: r.en(q.salida) })), 0, carros, vagones?.map(r.en), r.vueltas); };
        const carriles: Carro[][] = Array.from({ length: lanes }, () => []), entre: Carro[][] = Array.from({ length: Math.max(0, lanes - 1) }, () => []);
        for (let i = 0; i < n; i++) {
          let id = saca(rural ? CAMPO : CIUDAD); if (a.id === 'septima' && id === 'zonal') id = 'dual'; if (id === 'dual' && lanes < 2) id = 'zonal';
          const c = this.carro(id), fila = MOTOS.has(id) && entre.length ? entre[Math.floor(next() * entre.length)] : carriles[BUSES.has(id) ? lanes - 1 : Math.floor(next() * lanes)]; fila.push(c);
        }
        carriles.forEach((carros, k) => fila(inner + 1.7 + k * 3.3, carros)); entre.forEach((carros, k) => fila(inner + 3.35 + k * 3.3, carros));
        if (a.tipo === 'troncal') fila(4.3, Array.from({ length: Math.floor((path.length / 300) * amount) }, () => this.carro(saca(TRONCAL))), estacionesDeBus(plan).filter((e) => e.id === a.id).flatMap((e) => VAGONES.map((d) => { const u = e.pie + e.w * d; return way > 0 ? u : L - u; })).sort((p, q) => p - q));
      }
      this.hundir(primera, a.id);
    }
  }
  private carro(modelo: string): Carro { const next = this.next; return { modelo, traje: vestir(modelo, next), u: 0, top: (VELOZ[modelo] ?? 11.5) * (0.82 + next() * 0.4), speed: 7, freno: 0, rodado: 0, parada: BUSES.has(modelo) || modelo === 'zapatico' ? 60 + next() * 400 : Infinity, espera: 0, x: 9e9, y: 9e9, visto: 0, sigue: 0 }; }
  /** Reparte la fila por toda la vía con espacios desiguales. */
  private formar(path: Path, way: 1 | -1, altos: Alto[], lane: number, carros: Carro[], vagones?: number[], vueltas?: [number, number][]) { if (!carros.length) return; const paso = path.length / carros.length; carros.forEach((c, i) => { c.u = Math.min(path.length - 1, 30 + (i + this.next() * 0.62) * paso); if (vagones) c.parada = this.vagon(vagones, c); else if (c.parada < Infinity) c.parada += c.u; }); /* Nadie aparece a media vuelta: el anillo arranca vacío. */ if (vueltas) { carros = carros.filter((c) => !vueltas.some(([de, a]) => c.u > de - 8 && c.u < a + 24)); if (!carros.length) return; } const anillos = vueltas?.flatMap(([de, a]) => { const q = altos.find((v) => v.alto < de + 12 && v.salida > de + 12); return q ? [{ cruce: q.cruce, turno: q.turno, de: q.alto + 0.6, a }] : []; }); this.filas.push({ path, way, lane, carros, vueltas, anillos, altos, vagones }); }
  /** Dónde queda la trompa en la próxima estación: cada bus escoge uno de los dos vagones. */
  private vagon(vagones: number[], c: Carro) { const medio = this.largo(c.modelo) / 2, libres = vagones.filter((v) => v + medio > c.u + 45); if (!libres.length) return 1e8; const uno = libres[0], otro = libres[1]; return (otro !== undefined && otro - uno < 45 && this.next() < 0.5 ? otro : uno) + medio; }
  /** Las filas de una vía hundida ruedan por el fondo. */
  private hundir(desde: number, id: string) { const suyas = desniveles(this.plan).filter((z) => z.tramos.some((r) => r.via.id === id)); if (suyas.length) for (const f of this.filas.slice(desde)) f.bajo = (d) => { for (const z of suyas) { const h = z.deVia(id, d); if (h !== undefined) return h; } return undefined; }; }
  private largo(modelo: string) { return this.flota.modelos.get(modelo)?.ficha.largo ?? (modelo.includes('articulado') || modelo === 'electrico' ? 19 : 5); }

  /** Vehículos que no se mueven: buses esperando en un portal. */
  private quietos: { modelo: string; traje: Traje; tramos: { x: number; y: number; z: number; rumbo: number; cabeceo: number }[] }[] = [];
  private porArrimar: { modelo: string; x: number; y: number; rumbo: number }[] = [];
  arrimar(lista: { modelo: string; x: number; y: number; rumbo: number }[]) { this.porArrimar.push(...lista); }
  /** Los modelos llegan después que la ciudad: cada bus se cuadra apenas se conoce el suyo. */
  private cuadrar() {
    const t = this.plan.terrain; this.porArrimar = this.porArrimar.filter((b) => { const ficha = this.flota.modelos.get(b.modelo)?.ficha; if (!ficha) return true; const dx = Math.sin(b.rumbo), dy = Math.cos(b.rumbo), medio = this.largo(b.modelo) / 2; this.quietos.push({ modelo: b.modelo, traje: vestir(b.modelo, this.next), tramos: porLaVia(ficha.tramos.map((s) => s.largo), (atras) => { const x = b.x + dx * (medio - atras), y = b.y + dy * (medio - atras); return { x, y, z: t.height(x, y) + 0.17 }; }) }); return false; });
  }
  /** Avanza todo y anota en la flota lo que quede a menos de `reach` de `eye`. */
  update(dt: number, player?: { x: number; y: number; z?: number }, eye?: { x: number; y: number }, reach = 520) {
    const t = this.plan.terrain, noche = air.uNight.value > 0.2; this.tic++; this.reloj += dt; const cuadro = dt;
    if (this.porArrimar.length && this.tic % 60 === 1) this.cuadrar();
    if (eye) for (const b of this.quietos) if (Math.hypot(b.tramos[0].x - eye.x, b.tramos[0].y - eye.y) < reach) b.tramos.forEach((s, k) => { postura(this.base, s.x, s.y, s.z, s.rumbo, s.cabeceo, 0); this.flota.tramo(b.modelo, k, this.base, b.traje, { freno: 1, direccional: 0, luces: noche ? 1 : 0.3, rodado: 0, timon: 0 }); if (k) this.flota.fuelle(b.modelo, this.base, 0, b.tramos[k - 1].cabeceo - s.cabeceo, b.traje.suerte); });
    this.dando.clear(); for (const f of this.filas) if (f.anillos) for (const g of f.anillos) if (f.carros.some((c) => c.u > g.de && c.u - this.largo(c.modelo) < g.a)) this.dando.add(`${g.cruce} ${g.turno}`);
    for (const f of this.filas) {
      const { path, way, lane, carros, altos } = f, L = path.length;
      // La cinta gira de a poco en cada quiebre del eje para que nadie dé brincos de lado.
      const punto = (u: number, fino = true) => { const d = way > 0 ? u : L - u, c = path.sample(d); if (!fino) return { x: c.x + c.dy * way * lane, y: c.y - c.dx * way * lane, dx: c.dx * way, dy: c.dy * way }; const a = path.sample(d - 4), b = path.sample(d + 4), dx = (b.x - a.x) * way, dy = (b.y - a.y) * way, l = Math.hypot(dx, dy) || 1; return { x: c.x + (dy / l) * lane, y: c.y - (dx / l) * lane, dx: dx / l, dy: dy / l }; };
      for (let i = 0; i < carros.length; i++) {
        const c = carros[i], lider = carros[(i + 1) % carros.length], distante = !!eye && Math.hypot(eye.x - c.x, eye.y - c.y) > reach + 60;
        // A lo lejos nadie ve los detalles: esos se mueven uno de cada ocho cuadros, con pasos más largos.
        if (distante && (this.tic + i) % 8) continue;
        const largo = this.largo(c.modelo), p = punto(c.u, !distante), dt = distante ? Math.min(0.5, this.reloj - c.visto) : cuadro; let goal = c.top, detenido = false; c.visto = this.reloj;
        if (lider !== c) { let gap = lider.u - c.u; if (gap < 0) gap += L; gap -= this.largo(lider.modelo) + 2.2; goal = Math.min(goal, Math.max(0, gap * 0.8)); }
        while (c.sigue < altos.length && altos[c.sigue].alto < c.u - 1.2) c.sigue++;
        const q = altos[c.sigue], tramo = q ? q.alto - c.u : 99;
        if (tramo < 60) {
          const l = this.semaforos.luz(q.cruce, q.turno); let alto = l === 2 || (l === 1 && tramo > (c.speed * c.speed) / 9);
          // Con el otro lado lleno no se bloquea el cruce.
          if (!alto && lider !== c && lider.u > q.alto + 1 && lider.speed < 1.5 && lider.u - this.largo(lider.modelo) < q.salida + largo + 1) alto = true;
          // A la glorieta no se entra mientras quede gente de la otra vía dando la vuelta.
          if (!alto && tramo > -0.5 && f.anillos?.some((g) => g.cruce === q.cruce && this.semaforos.red.lista[g.cruce].turnos > 1 && [...this.dando].some((d) => d !== `${g.cruce} ${g.turno}` && d.startsWith(`${g.cruce} `)))) alto = true;
          if (alto) goal = Math.min(goal, Math.sqrt(Math.max(0, tramo - 0.3) * 4.8));
          if (c.parada > q.alto - 1 && c.parada < q.salida + largo) c.parada = q.salida + largo + 3;
        }
        if (f.vueltas) for (const [de, a] of f.vueltas) if (c.u > de - 22 && c.u - largo < a) goal = Math.min(goal, c.u < de ? 8 + (de - c.u) * 0.2 : 8);
        if (c.parada < Infinity) { const falta = c.parada - c.u; if (falta < 40) goal = Math.min(goal, Math.sqrt(Math.max(0, falta) * 4.4)); if (falta < 0.5) { detenido = true; goal = 0; if ((c.espera += dt) > 4.5 + c.traje.suerte * 4) { c.espera = 0; c.parada = f.vagones ? this.vagon(f.vagones, c) : c.u + 140 + this.next() * 420; } } }
        c.x = p.x; c.y = p.y;
        if (player && !distante) { const ax = player.x - p.x, ay = player.y - p.y, ahead = ax * p.dx + ay * p.dy, side = Math.abs(ax * p.dy - ay * p.dx); if (ahead > -largo * 0.5 && ahead < 14 && side < 2.4 && (player.z === undefined || Math.abs(player.z - (f.bajo?.(way > 0 ? c.u : L - c.u) ?? t.height(p.x, p.y))) < 2.8)) goal = Math.min(goal, Math.max(0, (ahead - 5) * 0.9)); }
        const cambio = THREE.MathUtils.clamp(goal - c.speed, -9 * dt, 2.8 * dt); c.speed = Math.max(0, c.speed + cambio); c.freno += ((cambio < -1.6 * dt || c.speed < 0.3 ? 1 : 0) - c.freno) * Math.min(1, dt * 9);
        c.u += c.speed * dt; c.rodado += c.speed * dt; if (c.u > L) { c.u = largo; c.sigue = 0; if (f.vagones) c.parada = this.vagon(f.vagones, c); else if (c.parada < Infinity) c.parada = 80 + this.next() * 300; }
        if (eye ? Math.hypot(eye.x - p.x, eye.y - p.y) > reach : i % 3) continue;
        const ficha = this.flota.modelos.get(c.modelo)?.ficha; if (!ficha) continue;
        const cerca = !!eye && Math.hypot(eye.x - p.x, eye.y - p.y) < 170, gesto: Gesto = { freno: c.freno, direccional: detenido || (c.parada - c.u < 25 && c.speed > 1) ? 1 : 0, luces: noche ? 1 : 0.3, rodado: c.rodado, timon: 0 };
        const alto = (atras: number) => { const u = Math.max(0, c.u - atras), q = punto(u, cerca); return { ...q, z: (f.bajo?.(way > 0 ? u : L - u) ?? t.height(q.x, q.y)) + 0.07 }; }, tramos = porLaVia(ficha.tramos.map((s) => s.largo), alto);
        tramos.forEach((s, k) => { const nx = Math.cos(s.rumbo) * 0.9, ny = -Math.sin(s.rumbo) * 0.9, ladeo = MOTOS.has(c.modelo) || f.bajo?.(way > 0 ? c.u : L - c.u) !== undefined ? 0 : Math.atan2(t.height(s.x + nx, s.y + ny) - t.height(s.x - nx, s.y - ny), 1.8); postura(this.base, s.x, s.y, s.z, s.rumbo, s.cabeceo, ladeo); this.flota.tramo(c.modelo, k, this.base, c.traje, gesto); if (k) this.flota.fuelle(c.modelo, this.base, vuelta(s.rumbo - tramos[k - 1].rumbo), tramos[k - 1].cabeceo - s.cabeceo, c.traje.suerte); });
      }
    }
  }
}
/** Junta un modelo entero en una sola geometría para repetirlo por miles. */
export function merge(group: THREE.Group) {
  group.updateMatrixWorld(true);
  const out = { position: [] as number[], normal: [] as number[], color: [] as number[], finish: [] as number[] }, v = new THREE.Vector3();
  group.traverse((o) => { if (!(o instanceof THREE.Mesh) || !o.geometry.attributes.finish) return; const { position, normal, color, finish } = o.geometry.attributes; for (let i = 0; i < position.count; i++) { v.fromBufferAttribute(position, i).applyMatrix4(o.matrixWorld); out.position.push(v.x, v.y, v.z); v.fromBufferAttribute(normal, i).transformDirection(o.matrixWorld); out.normal.push(v.x, v.y, v.z); out.color.push(color.getX(i), color.getY(i), color.getZ(i)); out.finish.push(finish.getX(i)); } });
  const g = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'color', 'finish'] as const) g.setAttribute(k, new THREE.Float32BufferAttribute(out[k], k === 'finish' ? 1 : 3)); return g;
}
