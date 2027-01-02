// Lo que se mueve en el parque de diversiones, minuto a minuto: la rueda, la montaña rusa, las sillas, el carrusel, el galeón, los carros chocones y el trencito. Solo cuentas: no dibuja nada.
import { BARCO, CARROS, CHOCONES, MONTANA, PARADA, RUEDA, TREN, VOLADORAS } from '../mundo/salitre.ts';
import { cruz, type P3 } from '../mundo/montana.ts';

/** Algo puesto en el parque: dónde, hacia dónde mira y dónde le queda arriba. */
export type Pose = { p: P3; t: P3; n: P3 };
export type Chocon = { x: number; f: number; rumbo: number; vx: number; vf: number; gira: number; golpe: number; quiere: number };
const TAU = Math.PI * 2, G = 9.8, acerca = (a: number, b: number, k: number) => a + Math.max(-k, Math.min(k, b - a)), vuelta = (a: number) => Math.atan2(Math.sin(a), Math.cos(a)), ARRIBA: P3 = [0, 0, 1];
/** Un turno de atracción: se para a cargar, arranca, anda y frena. `k` va de 0 (quieta) a 1 (a todo). */
class Turno { readonly carga: number; readonly sube: number; readonly anda: number; readonly baja: number; private t: number; k = 0; constructor(carga: number, sube: number, anda: number, baja: number, desde = 0) { this.carga = carga; this.sube = sube; this.anda = anda; this.baja = baja; this.t = desde; } get parada() { return this.t < this.carga; } avanzar(dt: number) { this.t = (this.t + dt) % (this.carga + this.sube + this.anda + this.baja); const u = this.t - this.carga, s = (v: number) => v * v * (3 - 2 * v); this.k = u < 0 ? 0 : u < this.sube ? s(u / this.sube) : u < this.sube + this.anda ? 1 : s(1 - (u - this.sube - this.anda) / this.baja); } }
/** Dónde para la montaña rusa y dónde el trencito, en metros de su riel. */
export const ANDEN_MONTANA = 16, PARA_TREN = (() => { let mejor = 0, d = 1e9; TREN.puntos.forEach((q, i) => { const e = Math.hypot(q.p[0] - (PARADA.x1 - 1.5), q.p[1] - 50.6); if (e < d) { d = e; mejor = i * TREN.paso; } }); return mejor; })(), VAGONES = 5;

export class Parque {
  rueda = 0; carrusel = 0; sillas = 0; galeon = 0; /** Centro del tren de la montaña y su velocidad. */ s = ANDEN_MONTANA; v = 0; espera = 6; tren = PARA_TREN; vTren = 0; private para = 10; /** Alguien en la plataforma: el tren lo espera un poco más. */ aguarda = false;
  readonly vuelo = new Turno(13, 9, 30, 9, 15); readonly bailan = new Turno(9, 6, 48, 6, 20); readonly mece = new Turno(11, 14, 22, 15, 20); private reloj = 0; readonly carros: Chocon[] = []; /** El carro que maneja quien juega. */ mando?: { acelera: number; gira: number }; choques = 0;
  private azar: () => number;
  constructor(azar: () => number) { this.azar = azar; const C = CHOCONES; for (let i = 0; i < C.n; i++) this.carros.push({ x: (C.x0 + C.x1) / 2 - 8 + (i % 4) * 5.2, f: (C.f0 + C.f1) / 2 - 3.4 + Math.floor(i / 4) * 3.4, rumbo: azar() * TAU, vx: 0, vf: 0, gira: 0, golpe: 0, quiere: azar() * TAU }); }
  get cargando() { return this.v === 0 && this.espera > 0; }
  /** A qué velocidad debe ir el tren en este punto del riel. */
  private marcha(s: number) { const L = MONTANA.largo, [a, b] = MONTANA.sube, u = ((s % L) + L) % L, sale = u - ANDEN_MONTANA; if (sale >= 0 && u < a) return Math.min(4.2, Math.sqrt(0.2 + 2.2 * sale)); if (u >= a && u <= b) return 3.2; const falta = (u < ANDEN_MONTANA ? ANDEN_MONTANA : ANDEN_MONTANA + L) - u; return Math.min(MONTANA.en(u).v, Math.sqrt(Math.max(0.02, 2 * 3.4 * falta))); }
  avanzar(dt: number, trenLibre = true) {
    this.reloj += dt; this.rueda = (this.rueda + dt * 0.058) % TAU; this.vuelo.avanzar(dt); this.bailan.avanzar(dt); this.mece.avanzar(dt); this.sillas = (this.sillas + dt * 1.02 * this.vuelo.k) % TAU; this.carrusel = (this.carrusel + dt * 0.42 * this.bailan.k) % TAU; this.galeon = Math.sin(this.reloj * 1.06) * 1.12 * this.mece.k;
    if (this.espera > 0) { this.espera -= dt * (this.aguarda ? 0.45 : 1); this.v = 0; if (this.espera <= 0) this.v = 0.3; }
    else { const L = MONTANA.largo, antes = this.s; this.v = acerca(this.v, this.marcha(this.s), dt * 13); let s = this.s + Math.max(0.12, this.v) * dt; if (antes < ANDEN_MONTANA && s >= ANDEN_MONTANA) { s = ANDEN_MONTANA; this.v = 0; this.espera = 11; } else if (s >= L) s -= L; this.s = s; }
    if (this.para > 0) { this.para -= dt; this.vTren = 0; } else { const L = TREN.largo, antes = this.tren, falta = (((PARA_TREN - this.tren) % L) + L) % L; this.vTren = acerca(this.vTren, trenLibre ? Math.min(2.6, Math.sqrt(0.06 + 1.1 * (falta < 0.02 ? L : falta))) : 0, dt * (trenLibre ? 0.9 : 5)); const s = antes + this.vTren * dt; if (antes < PARA_TREN && s >= PARA_TREN) { this.tren = PARA_TREN; this.para = 14; } else this.tren = s % L; if (this.para <= 0 && antes === PARA_TREN) this.tren = Math.max(this.tren, PARA_TREN + 0.001); }
    this.rodar(dt);
  }
  private rodar(dt: number) {
    const C = CHOCONES, r = 0.96, x0 = C.x0 + C.borde + r, x1 = C.x1 - C.borde - r, f0 = C.f0 + C.borde + r, f1 = C.f1 - C.borde - r, l = this.carros;
    l.forEach((c, i) => {
      const yo = this.mando && i === 0; let empuja = 2.6; if (!i && !yo) { empuja = 0; c.gira = 0; }
      if (yo) { c.gira = acerca(c.gira, this.mando!.gira * 2.3, dt * 9); empuja = this.mando!.acelera * 3.6; }
      else if (i) { if (this.azar() < dt * 0.5) { const o = l[Math.floor(this.azar() * l.length)]; c.quiere = o !== c && this.azar() < 0.75 ? Math.atan2(o.x - c.x, o.f - c.f) : this.azar() * TAU; } const borde = c.x < x0 + 1.4 || c.x > x1 - 1.4 || c.f < f0 + 1.2 || c.f > f1 - 1.2; if (borde && this.azar() < dt * 3) c.quiere = Math.atan2((x0 + x1) / 2 - c.x + (this.azar() - 0.5) * 6, (f0 + f1) / 2 - c.f + (this.azar() - 0.5) * 3); c.gira = acerca(c.gira, Math.max(-1.7, Math.min(1.7, vuelta(c.quiere - c.rumbo) * 1.9)), dt * 6); }
      c.rumbo += c.gira * dt; const h = [Math.sin(c.rumbo), Math.cos(c.rumbo)], va = c.vx * h[0] + c.vf * h[1], de = c.vx * h[1] - c.vf * h[0], a = va + (empuja * (yo ? 1 : 0.62) - va * 1.15) * dt, d = de * Math.exp(-dt * 3.4); c.vx = h[0] * a + h[1] * d; c.vf = h[1] * a - h[0] * d; c.x += c.vx * dt; c.f += c.vf * dt; c.golpe = Math.max(0, c.golpe - dt * 2.4);
      for (const [k, v, lo, hi] of [['x', 'vx', x0, x1], ['f', 'vf', f0, f1]] as const) { if (c[k] < lo || c[k] > hi) { c[k] = Math.max(lo, Math.min(hi, c[k])); if (Math.abs(c[v]) > 0.5) this.pega(c, yo); c[v] *= -0.45; } }
    });
    for (let i = 0; i < l.length; i++) for (let j = i + 1; j < l.length; j++) { const a = l[i], b = l[j], dx = b.x - a.x, df = b.f - a.f, d = Math.hypot(dx, df) || 0.01; if (d >= 2 * r) continue; const nx = dx / d, nf = df / d, m = (2 * r - d) / 2; a.x -= nx * m; a.f -= nf * m; b.x += nx * m; b.f += nf * m; const v = (a.vx - b.vx) * nx + (a.vf - b.vf) * nf; if (v <= 0) continue; const e = v * 0.88; a.vx -= nx * e; a.vf -= nf * e; b.vx += nx * e; b.vf += nf * e; if (v > 0.6) { this.pega(a, i === 0 && !!this.mando); this.pega(b); } }
    for (const c of l) { c.x = Math.max(x0, Math.min(x1, c.x)); c.f = Math.max(f0, Math.min(f1, c.f)); }
  }
  private pega(c: Chocon, mio = false) { if (c.golpe < 0.3 && mio) this.choques++; c.golpe = 1; }

  /** Cabina `i` de la rueda, colgada de su eje. */
  cabina(i: number): Pose { const g = this.rueda + (i * TAU) / RUEDA.n; return { p: [RUEDA.x + RUEDA.r * Math.sin(g), RUEDA.f, RUEDA.z + RUEDA.r * Math.cos(g)], t: [0, 1, 0], n: ARRIBA }; }
  /** La cabina que va más abajo. */
  get abajo() { let k = 0, z = 1e9; for (let i = 0; i < RUEDA.n; i++) { const c = this.cabina(i).p[2]; if (c < z) { z = c; k = i; } } return k; }
  carro(i: number): Pose { const q = MONTANA.en(this.s + ((CARROS.n - 1) / 2 - i) * CARROS.paso), a = CARROS.sobre; return { p: [q.p[0] + q.n[0] * a, q.p[1] + q.n[1] * a, q.p[2] + q.n[2] * a], t: q.t, n: q.n }; }
  /** Cuánto baja la corona de las sillas mientras la gente se sube. */
  get corona() { return VOLADORAS.z - 2.55 * (1 - Math.min(1, this.vuelo.k * 3)); }
  silla(i: number): Pose { const g = this.sillas + (i * TAU) / VOLADORAS.n, w = 1.02 * this.vuelo.k; let a = 0; for (let k = 0; k < 6; k++) a = Math.atan((w * w * (VOLADORAS.r + (VOLADORAS.cuelga + 0.3) * Math.sin(a))) / G); const s = Math.sin(g), c = Math.cos(g), t: P3 = [c, -s, 0], n: P3 = [-s * Math.sin(a), -c * Math.sin(a), Math.cos(a)]; return { p: [VOLADORAS.x + VOLADORAS.r * s, VOLADORAS.f + VOLADORAS.r * c, this.corona], t, n }; }
  galeonEn(): Pose { const a = this.galeon; return { p: [BARCO.x, BARCO.f, BARCO.z], t: [0, 1, 0], n: [Math.sin(a), 0, Math.cos(a)] }; }
  /** La locomotora es el 0; `altura` es el piso bajo un punto. */
  vagon(i: number, altura: (x: number, f: number) => number): Pose { const q = TREN.en(this.tren - (i ? 2.75 + (i - 1) * 2.42 : 0)), e = 0.9, z = (k: number) => altura(q.p[0] + q.t[0] * k, q.p[1] + q.t[1] * k), a = z(e), b = z(-e), l = Math.hypot(2 * e, a - b), t: P3 = [(q.t[0] * 2 * e) / l, (q.t[1] * 2 * e) / l, (a - b) / l], lado: P3 = [q.t[1], -q.t[0], 0]; return { p: [q.p[0], q.p[1], (a + b) / 2], t, n: cruz(lado, t) }; }
}
