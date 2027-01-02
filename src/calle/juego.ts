// Las cuentas de un partido que se juega de verdad: veintidós que corren, pasan, quitan y rematan. No sigue un libreto; el marcador es el que salga. No dibuja nada.
import { CANCHA } from '../mundo/campin.ts';

export type Jugador = { eq: 0 | 1; arquero: boolean; x: number; f: number; vx: number; vf: number; hx: number; hf: number; fase: number; brio: number; rumbo: number; suerte: number };
/** Puestos del equipo que ataca hacia +x. */
const PUESTOS: [number, number][] = [[-43.5, 0], [-27, -7], [-27, 7], [-24, -19], [-24, 19], [-13, 0], [-8, -12], [-8, 12], [7, -17], [7, 17], [11, 0]];
const PALO = 3.66, TRAVE = 2.44;
export class Juego {
  readonly quienes: Jugador[] = []; readonly bola = { x: 0, f: 0, z: 0.11, vx: 0, vf: 0, vz: 0 }; readonly goles: [number, number] = [0, 0]; reloj = 0; /** Cuánto falta para reanudar. */ pausa = 1.2; /** Cuánto queda de celebración. */ festejo = 0; private dueno = -1; private ultimo = -1; private suelta = 0; private piensa = 0; private saca: 0 | 1 = 0; private autor = -1;
  private azar: () => number;
  constructor(azar: () => number) { this.azar = azar; for (const eq of [0, 1] as const) PUESTOS.forEach(([x, f], i) => { const s = eq ? -1 : 1; this.quienes.push({ eq, arquero: i === 0, x: Math.min(s * x, eq ? 99 : -1) * 1, f: f * s, vx: 0, vf: 0, hx: x * s, hf: f * s, fase: azar() * 6, brio: 0, rumbo: 0, suerte: azar() }); }); this.centro(0); }
  get tiene() { return this.dueno; }
  /** Todos a su campo y el balón al centro. */
  private centro(saca: 0 | 1) { Object.assign(this.bola, { x: 0, f: 0, z: 0.11, vx: 0, vf: 0, vz: 0 }); this.dueno = -1; this.saca = saca; this.pausa = 4; }
  private cerca(x: number, f: number, eq?: 0 | 1, sin = -1) { let b = -1, d = 1e9; this.quienes.forEach((q, i) => { if ((eq !== undefined && q.eq !== eq) || i === sin) return; const e = Math.hypot(q.x - x, q.f - f); if (e < d) { d = e; b = i; } }); return { i: b, d }; }
  private patear(x: number, f: number, rapidez: number, alza: number) { const b = this.bola, d = Math.hypot(x - b.x, f - b.f) || 1; b.vx = ((x - b.x) / d) * rapidez; b.vf = ((f - b.f) / d) * rapidez; b.vz = alza; this.ultimo = this.dueno; this.dueno = -1; this.suelta = 0.35; }
  /** Alguien que no juega le pega al balón. */
  entrometido(x: number, f: number, vx: number, vf: number) { const b = this.bola, d = Math.hypot(b.x - x, b.f - f), v = Math.hypot(vx, vf); if (d > 0.62 || v < 0.4 || b.z > 1.2 || this.festejo > 0) return; this.dueno = -1; this.ultimo = -1; this.suelta = 0.6; const k = (5 + v * 2.2) / (d || 1); b.vx = (b.x - x) * k * 0.6 + vx * 1.2; b.vf = (b.f - f) * k * 0.6 + vf * 1.2; b.vz = 1 + v * 0.45; }
  private entregar(i: number) { this.dueno = i; this.piensa = 0.5 + this.azar() * 1.5; this.ultimo = -1; }
  private reanudar(eq: 0 | 1, x: number, f: number) { Object.assign(this.bola, { x, f, z: 0.11, vx: 0, vf: 0, vz: 0 }); const { i } = this.cerca(x, f, eq); this.dueno = -1; this.saca = eq; this.autor = i; this.pausa = 1.5; }
  avanzar(dt: number) {
    const b = this.bola, Q = this.quienes; this.reloj += dt;
    if (this.festejo > 0) { this.festejo -= dt; if (this.festejo <= 0) this.centro(this.saca); }
    else if (this.pausa > 0) { this.pausa -= dt; if (this.pausa <= 0) { const { i, d } = this.cerca(b.x, b.f, this.saca); if (d > 1.1) this.pausa = 0.15; else { this.autor = -1; this.entregar(i); } } }
    else if (this.dueno >= 0) {
      const q = Q[this.dueno], s = q.eq ? -1 : 1, gol = s * CANCHA.x, lejos = Math.hypot(gol - q.x, q.f); this.piensa -= dt; const rival = this.cerca(q.x, q.f, q.eq ? 0 : 1);
      b.x = q.x + Math.sin(q.rumbo) * 0.55; b.f = q.f + Math.cos(q.rumbo) * 0.55; b.z = 0.11 + Math.abs(Math.sin(q.fase * 0.5)) * 0.04; b.vx = q.vx; b.vf = q.vf;
      if (rival.d < 1.05 && !q.arquero && this.azar() < dt * 1.5) { this.entregar(rival.i); }
      else if (this.piensa <= 0) {
        if (lejos < 21 && !q.arquero && this.azar() < 0.72) { const alza = 1.5 + this.azar() * 4.2; this.patear(gol, (this.azar() - 0.5) * 9.6, 17 + this.azar() * 7, alza); }
        else { // El pase va a quien esté más adelantado y más solo.
          let m = -1, mejor = -1e9; Q.forEach((o, i) => { if (o.eq !== q.eq || i === this.dueno || o.arquero) return; const d = Math.hypot(o.x - q.x, o.f - q.f); if (d < 5 || d > 42) return; const v = (o.x - q.x) * s * 0.55 + Math.min(7, this.cerca(o.x, o.f, q.eq ? 0 : 1).d) * 2.1 - Math.abs(d - 16) * 0.35 + this.azar() * 9; if (v > mejor) { mejor = v; m = i; } });
          if (m < 0) this.piensa = 0.6; else { const o = Q[m], d = Math.hypot(o.x - q.x, o.f - q.f), t = d / 14; this.patear(o.x + o.vx * t * 0.8 + s * 1.2, o.f + o.vf * t * 0.8, d > 24 ? 14 + d * 0.22 : 8.5 + d * 0.42, d > 24 ? 4.6 + d * 0.05 : 0.4); } }
      }
    } else {
      this.suelta -= dt; b.x += b.vx * dt; b.f += b.vf * dt; b.z += b.vz * dt; b.vz -= 9.8 * dt; if (b.z < 0.11) { b.z = 0.11; b.vz = b.vz < -1.2 ? -b.vz * 0.52 : 0; } const v = Math.hypot(b.vx, b.vf), freno = Math.max(0, 1 - ((b.z < 0.15 ? 2.6 : 0.35) * dt) / Math.max(v, 0.01)); b.vx *= freno; b.vf *= freno;
      if (Math.abs(b.x) > CANCHA.x + 0.11) {
        const ataca = b.x > 0 ? 0 : 1, fondo = Math.sign(b.x); if (Math.abs(b.f) < PALO && b.z < TRAVE) { this.goles[ataca]++; this.festejo = 7; this.saca = ataca ? 0 : 1; this.autor = this.ultimo; b.vx *= 0.12; b.vf *= 0.3; b.vz = Math.min(b.vz, 0); }
        else { const toco = this.ultimo < 0 ? ataca : Q[this.ultimo].eq; if (toco === ataca) this.reanudar(ataca ? 0 : 1, fondo * (CANCHA.x - 5.5), Math.sign(b.f || 1) * 5); else this.reanudar(ataca, fondo * (CANCHA.x - 0.3), Math.sign(b.f || 1) * (CANCHA.f - 0.3)); }
      } else if (Math.abs(b.f) > CANCHA.f + 0.11) this.reanudar(this.ultimo >= 0 && Q[this.ultimo].eq === 0 ? 1 : 0, Math.max(-44, Math.min(44, b.x)), Math.sign(b.f) * (CANCHA.f - 0.1));
      else if (b.z < 1.9) { const { i, d } = this.cerca(b.x, b.f, undefined, this.suelta > 0 ? this.ultimo : -1), q = Q[i], alcanza = q.arquero ? 1.2 : 0.75; if (d < alcanza && (q.arquero ? this.azar() < 1 - Math.pow(0.02, dt * 2) : b.z < 1.3 && (v < 17 || this.azar() < dt * 5))) this.entregar(i); }
    }
    if (this.festejo > 0) { b.x += b.vx * dt; b.f += b.vf * dt; b.z = Math.max(0.11, b.z + b.vz * dt); b.vz -= 9.8 * dt; b.vx *= 1 - dt * 2; b.vf *= 1 - dt * 2; b.x = Math.sign(b.x) * Math.min(CANCHA.x + 1.7, Math.abs(b.x)); }
    this.correr(dt);
  }
  private correr(dt: number) {
    const b = this.bola, Q = this.quienes, libre = this.dueno < 0 && this.pausa <= 0 && this.festejo <= 0, sera: [number, number] = libre ? [b.x + b.vx * 0.45, b.f + b.vf * 0.45] : [b.x, b.f], van = [0, 1].map((e) => { let m = -1, d = 1e9; Q.forEach((q, i) => { if (q.eq !== e || (q.arquero && Math.abs(b.x - q.hx) > 15)) return; const k = Math.hypot(q.x - sera[0], q.f - sera[1]); if (k < d) { d = k; m = i; } }); return m; }), manda = this.dueno >= 0 ? Q[this.dueno].eq : -1;
    Q.forEach((q, i) => {
      const s = q.eq ? -1 : 1, sube = manda < 0 ? 0 : manda === q.eq ? 8 : -3; let tx = q.hx + b.x * 0.56 + s * sube + Math.sin(this.reloj * 0.23 + i * 2.1) * 2.6, tf = q.hf * (manda === q.eq ? 1 : 0.82) + b.f * 0.34 + Math.cos(this.reloj * 0.19 + i * 1.3) * 2.4, tope = 3.6;
      if (q.arquero) { tx = q.hx + Math.max(-3, Math.min(6, (b.x - q.hx) * 0.1)) ; tf = Math.max(-3.2, Math.min(3.2, b.f * 0.16 + (libre && Math.abs(b.vx) > 12 && Math.sign(b.vx) === -s ? (b.f + (b.vf * (q.x - b.x)) / (b.vx || 1) - b.f * 0.16) * 0.8 : 0))); tope = 4.6; if (i === van[q.eq] && libre && Math.hypot(b.vx, b.vf) < 9) { tx = sera[0]; tf = sera[1]; } }
      if (this.festejo > 0) { const [ax, af] = this.autor >= 0 ? [Math.sign(b.x) * 40, Math.sign(Q[this.autor].f || 1) * 25] : [0, 0]; if (q.eq !== this.saca) { tx = ax - s * (i % 4) * 1.1; tf = af - Math.sign(af || 1) * (i % 3) * 1.2; tope = i === this.autor ? 6.2 : 5; } else { tx = q.hx; tf = q.hf; tope = 1.5; } }
      else if (this.pausa > 0) { const centro = Math.abs(b.x) < 0.01 && Math.abs(b.f) < 0.01; if (centro) { tx = q.hx * (s * q.hx > -2 ? -0.35 : 1); tf = q.hf; if (s * tx > -1) tx = -s * 1.5; } const { i: cual } = this.autor >= 0 ? { i: this.autor } : this.cerca(b.x, b.f, this.saca); if (i === cual) { tx = b.x - s * 0.3; tf = b.f; tope = 5; } }
      else if (i === this.dueno) { const gol = s * CANCHA.x, r = this.cerca(q.x, q.f, q.eq ? 0 : 1), o = Q[r.i], huye = r.d < 5 ? Math.sign(q.f - o.f || 1) * (5 - r.d) * 1.5 : 0; tx = q.arquero ? q.x : gol; tf = q.arquero ? q.f : q.f * 0.92 + huye - Math.sign(q.f) * Math.max(0, Math.abs(q.f) - 24) * 2; if (!q.arquero) { const d = Math.hypot(tx - q.x, tf - q.f); tx = q.x + ((tx - q.x) / d) * 6; tf = q.f + (tf - q.f); } tope = 4.9; }
      else if (i === van[q.eq] && (libre || manda !== q.eq)) { tx = sera[0]; tf = sera[1]; tope = 5.5; }
      // Cada quien cuida su espacio.
      for (const o of Q) if (o !== q && o.eq === q.eq) { const dx = q.x - o.x, df = q.f - o.f, d = Math.hypot(dx, df); if (d < 3.4 && d > 0.01 && this.festejo <= 0) { tx += (dx / d) * (3.4 - d) * 1.4; tf += (df / d) * (3.4 - d) * 1.4; } }
      if (this.festejo <= 0) { tx = Math.max(-CANCHA.x - 0.6, Math.min(CANCHA.x + 0.6, tx)); tf = Math.max(-CANCHA.f - 0.6, Math.min(CANCHA.f + 0.6, tf)); }
      const dx = tx - q.x, df = tf - q.f, d = Math.hypot(dx, df), quiere = Math.min(tope, d < 0.35 ? 0 : d * 1.5), k = Math.min(1, dt * 3.2); q.vx += ((d ? (dx / d) * quiere : 0) - q.vx) * k; q.vf += ((d ? (df / d) * quiere : 0) - q.vf) * k; q.x += q.vx * dt; q.f += q.vf * dt;
      const v = Math.hypot(q.vx, q.vf), mira = v > 0.7 ? Math.atan2(q.vx, q.vf) : Math.atan2(b.x - q.x, b.f - q.f), gira = Math.atan2(Math.sin(mira - q.rumbo), Math.cos(mira - q.rumbo)); q.rumbo += gira * Math.min(1, dt * (v > 0.7 ? 8 : 4)); q.fase += v * dt * (v > 3.4 ? 2.15 : 2.9); q.brio += (Math.min(1.5, v * 0.46) - q.brio) * Math.min(1, dt * 7);
    });
  }
}
