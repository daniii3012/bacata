// El "amigo fiel": el cuatro de lámina plana, trompa inclinada y tres ventanas por lado que todavía sube a La Calera los domingos.
import * as THREE from 'three';
import { cabina, Carro, CAUCHO, cola, DIRECCIONAL, espejo, frente, LENTE, manija, METAL, PINTURA, placa, PLASTICO, reflector, STOP, tubo, type Medidas, type Rin } from '../auto.ts';
import { adentro, bloque, bulto, caja, contorno, curva, paso, pieza, type P2, type Punto } from '../taller.ts';

const L = 3.668;
const medidas: Medidas = {
  largo: L, ancho: 1.485, alto: 1.55, ejes: [0.66, 3.085], via: 0.63, llanta: { r: 0.29, ancho: 0.142, rin: 0.17 },
  cuerpo: curva([[0.35, 0.31], [0.17, 0.34], [0.125, 0.43], [0.118, 0.6], [0.128, 0.76], [0.165, 0.835], [0.28, 0.875], [0.6, 0.935], [0.95, 0.985], [1.2, 1.0], [2, 1.0], [3, 0.99], [3.4, 0.98], [3.5, 0.93], [3.55, 0.72], [3.568, 0.55], [3.545, 0.43], [3.4, 0.36], [2.8, 0.3], [1.5, 0.29]], true, 6),
  cabina: curva([[0.98, 0.88], [1.1, 0.995], [1.27, 1.21], [1.43, 1.41], [1.54, 1.468], [1.85, 1.503], [2.3, 1.512], [2.8, 1.495], [3.1, 1.46], [3.215, 1.41], [3.31, 1.25], [3.45, 0.98], [3.4, 0.86], [2.5, 0.84], [1.2, 0.84]], true, 6),
  planta: [[0.11, 0.6], [0.3, 0.665], [0.7, 0.7], [1.2, 0.712], [2.4, 0.718], [3.1, 0.712], [3.57, 0.665]], plantaCabina: [[0.98, 0.65], [1.4, 0.685], [2.2, 0.695], [2.9, 0.68], [3.45, 0.62]],
  costado: [[0.29, -0.03], [0.4, -0.006], [0.55, 0.004], [0.75, 0], [0.9, -0.014], [1.0, -0.03]], cierre: [[0.86, 0.004], [1, -0.008], [1.2, -0.045], [1.38, -0.09], [1.5, -0.15]],
  proa: 0.13, popa: 0.1, comba: 0.075, combaTecho: 0.045, panoramico: 0.1, luneta: 0.08, redondo: { cuerpo: 0.13, cabina: 0.11, union: 0.02 }, arco: { r: 0.335, labio: 0.014 },
  // La aleta delantera se marca sobre el capó y la cintura lleva un pliegue corrido.
  relieve: (z, y) => 0.006 * paso(0.9, 0.93, y) * paso(0.965, 0.935, y) * paso(1.15, 1.3, z) + 0.012 * paso(1.12, 0.9, z) * paso(0.2, 0.45, z) * paso(0.5, 0.62, y) * paso(0.9, 0.74, y),
};
const rin: Rin = { color: '#c3c2bb', fondo: '#55544f', plato: 0.03, tapa: '#c9cacb', dibujo: (r, a) => { const k = (Math.PI * 2) / 10, b = ((((a + k / 2) % k) + k) % k) - k / 2; return -(Math.hypot(b * r, (r - 0.124) / 0.8) - 0.0125); } };

export function amigo() {
  const c = new Carro(medidas), { o, forma, toca } = c, atras = cola(L), r = 0.045;
  c.costados([[[1.275, 1.022, 0.03], [1.5, 1.345, 0.05], [1.56, 1.378, r], [1.9, 1.385, r], [1.905, 1.018, 0.035]], [[2.015, 1.386, r], [2.585, 1.38, r], [2.6, 1.018, 0.035], [2.015, 1.018, 0.035]], [[2.715, 1.376, r], [2.97, 1.355, 0.055], [3.125, 1.045, 0.05], [3.09, 1.022, 0.03], [2.725, 1.02, 0.035]]]);
  c.vidrio(c.ver(adentro(contorno([[-1, 1.03], [0.575, 1.025, 0.07], [0.505, 1.4, 0.08], [-1, 1.418]])), (p) => p.nz < -0.25 && p.ny > 0.05 && p.z > 0.95 && p.z < 1.8 && p.y > 0.95), 0.02, '#17181a');
  c.vidrio(c.ver(adentro(contorno([[-1, 1.03], [0.475, 1.03, 0.07], [0.42, 1.36, 0.08], [-1, 1.368]])), (p) => p.nz > 0.3 && p.z > 3 && p.y > 0.95), 0.02, '#17181a');
  // Toma de aire negra delante del parabrisas.
  c.parche(c.planta(caja(0, 0.985, 0.3, 0.026, 0.012), 0.5), { fin: PLASTICO, color: '#131416', hondo: 0.008 });

  // Parrilla gris de una sola pieza con las farolas redondas adentro.
  const cara = adentro(contorno([[-1, 0.545], [0.55, 0.545, 0.06], [0.565, 0.79, 0.06], [-1, 0.8]])), parrilla = c.ver(cara, c.delante), aro = c.ver((x, y) => Math.hypot(x - 0.435, y - 0.672) - 0.094, c.delante);
  c.o.piel.cortar(aro); c.o.piel.cortar((p) => (parrilla(p) > 0.4 ? 0.5 : parrilla(p) + 0.018)); c.o.piel.cortar(parrilla);
  c.o.zonas.push({ en: (p) => aro(p) < 0, fin: PLASTICO, color: '#2b2c2e', hondo: 0.05 }, { en: (p) => parrilla(p) < -0.018, fin: PLASTICO, color: '#17181a', hondo: 0.024 }, { en: (p) => parrilla(p) < 0, fin: PLASTICO, color: '#8a8c8d', hondo: -0.006 });
  for (let y = 0.578; y < 0.775; y += 0.0215) { const x1 = Math.abs(y - 0.672) < 0.1 ? 0.435 - Math.sqrt(Math.max(0, 0.102 ** 2 - (y - 0.672) ** 2)) : 0.535; const p = Array.from({ length: 7 }, (_, i): [number, number, number] => { const x = -x1 + (i / 6) * x1 * 2; return [x, y, toca.frente(x, y) + 0.006]; }); tubo(o, p, 0.0062, PLASTICO, '#8a8c8d', 'uno', 4, 8); }
  reflector(o, forma, 0.435, 0.672, toca.frente(0.435, 0.672), 0.086, 0.026); { const z = toca.frente(0.435, 0.672); pieza(o.vidrio, new THREE.SphereGeometry(0.16, 20, 6, 0, Math.PI * 2, 0, 0.58).rotateX(-Math.PI / 2).translate(0, 0, 0.134), LENTE, '#f4f7f8', [0.435, 0.672, z + 0.004], [0, -0.06, 0], 'dos'); pieza(o.adorno, new THREE.TorusGeometry(0.091, 0.007, 6, 30), METAL, '#d3d6d8', [0.435, 0.672, z + 0.004], [0, -0.06, 0], 'dos'); }
  { const z = toca.frente(0, 0.672); pieza(o.adorno, new THREE.TorusGeometry(0.03, 0.006, 6, 20), METAL, '#d3d6d8', [0, 0.672, z - 0.006]); }
  c.parche((p) => (p.z < 0.6 && p.nz < 0.1 ? caja(0.6, 0.485, 0.075, 0.026, 0.012)(frente(p) - 0.118, p.y) : 0.5), { fin: DIRECCIONAL, color: '#d9771f', hondo: -0.007 });

  c.stop([[0.555, 0.52, 0.03], [0.555, 0.735, 0.03], [0.64, 0.75, 0.03], [0.65, 0.52, 0.03]].map(([a, b, d]) => [a + (L - 3.55) , b, d] as [number, number, number]), { ambar: (p) => 0.68 - p.y, cada: 0.05 });
  c.parche((p) => (Math.abs(p.nx) > 0.6 && p.z > 0.95 && p.z < 2.85 ? caja(1.885, 0.41, 0.83, 0.052, 0.012)(p.z, p.y) : 0.5), { fin: PLASTICO, color: '#77797a', hondo: -0.005 });
  c.puerta(curva([[1.2, 1.03], [1.17, 0.95], [1.165, 0.7], [1.15, 0.5], [1.1, 0.34]]), [[1.955, 1.41], [1.96, 0.34]], curva([[2.655, 1.405], [2.665, 1.0], [2.665, 0.85], [2.64, 0.7], [2.62, 0.5], [2.62, 0.34]]), [[1.1, 0.342], [2.62, 0.342]], curva([[1.2, 1.03], [1.47, 1.378], [1.58, 1.41], [2.6, 1.408], [2.655, 1.405]]));
  c.capo(curva([[-0.3, 0.2], [0, 0.2], [0.45, 0.215], [0.56, 0.27], [0.585, 0.5], [0.61, 0.98]]), 0.8); c.porton([[0.5, 1.45], [0.53, 1.36], [0.575, 1.0], [0.555, 0.8], [0.54, 0.52], [0.48, 0.47], [-0.3, 0.465]]);
  manija(o, forma, 1.86, 0.915, METAL, '#b9bcbe', 0.05); manija(o, forma, 2.56, 0.915, METAL, '#b9bcbe', 0.05); c.cerrar();

  // Bómperes de lámina con topes de caucho y canaleta del techo.
  const bomper = (delante: boolean, y: number) => { const s = delante ? 1 : -1, z0 = delante ? 0.028 : L - 0.028, f = (x: number, yy: number, z: number) => { const X = Math.abs(x), curva2 = z0 + s * (0.1 * (X / 0.7) ** 2 + Math.max(0, X - 0.62) * 1.4); return Math.max(Math.abs(z - curva2) - 0.017 - 0.012 * Math.cos(((yy - y) / 0.05) * 1.3), Math.abs(yy - y) - 0.052, X - 0.715); }; bulto(o.opaca, f, [-0.75, y - 0.08, Math.min(z0 - 0.05, z0 + s * 0.4)], [0.75, y + 0.08, Math.max(z0 + 0.05, z0 + s * 0.4)], 0.013, METAL, '#c2c5c7'); for (const k of [-0.34, 0.34]) bulto(o.opaca, bloque(k, y + 0.012, z0 + s * 0.022, 0.03, 0.085, 0.042, 0.018), [k - 0.05, y - 0.1, z0 - 0.06], [k + 0.05, y + 0.13, z0 + 0.09], 0.014, CAUCHO, '#1b1b1d'); };
  bomper(true, 0.4); bomper(false, 0.42);
  for (const s of [-1, 1]) tubo(o, [[1.17, 1.05], [1.48, 1.418], [1.7, 1.45], [2.4, 1.455], [2.95, 1.43], [3.13, 1.36]].map(([z, y]): [number, number, number] => [s * (toca.costado(y, z) + 0.004), y, z]), 0.0075, PINTURA, '#26272a', 'uno', 5, 26);
  placa(o, [0, 0.405, -0.005], Math.PI); placa(o, [0, 0.74, toca.atras(0, 0.74) + 0.006], 0, -0.08); espejo(o, [0.79, 1.02, 1.3], [0.07, 0.055, 0.03], PLASTICO, '#1a1b1d'); c.plumilla([-0.42, 1.04], [-0.02, 1.075]); c.plumilla([0.02, 1.04], [0.42, 1.07]);
  { const z = toca.atras(0, 0.885); pieza(o.adorno, new THREE.TorusGeometry(0.04, 0.007, 6, 14, Math.PI).rotateX(-0.5), METAL, '#b9bcbe', [0, 0.87, z + 0.01]); for (const s of [-1, 1]) pieza(o.adorno, new THREE.CylinderGeometry(0.012, 0.012, 0.09, 8).rotateZ(Math.PI / 2), PLASTICO, '#26272a', [s * 0.33, toca.arriba(0.33, 3.12) + 0.002, 3.12]); }
  pieza(o.opaca, new THREE.CylinderGeometry(0.019, 0.019, 0.3, 12, 1, true).rotateZ(Math.PI / 2 - 0.2), METAL, '#6d6a66', [-0.62, 0.3, 2.62]);
  cabina(o, { filas: [{ z: 1.98 }, { z: 2.76, ancha: true }], piso: 0.4, cojin: 0.66, tablero: [1.24, 0.9], timon: [1.5, 0.93], ancho: 0.6, tela: '#5b4634', plastico: '#2b2a28' }); void STOP; void atras;
  return o;
}
export default { id: 'amigo', nombre: 'Amigo fiel', hacer: amigo, rin }; export type { P2, Punto };
