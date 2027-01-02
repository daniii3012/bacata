// Recorrer la ciudad: a pie, en cualquier vehículo o sobre un riel. Física sencilla y siempre recuperable.
import * as THREE from 'three';
import { transmicable } from '../mundo/cable.ts';
import { funicular } from '../mundo/monserrate.ts';
import { viaduct } from '../mundo/metro.ts';
import { Path, type Place, type Plan, type Point } from '../mundo/plano.ts';
import type { People } from '../arte/gente.ts';
import type { Accion } from '../arte/gestos.ts';
import { lejania, separar, type Bulto } from './bultos.ts';
import { FIELD, losa, SolidWorld, STREET, WATER } from './mundo-solido.ts';
import { VEHICLES, type Vehicle } from './vehiculos.ts';
import { air } from '../arte/aire.ts';
import { vestir } from '../vehiculos/catalogo.ts';
import type { Flota, Gesto, Traje } from '../vehiculos/flota.ts';
import type { Ficha } from '../vehiculos/formato.ts';
import { porLaVia, postura, vuelta } from '../vehiculos/pose.ts';

export type Input = { throttle: number; steer: number; run: boolean; handbrake: boolean; look: number; tilt: number };
export type Status = { speed: number; travelled: number; seconds: number; district: number; avenue: string; surface: number };

const CORRE = new THREE.Matrix4();
export class Drive {
  readonly group = new THREE.Group();
  vehicle: Vehicle = VEHICLES[0];
  x = 0; y = 0; z = 0; heading = 0; speed = 0; travelled = 0; seconds = 0;
  private body = new THREE.Group(); /** Lo que hace quien va a pie mientras no camina. */ hace?: Accion;
  /** Lo que se maneja cuando viene de la flota: modelo, pintura y dónde quedó cada cuerpo la última vez. */
  montura?: { modelo: string; traje: Traje; tramos: THREE.Matrix4[]; dobla: number; nariz: number };
  /** Medidas de cada modelo, cuando ya cargó. */ fichas?: (modelo: string) => Ficha | undefined;
  /** Eje de cada remolque: sigue al pasador sin resbalar de lado. */
  private cola: { x: number; y: number }[] = []; private rodado = 0; private freno = 0; private cruce = 0; private peso = 0; private antes = 0;
  /** Vagones que siguen la curva por su cuenta; van sueltos en la escena. */
  readonly convoy = new THREE.Group();
  private wagons: { node: THREE.Object3D; back: number }[] = [];
  private rail?: { path: Path; at: number; lift: number; end: number; height?: (d: number) => number };
  private pitch = 0; private roll = 0; private orbit = 0; private lift = 0; private idle = 0; private steerNow = 0; private stride = 0; private step = 0; private halls: number[] = []; private sway = 0;
  private eye = new THREE.Vector3(); private fresh = true;
  districtAt: (x: number, y: number) => number;
  readonly paths: { nombre: string; path: Path; reach: number; tipo: string }[];

  constructor(private plan: Plan, readonly world: SolidWorld) {
    this.group.add(this.body);
    this.paths = plan.avenues.map((a) => ({ nombre: a.nombre, path: new Path(a.line), reach: a.ancho / 2 + 3, tipo: a.tipo }));
    // El barrio es el de la manzana más cercana: se guarda en una rejilla gruesa.
    const size = 40, cells = new Map<number, [number, number, number][]>();
    plan.blocks.forEach((b) => { const r = b.rings[0], c = r.reduce((s, p) => [s[0] + p[0] / r.length, s[1] + p[1] / r.length], [0, 0]); const k = Math.floor(c[0] / size / 4) * 4096 + Math.floor(c[1] / size / 4); (cells.get(k) ?? cells.set(k, []).get(k)!).push([c[0], c[1], b.district]); });
    this.districtAt = (x, y) => { let best = 170, found = -1; const i = Math.floor(x / size / 4), j = Math.floor(y / size / 4); for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const [cx, cy, d] of cells.get((i + a) * 4096 + j + b) ?? []) { const q = Math.hypot(cx - x, cy - y); if (q < best) { best = q; found = d; } } return found; };
  }

  choose(id: string, traje?: Traje) {
    const next = VEHICLES.find((v) => v.id === id)!;
    this.vehicle = next; this.body.clear(); this.convoy.clear(); this.speed = 0; this.cola = []; this.fresh = true; this.peso = this.sway = this.cruce = 0;
    this.montura = next.modelo ? { modelo: next.modelo, traje: traje ?? vestir(next.modelo, Math.random, next.color), tramos: [], dobla: 0, nariz: next.wheelbase / 2 + 0.9 } : undefined;
    const model = next.build?.() ?? new THREE.Group(); this.body.add(model);
    this.wagons = model.children.filter((c) => c.name === 'vagon').map((node) => ({ node, back: node.position.z })); for (const w of this.wagons) this.convoy.add(w.node);
    if (next.manejo === 'riel') this.board(id);
    else { this.rail = undefined; [this.x, this.y] = this.world.free(this.x, this.y, next.radius + 0.6); if (next.manejo === 'libre') this.align(); }
    this.settle();
  }
  /** Se sube a la línea; si está lejos, la lleva a la estación. */
  private board(id: string) {
    const over = id === 'metro' ? viaduct(this.plan) : undefined;
    const line = id === 'cable' ? transmicable(this.plan).path.line : id === 'funicular' ? funicular(this.plan).path.line : this.plan.lines.find((l) => l.modo === 'tren')!.trazado!;
    const path = over?.path ?? new Path(line), near = path.nearest(this.x, this.y), tail = this.largo(), end = (over?.built ?? path.length) - (over ? 34 : id === 'funicular' ? 4.7 : 2);
    this.rail = { path, end, height: over?.height ?? (id === 'cable' ? transmicable(this.plan).altura : id === 'funicular' ? funicular(this.plan).altura : undefined), at: THREE.MathUtils.clamp(near.distance < 80 ? near.where : 0, tail + 2, end), lift: id === 'cable' ? 0 : id === 'funicular' ? 0 : over ? 0.24 : 0.44 };
    // Arranca fuera de la estación, con la cámara corrida para que la pilona no tape la cabina.
    this.orbit = id === 'cable' ? 0.4 : id === 'metro' ? -0.3 : 0; this.rail.at = Math.max(this.rail.at, id === 'cable' ? 50 : id === 'funicular' ? 50 : 0);
    this.halls = over ? this.plan.stations.filter((o) => o.tipo === 'metro').map((o) => path.nearest(...o.pos).where) : [];
    const s = path.sample(this.rail.at); this.x = s.x; this.y = s.y; this.heading = Math.atan2(s.dx, s.dy);
  }
  /** Cuánto tren va detrás de la cabina. */
  private largo() { return this.vehicle.id === 'metro' ? 123 : (this.wagons.at(-1)?.back ?? 0); }
  place(x: number, y: number, heading?: number) {
    this.cola = []; this.z = Infinity; [this.x, this.y] = this.world.free(x, y, this.vehicle.radius + 0.6); this.speed = 0; this.fresh = true;
    if (heading !== undefined) this.heading = heading; else this.align();
    if (this.vehicle.manejo === 'riel') this.board(this.vehicle.id);
    this.settle();
  }
  /** Mira a lo largo de la vía: el eje si está sobre una avenida; si no, hacia donde la calle sigue más lejos. */
  private align() {
    let best = Infinity; for (const { path, reach, tipo } of this.paths) { if (tipo === 'sendero') continue; const n = path.nearest(this.x, this.y); if (n.distance < Math.min(best, reach + 2)) { best = n.distance; const s = path.sample(n.where); this.heading = Math.atan2(s.dx, s.dy); } }
    if (best < Infinity) return;
    let far = 0; for (let a = 0; a < 72; a++) { const angle = this.heading + (a * Math.PI) / 36, s = Math.sin(angle), c = Math.cos(angle); let d = 3; for (; d < 120; d += 2) { const at = this.world.at(this.x + s * d, this.y + c * d); if ((at !== STREET && !losa(at)) || this.world.roof(this.x + s * d, this.y + c * d) > this.z) break; } if (d > far + 4) { far = d; this.heading = angle; } }
  }

  update(dt: number, input: Input) {
    const v = this.vehicle, before: Point = [this.x, this.y];
    if (this.rail) this.ride(dt, input); else if (v.manejo === 'pie') this.walk(dt, input); else this.steer(dt, input);
    const moved = Math.hypot(this.x - before[0], this.y - before[1]);
    if (moved < 60) this.travelled += moved;
    if (Math.abs(this.speed) > 0.4) this.seconds += dt;
    this.orbit += input.look; this.lift = THREE.MathUtils.clamp(this.lift + input.tilt, -0.35, 0.9);
    this.idle = input.look || input.tilt ? 0 : this.idle + dt;
    if (this.idle > 1.6 && Math.abs(this.speed) > 1.5) { this.orbit *= Math.exp(-dt * 2); this.lift *= Math.exp(-dt * 1.4); }
    this.rodado += this.speed * dt; const golpe = dt > 0 ? (this.speed - this.antes) / dt : 0; this.antes = this.speed;
    // Al frenar se clava de trompa y al arrancar se sienta: la carrocería pesa.
    this.peso += (THREE.MathUtils.clamp(golpe * 0.0062, -0.055, 0.04) - this.peso) * Math.min(1, dt * 6); this.freno += ((v.manejo !== 'pie' && (input.handbrake || (input.throttle < 0 && this.speed > 0.3)) ? 1 : 0) - this.freno) * Math.min(1, dt * 14);
    this.cruce = Math.abs(input.steer) > 0.5 && Math.abs(this.speed) < 9 ? this.cruce + dt * Math.sign(input.steer) : 0;
    this.spinWheels(dt); this.settle(dt);
  }
  /** Las ruedas giran con el avance y las delanteras con el timón. */
  private spinWheels(dt: number) { for (const root of [this.body, this.convoy]) root.traverse((o) => { if (!o.name.startsWith('rueda')) return; o.rotation.x -= (this.speed * dt) / o.userData.r; if (o.name === 'rueda-giro') o.rotation.y = -this.steerNow * 0.5; }); }
  private walk(dt: number, input: Input) {
    const top = input.run ? this.vehicle.top : 2.1, wantX = input.steer, wantY = input.throttle, size = Math.hypot(wantX, wantY);
    const aim = this.heading + this.orbit;
    if (size > 0.1) {
      // A pie se camina hacia donde mira la cámara.
      const target = aim + Math.atan2(wantX, wantY), turn = Math.atan2(Math.sin(target - this.heading), Math.cos(target - this.heading)), step = turn * Math.min(1, dt * 11);
      this.heading += step; this.orbit -= step;
    }
    const goal = Math.min(1, size) * top * this.grade(1); this.speed += (goal - this.speed) * Math.min(1, dt * 9);
    this.advance(dt);
    this.stride += (this.speed / (0.42 + this.speed * 0.16)) * dt * 2.6;
    const walk = this.body.children[0]?.userData.walk as People | undefined; walk?.step(0, this.stride, Math.min(1.25, this.speed * 0.4), this.hace);
  }
  /** Pendiente que aguanta el vehículo. Sobre un sendero o una plaza hay escalones y a pie se sube el doble. */
  private climb(x = this.x, y = this.y) { const s = this.world.at(x, y); return this.vehicle.climb * (this.vehicle.manejo === 'pie' && (s === STREET || losa(s)) ? 2.2 : 1); }
  /** A pie se sube un peldaño si lo que sigue no es una pared ni una falda más parada que una escalera. */
  private peldano(alza: number, aqui: number) {
    if (this.vehicle.manejo !== 'pie' || alza > 0.26) return false;
    const d = 0.75, x = this.x + Math.sin(this.heading) * d, y = this.y + Math.cos(this.heading) * d; return (this.suelo(x, y) - aqui) / d < Math.max(this.climb(), this.climb(x, y));
  }
  /** Piso bajo un punto, al nivel en que se viene andando. */
  private suelo(x: number, y: number) { return this.world.piso(x, y, this.z); }
  private grade(sign: number) {
    const d = 2.4, h = this.suelo(this.x + Math.sin(this.heading) * d * sign, this.y + Math.cos(this.heading) * d * sign) - this.suelo(this.x, this.y);
    return Math.max(0, 1 - Math.max(0, h / d) / this.climb());
  }
  private steer(dt: number, input: Input) {
    const v = this.vehicle, surface = this.world.at(this.x, this.y), forward = Math.sign(this.speed) || Math.sign(input.throttle) || 1;
    const grip = surface === FIELD ? v.offroad : 1, top = v.top * grip * (0.35 + 0.65 * this.grade(forward));
    const fall = (this.suelo(this.x - Math.sin(this.heading) * 2, this.y - Math.cos(this.heading) * 2) - this.suelo(this.x + Math.sin(this.heading) * 2, this.y + Math.cos(this.heading) * 2)) / 4;
    let push = 0;
    if (input.throttle > 0) push = this.speed < -0.3 ? v.brake : v.power * input.throttle * Math.max(0, 1 - Math.max(0, this.speed) / top);
    else if (input.throttle < 0) push = this.speed > 0.3 ? -v.brake * -input.throttle : this.speed > -v.top * 0.25 ? -v.power * 0.7 : 0;
    // La pendiente empuja de verdad en bici y en moto; en los demás se siente menos.
    push += fall * 9.8 * (v.id === 'bici' ? 0.85 : v.id === 'moto' ? 0.4 : 0.25) * (Math.abs(this.speed) > 0.6 || input.throttle ? 1 : 0);
    const drag = (input.throttle ? 0.05 : 0.32) + (input.handbrake ? 2.6 : 0) + (this.speed > top ? 1.4 : 0);
    this.speed += push * dt; this.speed *= Math.exp(-drag * dt);
    if (this.speed > v.top * 1.5) this.speed = v.top * 1.5;
    if (!input.throttle && Math.abs(this.speed) < 0.12) this.speed = 0;
    const ease = input.steer ? 4.2 : 7; this.steerNow += (input.steer - this.steerNow) * Math.min(1, dt * ease);
    const limit = v.steer / (1 + Math.pow(Math.abs(this.speed) / 11, 1.35) * (input.handbrake ? 0.35 : 1));
    const turn = (this.speed / v.wheelbase) * Math.tan(this.steerNow * limit); this.heading += THREE.MathUtils.clamp(turn, -1.9, 1.9) * dt;
    this.sway += (THREE.MathUtils.clamp(turn * this.speed * (v.wheelbase < 1.5 ? 0.045 : -0.006), -0.6, 0.6) - this.sway) * Math.min(1, dt * 7);
    this.advance(dt);
  }
  /** Cómo es el cuerpo: a pie, un punto; un vehículo lleva círculos de trompa a cola contra los muros y su propia caja contra los demás. */
  private cuerpo(): { en: number[]; radio: number; caja?: [centro: number, largo: number, ancho: number, alto: number] } {
    const v = this.vehicle, m = v.manejo === 'libre' && this.montura ? this.fichas?.(this.montura.modelo) : undefined; if (!m) return { en: [0], radio: v.radius };
    const ejes = m.tramos[0].ruedas.map((r) => r.z), nariz = (Math.min(...ejes) + Math.max(...ejes)) / 2, largo = m.tramos[0].largo, radio = Math.max(0.4, m.ancho / 2), a = nariz - radio, b = nariz - largo + radio, n = Math.max(1, Math.ceil((a - b) / (radio * 1.5)));
    return { en: a <= b ? [(a + b) / 2] : Array.from({ length: n + 1 }, (_, i) => a + ((b - a) * i) / n), radio, caja: [nariz - largo / 2, largo / 2, m.ancho / 2 - 0.04, m.alto] };
  }
  /** Saca el vehículo de lo que toque; un golpe en la trompa o en la cola además lo endereza. */
  private salir(x: number, y: number): { x: number; y: number; hit?: Point } {
    const { en, radio, caja } = this.cuerpo(); let hit: Point | undefined;
    const golpe = (ex: number, ey: number, o: number, tope = 0.05) => { const s = Math.sin(this.heading), c = Math.cos(this.heading); x += ex; y += ey; if (Math.abs(o) > 0.4) this.heading += THREE.MathUtils.clamp(((ex * c - ey * s) / o) * 0.7, -tope, tope); };
    if (caja) for (let vez = 0; vez < 2; vez++) for (const cosas of [this.world.bultos, this.world.cajas]) for (const b of cosas) {
      if (this.z > b.z + b.alto - 0.2 || this.z + caja[3] < b.z) continue; const dx = Math.sin(this.heading), dy = Math.cos(this.heading), yo: Bulto = { x: x + dx * caja[0], y: y + dy * caja[0], dx, dy, largo: caja[1], ancho: caja[2], z: this.z, alto: caja[3] }, e = separar(yo, b); if (!e) continue;
      const l = Math.hypot(...e) || 1; hit = [e[0] / l, e[1] / l]; golpe(e[0], e[1], caja[0] + THREE.MathUtils.clamp((b.x - yo.x) * dx + (b.y - yo.y) * dy, -caja[1], caja[1]), 0.03);
    }
    for (const o of en) { const px = x + Math.sin(this.heading) * o, py = y + Math.cos(this.heading) * o, r = this.world.resolve(px, py, radio, this.suelo(px, py), !caja); if (!r.hit) continue; hit = r.hit; golpe(r.x - px, r.y - py, o); }
    return { x, y, hit };
  }
  private advance(dt: number) {
    const v = this.vehicle, total = this.speed * dt, steps = Math.max(1, Math.ceil(Math.abs(total) / 0.8));
    for (let i = 0; i < steps; i++) {
      let nx = this.x + (Math.sin(this.heading) * total) / steps, ny = this.y + (Math.cos(this.heading) * total) / steps;
      const aqui = this.suelo(this.x, this.y), alza = this.suelo(nx, ny) - aqui, rise = alza / Math.max(0.02, Math.abs(total) / steps);
      if (this.world.at(nx, ny) === WATER || (rise > this.climb() * 1.25 && !this.peldano(alza + this.world.lift(nx, ny, this.z) - this.world.lift(this.x, this.y, this.z), aqui))) {
        // Agua o pendiente imposible: intenta resbalar por el borde antes de frenar.
        const free = [0.7, -0.7, 1.3, -1.3].map((a): Point => [this.x + (Math.sin(this.heading + a) * total * 0.5) / steps, this.y + (Math.cos(this.heading + a) * total * 0.5) / steps]).find((p) => this.world.at(...p) !== WATER && (this.suelo(...p) - this.suelo(this.x, this.y)) / Math.max(0.02, Math.abs(total) / steps) < v.climb);
        if (!free) { this.speed *= 0.2; return; } [nx, ny] = free; this.speed *= 0.96;
      }
      const r = this.salir(nx, ny);
      if (r.hit && v.manejo === 'libre') { const facing = Math.abs(r.hit[0] * Math.sin(this.heading) + r.hit[1] * Math.cos(this.heading)); this.speed *= 1 - facing * 0.5; if (Math.abs(this.speed) > 3) this.speed *= 0.985; }
      this.x = r.x; this.y = r.y;
    }
    const [x0, y0, x1, y1] = this.plan.limits; this.x = THREE.MathUtils.clamp(this.x, x0 + 30, x1 - 30); this.y = THREE.MathUtils.clamp(this.y, y0 + 30, y1 - 30);
  }
  private ride(dt: number, input: Input) {
    const r = this.rail!, v = this.vehicle;
    const goal = input.throttle * v.top; this.speed += THREE.MathUtils.clamp(goal - this.speed, -v.brake * dt, v.power * dt);
    r.at += this.speed * dt; const tail = this.largo(); if (r.at < tail || r.at > r.end) { r.at = THREE.MathUtils.clamp(r.at, tail, r.end); this.speed = 0; }
    const s = r.path.sample(r.at); this.x = s.x; this.y = s.y; this.heading += Math.atan2(Math.sin(Math.atan2(s.dx, s.dy) - this.heading), Math.cos(Math.atan2(s.dx, s.dy) - this.heading)) * Math.min(1, dt * 4);
  }
  private settle(dt = 1) {
    const t = this.plan.terrain, v = this.vehicle, half = Math.max(0.6, v.wheelbase / 2), s = Math.sin(this.heading), c = Math.cos(this.heading);
    const front = this.suelo(this.x + s * half, this.y + c * half), back = this.suelo(this.x - s * half, this.y - c * half), left = this.suelo(this.x - c * v.radius, this.y + s * v.radius), right = this.suelo(this.x + c * v.radius, this.y - s * v.radius);
    const k = Math.min(1, dt * 12); this.pitch += (Math.atan2(front - back, half * 2) - this.pitch) * k; this.roll += (Math.atan2(left - right, v.radius * 2) - this.roll) * k;
    this.step += (this.world.lift(this.x, this.y, this.z) - this.step) * k; const lift = this.rail ? this.rail.lift : this.step;
    if (this.rail && this.vehicle.id === 'cable') { this.z = this.rail.height!(this.rail.at); this.pitch = this.roll = 0; }
    else if (this.rail?.height) { const h = this.rail.height, d = this.rail.at; this.z = h(d) + lift; const e = this.vehicle.id === 'funicular' ? 3.1 : 8; this.pitch = Math.atan2(h(d + e) - h(d - e), 2 * e); this.roll = 0; }
    else this.z = Math.max((front + back) / 2, this.suelo(this.x, this.y)) + lift;
    for (const w of this.wagons) { const r = this.rail!, h = (d: number) => { const p = r.path.sample(Math.max(0, d)); return (r.height ? r.height(d) : t.height(p.x, p.y)) + r.lift; }, d = r.at - w.back, a = r.path.sample(Math.max(0, d + 5)), b = r.path.sample(Math.max(0, d - 5)); w.node.position.set((a.x + b.x) / 2, h(d), -(a.y + b.y) / 2); w.node.rotation.set(Math.atan2(h(d + 5) - h(d - 5), 10), -Math.atan2(a.x - b.x, a.y - b.y), 0, 'YXZ'); }
    this.group.position.set(this.x, this.z, -this.y);
    this.body.rotation.set(v.manejo === 'pie' ? 0 : this.pitch, 0, v.manejo === 'pie' ? 0 : -this.roll * 0.9 - this.sway, 'YXZ'); this.group.rotation.y = -this.heading;
  }
  /** Anota en la flota el vehículo que se maneja, con todos sus cuerpos. */
  dibujar(flota: Flota) {
    const q = this.montura, m = q && flota.modelos.get(q.modelo)?.ficha; if (!q || !m) return;
    const noche = air.uNight.value > 0.2, gesto: Gesto = { freno: this.freno, direccional: Math.abs(this.cruce) > 0.25 ? (Math.sign(this.cruce) as -1 | 1) : 0, luces: noche ? 1 : 0.3, rodado: this.rodado, timon: this.steerNow * this.vehicle.steer * 0.8 }, t = this.plan.terrain;
    const pon = (n: number, k: number, dobla = 0, cabecea = 0) => { flota.tramo(q.modelo, n, q.tramos[k], q.traje, gesto); if (k) flota.fuelle(q.modelo, q.tramos[k], dobla, cabecea, q.traje.suerte); }, matriz = (k: number) => (q.tramos[k] ??= new THREE.Matrix4());
    if (this.rail) {
      const r = this.rail, orden = q.modelo === 'metro' ? [0, 1, 1, 1, 1, 2] : m.tramos.map((_, i) => i), todos = porLaVia(orden.map((i) => m.tramos[i].largo), (atras) => { const d = Math.max(0, r.at + 11 - atras), s = r.path.sample(d); return { x: s.x, y: s.y, z: (r.height ? r.height(d) : t.height(s.x, s.y)) + r.lift }; });
      todos.forEach((p, k) => { postura(matriz(k), p.x, p.y, p.z, p.rumbo, p.cabeceo); pon(orden[k], k, k ? vuelta(p.rumbo - todos[k - 1].rumbo) : 0, k ? todos[k - 1].cabeceo - p.cabeceo : 0); }); return;
    }
    // El punto que se maneja queda en la mitad de los ejes del primer cuerpo.
    const ejes = m.tramos[0].ruedas.map((r) => r.z), cabeceo = this.pitch + (this.vehicle.wheelbase > 1.5 ? this.peso : 0); q.nariz = (Math.min(...ejes) + Math.max(...ejes)) / 2;
    postura(matriz(0), this.x, this.y, this.z, this.heading, cabeceo, -this.roll * 0.9 - this.sway).multiply(CORRE.makeTranslation(0, 0, -q.nariz)); pon(0, 0);
    let rumbo = this.heading, alza = cabeceo; const P = new THREE.Vector3(0, 0, m.tramos[0].largo).applyMatrix4(q.tramos[0]);
    for (let k = 1; k < m.tramos.length; k++) {
      const f = m.tramos[k], e = Math.max(...f.ruedas.map((r) => r.z)), x = P.x, y = -P.z, eje = (this.cola[k - 1] ??= { x: x - Math.sin(rumbo) * e, y: y - Math.cos(rumbo) * e });
      const dobla = THREE.MathUtils.clamp(vuelta(Math.atan2(x - eje.x, y - eje.y) - rumbo), -0.85, 0.85), mio = rumbo + dobla; eje.x = x - Math.sin(mio) * e; eje.y = y - Math.cos(mio) * e;
      const sube = Math.atan2(P.y - this.suelo(eje.x, eje.y) - this.step, e); postura(matriz(k), x, y, P.y, mio, sube); pon(k, k, dobla, alza - sube); q.dobla = dobla; rumbo = mio; alza = sube; P.set(0, 0, f.largo).applyMatrix4(q.tramos[k]);
    }
  }
  aim(camera: THREE.PerspectiveCamera, dt: number) {
    const v = this.vehicle, t = this.plan.terrain, [far, high] = v.camera, a = this.heading + this.orbit;
    const target = new THREE.Vector3(this.x, this.z + (v.id === 'cable' ? -2 : Math.min(3.2, high * 0.56)), -this.y);
    let reach = far * (1 + Math.min(0.22, Math.abs(this.speed) / 120));
    const raso = v.manejo === 'pie' ? this.world.raso(this.x, this.y, this.z) : undefined; if (raso !== undefined) reach = Math.min(reach, 3.1);
    const up = Math.min(high + this.lift * far, raso === undefined ? Infinity : raso - this.z - 0.5);
    // Acorta la cámara si un edificio se mete entre ella y el vehículo.
    if (v.id !== 'cable') for (let d = 0.9; d <= reach; d += 0.3) { const px = this.x - Math.sin(a) * d, py = this.y - Math.cos(a) * d; if (this.world.roof(px, py, this.z) > this.z + up * (d / reach) + 0.3) { reach = Math.max(raso === undefined ? 1.6 : 0.9, d - Math.max(raso === undefined ? 0.8 : 0.35, far * 0.08 * (raso === undefined ? 1 : 0))); break; } }
    const want = new THREE.Vector3(this.x - Math.sin(a) * reach, 0, -(this.y - Math.cos(a) * reach));
    want.y = Math.max(this.z + up * (0.5 + 0.5 * (reach / far)), this.suelo(want.x, -want.z) + 0.9); if (raso !== undefined) want.y = Math.min(want.y, raso - 0.3);
    // Bajo un puente la cámara se agacha para no meterse en la losa.
    let vientre = Infinity; for (const k of [-0.4, 0, 0.35, 0.7, 1]) vientre = Math.min(vientre, this.world.techo(this.x - Math.sin(a) * reach * k, this.y - Math.cos(a) * reach * k, this.z)); if (vientre < Infinity) { want.y = Math.min(want.y, vientre - 0.55); target.y = Math.min(target.y, vientre - 0.9); }
    // Pasa por encima de los vehículos en vez de meterse en ellos.
    for (const b of this.world.bultos) if (b.z < want.y && lejania(b, want.x, -want.z) < 0.7) want.y = Math.max(want.y, b.z + b.alto + 0.35);
    // Bajo el techo de una estación el metro se maneja desde la cabina.
    if (this.rail && this.halls.some((d) => Math.abs(d - this.rail!.at) < 74)) { const nose = this.rail.path.sample(this.rail.at + 14), ahead = this.rail.path.sample(this.rail.at + 60); want.set(nose.x, this.z + 3, -nose.y); target.set(ahead.x, this.z + 1.6, -ahead.y); }
    if (this.fresh) { this.eye.copy(want); this.fresh = false; } else { const k = 1 - Math.exp(-dt * 9); this.eye.lerp(want, k); }
    camera.position.copy(this.eye); camera.lookAt(target);
    const fov = 60 + Math.min(16, Math.abs(this.speed) * 0.55); if (Math.abs(camera.fov - fov) > 0.05) { camera.fov += (fov - camera.fov) * Math.min(1, dt * 4); camera.updateProjectionMatrix(); }
  }
  status(): Status {
    let avenue = '', best = Infinity;
    for (const { path, reach, nombre } of this.paths) { const n = path.nearest(this.x, this.y); if (n.distance < reach && n.distance / reach < best) { best = n.distance / reach; avenue = nombre; } }
    return { speed: Math.abs(this.speed) * 3.6, travelled: this.travelled, seconds: this.seconds, district: this.districtAt(this.x, this.y), avenue, surface: this.world.at(this.x, this.y) };
  }
}

export const within = (p: Place, x: number, y: number) => Math.hypot(p.pos[0] - x, p.pos[1] - y) < Math.max(26, p.planta ? Math.hypot(...p.planta) / 2 + 16 : 30);
