// El "zapatico": el taxi pequeño, alto y redondo que llenó la ciudad de amarillo. Placa pintada en las puertas y el techo.
import * as THREE from 'three';
import { cabina, Carro, cola, cuadro, espejo, frente, manija, METAL, PLASTICO, STOP, tubo, type Medidas, type Rin } from '../auto.ts';
import { adentro, bulto, caja, contorno, curva, linea, paso, pieza, type P2, type Punto } from '../taller.ts';

const L = 3.565;
const medidas: Medidas = {
  largo: L, ancho: 1.525, alto: 1.55, ejes: [0.69, 3.07], via: 0.655, llanta: { r: 0.274, ancho: 0.158, rin: 0.17 },
  cuerpo: curva([[0.3, 0.2], [0.08, 0.215], [0.012, 0.32], [0, 0.46], [0.018, 0.56], [0.035, 0.64], [0.085, 0.725], [0.2, 0.785], [0.45, 0.865], [0.75, 0.925], [1.1, 0.95], [2, 0.985], [2.9, 1.03], [3.3, 1.02], [3.44, 0.95], [3.485, 0.78], [3.505, 0.62], [3.555, 0.575], [3.565, 0.46], [3.545, 0.32], [3.42, 0.25], [3, 0.2], [1.5, 0.18]], true, 6),
  cabina: curva([[0.62, 0.82], [0.83, 0.935], [1.15, 1.18], [1.45, 1.395], [1.68, 1.488], [2.05, 1.526], [2.5, 1.518], [2.85, 1.485], [3.06, 1.435], [3.16, 1.36], [3.33, 1.12], [3.43, 0.95], [3.35, 0.82], [2.5, 0.8], [0.9, 0.78]], true, 6),
  planta: [[0, 0.68], [0.2, 0.727], [0.5, 0.74], [1.2, 0.742], [2.6, 0.744], [3.1, 0.735], [3.565, 0.69]], plantaCabina: [[0.62, 0.66], [1.1, 0.705], [1.9, 0.715], [2.6, 0.71], [3.1, 0.68], [3.43, 0.62]],
  costado: [[0.18, -0.06], [0.32, -0.02], [0.5, 0], [0.7, 0], [0.85, -0.012], [0.98, -0.034]], cierre: [[0.85, 0.004], [1, -0.01], [1.2, -0.052], [1.38, -0.105], [1.52, -0.175]],
  proa: 0.3, popa: 0.17, comba: 0.05, combaTecho: 0.035, panoramico: 0.24, luneta: 0.13, redondo: { cuerpo: 0.13, cabina: 0.12, union: 0.045 }, arco: { r: 0.322, labio: 0.018 },
  relieve: (z, y) => { const d = y - 0.8 - (z - 1) * 0.03; return 0.007 * paso(-0.08, 0, d) * paso(0.08, 0, d) * paso(0.6, 1.1, z) * paso(3.4, 3, z); },
};
/** Rin de lámina con ocho huecos y copa negra. */
const rin: Rin = { color: '#8d8f91', fondo: '#3d3e40', plato: 0.034, tapa: '#1b1c1e', dibujo: (r, a) => { const k = (Math.PI * 2) / 8, b = ((((a + k / 2) % k) + k) % k) - k / 2; return -(Math.hypot(b * r / 1.25, r - 0.112) - 0.0165); } };

export function zapatico() {
  const c = new Carro(medidas), { o, forma, toca } = c, atras = cola(L);
  c.costados([[[1.07, 0.985, 0.02], [1.1, 1.05, 0.02], [1.44, 1.318, 0.12], [1.62, 1.388, 0.08], [1.945, 1.41, 0.025], [1.94, 1.0, 0.02]], [[2.045, 1.41, 0.025], [2.5, 1.4, 0.12], [2.7, 1.345, 0.08], [2.865, 1.08, 0.05], [2.8, 1.035, 0.03], [2.04, 1.005, 0.02]]]);
  c.vidrio(c.ver(adentro(contorno([[-1, 0.965], [0.6, 0.955, 0.05], [0.485, 1.39, 0.06], [-1, 1.415]])), (p) => p.nz < -0.2 && p.ny > 0.1 && p.z > 0.6 && p.z < 1.9 && p.y > 0.9), 0.024);
  c.parche((p) => (p.z > 0.62 && p.z < 1.1 && p.ny > 0.3 && Math.abs(p.x) < 0.62 && p.y < 1 ? Math.abs(p.y - 0.944) - 0.014 : 0.5), { fin: PLASTICO, color: '#17181a', hondo: 0.01 });
  c.vidrio(c.ver(adentro(contorno([[-1, 0.985], [0.55, 0.985, 0.07], [0.6, 1.05, 0.05], [0.5, 1.37, 0.08], [-1, 1.385]])), (p) => p.nz > 0.3 && p.z > 2.95 && p.y > 0.9), 0.022);

  c.farola([[0.33, 0.6, 0.03], [0.375, 0.715, 0.03], [0.6, 0.752, 0.12], [0.93, 0.742, 0.045], [0.95, 0.63, 0.05], [0.72, 0.575, 0.1]], [[0.495, 0.662, 0.06]], { dir: (p) => 0.7 - frente(p) + (p.y - 0.66) * 0.5, hondo: 0.034 });
  c.boca([[-1, 0.592], [0.2, 0.592, 0.03], [0.272, 0.705, 0.03], [-1, 0.712]], [0.61, 0.702], 0.27, { marco: [0.009, '#c9cccf'], hondo: 0.03, dy: 0.022, dx: 0 });
  { const z = toca.frente(0, 0.655); pieza(o.adorno, new THREE.TorusGeometry(0.03, 0.0045, 6, 22).scale(1.35, 0.85, 1), METAL, '#d3d6d8', [0, 0.655, z - 0.002]); }
  c.boca([[-1, 0.29], [0.4, 0.29, 0.03], [0.43, 0.365, 0.03], [-1, 0.37]], [0.303, 0.36], 0.42, { hondo: 0.04, dx: 0, dy: 0.018 });
  c.bajos((p) => (p.z < 0.75 && p.nz < 0.3 ? caja(0.63, 0.485, 0.22, 0.032, 0.02)(frente(p), p.y) : 0.5), '#1a1b1d', 0.007); c.bajos((p) => (p.z > L - 0.6 && p.nz > -0.3 ? caja(0, 0.52, 1.02, 0.034, 0.02)(atras(p), p.y) : 0.5), '#1a1b1d', 0.007);
  c.bajos((p) => (Math.abs(p.nx) > 0.6 && p.z > 0.9 && p.z < 2.9 ? caja(1.86, 0.5, 0.855, 0.034, 0.012)(p.z, p.y) : 0.5), '#1a1b1d', 0.008);

  c.stop([[0.5, 0.63, 0.03], [0.55, 0.92, 0.03], [0.72, 0.985, 0.05], [0.82, 0.93, 0.05], [0.93, 0.66, 0.04], [0.8, 0.615, 0.05]], { clara: (p) => Math.abs(p.y - 0.715) - 0.024, ambar: (p) => Math.abs(p.y - 0.775) - 0.026 });
  const nicho: (p: Punto) => number = c.ver(caja(0, 0.8, 0.25, 0.085, 0.03), c.detras); c.parche(nicho, { fin: 10, color: '#ffffff', hondo: (p) => 0.016 * paso(0, -0.03, nicho(p)) }); c.parche(c.ver(caja(0, 1.405, 0.11, 0.011, 0.004), c.detras), { fin: STOP, color: '#a5140f', hondo: 0.0035 });

  c.puerta(curva([[0.98, 1.0], [0.955, 0.86], [0.96, 0.6], [1.0, 0.3], [1.01, 0.27]]), curva([[1.995, 1.43], [1.99, 1], [1.985, 0.6], [2.0, 0.27]]), curva([[2.93, 1.08], [2.92, 0.9], [2.83, 0.74], [2.72, 0.58], [2.66, 0.42], [2.65, 0.27]]), [[1.01, 0.272], [2.65, 0.272]], curva([[0.98, 1.0], [1.42, 1.345], [1.62, 1.42], [2.0, 1.44], [2.5, 1.435], [2.74, 1.375], [2.93, 1.08]]), curva([[0.5, 0.57], [0.4, 0.66]]));
  c.capo(curva([[-0.3, 0.085], [0, 0.085], [0.24, 0.1], [0.36, 0.13], [0.52, 0.3], [0.61, 0.45], [0.645, 0.8]]), 0.7); c.porton([[0.54, 1.43], [0.6, 1.3], [0.645, 1.02], [0.56, 0.93], [0.53, 0.64], [0.48, 0.605], [-0.3, 0.6]]);
  manija(o, forma, 1.86, 0.86, PLASTICO, '#17181a', 0.075); manija(o, forma, 2.72, 0.885, PLASTICO, '#17181a', 0.075); c.cerrar();

  // Placa pintada en las puertas de atrás y en el techo, como manda el servicio público.
  const xp = toca.costado(0.735, 2.33); for (const s of [-1, 1]) { pieza(o.adorno, new THREE.PlaneGeometry(0.5, 0.2), PLASTICO, '#eeece4', [s * (xp + 0.0045), 0.735, 2.33], [0, (s * Math.PI) / 2, 0]); cuadro(o, 'placa', [s * (xp + 0.007), 0.738, 2.33], [0.4, 0.168], (s * Math.PI) / 2); }
  cuadro(o, 'placa', [0, toca.arriba(0, 2.15) + 0.006, 2.15], [0.72, 0.31], Math.PI, -Math.PI / 2);
  const chapa = (at: [number, number, number], rumbo: number) => { pieza(o.adorno, new THREE.BoxGeometry(0.35, 0.175, 0.012), PLASTICO, '#17181a', at, [0, rumbo, 0]); cuadro(o, 'placa', [at[0], at[1], at[2] + (Math.cos(rumbo) < 0 ? -1 : 1) * 0.0085], [0.33, 0.145], rumbo); };
  chapa([0, 0.455, toca.frente(0, 0.455) - 0.008], Math.PI); chapa([0, 0.8, toca.atras(0, 0.8) - 0.002], 0);
  espejo(o, [0.82, 1.0, 1.13], [0.085, 0.066, 0.055], PLASTICO, '#1a1b1d'); c.plumilla([-0.5, 0.965], [0.02, 1.02]); c.plumilla([0.0, 0.965], [0.46, 1.01]); c.plumilla([0, 1.0], [-0.3, 1.03], true);
  tubo(o, [[0.42, toca.arriba(0.42, 1.55), 1.55], [0.42, toca.arriba(0.42, 1.55) + 0.34, 1.95]], 0.003, PLASTICO, '#17181a'); pieza(o.opaca, new THREE.CylinderGeometry(0.022, 0.022, 0.14, 14, 1, true).rotateX(Math.PI / 2), METAL, '#77797c', [-0.42, 0.225, 3.44]);
  cabina(o, { filas: [{ z: 1.82 }, { z: 2.72, ancha: true }], piso: 0.32, cojin: 0.6, tablero: [1.08, 0.87], timon: [1.36, 0.86], ancho: 0.62, tela: '#4a4238' });
  // Taxímetro y rosario del espejo: lo primero que se ve al subirse.
  pieza(o.adorno, new THREE.BoxGeometry(0.13, 0.05, 0.07), PLASTICO, '#101113', [0.05, 0.985, 1.12]); pieza(o.adorno, new THREE.PlaneGeometry(0.1, 0.028), 6, '#ff4a26', [0.05, 0.988, 1.156]); tubo(o, [[0, 1.33, 1.5], [-0.012, 1.24, 1.5], [0, 1.17, 1.5], [0.012, 1.24, 1.5], [0, 1.33, 1.5]], 0.003, PLASTICO, '#6b2d1c'); pieza(o.adorno, new THREE.BoxGeometry(0.22, 0.055, 0.02), PLASTICO, '#151618', [0, 1.36, 1.5]);
  void bulto; void linea; return o;
}
export default { id: 'zapatico', nombre: 'Taxi zapatico', hacer: zapatico, rin }; export type { P2 };
