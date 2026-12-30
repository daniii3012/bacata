// La camioneta eléctrica que apareció por todas partes en 2026: techo de vidrio, trompa cerrada y una sola línea de luz.
import { cabina, Carro, cola, FAROLA, frente, junta, lado, PINTURA, placa, PLASTICO, PROPIA, STOP, espejo, type Medidas, type Rin } from '../auto.ts';
import { adentro, caja, contorno, curva, paso, type P2, type Punto } from '../taller.ts';

const L = 4.79;
const medidas: Medidas = {
  largo: L, ancho: 1.92, alto: 1.624, ejes: [0.89, 3.78], via: 0.815, llanta: { r: 0.356, ancho: 0.25, rin: 0.258 },
  cuerpo: curva([[0.35, 0.2], [0.1, 0.215], [0.02, 0.32], [0, 0.46], [0.012, 0.6], [0.05, 0.69], [0.13, 0.755], [0.35, 0.84], [0.7, 0.935], [1.05, 1.005], [1.4, 1.04], [2.5, 1.07], [3.6, 1.11], [4.3, 1.14], [4.6, 1.135], [4.7, 1.12], [4.672, 1.03], [4.69, 0.86], [4.74, 0.66], [4.785, 0.56], [4.79, 0.46], [4.75, 0.34], [4.6, 0.27], [4.2, 0.2], [2.5, 0.18], [1.2, 0.18]], true, 6),
  cabina: curva([[0.85, 0.88], [1.05, 1.005], [1.4, 1.225], [1.75, 1.42], [2.05, 1.535], [2.4, 1.592], [2.75, 1.594], [3.15, 1.545], [3.6, 1.435], [4, 1.315], [4.35, 1.2], [4.6, 1.125], [4.5, 0.98], [3, 0.92], [1.1, 0.88]], true, 6),
  planta: [[0, 0.86], [0.25, 0.915], [0.7, 0.93], [1.3, 0.925], [2.6, 0.925], [3.6, 0.938], [4.2, 0.925], [4.79, 0.86]], plantaCabina: [[0.85, 0.8], [1.5, 0.865], [2.4, 0.875], [3.3, 0.85], [4, 0.785], [4.6, 0.7]],
  costado: [[0.18, -0.09], [0.3, -0.045], [0.45, -0.012], [0.62, 0], [0.8, -0.002], [0.95, -0.02], [1.08, -0.055]], cierre: [[0.92, 0.004], [1.08, -0.012], [1.25, -0.06], [1.42, -0.135], [1.6, -0.25]],
  proa: 0.5, popa: 0.26, comba: 0.07, combaTecho: 0.045, panoramico: 0.36, luneta: 0.16, redondo: { cuerpo: 0.13, cabina: 0.16, union: 0.06 }, arco: { r: 0.4, labio: 0.02 },
  relieve: (z, y) => 0.012 * paso(0.52, 0.42, y) * paso(0.26, 0.36, y) * paso(1.3, 1.6, z) * paso(3.4, 3.1, z) + 0.012 * paso(0.8, 0.93, y) * paso(1.06, 0.96, y) * paso(3.1, 3.7, z) * paso(4.7, 4.2, z),
};
/** Diez aspas: cinco de aluminio abiertas en ye y el fondo negro. */
const rin: Rin = { color: '#9fa3a7', fondo: '#18191b', plato: 0.03, tapa: '#1b1c1e', dibujo: (r, a) => { const k = (Math.PI * 2) / 5, g = a + r * 0.9, b = ((((g + k / 2) % k) + k) % k) - k / 2, u = Math.abs(b) * r, abre = Math.max(0, r - 0.1) * 0.34; return Math.min(Math.max(Math.abs(u - abre) - (0.0165 - r * 0.02), 0.045 - r), r - 0.066); } };

export function ye() {
  const c = new Carro(medidas), { o, toca } = c, { piel, zonas } = o, atras = cola(L);
  c.costados([[[1.43, 1.1, 0.02], [1.46, 1.145, 0.02], [1.8, 1.33, 0.2], [2.15, 1.445, 0.2], [2.4, 1.478, 0.02], [2.4, 1.115, 0.02]], [[2.485, 1.483, 0.02], [2.8, 1.478, 0.2], [3.2, 1.41, 0.2], [3.4, 1.352, 0.03], [3.47, 1.165, 0.05], [3.4, 1.15, 0.03], [2.485, 1.118, 0.02]], [[3.475, 1.33, 0.02], [3.72, 1.245, 0.06], [3.82, 1.2, 0.03], [3.78, 1.172, 0.03], [3.545, 1.166, 0.03]]],
    [[1.36, 1.075, 0.02], [1.42, 1.15, 0.03], [1.79, 1.35, 0.2], [2.15, 1.466, 0.2], [2.45, 1.5, 0.1], [2.8, 1.498, 0.2], [3.2, 1.43, 0.2], [3.73, 1.262, 0.1], [3.9, 1.192, 0.03], [3.82, 1.153, 0.05], [3.4, 1.133, 0.1], [2.45, 1.1, 0.1]]);
  // Un solo vidrio desde el capó hasta la cola, cortado en parabrisas, techo y luneta.
  const vidrio = c.planta(adentro(contorno([[-1, 1.12], [0.4, 1.17, 0.3], [0.7, 1.36, 0.08], [0.6, 2.05, 0.3], [0.57, 2.6, 0.3], [0.58, 3.35, 0.3], [0.585, 4.25, 0.1], [0.5, 4.44, 0.1], [-1, 4.47]])), 0.12), corte = (z: number) => (p: Punto) => (vidrio(p) < 0 ? p.z - z - 0.06 * (p.x / 0.6) ** 2 : 0.5); piel.cortar(vidrio); piel.cortar((p) => (vidrio(p) > 0.4 ? 0.5 : vidrio(p) + 0.03));
  for (const z of [2.06, 3.3]) { junta(o, corte(z), 0.004, 0.006); piel.cortar((p) => (vidrio(p) < 0 ? Math.abs(corte(z)(p)) - 0.045 : 0.5)); }
  zonas.push({ en: (p) => vidrio(p) < 0 && corte(2.06)(p) > 0.045 && corte(3.3)(p) < -0.045, fin: PINTURA, color: '#101316' }, { en: (p) => vidrio(p) < -0.03 && Math.abs(corte(2.06)(p)) > 0.045 && Math.abs(corte(3.3)(p)) > 0.045, fin: 2, color: '#12191c', hondo: 0.002, vidrio: true }, { en: (p) => vidrio(p) < 0, fin: PINTURA, color: '#090a0b' });
  c.parche((p) => (p.z > 0.85 && p.z < 1.5 && p.ny > 0.4 && vidrio(p) > 0 && vidrio(p) < 0.4 && Math.abs(p.x) < 0.72 ? vidrio(p) - 0.05 : 0.5), { fin: PLASTICO, color: '#131416', hondo: 0.01 });

  // Línea de luz de lado a lado y farolas escondidas más abajo.
  const linea2 = (p: Punto) => (p.z < 0.85 && p.nz < 0.1 && p.y < 0.86 ? Math.max(Math.abs(p.y - 0.703 - 0.06 * paso(0.7, 1.35, frente(p))) - 0.0075, frente(p) - 1.32) : 0.5); piel.cortar(linea2); piel.cortar((p) => (linea2(p) > 0.4 ? 0.5 : linea2(p) - 0.009)); zonas.push({ en: (p) => linea2(p) < 0, fin: FAROLA, color: '#eef3f6', hondo: 0.002 }, { en: (p) => linea2(p) < 0.009, fin: PINTURA, color: '#0b0c0d', hondo: 0.005 });
  c.farola([[0.8, 0.575, 0.012], [0.85, 0.628, 0.015], [1.2, 0.652, 0.02], [1.16, 0.585, 0.02]], [[0.735, 0.6, 0.021], [0.79, 0.605, 0.021]], { hondo: 0.022, fondo: '#3a3d40', borde: '#0b0c0d' });
  c.bajos((p) => (p.z < 1.1 && p.nz < 0.3 ? adentro(contorno([[1.11, 0.33, 0.03], [1.13, 0.565, 0.03], [1.19, 0.57, 0.02], [1.18, 0.33, 0.02]]))(frente(p), p.y) : 0.5), '#0f1011', 0);
  c.boca([[-1, 0.275], [0.6, 0.275, 0.03], [0.66, 0.385, 0.05], [-1, 0.39]], [0.29, 0.38], 0.64, { hondo: 0.05, dy: 0.022, dx: 0 });

  // Atrás: cola de pato, luz escondida que rebota en la lata y difusor negro.
  const bajoCola = (p: Punto) => (p.z > L - 0.75 && p.nz > -0.1 ? adentro(contorno([[-1, 0.965], [0.78, 0.965, 0.02], [1.12, 0.985, 0.02], [1.2, 1.055, 0.03], [0.8, 1.06, 0.02], [-1, 1.06]]))(atras(p) - 0.1, p.y) : 0.5); piel.cortar(bajoCola); const brasa = (p: Punto) => (bajoCola(p) < 0 ? Math.abs(p.y - 1.043) - 0.0065 : 0.5); piel.cortar(brasa); zonas.push({ en: (p) => brasa(p) < 0, fin: STOP, color: '#d3180f', hondo: 0.004 }, { en: (p) => bajoCola(p) < 0, fin: PINTURA, color: '#121214', hondo: 0.014 });
  c.parche((p) => (p.z > L - 0.9 && p.nz > -0.2 ? caja(1.05, 0.605, 0.15, 0.01, 0.005)(atras(p), p.y) : 0.5), { fin: STOP, color: '#9c120d', hondo: 0.0035 });
  c.bajos((p) => { const a = c.arcos(p); return Math.min(p.y - 0.262, p.z > 4.3 ? p.y - 0.5 - 0.06 * paso(0.5, 0.7, Math.abs(p.x)) : 0.5, Math.abs(p.nx) > 0.1 && a < 0.5 ? a - 0.432 : 0.5); }, '#161719');
  const nicho: (p: Punto) => number = c.ver(caja(0, 0.605, 0.27, 0.09, 0.03), c.detras); c.parche(nicho, { fin: PROPIA, color: '#ffffff', hondo: (p) => 0.012 * paso(0, -0.03, nicho(p)) });

  c.puerta(curva([[1.36, 1.1], [1.3, 1.0], [1.275, 0.8], [1.3, 0.5], [1.36, 0.27]]), curva([[2.445, 1.12], [2.435, 0.9], [2.42, 0.6], [2.43, 0.27]]), curva([[3.52, 1.16], [3.5, 1.0], [3.42, 0.8], [3.3, 0.62], [3.24, 0.45], [3.22, 0.27]]), [[1.36, 0.285], [3.22, 0.285]], curva([[0.62, 0.62], [0.52, 0.72]]), curva([[4.12, 0.62], [4.2, 0.8], [4.33, 0.99]]));
  c.capo(curva([[-0.3, 0.066], [0, 0.066], [0.4, 0.105], [0.62, 0.2], [0.75, 0.36], [0.79, 0.6], [0.775, 1.25]]), 0.68); c.porton([[0.6, 1.1], [0.66, 0.96], [0.68, 0.72], [0.62, 0.53], [-0.3, 0.52]]);
  // Manijas al ras: solo se ve su contorno.
  for (const z of [2.2, 3.22]) junta(o, lado(caja(z, 0.955, 0.105, 0.013, 0.012), 0.4), 0.0018, 0.005); c.cerrar();
  espejo(o, [1.0, 1.13, 1.55], [0.1, 0.068, 0.075]); placa(o, [0, 0.485, toca.frente(0, 0.485) - 0.008], Math.PI); placa(o, [0, 0.605, toca.atras(0, 0.605) + 0.002], 0, 0.1);
  c.plumilla([-0.6, 1.045], [0.05, 1.09]); c.plumilla([0.02, 1.04], [0.6, 1.075]);
  cabina(o, { filas: [{ z: 2.3 }, { z: 3.12, ancha: true }], piso: 0.32, cojin: 0.66, tablero: [1.5, 0.93], timon: [1.84, 0.93], ancho: 0.76, tela: '#e6e2da' });
  return o;
}
export default { id: 'ye', nombre: 'Camioneta eléctrica', hacer: ye, rin }; export type { P2 };
