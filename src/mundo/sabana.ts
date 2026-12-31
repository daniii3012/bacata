// La Sabana parcelada: potreros de distinto verde separados por hileras de árboles y vallados.
import type { Point } from './plano.ts';
const GIRO = 0.42, FILA = 186, C = Math.cos(GIRO), S = Math.sin(GIRO);
const azar = (a: number, b: number) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };
const ancho = (fila: number) => 150 + azar(fila, 7) * 170, corre = (fila: number) => azar(fila, 3) * 300;
/** Qué potrero es y qué tan lejos queda su lindero. */
export function potrero(x: number, y: number) {
  const u = x * C + y * S, v = -x * S + y * C + Math.sin(u * 0.004) * 26, fila = Math.floor(v / FILA), w = ancho(fila), k = (u + corre(fila)) / w, col = Math.floor(k), f = v - fila * FILA;
  return { tinte: azar(fila * 3.1 + 1, col * 5.3 + 2), lindero: Math.min(f, FILA - f, (k - col) * w, (1 - k + col) * w) };
}
/** Linderos dentro de una caja, como tramos de unos 9 m con la suerte de su hilera. */
export function linderos([x0, y0, x1, y1]: [number, number, number, number], paso: number, pon: (p: Point, suerte: number, i: number) => void) {
  const esquinas = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]].map(([x, y]) => [x * C + y * S, -x * S + y * C]), us = esquinas.map((p) => p[0]), vs = esquinas.map((p) => p[1]), u0 = Math.min(...us), u1 = Math.max(...us);
  const mundo = (u: number, v: number): Point => { const q = v - Math.sin(u * 0.004) * 26; return [u * C - q * S, u * S + q * C]; }, ve = (p: Point, suerte: number, i: number) => { if (p[0] > x0 && p[0] < x1 && p[1] > y0 && p[1] < y1) pon(p, suerte, i); };
  for (let fila = Math.floor((Math.min(...vs) - 26) / FILA); fila <= (Math.max(...vs) + 26) / FILA; fila++) {
    const w = ancho(fila), c = corre(fila); let i = 0; for (let u = u0; u < u1; u += paso) ve(mundo(u, fila * FILA), azar(fila, Math.floor((u + c) / w) + 40), i++);
    for (let col = Math.floor((u0 + c) / w); col <= (u1 + c) / w; col++) for (let v = paso, n = 0; v < FILA; v += paso) ve(mundo(col * w - c, fila * FILA + v), azar(fila * 2 + 9, col), n++);
  }
}
