// Los aviones que llegan y salen: aterrizan, sueltan la pista, pasan frente al terminal por la calle de rodaje y vuelven a despegar.
// Metros del frente del aeropuerto: `x` a la derecha de quien lo mira, `f` hacia la ciudad. No dibuja nada.
export type Vuelo = { x: number; f: number; /** Altura de las ruedas. */ h: number; /** Hacia dónde apunta la nariz: seno sobre x y coseno sobre f. */ rumbo: number; sube: number; ladea: number; /** Qué tan fuerte van los motores, de 0 a 1. */ empuje: number };
const EJE = 330, RODAJE = 221, TOCA = -40, SALE = -1286, CABEZA = 96, LLEGA = 1900;
/** Tramos del recorrido: por dónde va y a qué velocidad entra y sale. */
const TRAMOS: { a: [number, number]; b: [number, number]; v0: number; v1: number }[] = [
  { a: [EJE, LLEGA], b: [EJE, TOCA], v0: 74, v1: 68 }, { a: [EJE, TOCA], b: [EJE, SALE + 120], v0: 68, v1: 14 }, { a: [EJE, SALE + 120], b: [EJE, SALE], v0: 14, v1: 8 }, { a: [EJE, SALE], b: [RODAJE, SALE], v0: 8, v1: 8 },
  { a: [RODAJE, SALE], b: [RODAJE, CABEZA], v0: 15, v1: 15 }, { a: [RODAJE, CABEZA], b: [EJE, CABEZA], v0: 8, v1: 6 }, { a: [EJE, CABEZA], b: [EJE, CABEZA - 1000], v0: 3, v1: 76 }, { a: [EJE, CABEZA - 1000], b: [EJE, -6200], v0: 76, v1: 100 },
];
const DURA = TRAMOS.map((t) => (2 * Math.hypot(t.b[0] - t.a[0], t.b[1] - t.a[1])) / (t.v0 + t.v1)), DESPEGA = CABEZA - 760;
/** Lo que tarda en volver a empezar. */
export const CICLO = DURA.reduce((s, v) => s + v, 0) + 12;
const sitio = (t: number): [number, number] => { let i = 0; while (i < DURA.length - 1 && t > DURA[i]) t -= DURA[i++]; const { a, b, v0, v1 } = TRAMOS[i], d = Math.hypot(b[0] - a[0], b[1] - a[1]), q = Math.min(t, DURA[i]), u = Math.max(0, Math.min(1, (v0 * q + ((v1 - v0) * q * q) / (2 * DURA[i])) / d)); return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]; };
/** Dónde va un avión `t` segundos después de aparecer. `lado` 1 es la pista norte y -1 la sur. */
export function vuelo(t: number, lado: 1 | -1 = 1): Vuelo | undefined {
  t = ((t % CICLO) + CICLO) % CICLO; if (t > CICLO - 12) return undefined; const fin = CICLO - 12, salida = DURA.slice(0, 6).reduce((s, v) => s + v, 0), m = 1.3;
  // En las esquinas dobla de a poco: se promedia por dónde venía y por dónde va.
  const p = sitio(Math.max(0, t - m)), c = sitio(t), q = sitio(Math.min(fin, t + m)), x = (p[0] + c[0] * 2 + q[0]) / 4, f = (p[1] + c[1] * 2 + q[1]) / 4, atras = sitio(Math.max(0, t - m * 1.6)), adelante = sitio(Math.min(fin, t + m * 1.6)), dx = adelante[0] - atras[0], df = adelante[1] - atras[1];
  let h = 0, sube = 0; if (t < DURA[0]) { const d = f - TOCA; h = d * 0.075 * Math.min(1, 0.35 + d / 260); sube = 0.05 * Math.min(1, 1.6 - d / 400 > 0.4 ? 1.6 - d / 400 : 0.4); } else if (t < DURA[0] + 3) sube = 0.05 * (1 - (t - DURA[0]) / 3);
  if (t > salida && f < DESPEGA) { const d = DESPEGA - f; h = Math.max(0, d - 60) * 0.14 * Math.min(1, d / 420); sube = 0.17 * Math.min(1, d / 130); } const empuje = t > salida ? 1 : t < DURA[0] ? 0.55 : t < DURA[0] + 9 ? 0.8 : 0.16;
  return { x: x * lado, f, h, rumbo: Math.atan2(dx * lado, df), sube, ladea: t < DURA[0] ? 0.02 * Math.sin(t * 0.9) : 0, empuje };
}
