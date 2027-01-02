// Trazos de mano alzada con los que se pintan murales, avisos y carteles. No depende de nada más, para que también sirva fuera del hilo principal.
export type G = OffscreenCanvasRenderingContext2D; export type Zona = [number, number, number, number];
const TAU = Math.PI * 2;

export const linea = (g: G, p: number[][], cerrar = false) => { g.beginPath(); p.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); if (cerrar) g.closePath(); };
export const gota = (g: G, x: number, y: number, l: number, a: number, giro: number, color: string) => { g.save(); g.translate(x, y); g.rotate(giro); g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(l * 0.5, -a, l, 0); g.quadraticCurveTo(l * 0.5, a, 0, 0); g.fillStyle = color; g.fill(); g.restore(); };
export const bola = (g: G, x: number, y: number, r: number, color: string, ry = r, giro = 0) => { g.beginPath(); g.ellipse(x, y, r, ry, giro, 0, TAU); g.fillStyle = color; g.fill(); };
/** Mano del pintor: trazos sueltos encima de lo pintado que rompen los planos lisos. */
export function brocha(g: G, [, , w, h]: Zona, azar: () => number, n = 900) {
  g.save(); g.globalCompositeOperation = 'soft-light'; for (let i = 0; i < n; i++) { const x = azar() * w, y = azar() * h, l = 40 + azar() * 170, a = (azar() - 0.5) * 0.7 + (y / h) * 0.4; g.globalAlpha = 0.08 + azar() * 0.2; g.strokeStyle = azar() < 0.5 ? '#ffffff' : '#1a1030'; g.lineWidth = 3 + azar() * 16; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a) * l * 0.5, y + Math.sin(a) * l * 0.5 + 8, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); } g.restore();
}
/** Franja de montaña con planos de luz como tallados. */
export function monte(g: G, w: number, base: number, puntos: number[][], claro: string, oscuro: string, azar: () => number) {
  linea(g, [[0, base + 700], ...puntos, [w, base + 700]], true); g.fillStyle = oscuro; g.fill(); g.save(); g.clip();
  for (let i = 1; i < puntos.length - 1; i++) { const [x, y] = puntos[i], [a, b] = puntos[i - 1]; if (y > b) continue; for (let k = 0; k < 7; k++) { const t = k / 7; linea(g, [[x + (a - x) * t, y + (b - y) * t], [x + (a - x) * (t + 0.11), y + (b - y) * (t + 0.11)], [x + (a - x) * (t + 0.02) - 60 * azar(), y + 420 + azar() * 260], [x + (a - x) * t + 50 * azar(), y + 240 + azar() * 200]], true); g.globalAlpha = 0.35 + azar() * 0.5; g.fillStyle = claro; g.fill(); } } g.restore(); g.globalAlpha = 1;
}
export function flor(g: G, x: number, y: number, r: number, color: string, centro: string, petalos = 5, giro = 0) { for (let i = 0; i < petalos; i++) { const a = giro + (i / petalos) * TAU; gota(g, x, y, r, r * 0.42, a, color); g.globalAlpha = 0.35; gota(g, x, y, r * 0.8, r * 0.12, a, '#ffffff'); g.globalAlpha = 1; } bola(g, x, y, r * 0.2, centro); for (let i = 0; i < 7; i++) bola(g, x + Math.cos(i) * r * 0.26, y + Math.sin(i) * r * 0.26, r * 0.05, '#fff3c4'); }
export function hojas(g: G, x: number, y: number, r: number, n: number, colores: string[], azar: () => number, a0 = 0, a1 = TAU) { for (let i = 0; i < n; i++) { const a = a0 + (a1 - a0) * (i / n) + azar() * 0.2, l = r * (0.7 + azar() * 0.5); gota(g, x, y, l, l * 0.2, a, colores[Math.floor(azar() * colores.length)]); g.strokeStyle = '#0d2b2688'; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l * 0.92, y + Math.sin(a) * l * 0.92); g.stroke(); } }
