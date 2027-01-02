// Carrileras de parque de diversiones: una curva cerrada en el espacio, con el peralte que pide la velocidad. Solo cuentas.
export type P3 = [x: number, f: number, z: number];
/** Un punto del riel: dónde va, hacia dónde corre, dónde es arriba para quien va montado y a qué velocidad pasa. */
export type Punto = { p: P3; t: P3; n: P3; v: number };
const suma = (a: P3, b: P3, k = 1): P3 => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], largo = (a: P3) => Math.hypot(...a), uno = (a: P3): P3 => { const l = largo(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, punto = (a: P3, b: P3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cruz = (a: P3, b: P3): P3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

/** Rizo en gota: ancho abajo y cerrado arriba, para que nadie se caiga ni se aplaste. Arranca en `a` corriendo hacia `dir` y se corre `lado` metros a la izquierda. */
export function rizo(a: P3, dir: 1 | -1, abajo: number, arriba: number, lado: number, n = 26): P3[] { const out: P3[] = []; let x = 0, z = 0; const d = (2 * Math.PI) / (n * 8); for (let i = 0; i <= n * 8; i++) { if (i % 8 === 0) out.push([a[0] + dir * x, a[1] - lado * (i / (n * 8)), a[2] + z]); const g = d * (i + 0.5), r = abajo + ((arriba - abajo) * (1 - Math.cos(g))) / 2; x += Math.cos(g) * r * d; z += Math.sin(g) * r * d; } return out; }

export class Carrilera {
  readonly puntos: Punto[] = []; readonly largo: number; readonly paso: number;
  /** `guia`: por dónde pasa, en orden y cerrada. `sube`: entre qué puntos de la guía la arrastra la cadena. `calma`: siempre a la misma velocidad. */
  constructor(guia: P3[], op: { sube?: [number, number]; cadena?: number; roce?: number; calma?: number; suaviza?: number; /** Entre qué puntos de la guía va cada rizo. */ rizos?: [number, number][]; /** Qué parte de la velocidad de verdad se usa: un parque chico corre menos. */ brio?: number } = {}) {
    const n = guia.length, d = (a: P3, b: P3) => Math.max(1e-4, Math.sqrt(largo(suma(b, a, -1)))), fino: P3[] = [], marca: number[] = []; // Catmull-Rom centrípeta.
    for (let i = 0; i < n; i++) { const [a, b, c, e] = [-1, 0, 1, 2].map((k) => guia[(i + k + n) % n]), t1 = d(a, b), t2 = t1 + d(b, c), t3 = t2 + d(c, e), m = Math.max(4, Math.ceil(largo(suma(c, b, -1)) / 0.12)), l = (p: P3, q: P3, u: number, v: number, t: number): P3 => { const k = (t - u) / (v - u); return [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k, p[2] + (q[2] - p[2]) * k]; }; marca.push(fino.length); for (let j = 0; j < m; j++) { const t = t1 + ((t2 - t1) * j) / m, A = l(a, b, 0, t1, t), B = l(b, c, t1, t2, t), C = l(c, e, t2, t3, t); fino.push(l(l(A, B, 0, t2, t), l(B, C, t1, t3, t), t1, t2, t)); } }
    const ac = [0]; for (let i = 1; i <= fino.length; i++) ac.push(ac[i - 1] + largo(suma(fino[i % fino.length], fino[i - 1], -1))); this.largo = ac[fino.length]; const N = Math.round(this.largo / 0.5); this.paso = this.largo / N; let P: P3[] = [], j = 0; for (let i = 0; i < N; i++) { const s = i * this.paso; while (ac[j + 1] < s) j++; const k = (s - ac[j]) / (ac[j + 1] - ac[j] || 1); P.push(suma(fino[j], suma(fino[(j + 1) % fino.length], fino[j], -1), k)); }
    for (let k = 0; k < (op.suaviza ?? 6); k++) P = P.map((p, i) => { const a = P[(i + N - 1) % N], b = P[(i + 1) % N]; return [p[0] * 0.5 + (a[0] + b[0]) * 0.25, p[1] * 0.5 + (a[1] + b[1]) * 0.25, p[2] * 0.5 + (a[2] + b[2]) * 0.25]; });
    const T = P.map((_, i) => uno(suma(P[(i + 1) % N], P[(i + N - 1) % N], -1))), K = T.map((_, i) => { const v = suma(T[(i + 1) % N], T[(i + N - 1) % N], -1); return [v[0], v[1], v[2]].map((c) => c / (2 * this.paso)) as P3; });
    const [s0, s1] = (op.sube ?? [0, 0]).map((i) => ac[marca[i]]); this.sube = [s0, s1]; const V = new Array<number>(N).fill(op.calma ?? 2.5); if (op.calma === undefined) { const i1 = Math.round(s1 / this.paso); let e = (op.cadena ?? 3.2) ** 2; for (let k = 0; k < N; k++) { const i = (i1 + k) % N, a = P[(i + N - 1) % N], s = i * this.paso; if (s >= s0 && s <= s1) { V[i] = op.cadena ?? 3.2; continue; } e -= 19.6 * (P[i][2] - a[2]) + this.paso * 2 * ((op.roce ?? 0.012) * 9.8 + e * 0.00045); V[i] = Math.sqrt(Math.max(4, e)); } }
    // Arriba es hacia donde empuja el asiento: el peso al revés más lo que pide la curva.
    const zonas = (op.rizos ?? []).map((z) => z.map((i) => ac[marca[i]])), brio = op.brio ?? 1; if (op.calma === undefined) V.forEach((v, i) => { const s = i * this.paso; if (s < s0 || s > s1) V[i] = Math.max(2.4, v * brio); });
    let U: P3[] = P.map((_, i) => { const s = i * this.paso, k = K[i], v2 = V[i] ** 2, r = zonas.some(([a, b]) => s >= a && s <= b), l = Math.hypot(k[0], k[1]) * v2, m = l > 15 ? 15 / l : 1, a: P3 = r ? [k[0] * v2 * 4, k[1] * v2 * 4, k[2] * v2 * 4 + 9.8] : [k[0] * v2 * m, k[1] * v2 * m, 9.8 + Math.max(0, k[2] * v2) * 0.3], u = suma(a, T[i], -punto(a, T[i])); return largo(u) < 0.5 ? [0, 0, 0] : uno(u); });
    for (let k = 0; k < 14; k++) U = U.map((u, i) => uno(suma(suma(u, U[(i + 1) % N]), U[(i + N - 1) % N]))); this.puntos = P.map((p, i) => ({ p, t: T[i], n: uno(suma(U[i], T[i], -punto(U[i], T[i]))), v: V[i] }));
  }
  readonly sube: [number, number];
  /** El riel a `s` metros del arranque; da la vuelta solo. */
  en(s: number): Punto { const N = this.puntos.length, u = (((s / this.paso) % N) + N) % N, i = Math.floor(u), k = u - i, a = this.puntos[i], b = this.puntos[(i + 1) % N], m = (p: P3, q: P3): P3 => [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k, p[2] + (q[2] - p[2]) * k]; return { p: m(a.p, b.p), t: uno(m(a.t, b.t)), n: uno(m(a.n, b.n)), v: a.v + (b.v - a.v) * k }; }
}
