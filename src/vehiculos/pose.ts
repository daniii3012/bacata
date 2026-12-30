// Postura: convierte un punto, un rumbo y las pendientes del suelo en la matriz de cada tramo.
import * as THREE from 'three';

const E = new THREE.Euler(0, 0, 0, 'YXZ'), Q = new THREE.Quaternion(), P = new THREE.Vector3(), U = new THREE.Vector3(1, 1, 1);
/** `x, y` en el plano, `z` la altura; el rumbo mide desde el norte hacia el oriente. */
export const postura = (m: THREE.Matrix4, x: number, y: number, z: number, rumbo: number, cabeceo = 0, ladeo = 0) => m.compose(P.set(x, z, -y), Q.setFromEuler(E.set(cabeceo, -rumbo, ladeo)), U);
export const vuelta = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));

/** Dónde queda cada tramo de un vehículo articulado que sigue un camino: los pasadores van sobre la vía. */
export function porLaVia(largos: number[], punto: (atras: number) => { x: number; y: number; z: number }) {
  let atras = 0; return largos.map((largo) => { const a = punto(atras), b = punto((atras += largo)), d = Math.hypot(a.x - b.x, a.y - b.y); return { x: a.x, y: a.y, z: a.z, rumbo: Math.atan2(a.x - b.x, a.y - b.y), cabeceo: Math.atan2(a.z - b.z, d || 1) }; });
}
