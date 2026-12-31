// Niebla: qué parte de la ciudad se conoce. Hay tres estados: tapado, visto de lejos desde un alto y recorrido de cerca.
import { inside, type Point, type Ring } from '../mundo/plano.ts';

const PASO = 32;
/** Cuánto se adelgaza la niebla según la distancia de la cámara al mapa: cerrada desde 5 km, tenue por debajo de 1 km. */
export const trasluce = (distancia: number) => { const u = Math.max(0, Math.min(1, (5000 - distancia) / 4000)); return u * u * (3 - 2 * u); };
const aTexto = (bits: Uint8Array) => { let s = ''; for (let i = 0; i < bits.length; i += 8) { let b = 0; for (let k = 0; k < 8; k++) if (bits[i + k]) b |= 1 << k; s += String.fromCharCode(b); } return btoa(s); };
const deTexto = (texto: string, bits: Uint8Array) => { const s = atob(texto); for (let i = 0; i < bits.length; i++) bits[i] = (s.charCodeAt(i >> 3) >> (i & 7)) & 1; };

export class Niebla {
  readonly x0: number; readonly y0: number; readonly columnas: number; readonly filas: number; readonly paso = PASO;
  readonly recorrido: Uint8Array; readonly visto: Uint8Array;
  /** Rojo, lo recorrido; verde, lo visto de lejos. Suavizado, listo para subir como textura. */
  readonly datos: Uint8Array;
  /** Cambia cada vez que se despeja algo. */ version = 0;
  private ciudad: Uint8Array; private total = 0;

  constructor(limites: [number, number, number, number], perimetros: Ring[]) {
    this.x0 = limites[0]; this.y0 = limites[1]; this.columnas = Math.ceil((limites[2] - limites[0]) / PASO); this.filas = Math.ceil((limites[3] - limites[1]) / PASO);
    const n = this.columnas * this.filas; this.recorrido = new Uint8Array(n); this.visto = new Uint8Array(n); this.datos = new Uint8Array(n * 2); this.ciudad = new Uint8Array(n);
    for (let i = 0; i < n; i++) { const p = this.centro(i); if (perimetros.some((r) => inside(p, r))) { this.ciudad[i] = 1; this.total++; } }
  }
  private centro(i: number): Point { return [this.x0 + ((i % this.columnas) + 0.5) * PASO, this.y0 + (Math.floor(i / this.columnas) + 0.5) * PASO]; }
  private indice(x: number, y: number) { const c = Math.floor((x - this.x0) / PASO), f = Math.floor((y - this.y0) / PASO); return c < 0 || f < 0 || c >= this.columnas || f >= this.filas ? -1 : f * this.columnas + c; }

  /** Despeja un círculo por donde se pasa. Devuelve cuántas celdas nuevas quedaron a la vista. */
  destapar(x: number, y: number, radio: number) {
    const r = Math.ceil(radio / PASO), c = Math.floor((x - this.x0) / PASO), f = Math.floor((y - this.y0) / PASO); let nuevas = 0;
    for (let j = Math.max(0, f - r); j <= Math.min(this.filas - 1, f + r); j++) for (let i = Math.max(0, c - r); i <= Math.min(this.columnas - 1, c + r); i++) { const k = j * this.columnas + i, p = this.centro(k); if (this.recorrido[k] || Math.hypot(p[0] - x, p[1] - y) > radio) continue; this.recorrido[k] = this.visto[k] = 1; nuevas++; }
    if (nuevas) this.suavizar(c - r - 1, f - r - 1, c + r + 1, f + r + 1); return nuevas;
  }
  /** Mira alrededor desde un alto y dibuja en boceto lo que no tapa ninguna loma. */
  otear(x: number, y: number, ojo: number, suelo: (x: number, y: number) => number, alcance = 2600) {
    let nuevas = 0; const rayos = Math.ceil((Math.PI * 2 * alcance) / PASO);
    for (let i = 0; i < rayos; i++) {
      const a = (i / rayos) * Math.PI * 2, s = Math.sin(a), c = Math.cos(a); let filo = -Infinity;
      for (let d = PASO; d <= alcance; d += PASO * 0.75) {
        const px = x + s * d, py = y + c * d, k = this.indice(px, py); if (k < 0) break; const z = suelo(px, py), techo = (z + 9 - ojo) / d; if (techo >= filo && !this.visto[k]) { this.visto[k] = 1; nuevas++; } filo = Math.max(filo, (z - ojo) / d);
      }
    }
    if (nuevas) this.suavizar(0, 0, this.columnas - 1, this.filas - 1); return nuevas;
  }
  private suavizar(c0: number, f0: number, c1: number, f1: number) {
    const { columnas: n, filas: m, datos } = this, capas = [this.recorrido, this.visto];
    for (let f = Math.max(0, f0); f <= Math.min(m - 1, f1); f++) for (let c = Math.max(0, c0); c <= Math.min(n - 1, c1); c++) for (let q = 0; q < 2; q++) {
      let s = 0; for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const x = c + i, y = f + j; if (x < 0 || y < 0 || x >= n || y >= m) continue; if (capas[q][y * n + x]) s += (2 - Math.abs(i)) * (2 - Math.abs(j)); } datos[(f * n + c) * 2 + q] = (s / 16) * 255;
    }
    this.version++;
  }
  /** 0, tapado; 1, visto de lejos; 2, recorrido. */
  sabe(x: number, y: number): 0 | 1 | 2 { const k = this.indice(x, y); return k < 0 ? 0 : this.recorrido[k] ? 2 : this.visto[k] ? 1 : 0; }
  /** Qué parte de la ciudad se ha recorrido, de 0 a 1. */
  parte() { let n = 0; for (let i = 0; i < this.ciudad.length; i++) if (this.ciudad[i] && this.recorrido[i]) n++; return n / Math.max(1, this.total); }
  guardar() { return `${this.columnas}x${this.filas}:${aTexto(this.recorrido)}:${aTexto(this.visto)}`; }
  /** Retoma una partida guardada; si es de un plano de otro tamaño, empieza de nuevo. */
  retomar(texto: string | null) {
    const [medida, a, b] = (texto ?? '').split(':'); if (medida !== `${this.columnas}x${this.filas}` || !a || !b) return false;
    try { deTexto(a, this.recorrido); deTexto(b, this.visto); } catch { this.recorrido.fill(0); this.visto.fill(0); return false; } this.suavizar(0, 0, this.columnas - 1, this.filas - 1); return true;
  }
}
