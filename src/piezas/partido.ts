// El partido del estadio puesto en la cancha: los jugadores, el juez, el balón y el tablero. Quien camina por ahí también puede patear.
import * as THREE from 'three';
import { air } from '../arte/aire.ts';
import { People, type Quien } from '../arte/gente.ts';
import { Juego } from '../calle/juego.ts';
import type { Sitio } from '../mundo/hito.ts';
import { fiesta } from './pintura.ts';

const UNIFORMES = { azul: { arriba: '#2b55a8', abajo: '#f1efe8', extra: '#f1efe8', medias: '#2b55a8' }, rojo: { arriba: '#c0332e', abajo: '#f1efe8', extra: '#f1efe8', medias: '#c0332e' }, arco: { arriba: '#d9c02c', abajo: '#26262a', extra: '#26262a', medias: '#d9c02c' }, juez: { arriba: '#2f8a6a', abajo: '#26262a', extra: '#f1efe8', medias: '#26262a' } };
/** El partido puesto en el estadio: los jugadores, el juez, el balón y el tablero. */
export class Partido {
  readonly grupo = new THREE.Group(); readonly juego: Juego; private equipos: [People, People]; private arqueros: People; private juez: People; private balon: THREE.Mesh; private lienzo: OffscreenCanvasRenderingContext2D; private tabla: THREE.CanvasTexture; private juezEn = { x: 4, f: -6, fase: 0, rumbo: 0, brio: 0 }; private antes = ''; private van = 0; private foco = { value: 0 }; private yo: [number, number] = [0, 0]; private m = new THREE.Matrix4(); private q = new THREE.Quaternion(); private v = new THREE.Vector3(); private uno = new THREE.Vector3(); private eje = new THREE.Vector3(0, 1, 0); private rueda = new THREE.Quaternion();
  constructor(private s: Sitio, balon: THREE.BufferGeometry, material: THREE.Material, azar: () => number, pantalla: THREE.Matrix4, tamano: [number, number], quien: Quien = 'hincha') {
    this.juego = new Juego(azar); const de = (n: number, { medias, ...pinta }: (typeof UNIFORMES)['azul']) => new People(quien, n, { nivel: 'b', pinta, medias, foco: this.foco }); this.equipos = [de(10, UNIFORMES.azul), de(10, UNIFORMES.rojo)]; this.arqueros = de(2, UNIFORMES.arco); this.juez = de(1, UNIFORMES.juez); this.balon = new THREE.Mesh(balon, material); this.balon.castShadow = true; this.grupo.name = 'partido'; this.grupo.add(this.equipos[0].mesh, this.equipos[1].mesh, this.arqueros.mesh, this.juez.mesh, this.balon);
    const c = new OffscreenCanvas(512, 256); this.lienzo = c.getContext('2d')!; this.tabla = new THREE.CanvasTexture(c as unknown as HTMLCanvasElement); this.tabla.colorSpace = THREE.SRGBColorSpace; this.tabla.anisotropy = 4; const p = new THREE.Mesh(new THREE.PlaneGeometry(...tamano), new THREE.MeshBasicMaterial({ map: this.tabla, toneMapped: false })); p.applyMatrix4(pantalla); p.name = 'tablero'; this.grupo.add(p); this.pintar(); this.poner(0);
  }
  private pintar() {
    const [a, b] = this.juego.goles, t = Math.floor(this.juego.reloj / 2) % 90, dice = this.juego.festejo > 0 ? 'gol' : `${a}-${b}-${t}`; if (dice === this.antes) return; this.antes = dice; const g = this.lienzo; g.fillStyle = '#0d1016'; g.fillRect(0, 0, 512, 256); g.textAlign = 'center'; g.textBaseline = 'middle';
    if (dice === 'gol') { g.fillStyle = '#f2c230'; g.fillRect(0, 0, 512, 256); g.fillStyle = '#14161c'; g.font = '900 150px Archivo, Arial Black, sans-serif'; g.fillText('¡GOL!', 256, 136); }
    else { g.fillStyle = '#2b55a8'; g.fillRect(14, 62, 232, 132); g.fillStyle = '#c0332e'; g.fillRect(266, 62, 232, 132); g.fillStyle = '#f5f2e8'; g.font = '800 112px Archivo, Arial, sans-serif'; g.fillText(String(a), 130, 134); g.fillText(String(b), 382, 134); g.font = '700 30px Archivo, Arial, sans-serif'; g.fillText('CLÁSICO CAPITALINO', 256, 32); g.fillStyle = '#f2c230'; g.fillText(`${String(t).padStart(2, '0')}′   BACATÁ`, 256, 224); }
    this.tabla.needsUpdate = true;
  }
  private poner(dt: number) {
    const { s, juego } = this, n = [0, 0], J = this.juezEn, b = juego.bola, planta = (x: number, f: number, z: number) => { const p = s.punto(x, f); return this.v.set(p[0], s.z + z, -p[1]); }, gira = (rumbo: number) => { const dx = s.U[0] * Math.sin(rumbo) + s.F[0] * Math.cos(rumbo), dy = s.U[1] * Math.sin(rumbo) + s.F[1] * Math.cos(rumbo); return this.q.setFromAxisAngle(this.eje, -Math.atan2(dx, dy)); };
    juego.quienes.forEach((q) => { const p = q.arquero ? this.arqueros : this.equipos[q.eq], i = q.arquero ? q.eq : n[q.eq]++; this.m.compose(planta(q.x, q.f, 0), gira(q.rumbo), this.uno.setScalar(0.96 + q.suerte * 0.09)); p.mesh.setMatrixAt(i, this.m); p.step(i, q.fase, q.brio, undefined, q.suerte); });
    { const tx = b.x - Math.sign(b.x || 1) * 7, tf = b.f * 0.7 - 6, dx = tx - J.x, df = tf - J.f, d = Math.hypot(dx, df), v = Math.min(4, Math.max(0, d - 2)); if (d > 0.1) { J.x += (dx / d) * v * dt; J.f += (df / d) * v * dt; } const mira = v > 0.8 ? Math.atan2(dx, df) : Math.atan2(b.x - J.x, b.f - J.f); J.rumbo += Math.atan2(Math.sin(mira - J.rumbo), Math.cos(mira - J.rumbo)) * Math.min(1, dt * 5); J.fase += v * dt * 2.5; J.brio += (Math.min(1.5, v * 0.46) - J.brio) * Math.min(1, dt * 5); this.m.compose(planta(J.x, J.f, 0), gira(J.rumbo), this.uno.setScalar(1)); this.juez.mesh.setMatrixAt(0, this.m); this.juez.step(0, J.fase, J.brio, undefined, 0.3); }
    for (const p of [...this.equipos, this.arqueros, this.juez]) p.mesh.instanceMatrix.needsUpdate = true;
    this.balon.position.copy(planta(b.x, b.f, b.z)); const wx = s.U[0] * b.vx + s.F[0] * b.vf, wy = s.U[1] * b.vx + s.F[1] * b.vf, v = Math.hypot(wx, wy); if (v > 0.05) { this.rueda.setFromAxisAngle(this.v.set(-wy / v, 0, -wx / v).normalize(), (v * dt) / 0.11); this.balon.quaternion.premultiply(this.rueda); }
  }
  /** `x`, `y`: dónde va quien juega. El partido se detiene cuando nadie lo puede ver. */
  mover(dt: number, x: number, y: number) {
    const [lx, lf] = this.s.local([x, y]), lejos = Math.hypot(lx, lf) > 260; this.grupo.visible = !lejos; fiesta.value = Math.max(0, fiesta.value - dt / 9); if (lejos || !dt) return; const d = Math.min(dt, 0.1);
    if (Math.abs(lx) < 50 && Math.abs(lf) < 34) this.juego.entrometido(lx, lf, (lx - this.yo[0]) / d, (lf - this.yo[1]) / d); this.yo = [lx, lf]; for (let t = d; t > 0; t -= 0.034) this.juego.avanzar(Math.min(t, 0.034)); this.poner(d); this.pintar(); this.foco.value = air.uNight.value * 0.95; const van = this.juego.goles[0] + this.juego.goles[1]; if (van > this.van) { this.van = van; fiesta.value = 1; }
  }
}
