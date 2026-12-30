// Camioneta familiar gris: siete puestos, parrilla partida, faldones negros y rieles en el techo.
import * as THREE from 'three';
import { cabina, Carro, cola, espejo, lado, LENTE, manija, METAL, placa, PLASTICO, PROPIA, reflector, serie, STOP, tubo, type Medidas, type Rin } from '../auto.ts';
import { adentro, bloque, bulto, caja, circulo, contorno, curva, paso, pieza, type P2, type Punto } from '../taller.ts';

const L = 4.652;
const medidas: Medidas = {
  largo: L, ancho: 1.836, alto: 1.633, ejes: [0.9, 3.66], via: 0.79, llanta: { r: 0.332, ancho: 0.215, rin: 0.216 },
  cuerpo: curva([[0.35, 0.235], [0.1, 0.255], [0.018, 0.36], [0, 0.5], [0.006, 0.66], [0.03, 0.8], [0.085, 0.895], [0.22, 0.965], [0.55, 1.035], [0.95, 1.092], [1.3, 1.12], [2.5, 1.15], [3.6, 1.2], [4.3, 1.215], [4.51, 1.15], [4.565, 1.0], [4.58, 0.82], [4.598, 0.735], [4.642, 0.69], [4.652, 0.57], [4.632, 0.41], [4.5, 0.315], [4.2, 0.26], [3, 0.215], [1.5, 0.215]], true, 6),
  cabina: curva([[0.9, 0.98], [1.15, 1.128], [1.6, 1.355], [1.92, 1.5], [2.15, 1.56], [2.5, 1.592], [3, 1.6], [3.5, 1.593], [4, 1.572], [4.29, 1.545], [4.35, 1.5], [4.45, 1.27], [4.52, 1.08], [4.48, 0.95], [3.5, 0.93], [1.1, 0.93]], true, 6),
  planta: [[0, 0.83], [0.25, 0.885], [0.6, 0.9], [1.2, 0.9], [3.4, 0.902], [4.1, 0.893], [4.652, 0.862]], plantaCabina: [[0.9, 0.78], [1.5, 0.845], [2.4, 0.86], [3.4, 0.855], [4.1, 0.825], [4.55, 0.755]],
  costado: [[0.2, -0.075], [0.33, -0.03], [0.5, -0.004], [0.7, 0], [0.9, -0.006], [1.05, -0.026], [1.18, -0.055]], cierre: [[0.95, 0.004], [1.15, -0.012], [1.35, -0.066], [1.5, -0.128], [1.62, -0.19]],
  proa: 0.4, popa: 0.17, comba: 0.055, combaTecho: 0.035, panoramico: 0.3, luneta: 0.12, redondo: { cuerpo: 0.1, cabina: 0.1, union: 0.035 }, arco: { r: 0.392, labio: 0.022 },
  // Hombro que sube hacia atrás y pliegue bajo las puertas.
  relieve: (z, y) => { const d = y - 0.885 - (z - 1.2) * 0.045; return 0.011 * paso(-0.09, 0, d) * paso(0.1, 0, d) * paso(0.9, 1.6, z) * paso(4.5, 3.9, z) + 0.01 * paso(0.5, 0.435, y) * paso(0.34, 0.4, y) * paso(1.3, 1.5, z) * paso(3.3, 3.1, z); },
};
/** Cinco radios dobles, abiertos hacia el aro. */
const rin: Rin = { color: '#b9bcc0', plato: 0.026, dibujo: (r, a) => { const k = (Math.PI * 2) / 5, b = ((((a + k / 2) % k) + k) % k) - k / 2, u = Math.abs(b) * r; return Math.min(Math.max(Math.abs(u - 0.018 - r * 0.05) - (0.0125 - r * 0.012), 0.05 - r), r - 0.07); } };

export function familiar() {
  const c = new Carro(medidas), { o, forma, toca } = c, { piel, zonas } = o, atras = cola(L);
  c.costados([[[1.55, 1.09, 0.02], [1.535, 1.21, 0.03], [1.74, 1.338, 0.25], [2.05, 1.44, 0.25], [2.385, 1.482, 0.03], [2.315, 1.128, 0.03]], [[2.49, 1.487, 0.03], [3.335, 1.486, 0.03], [3.365, 1.192, 0.035], [2.435, 1.138, 0.03]], [[3.43, 1.483, 0.03], [3.84, 1.455, 0.09], [3.965, 1.335, 0.09], [3.89, 1.243, 0.07], [3.46, 1.2, 0.03]]],
    [[1.52, 1.075, 0.02], [1.505, 1.215, 0.03], [1.73, 1.358, 0.25], [2.05, 1.46, 0.25], [2.4, 1.505, 0.1], [3.45, 1.505, 0.1], [3.86, 1.475, 0.1], [3.99, 1.335, 0.1], [3.9, 1.225, 0.07], [2.45, 1.12, 0.1]]);
  c.vidrio(c.ver(adentro(contorno([[-1, 1.14], [0.7, 1.128, 0.05], [0.575, 1.488, 0.06], [-1, 1.507]])), (p) => p.nz < -0.2 && p.ny > 0.1 && p.z > 0.8 && p.z < 2.6 && p.y > 1.05), 0.028);
  const cenicero = (p: Punto) => (p.z > 0.8 && p.z < 1.6 && p.ny > 0.3 && Math.abs(p.x) < 0.78 && p.y < 1.2 ? Math.abs(p.y - 1.118) - 0.02 : 0.5); piel.cortar((p) => (cenicero(p) > 0.4 ? 0.5 : p.y - 1.1)); c.parche(cenicero, { fin: PLASTICO, color: '#17181a', hondo: 0.012 });
  c.vidrio(c.ver(adentro(contorno([[-1, 1.2], [0.6, 1.2, 0.07], [0.56, 1.468, 0.07], [-1, 1.478]])), (p) => p.nz > 0.35 && p.z > 4 && p.y > 1.12), 0.022);

  c.farola([[0.455, 0.672, 0.035], [0.515, 0.852, 0.045], [0.86, 0.945, 0.2], [1.37, 0.985, 0.035], [1.25, 0.768, 0.07], [0.9, 0.682, 0.12]], [[0.655, 0.79, 0.056], [0.775, 0.828, 0.046]], { dir: (p) => Math.abs(p.x) + Math.max(0, p.z) - 0.545 - (p.y - 0.67) * 0.22 });
  const cromo: [number, string] = [0.013, '#d3d6d8'];
  c.boca([[-1, 0.868], [0.365, 0.866, 0.02], [0.335, 0.917, 0.02], [-1, 0.923]], [0.88, 0.913], 0.36, { marco: cromo }); c.boca([[-1, 0.8], [0.385, 0.798, 0.025], [0.345, 0.685, 0.06], [0.24, 0.628, 0.1], [-1, 0.622]], [0.636, 0.792], 0.385, { marco: cromo });
  { const zz = toca.frente(0, 0.843), e = (x: number, y: number, z: number, a: number, b: number, k: number) => (Math.hypot(x / a, y / b, z / k) - 1) * Math.min(b, k); bulto(o.adorno, (x, y, z) => e(x, y - 0.843, z - zz, 0.078, 0.034, 0.016), [-0.1, 0.8, zz - 0.03], [0.1, 0.89, zz + 0.03], 0.008, METAL, '#d3d6d8'); bulto(o.adorno, (x, y, z) => e(x, y - 0.843, z - zz + 0.007, 0.064, 0.024, 0.014), [-0.1, 0.8, zz - 0.035], [0.1, 0.89, zz + 0.02], 0.007, METAL, '#b98a2e'); }
  c.boca([[-1, 0.372], [0.515, 0.372, 0.02], [0.56, 0.455, 0.03], [-1, 0.46]], [0.385, 0.455], 0.55, { hondo: 0.05 });
  c.parche(c.ver(adentro(contorno([[0.6, 0.355, 0.03], [0.82, 0.37, 0.03], [0.835, 0.47, 0.05], [0.63, 0.465, 0.04]])), c.delante), { fin: PLASTICO, color: '#121315', hondo: 0.03 }); { const z = toca.frente(0.7, 0.412); reflector(o, forma, 0.7, 0.412, z, 0.043, 0.03); pieza(o.vidrio, new THREE.CircleGeometry(0.043, 18).rotateY(Math.PI), LENTE, '#f4f7f8', [0.7, 0.412, z + 0.006], [0, -0.35, 0], 'dos'); }
  c.parche(c.ver(adentro(contorno([[-1, 0.272], [0.47, 0.276, 0.02], [0.54, 0.335, 0.03], [-1, 0.33]])), c.delante), { fin: PLASTICO, color: '#85888b', hondo: -0.005 });

  const stop = c.stop([[0.53, 0.9, 0.025], [0.53, 1.05, 0.03], [0.78, 1.068, 0.08], [0.97, 1.168, 0.04], [1.32, 1.055, 0.035], [1.3, 0.888, 0.035]], { clara: (p) => 1.045 - p.y });
  { const corte = (p: Punto) => (stop(p) < 0 ? atras(p) - 0.725 : 0.5); piel.junta(corte, 0.004); zonas.unshift({ en: (p) => Math.abs(corte(p)) < 0.004, fin: PLASTICO, color: '#0a0a0b', hondo: 0.012 }); }
  c.parche(c.ver(caja(0, 1.112, 0.295, 0.031, 0.008), c.detras), { fin: METAL, color: '#d3d6d8', hondo: -0.009 }); const nicho: (p: Punto) => number = c.ver(caja(0, 0.985, 0.285, 0.092, 0.03), c.detras); c.parche(nicho, { fin: PROPIA, color: '#ffffff', hondo: (p) => 0.022 * paso(0, -0.03, nicho(p)) });
  for (const [f, color, fin] of [[caja(0.16, 0.625, 0.085, 0.026, 0.01), '#d9dddd', METAL], [caja(0.56, 0.675, 0.11, 0.0125, 0.005), '#9c120d', STOP], [caja(0, 1.507, 0.15, 0.011, 0.004), '#a5140f', STOP]] as const) c.parche(c.ver(f, c.detras), { fin, color, hondo: 0.0035 });
  c.parche(c.ver(adentro(contorno([[-1, 0.36], [0.5, 0.36, 0.02], [0.56, 0.425, 0.02], [0.4, 0.435, 0.03], [0.36, 0.41, 0.03], [-1, 0.41]])), c.detras), { fin: PLASTICO, color: '#85888b', hondo: -0.006 });
  c.bajos((p) => { const a = c.arcos(p); return Math.min(p.y - (p.z > 3.6 ? 0.352 + 0.118 * paso(3.9, 4.15, p.z) : 0.352), Math.abs(p.nx) > 0.1 || a < medidas.arco.r + 0.03 ? a - 0.458 : 0.5); });

  c.puerta(curva([[1.43, 1.19], [1.3, 1.085], [1.258, 0.95], [1.256, 0.62], [1.3, 0.4], [1.345, 0.34]]), curva([[2.36, 1.12], [2.336, 0.9], [2.336, 0.6], [2.365, 0.34]]), curva([[3.425, 1.2], [3.42, 0.92], [3.37, 0.76], [3.27, 0.62], [3.19, 0.48], [3.165, 0.34]]), [[1.345, 0.362], [3.165, 0.362]], curva([[1.43, 1.19], [1.74, 1.385], [2.05, 1.485], [2.42, 1.528], [3.42, 1.528], [3.425, 1.48]]), curva([[0.545, 0.66], [0.47, 0.74], [0.43, 0.8]]), curva([[4.02, 0.63], [4.16, 0.74], [4.29, 0.885]]));
  c.junta(lado(circulo(3.985, 1.03, 0.092), 0.3), 0.0024, 0.006); c.capo(curva([[-0.3, 0.075], [0, 0.075], [0.3, 0.09], [0.5, 0.16], [0.68, 0.34], [0.765, 0.52], [0.79, 0.8], [0.785, 1.2]]), 0.86);
  c.porton([[0.62, 1.53], [0.665, 1.45], [0.715, 1.18], [0.66, 1.165], [0.645, 0.88], [0.62, 0.735], [0.5, 0.718], [-0.3, 0.716]]);
  manija(o, forma, 2.17, 0.925); manija(o, forma, 3.24, 0.975); c.cerrar();

  espejo(o, [0.985, 1.13, 1.5], [0.105, 0.082, 0.07]); placa(o, [0, 0.545, toca.frente(0, 0.545) - 0.008], Math.PI); placa(o, [0, 0.985, toca.atras(0, 0.985) - 0.006], 0, -0.06);
  for (const s of [-1, 1]) { tubo(o, [[0.585 * s, toca.arriba(0.585, 1.98) + 0.004, 1.98], [0.59 * s, toca.arriba(0.59, 2.12) + 0.034, 2.12], [0.6 * s, toca.arriba(0.6, 3) + 0.036, 3], [0.59 * s, toca.arriba(0.59, 3.95) + 0.034, 3.95], [0.58 * s, toca.arriba(0.58, 4.1) + 0.004, 4.1]], 0.013, METAL, '#2a2b2e', 'uno', 8); bulto(o.opaca, bloque(0.6 * s, toca.arriba(0.6, 3) + 0.015, 3.02, 0.011, 0.018, 0.05, 0.008), [0.6 * s - 0.02, 1.4, 2.94], [0.6 * s + 0.02, 1.68, 3.1], 0.01, PLASTICO, '#2a2b2e'); }
  c.plumilla([-0.62, 1.145], [0.02, 1.2]); c.plumilla([0.03, 1.14], [0.6, 1.185]); c.plumilla([0.02, 1.215], [-0.36, 1.25], true);
  tubo(o, [[0, toca.arriba(0, 4.14), 4.14], [0, toca.arriba(0, 4.14) + 0.16, 4.25]], 0.0035, PLASTICO, '#17181a'); pieza(o.opaca, new THREE.CylinderGeometry(0.03, 0.03, 0.16, 18, 1, true).rotateX(Math.PI / 2), METAL, '#77797c', [-0.56, 0.262, 4.5]);
  cabina(o, { filas: [{ z: 2.28 }, { z: 3.08, ancha: true }, { z: 3.86, ancha: true }], piso: 0.42, cojin: 0.74, tablero: [1.42, 1.03], timon: [1.74, 1.0], ancho: 0.74 }); void serie;
  return o;
}
export default { id: 'familiar', nombre: 'Camioneta familiar', hacer: familiar, rin }; export type { P2 };
