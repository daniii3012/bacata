// Bultos: el contorno de cada vehículo como una caja girada, para que frene justo donde se ve la lata.
/** Centro, hacia dónde mira, medio largo, medio ancho y entre qué alturas está. */
export type Bulto = { x: number; y: number; dx: number; dy: number; largo: number; ancho: number; z: number; alto: number };

/** Caja de un cuerpo rígido que va de la trompa (cero) hacia atrás; `m` es su matriz de tres columnas y sitio, como la guarda three. */
export function bultoDe(m: ArrayLike<number>, largo: number, ancho: number, alto: number): Bulto {
  const l = Math.hypot(m[8], m[10]) || 1, c = largo / 2; return { x: m[12] + m[8] * c, y: -(m[14] + m[10] * c), dx: -m[8] / l, dy: m[10] / l, largo: c, ancho: ancho / 2, z: Math.min(m[13], m[13] + m[9] * largo), alto: alto + Math.abs(m[9]) * largo };
}

/** Caja de algo quieto: su sitio, hacia dónde corre y sus medidas, de `x0` a `x1` a lo largo y de `f0` a `f1` hacia el frente. */
export function cajaEn([x, y]: readonly [number, number], giro: number, [x0, x1, f0, f1]: readonly number[], z: number, alto: number): Bulto {
  const dx = Math.cos(giro), dy = Math.sin(giro), a = (x0 + x1) / 2, f = (f0 + f1) / 2; return { x: x + dx * a + dy * f, y: y + dy * a - dx * f, dx, dy, largo: Math.abs(x1 - x0) / 2, ancho: Math.abs(f1 - f0) / 2, z, alto };
}

/** Si un círculo se mete en la caja, cuánto hay que correrlo para sacarlo por el lado más corto. */
export function empuje(b: Bulto, x: number, y: number, radio: number): [number, number] | undefined {
  const rx = x - b.x, ry = y - b.y; if (Math.abs(rx) + Math.abs(ry) > (b.largo + b.ancho + radio) * 1.5) return undefined;
  const a = rx * b.dx + ry * b.dy, c = rx * b.dy - ry * b.dx, qa = Math.max(-b.largo, Math.min(b.largo, a)), qc = Math.max(-b.ancho, Math.min(b.ancho, c)); let ea = a - qa, ec = c - qc; const d = Math.hypot(ea, ec);
  if (d >= radio) return undefined;
  if (d > 1e-6) { const k = (radio - d) / d; ea *= k; ec *= k; }
  else { const fa = b.largo + radio - Math.abs(a), fc = b.ancho + radio - Math.abs(c); if (fa < fc) { ea = fa * (a < 0 ? -1 : 1); ec = 0; } else { ea = 0; ec = fc * (c < 0 ? -1 : 1); } }
  return [ea * b.dx + ec * b.dy, ea * b.dy - ec * b.dx];
}

/** Si dos cajas se montan una en otra, cuánto hay que correr la primera para que apenas se toquen. */
export function separar(a: Bulto, b: Bulto): [number, number] | undefined {
  const rx = a.x - b.x, ry = a.y - b.y; if (Math.abs(rx) + Math.abs(ry) > (a.largo + a.ancho + b.largo + b.ancho) * 1.5) return undefined;
  let menos = Infinity, sale: [number, number] = [0, 0]; const media = (c: Bulto, x: number, y: number) => Math.abs(c.dx * x + c.dy * y) * c.largo + Math.abs(c.dy * x - c.dx * y) * c.ancho;
  for (const [x, y] of [[a.dx, a.dy], [a.dy, -a.dx], [b.dx, b.dy], [b.dy, -b.dx]]) { const d = rx * x + ry * y, mete = media(a, x, y) + media(b, x, y) - Math.abs(d); if (mete <= 0) return undefined; if (mete < menos) { menos = mete; const k = d < 0 ? -mete : mete; sale = [x * k, y * k]; } }
  return sale;
}

/** Distancia de un punto al borde de la caja; cero si está adentro. */
export const lejania = (b: Bulto, x: number, y: number) => { const rx = x - b.x, ry = y - b.y; return Math.hypot(Math.max(0, Math.abs(rx * b.dx + ry * b.dy) - b.largo), Math.max(0, Math.abs(rx * b.dy - ry * b.dx) - b.ancho)); };
