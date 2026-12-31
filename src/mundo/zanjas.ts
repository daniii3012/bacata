// Vías hundidas: calzada, muro bajo, talud sembrado, brocal y baranda; y los puentes que les pasan por encima, con estribos pintados.
import * as THREE from 'three';
import { murals, type Farol } from '../arte/detalle.ts';
import type { Spot } from '../arte/arboles.ts';
import { groundMaterial } from '../arte/materia.ts';
import type { Collider } from './ciudad.ts';
import { calzada, desniveles, MURO, punto, type Desnivel, type Tablero, type Tramo } from './desniveles.ts';
import { CARA, lado, laderas, LOMO, rellenoEn } from './laderas.ts';
import { beam } from './lugares.ts';
import { Solid, tone } from './malla.ts';
import { Path, seeded, type Plan, type Point } from './plano.ts';
import { GROUND } from './tema.ts';

type RGB = [number, number, number];
type V3 = [number, number, number];
const M = { muro: '#b9b2a3', claro: '#cdc7b8', oscuro: '#8f897d', baranda: '#3f4a48', riel: '#66716d', talud: '#5f7340', acero: '#6d3b2c', luz: '#fff2cf' };
const oscurece = (c: RGB, k: number): RGB => [c[0] * k, c[1] * k, c[2] * k];

/** Mallas de suelo en rejilla: comparten vértices para que la luz pase suave. */
export class Tela {
  private p: number[] = []; private c: number[] = []; private i: number[] = [];
  grilla(filas: V3[][], color: (f: number, c: number) => RGB) {
    const base = this.p.length / 3, n = filas[0].length; filas.forEach((fila, f) => fila.forEach((v, k) => { this.p.push(v[0], v[2], -v[1]); this.c.push(...color(f, k)); }));
    const [a, b, d] = [filas[0][0], filas[0][n - 1], filas[1][0]], arriba = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]) > 0;
    for (let f = 0; f + 1 < filas.length; f++) for (let k = 0; k + 1 < n; k++) { const q = base + f * n + k, r = q + 1, s = q + n, t = s + 1; if (arriba) this.i.push(q, r, s, r, t, s); else this.i.push(q, s, r, r, s, t); }
  }
  get vacia() { return !this.i.length; }
  malla(capa: number, nombre: string) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); g.setIndex(this.i); g.computeVertexNormals(); const m = new THREE.Mesh(g, groundMaterial(capa)); m.receiveShadow = true; m.renderOrder = capa - 1; m.name = nombre; return m; }
}
/** Cuadros con imagen: murales y señales. */
class Laminas {
  private p: number[] = []; private u: number[] = []; private c: number[] = []; private i: number[] = [];
  /** Esquinas: abajo izquierda, abajo derecha, arriba derecha, arriba izquierda, vistas de frente. */
  pega(q: V3[], [u, v, w, h]: [number, number, number, number], luz: number) { const b = this.p.length / 3; for (const [x, y, z] of q) this.p.push(x, z, -y); this.u.push(u, v, u + w, v, u + w, v + h, u, v + h); for (let k = 0; k < 4; k++) this.c.push(luz, luz, luz); this.i.push(b, b + 1, b + 2, b, b + 2, b + 3); }
  malla(map: THREE.Texture, brillo: number, nombre: string) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); g.setIndex(this.i); g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map, vertexColors: true, side: THREE.DoubleSide, emissive: '#ffffff', emissiveMap: map, emissiveIntensity: brillo })); m.receiveShadow = true; m.name = nombre; return m; }
}
const SENALES = ['Centro|Monserrate', 'Aeropuerto|Occidente', 'Calle 100|Cerros', 'Calle 100|Autopista'];
function senales() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 1024; const g = c.getContext('2d')!;
  SENALES.forEach((s, i) => { const y = i * 256, [a, b] = s.split('|'); g.fillStyle = '#0f6a47'; g.fillRect(0, y, 1024, 256); g.strokeStyle = '#f3f1e6'; g.lineWidth = 9; g.beginPath(); g.roundRect(16, y + 16, 992, 224, 26); g.stroke(); g.fillStyle = '#f6f4ea'; g.textBaseline = 'middle'; g.textAlign = 'left'; g.font = '700 92px "Archivo Variable", "Archivo", sans-serif'; g.fillText(a, 64, y + 84, 700); g.font = '600 72px "Archivo Variable", "Archivo", sans-serif'; g.fillText(b, 64, y + 178, 700);
    g.save(); g.translate(890, y + 128); g.beginPath(); g.moveTo(0, -78); g.lineTo(56, -14); g.lineTo(20, -14); g.lineTo(20, 76); g.lineTo(-20, 76); g.lineTo(-20, -14); g.lineTo(-56, -14); g.closePath(); g.fill(); g.restore();
    for (let k = 0; k < 90; k++) { g.fillStyle = `rgba(30,26,20,${Math.random() * 0.1})`; g.fillRect(Math.random() * 1024, y + Math.random() * 256, 3, 10 + Math.random() * 60); } });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

export type Zanjas = { group: THREE.Group; faroles: Farol[]; matas: Spot[] };
export function zanjas(plan: Plan, fachada: THREE.Material, colliders: Collider[]): Zanjas {
  const group = new THREE.Group(), faroles: Farol[] = [], matas: Spot[] = [], next = seeded(2600), tren = plan.lines.find((l) => l.modo === 'tren'), riel = tren && new Path(tren.trazado!), t = plan.terrain, pintado = new Laminas(), verde = new Laminas(); let mural = 0;
  for (const z of desniveles(plan)) {
    const piso = new Tela(), marcas = new Tela(), pasto = new Tela(), arriba = new Tela(), obra = new Solid(), hierro = new Solid();
    const lugar = (r: Tramo, d: number, l: number): Point => { const p = punto(r.path, d); return [p.x + p.dy * l, p.y - p.dx * l]; };
    /** Cuánta luz del cielo llega abajo: poca bajo un puente, algo menos contra los muros. */
    const cielo = (x: number, y: number, h: number) => { let k = 1 - 0.13 * Math.min(1, h / 6); for (const p of z.tableros) { const n = p.path.nearest(x, y), q = punto(p.path, n.where), largo = n.where + (x - q.x) * q.dx + (y - q.y) * q.dy, lado = Math.abs((x - q.x) * q.dy - (y - q.y) * q.dx), m = Math.min(p.medio - lado, largo - p.de, p.a - largo); if (m > -4) k = Math.min(k, 1 - 0.58 * Math.min(1, (m + 4) / 7)); } return k; };
    const paso = (r: Tramo, desde = 0, hasta = r.path.length, cada = 2) => { const n = Math.max(1, Math.ceil((hasta - desde) / cada)), d = Array.from({ length: n + 1 }, (_, i) => desde + ((hasta - desde) * i) / n); return [...new Set([...d, ...r.path.at.filter((a) => a > desde && a < hasta)])].sort((a, b) => a - b); };
    const franja = (tela: Tela, r: Tramo, ds: number[], a: number, b: number, color: RGB, alza: number, n = 1) => { const filas = ds.map((d) => Array.from({ length: n + 1 }, (_, k): V3 => { const l = a + ((b - a) * k) / n; return [...lugar(r, d, l), z.rasante(r.desde + d) + alza]; })); tela.grilla(filas, (f, k) => { const [x, y] = filas[f][k]; return oscurece(color, cielo(x, y, z.hondo(r.desde + ds[f]))); }); };

    z.tramos.forEach((r, orden) => {
      const L = r.path.length, { inicio, carriles } = calzada(r.via), B = r.borde, todo = paso(r, orden ? -5 : -0.8, orden < z.tramos.length - 1 ? L + 5 : L + 0.8);
      // En una unión, el muro de la parte angosta no se mete en la calzada ancha.
      const invade = (x: number, y: number) => z.tramos.some((o) => { if (o === r || o.borde <= r.borde) return false; const n = o.path.nearest(x, y), p = punto(o.path, n.where), largo = n.where + (x - p.x) * p.dx + (y - p.y) * p.dy; return largo > 0.05 && largo < o.path.length - 0.05 && Math.abs((x - p.x) * p.dy - (y - p.y) * p.dx) < o.borde + 0.3; });
      franja(piso, r, todo, -B - 0.35, B + 0.35, tone(GROUND.avenue), orden ? 0.005 : 0.02, Math.ceil(B / 2));
      if (r.via.tipo === 'troncal') franja(marcas, r, paso(r), -7.6, 7.6, tone(GROUND.troncal), 0.03, 4);
      const raya = (l: number, ancho: number, color: string, corte?: [number, number]) => { if (!corte) franja(marcas, r, paso(r), l - ancho / 2, l + ancho / 2, tone(color), 0.05); else for (let d = 0; d < L - corte[0]; d += corte[0] + corte[1]) franja(marcas, r, [d, d + corte[0]], l - ancho / 2, l + ancho / 2, tone(color), 0.05); };
      for (const w of [-1, 1]) { raya(w * (B - 0.28), 0.14, GROUND.line); if (inicio) raya(w * (inicio + 0.18), 0.14, GROUND.yellow); for (let k = 1; k < carriles; k++) raya(w * (inicio + k * 3.3), 0.16, GROUND.line, [3.5, 6]); }
      if (!inicio) raya(0, 0.26, GROUND.yellow);
      // Separador: barrera baja con el lomo redondeado.
      if (inicio) for (const [de, a] of [[0, L]]) {
        const perfil: Point[] = [[-0.42, 0], [-0.36, 0.2], [-0.16, 0.34], [-0.11, 0.86], [0.11, 0.86], [0.16, 0.34], [0.36, 0.2], [0.42, 0]], ds = paso(r, de, a, 3), corte = (d: number) => perfil.map(([l, h]): V3 => [...lugar(r, d, l), z.rasante(r.desde + d) + h * Math.min(1, z.hondo(r.desde + d) / 0.8 + 0.25)]);
        for (let i = 1; i < ds.length; i++) { const p = corte(ds[i - 1]), q = corte(ds[i]), k = cielo(p[3][0], p[3][1], 0); for (let j = 1; j < perfil.length; j++) obra.quad([p[j - 1], q[j - 1], q[j], p[j]], tone(M.claro, k * (j === 4 ? 1.05 : 0.95))); }
        for (let i = 2; i < ds.length; i += 2) colliders.push({ ring: [lugar(r, ds[i - 2], -0.35), lugar(r, ds[i], -0.35), lugar(r, ds[i], 0.35), lugar(r, ds[i - 2], 0.35)], top: z.rasante(r.desde + ds[i - 1]) + 0.86 });
      }
      for (const w of [-1, 1]) {
        const ds = paso(r).filter((d) => !invade(...lugar(r, d, w * (B + 0.35)))), alto = (d: number) => z.hondo(r.desde + d), base = (d: number) => z.rasante(r.desde + d), en = (d: number, l: number, h: number): V3 => [...lugar(r, d, w * l), h], suelo = (d: number, l: number) => t.height(...lugar(r, d, w * l)), T = r.medio - 0.7, C = B + 0.35;
        // Talud: sube del muro al brocal con bultos de mata.
        const cols = 5, filas = ds.map((d) => { const g = suelo(d, T), pie = Math.min(g, base(d) + Math.min(alto(d), MURO)), bulto = Math.min(1, alto(d) / 3); return Array.from({ length: cols + 1 }, (_, k): V3 => { const u = k / cols, m = Math.sin(d * 0.9 + k * 2.1) * Math.cos(d * 0.37 + k) * 0.22 * bulto * Math.sin(u * Math.PI); return en(d, C + 0.35 + (T - C - 0.35) * u - m, pie - 0.02 + (g - pie) * u + 0.35 * bulto * Math.sin(u * Math.PI) + m * 0.6); }); });
        pasto.grilla(filas, (f, k) => { const [x, y] = filas[f][k]; return oscurece(tone(M.talud, 0.78 + 0.22 * (k / cols) + 0.1 * Math.sin(ds[f] * 0.23 + k)), cielo(x, y, alto(ds[f]) * (1 - k / cols))); });
        // Matas sembradas al desgaire, más tupidas junto al brocal y colgando del muro.
        for (let d = 3; d < L - 3; d += 0.9 + next() * 1.6) { const h = alto(d), u = next() < 0.3 ? 0.03 : 0.25 + 0.7 * Math.sqrt(next()), l = C + 0.35 + (T - C - 0.35) * u, [x, y] = lugar(r, d, w * l); if (h < 1.6 || z.tablero(x, y, 1.2)) continue; const pie = base(d) + Math.min(h, MURO), g = suelo(d, T); matas.push({ x, y, z: pie + (g - pie) * u + 0.1, size: (u < 0.1 ? 0.6 : 0.65 + next() * 0.75), kind: 'mata' }); }
        for (let i = 1; i < ds.length; i++) {
          const a = ds[i - 1], b = ds[i], p = (d: number) => base(d) + Math.min(alto(d), MURO), k = cielo(...lugar(r, (a + b) / 2, w * C), alto(a));
          obra.quad([en(a, C, base(a) - 0.3), en(b, C, base(b) - 0.3), en(b, C, p(b)), en(a, C, p(a))], tone(M.muro, k)); obra.quad([en(a, C, p(a)), en(b, C, p(b)), en(b, C + 0.4, p(b)), en(a, C + 0.4, p(a))], tone(M.claro, k));
          if (z.tablero(...lugar(r, (a + b) / 2, w * (T + 0.25)), -0.4)) continue;
          // Brocal del andén de arriba.
          const alza = (d: number) => 0.24 * Math.min(1, alto(d)), g = (d: number, l: number) => suelo(d, l);
          obra.quad([en(a, T, g(a, T) - 0.5), en(b, T, g(b, T) - 0.5), en(b, T, g(b, T) + alza(b)), en(a, T, g(a, T) + alza(a))], tone(M.muro)); obra.quad([en(a, T, g(a, T) + alza(a)), en(b, T, g(b, T) + alza(b)), en(b, T + 0.5, g(b, T) + alza(b)), en(a, T + 0.5, g(a, T) + alza(a))], tone(M.claro)); obra.quad([en(a, T + 0.5, g(a, T) - 0.4), en(b, T + 0.5, g(b, T) - 0.4), en(b, T + 0.5, g(b, T) + alza(b)), en(a, T + 0.5, g(a, T) + alza(a))], tone(M.muro));
        }
        // Baranda y choques, salvo donde entra un puente.
        for (let d = 0; d + 2 <= L + 0.01; d += 2) {
          const h = alto(d + 1), m = lugar(r, d + 1, w * (T + 0.25)); if (invade(...lugar(r, d + 1, w * C))) continue; if (h > 0.7) colliders.push({ ring: [lugar(r, d, w * C), lugar(r, d + 2, w * C), lugar(r, d + 2, w * (T - 0.05)), lugar(r, d, w * (T - 0.05))], top: t.height(...m) - 0.25 });
          if (h < 0.55 || z.tablero(...m, 0.1)) continue;
          const p = lugar(r, d, w * (T + 0.25)), q = lugar(r, d + 2, w * (T + 0.25)), zp = t.height(...p) + 0.24, zq = t.height(...q) + 0.24; barra(hierro, [...p, zp], [...q, zq]);
          colliders.push({ ring: [lugar(r, d, w * T), lugar(r, d + 2, w * T), lugar(r, d + 2, w * (T + 0.5)), lugar(r, d, w * (T + 0.5))], top: Math.max(zp, zq) + 1.05, base: Math.min(zp, zq) - 0.8 });
        }
      }
      // Donde la zanja cambia de ancho, un muro cierra el escalón.
      const otra = z.tramos[orden + 1]; if (otra && Math.abs(otra.medio - r.medio) > 0.5) { const ancha = otra.medio > r.medio ? otra : r, corta = ancha === r ? otra : r, d = ancha === r ? L : 0.02, base = z.rasante(ancha.desde + d); for (const w of [-1, 1]) {
        // Por fuera del quiebre queda una cuña abierta: la cierra un paño entre los dos muros.
        const P = lugar(r, L, w * (B + 0.35)), Q = lugar(otra, 0.02, w * (corta.borde + 0.35)), n = otra.path.nearest(...P); if (n.where < 0.05 || ancha === r) { obra.quad([[...P, base - 0.3], [...Q, base - 0.3], [...Q, t.height(...Q) - 0.3], [...P, t.height(...P) - 0.3]], tone(M.muro, 0.5)); colliders.push({ ring: [P, Q, lugar(otra, -0.4, w * (corta.borde + 1)), lugar(r, L, w * (B + 1))], top: t.height(...P) - 0.3 }); }
        for (let l = corta.borde + 0.35; l < ancha.medio - 0.2; l += 2) { const c = lugar(ancha, d, w * (l + 1)), k = corta.path.nearest(...c); if (k.distance < corta.borde + 0.3 && k.where < corta.path.length - 0.05 && k.where > 0.05) continue; const m = Math.min(l + 2, ancha.medio - 0.2), a = lugar(ancha, d, w * l), b = lugar(ancha, d, w * m); obra.quad([[...a, base - 0.3], [...b, base - 0.3], [...b, t.height(...b) - 0.3], [...a, t.height(...a) - 0.3]], tone(M.muro, 0.5)); colliders.push({ ring: [a, b, lugar(ancha, d + (ancha === r ? 0.4 : -0.4), w * m), lugar(ancha, d + (ancha === r ? 0.4 : -0.4), w * l)], top: t.height(...a) - 0.3 }); } } }
      // Postes dobles en el separador, lejos de los puentes.
      if (inicio) for (let d = 16; d < L - 6; d += 30) { const p = punto(r.path, d), base = z.rasante(r.desde + d); if (z.tablero(p.x, p.y, 5) || (riel && riel.nearest(p.x, p.y).distance < 4)) continue; const H = 9.2; beam(hierro, [p.x, p.y, base + 0.8], [p.x, p.y, base + H], 0.085, M.riel); for (const w of [-1, 1]) { const q = lugar(r, d, w * 2.3), m = lugar(r, d, w * 0.9); beam(hierro, [p.x, p.y, base + H - 0.7], [...m, base + H + 0.05], 0.05, M.riel); beam(hierro, [...m, base + H + 0.05], [...q, base + H + 0.12], 0.05, M.riel); caja(hierro, q, p.dx, p.dy, base + H + 0.02, 0.5, 0.17, 0.12, M.luz); faroles.push([q[0], base + H - 0.3, -q[1], 1, false]); } }
    });

    // Puentes --------------------------------------------------------------
    const fondo = (x: number, y: number) => { const u = z.ubica(x, y); return t.height(x, y) - (u ? z.grueso(u) : 1.5); };
    const tapado = (x: number, y: number, yo: Tablero, soloCalzada = false) => z.tableros.some((o) => { if (o === yo) return false; const n = o.path.nearest(x, y), q = punto(o.path, n.where), largo = n.where + (x - q.x) * q.dx + (y - q.y) * q.dy, lado = Math.abs((x - q.x) * q.dy - (y - q.y) * q.dx); return largo >= o.de - 0.05 && largo <= o.a + 0.05 && lado <= (soloCalzada ? Math.max(o.calzada, o.pie ? o.medio : 0) : o.medio); });
    for (const p of z.tableros) {
      const sobre = (d: number, l: number): Point => { const s = punto(p.path, d); return [s.x + s.dy * l, s.y - s.dx * l]; }, n = Math.ceil(p.a - p.de), k = Math.max(4, Math.ceil(p.medio)), D = (i: number) => p.de + ((p.a - p.de) * i) / n, W = (j: number) => -p.medio + (2 * p.medio * j) / k;
      // Por debajo: vientre arqueado, con las vigas marcadas.
      for (let i = 0; i < n; i++) for (let j = 0; j < k; j++) { const q = [[i, j], [i, j + 1], [i + 1, j + 1], [i + 1, j]].map(([a, b]): V3 => { const c = sobre(D(a), W(b)); return [...c, fondo(...c)]; }); obra.quad(q, tone(j % 2 ? M.muro : M.oscuro, 0.5)); }
      // Por encima: andén levantado a cada lado; en los propios, también la calzada.
      const losa = (a: number, b: number, color: RGB, alza: number) => { for (let i = 0; i < n; i++) { const medio = sobre((D(i) + D(i + 1)) / 2, (a + b) / 2); if (!p.pie && alza > 0.1) { const u = z.ubica(...sobre((D(i) + D(i + 1)) / 2, Math.sign(a + b) * (p.medio + 0.6))); if (!u || u.h < 0.3 || tapado(...medio, p, true)) continue; } const cols = Math.max(1, Math.ceil(Math.abs(b - a) / 3)), filas = [D(i), D(i + 1)].map((d) => Array.from({ length: cols + 1 }, (_, j): V3 => { const c = sobre(d, a + ((b - a) * j) / cols); return [...c, t.height(...c) + alza]; })); arriba.grilla(filas, () => color); if (alza > 0.1 && !p.pie) { const l = Math.abs(a) < Math.abs(b) ? a : b, u = sobre(D(i), l), v = sobre(D(i + 1), l); obra.quad([[...u, t.height(...u)], [...v, t.height(...v)], [...v, t.height(...v) + alza], [...u, t.height(...u) + alza]], tone(M.claro)); } } };
      if (p.pie) losa(-p.medio, p.medio, tone(p.propio ? GROUND.block : '#c2a184'), p.propio ? 0.16 : 0.025); else { losa(p.calzada, p.medio, tone(GROUND.block), 0.17); losa(-p.medio, -p.calzada, tone(GROUND.block), 0.17); }
      // Borde: solo donde al lado queda el vacío.
      const esquina: Point[] = [[p.de, -p.medio], [p.a, -p.medio], [p.a, p.medio], [p.de, p.medio]];
      esquina.forEach((e, i) => {
        const f = esquina[(i + 1) % 4], largo = Math.hypot(f[0] - e[0], f[1] - e[1]), m = Math.max(1, Math.round(largo / 1.6)), fuera: Point = i === 0 ? [0, -0.5] : i === 1 ? [0.5, 0] : i === 2 ? [0, 0.5] : [-0.5, 0];
        for (let q = 0; q < m; q++) {
          const a = q / m, b = (q + 1) / m, A = [e[0] + (f[0] - e[0]) * a, e[1] + (f[1] - e[1]) * a], F = [e[0] + (f[0] - e[0]) * b, e[1] + (f[1] - e[1]) * b], c: Point = [(A[0] + F[0]) / 2, (A[1] + F[1]) / 2], afuera = sobre(c[0] + fuera[0], c[1] + fuera[1]), u = z.ubica(...afuera);
          if (!u || u.h < 0.3 || Math.abs(u.lado) > u.tramo.medio - 0.3 || tapado(...afuera, p)) continue;
          const via = riel ? riel.nearest(...sobre(...c)).distance < 2.4 : false, P = sobre(A[0], A[1]), Q = sobre(F[0], F[1]), adentro = (v: number[]): Point => sobre(v[0] - fuera[0] * 0.6, v[1] - fuera[1] * 0.6), P1 = adentro(A), Q1 = adentro(F), zP = t.height(...P), zQ = t.height(...Q), alto = via ? -0.05 : 0.42;
          obra.quad([[...P, fondo(...P)], [...Q, fondo(...Q)], [...Q, zQ + alto], [...P, zP + alto]], tone(M.claro)); obra.quad([[...P, zP + alto], [...Q, zQ + alto], [...Q1, zQ + alto], [...P1, zP + alto]], tone(M.claro, 1.05)); obra.quad([[...P1, zP], [...Q1, zQ], [...Q1, zQ + alto], [...P1, zP + alto]], tone(M.muro));
          const mp: Point = [(P[0] + P1[0]) / 2, (P[1] + P1[1]) / 2], mq: Point = [(Q[0] + Q1[0]) / 2, (Q[1] + Q1[1]) / 2]; if (!via) barra(hierro, [...mp, zP + alto], [...mq, zQ + alto], 0.75);
          colliders.push({ ring: [P, Q, Q1, P1], top: Math.max(zP, zQ) + 1.15, base: Math.min(zP, zQ) - 1.8 });
        }
      });
    }
    // Estribos, columnas, luces y murales: se miran desde la calzada de abajo.
    for (const r of z.tramos) {
      const cubre = (d: number, l: number) => z.tablero(...lugar(r, d, l)), base = (d: number) => z.rasante(r.desde + d);
      for (const w of [-1, 1]) {
        const l = w * (r.borde + 0.32); let de = -1;
        for (let d = 0; d <= r.path.length + 0.01; d += 1) {
          const dentro = d < r.path.length && !!cubre(d, l) && z.hondo(r.desde + d) > 2; if (dentro && de < 0) de = d; if (dentro || de < 0) continue;
          const a = de, b = d - 1; de = -1; if (b - a < 2) continue; const cima = (e: number, m = l) => fondo(...lugar(r, e, m)) + 0.12;
          for (let e = a; e < b; e += 2) { const f = Math.min(b, e + 2), P = lugar(r, e, l), Q = lugar(r, f, l); obra.quad([[...P, base(e) - 0.2], [...Q, base(f) - 0.2], [...Q, cima(f)], [...P, cima(e)]], tone(M.muro, 0.62)); }
          for (const e of [a, b]) { const m = w * (r.medio - 0.2), P = lugar(r, e, l), Q = lugar(r, e, m); obra.quad([[...P, base(e) - 0.2], [...Q, base(e) - 0.2], [...Q, t.height(...Q) - 0.3], [...P, cima(e)]], tone(M.muro, 0.8)); }
          // El mural corre de punta a punta, en paños de hasta nueve metros.
          const paños = Math.max(1, Math.round((b - a - 0.8) / 8.5)), ancho = (b - a - 0.8) / paños;
          for (let q = 0; q < paños; q++) { const e = a + 0.4 + q * ancho, f = e + ancho, x = w * (r.borde + 0.27), P = lugar(r, e, x), Q = lugar(r, f, x), top = Math.min(cima(e, x), cima(f, x)) - 0.45, n = mural++ % 6, H = Math.min(top - Math.max(base(e), base(f)) - 0.55, ancho * 0.56), u: [number, number, number, number] = [(n % 2) / 2, 1 - (Math.floor(n / 2) + 1) / 3, 0.5, 1 / 3], izq = w < 0 ? [Q, f] as const : [P, e] as const, der = w < 0 ? [P, e] as const : [Q, f] as const; pintado.pega([[...izq[0], base(izq[1]) + 0.55], [...der[0], base(der[1]) + 0.55], [...der[0], base(der[1]) + 0.55 + H], [...izq[0], base(izq[1]) + 0.55 + H]], u, 0.8); }
          for (let e = a + 2.5; e < b - 1; e += 6) for (const x of [w * (r.borde * 0.55)]) { const P = lugar(r, e, x), p = punto(r.path, e), h = fondo(...P) - 0.08; caja(hierro, P, p.dx, p.dy, h - 0.1, 0.75, 0.1, 0.09, M.luz); faroles.push([P[0], h - 0.35, -P[1], 0.85, false]); }
        }
      }
      // Columnas al centro cuando la luz es grande.
      if (r.borde > 10) { let de = -1; for (let d = 0; d <= r.path.length + 0.01; d += 0.5) { const dentro = d < r.path.length && !!cubre(d, 0) && z.hondo(r.desde + d) > 2; if (dentro && de < 0) de = d; if (dentro || de < 0) continue; const a = de + 1.4, b = d - 1.9, n = Math.max(1, Math.round((b - a) / 5)); de = -1;
        for (let i = 0; i <= n; i++) { const e = a + ((b - a) * i) / n, p = punto(r.path, e), h = fondo(p.x, p.y), z0 = base(e), ring = (m: number): Point[] => Array.from({ length: 12 }, (_, g): Point => [p.x + Math.cos((g * Math.PI) / 6) * m, p.y + Math.sin((g * Math.PI) / 6) * m]); obra.walls(ring(0.5), z0 - 0.2, h - 0.7, tone(M.claro, 0.72)); const [lo, hi] = [ring(0.5), ring(0.95)]; for (let g = 0; g < 12; g++) { const j = (g + 1) % 12; obra.quad([[...lo[g], h - 0.7], [...lo[j], h - 0.7], [...hi[j], h + 0.1], [...hi[g], h + 0.1]], tone(M.muro, 0.62)); } colliders.push({ ring: ring(0.55), top: h - 0.2 }); } } }
    }
    // Si la carrilera va por el separador, pasa la zanja sobre vigas de acero.
    if (riel) { let de = -1; for (let d = 0; d <= riel.length; d += 1) { const s = riel.sample(d), u = z.ubica(s.x, s.y), dentro = !!u && u.h > 0.35; if (dentro && de < 0) de = d; if (dentro || de < 0) continue; const a = de - 1, b = d + 1; de = -1; ferreo(a, b); } }
    function ferreo(a: number, b: number) {
      const en = (d: number, l: number, h: number): V3 => { const s = riel!.sample(d); return [s.x + s.dy * l, s.y - s.dx * l, t.height(s.x, s.y) + h]; }, bajo = (d: number) => { const s = riel!.sample(d), u = z.ubica(s.x, s.y); return u ? z.rasante(u.s) - t.height(s.x, s.y) : 0; }, H = -1.15;
      for (let d = a; d < b; d += 2) { const e = Math.min(b, d + 2), fin = (o: number) => Math.max(H, bajo(o) - 0.2);
        for (const w of [-1, 1]) { obra.quad([en(d, w * 1.62, fin(d)), en(e, w * 1.62, fin(e)), en(e, w * 1.62, 0.1), en(d, w * 1.62, 0.1)], tone(M.acero)); for (const [h, g] of [[0.1, 0.2], [H + 0.08, 0.2]]) if (h > fin(d)) obra.quad([en(d, w * 1.55, h), en(e, w * 1.55, h), en(e, w * (1.62 + g), h), en(d, w * (1.62 + g), h)], tone(M.acero, 1.15)); beam(obra, en(d, w * 1.7, fin(d)), en(d, w * 1.7, 0.1), 0.05, M.acero); }
        obra.quad([en(d, -1.62, fin(d)), en(e, -1.62, fin(e)), en(e, 1.62, fin(e)), en(d, 1.62, fin(d))], tone(M.oscuro, 0.5));
        // Donde la rampa apenas baja, un muro macizo en lugar de pilas.
        if (bajo((d + e) / 2) > -3.4) for (const w of [-1, 1]) obra.quad([en(d, w * 1.1, bajo(d) - 0.2), en(e, w * 1.1, bajo(e) - 0.2), en(e, w * 1.1, fin(e) + 0.05), en(d, w * 1.1, fin(d) + 0.05)], tone(M.muro, 0.8)); }
      const n = Math.max(1, Math.round((b - a) / 13)); for (let i = 1; i < n; i++) { const d = a + ((b - a) * i) / n, s = riel!.sample(d), z0 = t.height(s.x, s.y) + bajo(d), top = t.height(s.x, s.y) + H; if (bajo(d) > -3.4) continue; const pila = (l: number, m: number): Point[] => ([[-l, -m], [l, -m], [l, m], [-l, m]] as Point[]).map(([o, q]) => [s.x + s.dy * o + s.dx * q, s.y - s.dx * o + s.dy * q]); obra.walls(pila(0.55, 0.75), z0 - 0.2, top - 0.5, tone(M.muro, 0.85)); obra.walls(pila(1.75, 0.85), top - 0.55, top, tone(M.claro, 0.8)); obra.cap(pila(1.75, 0.85), top - 0.55, tone(M.oscuro, 0.6)); colliders.push({ ring: pila(0.6, 0.8), top: top - 0.3 }); for (const w of [-1, 1]) { const q = en(d, w * 1.9, H - 0.25); caja(hierro, [q[0], q[1]], s.dx, s.dy, q[2], 0.5, 0.12, 0.1, M.luz); faroles.push([q[0], q[2] - 0.2, -q[1], 0.75, false]); } }
    }
    // Señales verdes en la frente de los puentes, para quien llega por debajo.
    for (const p of z.tableros) if (!p.pie && !p.propio) {
      const s = p.path.sample(Math.max(0, Math.min(p.path.length, (p.de + p.a) / 2))), u = z.ubica(s.x, s.y); if (!u) continue; const r = u.tramo, cien = z.fuente.id.startsWith('cien');
      for (const w of [-1, 1]) { // w = 1: va en el sentido del trazado y lee la cara de entrada.
        let d = u.s - r.desde; const l = w * (r.borde * 0.52); while (d > 0 && d < r.path.length && z.tablero(...lugar(r, d, l))) d -= w * 0.25; if (d <= 0 || d >= r.path.length || Math.abs(d - (u.s - r.desde)) > 40) continue;
        const c = lugar(r, d, l), g = t.height(...c), q = (o: number, h: number): V3 => [...lugar(r, d - w * 0.12, l + w * o), g + h], n = cien ? (w > 0 ? 2 : 3) : w > 0 ? 1 : 0;
        verde.pega([q(-2.7, -0.75), q(2.7, -0.75), q(2.7, 0.6), q(-2.7, 0.6)], [0, 1 - (n + 1) / 4, 1, 0.25], 1);
      }
    }
    for (const [tela, capa, nombre] of [[piso, 2, 'fondo'], [marcas, 5, 'marcas'], [pasto, 3, 'talud'], [arriba, 4, 'andén del puente']] as const) if (!tela.vacia) group.add(tela.malla(capa, `${nombre} ${z.fuente.id}`));
    for (const [s, nombre] of [[obra, 'obra'], [hierro, 'baranda']] as const) if (!s.empty) { const m = new THREE.Mesh(s.geometry(), fachada); m.castShadow = m.receiveShadow = true; m.name = `${nombre} ${z.fuente.id}`; group.add(m); }
  }
  if (desniveles(plan).length) group.add(pintado.malla(murals(), 0.03, 'murales de la 26'), verde.malla(senales(), 0.12, 'señales'));
  return { group, faroles, matas };
}
/** Tierra que aguantan los muros de ladera: sale del remate y se acuesta sobre el cerro, con el mismo verde de la loma. */
export function rellenos(plan: Plan) {
  const tela = new Tela(), t = plan.terrain; for (const v of laderas(plan).vias) for (const m of v.muros) { const n = 9, filas = m.map((c) => { const tras = t.height(...lado(v.path, c.d, CARA + LOMO)); return Array.from({ length: n + 1 }, (_, k): V3 => { const l = CARA + LOMO - 0.1 + (c.fondo + 0.1) * Math.pow(k / n, 1.25), p = lado(v.path, c.d, l), g = t.height(...p); return [...p, k === n ? g - 0.05 : rellenoEn(c, l, g, tras) + 0.12]; }); }); tela.grilla(filas, (f, k) => tone(GROUND.forest, 0.94 + 0.08 * Math.sin(m[f].d * 0.31 + k * 1.7) + (k < 2 ? 0.1 : 0))); }
  return tela.vacia ? undefined : tela.malla(4, 'relleno de ladera');
}
/** Baranda de tubo: parales cada dos metros y tres rieles. */
function barra(s: Solid, a: V3, b: V3, alto = 1) { beam(s, a, [a[0], a[1], a[2] + alto], 0.035, M.baranda); for (const k of [0.36, 0.68, 1]) beam(s, [a[0], a[1], a[2] + alto * k], [b[0], b[1], b[2] + alto * k], k === 1 ? 0.04 : 0.022, k === 1 ? M.riel : M.baranda); }
function caja(s: Solid, [x, y]: Point, dx: number, dy: number, z: number, largo: number, ancho: number, alto: number, color: string) { const e = ([[-1, -1], [1, -1], [1, 1], [-1, 1]] as Point[]).map(([a, b]): Point => [x + dx * a * largo + dy * b * ancho, y + dy * a * largo - dx * b * ancho]); s.walls(e, z, z + alto, tone(color)); s.cap(e, z + alto, tone(color)); s.cap(e, z, tone(color)); }
