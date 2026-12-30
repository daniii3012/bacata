// Catálogo de medios de transporte. Cifras en metros y segundos; el modelo es una volumetría provisional.
import * as THREE from 'three';
import { tone } from '../mundo/malla.ts';

export type Vehicle = {
  id: string; nombre: string; frase: string;
  /** `libre` se maneja por cualquier calle; `riel` sigue su línea. */
  manejo: 'pie' | 'libre' | 'riel';
  top: number; power: number; brake: number; wheelbase: number; steer: number; radius: number; climb: number; offroad: number;
  camera: [number, number]; trailer?: number;
  build: () => THREE.Group;
};

type Part = { geometry: THREE.BufferGeometry; color: string; at?: [number, number, number]; spin?: [number, number, number] };
const material = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });
function parts(list: Part[]) {
  const group = new THREE.Group();
  for (const { geometry, color, at = [0, 0, 0], spin } of list) {
    const g = geometry.index ? geometry.toNonIndexed() : geometry, c = tone(color), n = g.attributes.position.count;
    g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(Array.from({ length: n * 3 }, (_, i) => c[i % 3])), 3));
    const mesh = new THREE.Mesh(g, material); mesh.position.fromArray(at); if (spin) mesh.rotation.set(spin[0], spin[1], spin[2]); mesh.castShadow = true; group.add(mesh);
  }
  return group;
}
const box = (w: number, h: number, d: number) => new THREE.BoxGeometry(w, h, d);
const wheel = (r: number, w: number): THREE.BufferGeometry => { const g = new THREE.CylinderGeometry(r, r, w, 12); g.rotateZ(Math.PI / 2); return g; };
const wheels = (r: number, w: number, x: number, zs: number[]): Part[] => zs.flatMap((z) => [-x, x].map((s) => ({ geometry: wheel(r, w), color: '#26272b', at: [s, r, z] as [number, number, number] })));

export const person = (shirt = '#c5362c') => { const g = parts([
  { geometry: box(0.46, 0.62, 0.26), color: shirt, at: [0, 1.12, 0] }, { geometry: new THREE.IcosahedronGeometry(0.17, 1), color: '#b98360', at: [0, 1.62, 0] }, { geometry: box(0.4, 0.14, 0.36), color: '#2f3a4a', at: [0, 1.74, 0.02] },
  { geometry: box(0.34, 0.3, 0.16), color: '#e7b73a', at: [0, 1.18, 0.2] },
]); for (const s of [-1, 1]) { const leg = parts([{ geometry: box(0.17, 0.82, 0.2), color: '#33475c', at: [0, -0.41, 0] }]); leg.position.set(s * 0.12, 0.82, 0); leg.name = s < 0 ? 'izquierda' : 'derecha'; g.add(leg); } return g; };
/** Frente hacia −z, como la cámara de three. */
const rider = (y: number, z: number, shirt: string) => [{ geometry: box(0.42, 0.62, 0.3), color: shirt, at: [0, y + 0.5, z] as [number, number, number], spin: [-0.35, 0, 0] as [number, number, number] }, { geometry: new THREE.IcosahedronGeometry(0.19, 1), color: '#e8e2d2', at: [0, y + 0.98, z - 0.2] as [number, number, number] }, { geometry: box(0.4, 0.2, 0.6), color: '#33475c', at: [0, y + 0.14, z - 0.12] as [number, number, number] }];
const sedan = (body: string, roof = body) => parts([{ geometry: box(1.78, 0.62, 4.1), color: body, at: [0, 0.66, 0] }, { geometry: box(1.56, 0.56, 2.1), color: '#2c3942', at: [0, 1.2, 0.16] }, { geometry: box(1.5, 0.1, 1.8), color: roof, at: [0, 1.5, 0.16] }, { geometry: box(1.5, 0.12, 0.06), color: '#fff3cf', at: [0, 0.74, -2.06] }, { geometry: box(1.5, 0.12, 0.06), color: '#d2362a', at: [0, 0.76, 2.06] }, ...wheels(0.33, 0.24, 0.8, [-1.3, 1.3])]);
const taxi = () => { const g = sedan('#f2c230'); g.add(parts([{ geometry: box(0.6, 0.2, 0.26), color: '#f7f3e6', at: [0, 1.64, 0.1] }, { geometry: box(1.8, 0.16, 0.9), color: '#3a3a3c', at: [0, 0.62, 0.2] }])); return g; };
const busBody = (length: number, color: string, band: string, front = true) => parts([{ geometry: box(2.5, 2.5, length), color, at: [0, 1.75, 0] }, { geometry: box(2.54, 0.86, length - 0.7), color: '#26323a', at: [0, 2.05, 0] }, { geometry: box(2.56, 0.26, length), color: band, at: [0, 1.36, 0] }, ...(front ? [{ geometry: box(2.2, 1.1, 0.08), color: '#26323a', at: [0, 2.05, -length / 2 - 0.02] as [number, number, number] }, { geometry: box(2, 0.16, 0.08), color: '#fff3cf', at: [0, 0.84, -length / 2 - 0.02] as [number, number, number] }] : []), { geometry: box(2, 0.3, length * 0.4), color: '#e8e4da', at: [0, 3.12, 0] }, ...wheels(0.48, 0.3, 1.08, [-length * 0.34, length * 0.34])]);
export const cabin = (color = '#c5362c') => parts([{ geometry: box(2, 2.1, 2.2), color, at: [0, -3.2, 0] }, { geometry: box(2.06, 1, 1.7), color: '#7f9aa8', at: [0, -2.9, 0] }, { geometry: box(0.14, 2.2, 0.14), color: '#3a3d42', at: [0, -1.1, 0] }]);
const tram = (color: string, length: number) => parts([{ geometry: box(2.3, 2.5, length), color, at: [0, 1.9, 0] }, { geometry: box(2.34, 0.9, length - 0.8), color: '#2b3a42', at: [0, 2.3, 0] }, { geometry: box(2.5, 0.2, length + 0.4), color: '#e8e2d2', at: [0, 3.2, 0] }, ...wheels(0.4, 0.2, 0.8, [-length * 0.32, length * 0.32])]);
const train = () => { const g = parts([{ geometry: box(2.4, 1.2, 7.6), color: '#2f3b36', at: [0, 1.5, 0.6] }, { geometry: new THREE.CylinderGeometry(0.95, 0.95, 5.4, 12).rotateX(Math.PI / 2) as THREE.BufferGeometry, color: '#26302d', at: [0, 2.4, -1.4] }, { geometry: box(2.4, 2.2, 2.4), color: '#8d2f27', at: [0, 3, 2.8] }, { geometry: new THREE.CylinderGeometry(0.28, 0.2, 1.4, 8), color: '#1f2523', at: [0, 3.8, -3.2] }, ...wheels(0.6, 0.2, 0.9, [-2.6, -1, 0.6, 2.6])]); for (let i = 1; i <= 3; i++) { const wagon = tram('#8d2f27', 11); wagon.name = 'vagon'; wagon.position.z = 12.4 * i - 1; g.add(wagon); } return g; };
/** Vagón del metro: rojo con amarillo, 22,3 m × 2,90 × 3,90; la punta inclinada recuerda al águila del escudo. */
const metroCar = (nose: -1 | 0 | 1) => {
  const half = 11, w = 1.45, h = 3.62, side: [number, number][] = [[-w * 0.94, 0.55], [-w, 1.1], [-w, 2.7], [-w * 0.9, 3.3], [-w * 0.62, h], [w * 0.62, h], [w * 0.9, 3.3], [w, 2.7], [w, 1.1], [w * 0.94, 0.55]];
  const shape = new THREE.Shape(side.map(([x, y]) => new THREE.Vector2(x, y))), hull = new THREE.ExtrudeGeometry(shape, { depth: half * 2, bevelEnabled: false, steps: 12 }); hull.translate(0, 0, -half);
  if (nose) { const p = hull.attributes.position; for (let i = 0; i < p.count; i++) { const z = p.getZ(i) * -nose, k = Math.max(0, (z - half + 3.7) / 3.7), y = p.getY(i); if (k > 0) { p.setX(i, p.getX(i) * (1 - 0.34 * k * k)); p.setZ(i, p.getZ(i) + nose * Math.max(0, y - 1.5) * k * 0.95); if (y > 3) p.setY(i, y - 0.5 * k * k); } } hull.computeVertexNormals(); }
  const list: Part[] = [{ geometry: hull, color: '#b3231f' }, { geometry: box(2.94, 0.95, 19.4), color: '#1d262b', at: [0, 2.25, -nose * -0.6] }, { geometry: box(2.95, 0.16, 20.4), color: '#e8b02c', at: [0, 1.4, -nose * -0.4] }, { geometry: box(2.2, 0.5, 18), color: '#3b3f43', at: [0, 0.36, 0] }, { geometry: box(1.9, 0.3, 14), color: '#c9ccca', at: [0, 3.72, 0] }];
  for (let i = -2; i <= 2; i++) list.push({ geometry: box(2.97, 2.05, 1.5), color: '#c8352d', at: [0, 1.75, i * 4.3] }, { geometry: box(2.99, 1, 1.1), color: '#26333a', at: [0, 2.2, i * 4.3] });
  if (nose) list.push({ geometry: box(1.5, 0.95, 0.1), color: '#12181c', at: [0, 2.35, nose * 10.1], spin: [nose * -0.72, 0, 0] }, { geometry: box(1.7, 0.1, 0.1), color: '#fff6d8', at: [0, 1.35, nose * 11.02] });
  return parts(list);
};
const metroTrain = () => { const g = new THREE.Group(); g.add(metroCar(-1)); for (let i = 1; i < 6; i++) { const car = metroCar(i === 5 ? 1 : 0); car.name = 'vagon'; car.position.z = i * 22.3; g.add(car); } return g; };
export const articulated = () => { const g = new THREE.Group(); g.add(busBody(10.4, '#c5281f', '#e8b93a')); const tail = busBody(7.6, '#c5281f', '#e8b93a', false); tail.position.z = 4.4; tail.name = 'remolque-cuerpo'; const hinge = new THREE.Group(); hinge.name = 'remolque'; hinge.position.z = 5.3; hinge.add(tail); g.add(hinge); return g; };

export const VEHICLES: Vehicle[] = [
  { id: 'pie', nombre: 'A pie', frase: 'Entra a todas partes', manejo: 'pie', top: 5.2, power: 18, brake: 24, wheelbase: 1, steer: 3, radius: 0.45, climb: 0.95, offroad: 1, camera: [5.2, 2.5], build: () => person() },
  { id: 'bici', nombre: 'Bicicleta', frase: 'Vuela en bajada y se cuela por los parques', manejo: 'libre', top: 9.5, power: 3.6, brake: 9, wheelbase: 1.1, steer: 0.62, radius: 0.6, climb: 0.5, offroad: 0.72, camera: [6, 2.7], build: () => parts([...[-0.55, 0.55].map((z) => ({ geometry: new THREE.TorusGeometry(0.33, 0.035, 6, 16).rotateY(Math.PI / 2) as THREE.BufferGeometry, color: '#26272b', at: [0, 0.35, z] as [number, number, number] })), { geometry: box(0.06, 0.08, 0.9), color: '#2a9d8f', at: [0, 0.68, 0] }, { geometry: box(0.5, 0.05, 0.05), color: '#26272b', at: [0, 1.02, -0.46] }, ...rider(0.72, 0.2, '#e7b73a')]) },
  { id: 'moto', nombre: 'Moto', frase: 'La más ágil entre el trancón', manejo: 'libre', top: 25, power: 7.5, brake: 14, wheelbase: 1.35, steer: 0.5, radius: 0.7, climb: 0.55, offroad: 0.5, camera: [7, 2.9], build: () => parts([...[-0.68, 0.68].map((z) => ({ geometry: wheel(0.32, 0.14), color: '#26272b', at: [0, 0.32, z] as [number, number, number] })), { geometry: box(0.34, 0.42, 1.1), color: '#c5362c', at: [0, 0.68, 0] }, { geometry: box(0.7, 0.06, 0.06), color: '#26272b', at: [0, 1.06, -0.5] }, ...rider(0.84, 0.22, '#3b4a5c')]) },
  { id: 'carro', nombre: 'Carro', frase: 'Cómodo para cruzar la ciudad', manejo: 'libre', top: 27, power: 6, brake: 13, wheelbase: 2.6, steer: 0.56, radius: 1.15, climb: 0.42, offroad: 0.42, camera: [9, 3.6], build: () => sedan('#2f6fb2', '#285f99') },
  { id: 'taxi', nombre: 'Taxi', frase: 'Amarillo, terco y conoce los atajos', manejo: 'libre', top: 26, power: 6.4, brake: 13, wheelbase: 2.5, steer: 0.6, radius: 1.1, climb: 0.42, offroad: 0.42, camera: [8.6, 3.5], build: taxi },
  { id: 'buseta', nombre: 'Buseta', frase: 'Pesada, colorida y con tablero de rutas', manejo: 'libre', top: 18, power: 3.2, brake: 8, wheelbase: 4.4, steer: 0.62, radius: 1.5, climb: 0.32, offroad: 0.3, camera: [13, 5.2], build: () => { const g = busBody(7.4, '#e9e2d0', '#2a7f62'); g.add(parts([{ geometry: box(1.5, 0.5, 0.1), color: '#e7b73a', at: [0, 2.9, -3.76] }])); return g; } },
  { id: 'transmilenio', nombre: 'TransMilenio', frase: 'Dieciocho metros con carril propio', manejo: 'libre', top: 18.5, power: 2.6, brake: 7, wheelbase: 6, steer: 0.68, radius: 1.6, climb: 0.26, offroad: 0.2, camera: [19, 7], trailer: 7.4, build: articulated },
  { id: 'cable', nombre: 'TransMiCable', frase: 'Por encima de los tejados de la loma', manejo: 'riel', top: 7, power: 2.5, brake: 5, wheelbase: 1, steer: 0, radius: 1, climb: 9, offroad: 1, camera: [11, 1.5], build: () => cabin() },
  { id: 'metro', nombre: 'Metro', frase: 'En pruebas: sin pasajeros y con la obra al frente', manejo: 'riel', top: 22, power: 1.5, brake: 3.4, wheelbase: 1, steer: 0, radius: 1.4, climb: 9, offroad: 1, camera: [30, 10], build: metroTrain },
  { id: 'funicular', nombre: 'Funicular', frase: 'Directo al santuario', manejo: 'riel', top: 7, power: 2.5, brake: 5, wheelbase: 1, steer: 0, radius: 1, climb: 9, offroad: 1, camera: [13, 5], build: () => tram('#b5573a', 7) },
  { id: 'tren', nombre: 'Tren de la Sabana', frase: 'Humo, pito y carrilera', manejo: 'riel', top: 14, power: 1.6, brake: 4, wheelbase: 1, steer: 0, radius: 1.4, climb: 9, offroad: 1, camera: [24, 9], build: train },
];
export const trafficModels = { carro: ['#d9d6cc', '#7c868c', '#2f4a68', '#8f2f2a', '#3c3f44'].map((c) => () => sedan(c)), taxi, bus: () => busBody(9, '#2f6fb2', '#e8e4da'), articulated };
export { parts, busBody };
