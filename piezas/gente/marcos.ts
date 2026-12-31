// Dónde queda la mano derecha en un gesto: el puño y hacia dónde miran sus ejes. Lo usa enseres.py para modelar cada cosa derecha y en su sitio.
import { BRAZO_D, listo, mano, MANO_D, PUNO, type NombreGesto } from '../../src/arte/gestos.ts';
const pedidos = process.argv.slice(2), o: Record<string, { q: number[]; ejes: number[][]; reposo: number[] }> = {};
for (const p of pedidos) { const [n, k] = p.split('.') as [NombreGesto, 'a' | 'b'], g = listo(n)[k], a = [g[BRAZO_D], g[BRAZO_D + 1], g[BRAZO_D + 2], g[BRAZO_D + 3], g[MANO_D + 1], g[MANO_D]], q = mano(PUNO, a); o[p] = { q, reposo: PUNO, ejes: [0, 1, 2].map((e) => mano([0, 1, 2].map((i) => PUNO[i] + (i === e ? 1 : 0)) as [number, number, number], a).map((v, i) => v - q[i])) }; }
console.log(JSON.stringify(o));
