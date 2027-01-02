// Detalle cercano: lo que se ve cuando se camina. Se arma por edificio y por manzana, solo alrededor de quien juega.
import * as THREE from 'three';
import { air, dress } from './aire.ts';
import { bodywork, GLASS, LAMP, MATTE, METAL, PAINT, Shell } from './carroceria.ts';
import { OPENINGS } from './materia.ts';
import { losa, type SolidWorld } from '../calle/mundo-solido.ts';
import { merge } from '../calle/transito.ts';
import { traits } from '../mundo/rasgos.ts';
import { ambulantes } from '../mundo/ambulantes.ts';
import { vecindario } from '../mundo/barrio.ts';
import { placeWalls } from '../mundo/lugares.ts';
import { esDeTorres } from '../mundo/torres.ts';
import { bay, wallsOf } from '../mundo/malla.ts';
import { esDeTeja } from '../mundo/colonial.ts';
import { esRepublicano } from '../mundo/republicano.ts';
import { Nomenclatura } from '../mundo/nomenclatura.ts';
import { area, centroid, Path, seeded, type Building, type Plan, type Point, type Ring } from '../mundo/plano.ts';
import { vestir } from '../vehiculos/catalogo.ts';
import type { Flota, Traje } from '../vehiculos/flota.ts';
import { postura } from '../vehiculos/pose.ts';

type Batch = { m: number[]; c: number[]; u?: number[] };
type Scene = Map<string, Batch>;
type Frame = { x: number; y: number; z: number; dx: number; dy: number };
type Stand = { x: number; y: number; turn: number; hace?: 'bus' };
/** x, altura, z en three; fuerza de 0 a 1; si está bajo techo. */
export type Farol = [number, number, number, number, boolean];
type Chunk = { scene: Scene; solid: [number, number, number][]; people: Stand[]; lamps: [number, number, number][] };
const C = new THREE.Color();

// Letreros --------------------------------------------------------------------
const SHOPS = ['Panadería La Espiga', 'Tienda Doña Rosa', 'Droguería San Blas', 'Cafetería El Trébol', 'Minutos y recargas', 'Papelería El Lápiz', 'Ferretería El Tornillo', 'Almuerzo ejecutivo', 'Asadero Brasa Roja', 'Frutería La Palma', 'Cigarrería El Paso', 'Miscelánea Lucy', 'Peluquería Estilos', 'Lavandería Blanca Nieve', 'Tejo y cerveza', 'Arepas rellenas', 'Tamales tolimenses', 'Ajiaco y puchero', 'Parqueadero', 'Internet · Copias', 'Ropa americana', 'Calzado El Andariego', 'Cueros del Sur', 'Esmeraldas del Centro', 'Librería Los Andes', 'Óptica Mirar Bien', 'Variedades Todo a Mil', 'Carnes finas', 'Pollo broaster', 'Sastrería Don Julio', 'Floristería Margarita', 'Muebles 12 de Octubre', 'Repuestos La 27', 'Montallantas', 'Lavautos', 'Odontología', 'Billares El Taco', 'Café de origen', 'Chocolate con queso', 'Obleas y solteritas', 'Salón de onces', 'Cerrajería 24 horas', 'Marquetería', 'Remontadora de calzado', 'Veterinaria', 'Pizzería Nonna', 'Jugos naturales', 'Hotel Sabana'];
const PALETTE = [['#8e2a20', '#fbeed3'], ['#1d4b3c', '#f4e3b0'], ['#f0c23c', '#2a1c12'], ['#1f3f66', '#fbf5e6'], ['#f3ead6', '#7c2418'], ['#2b2724', '#f2c14b'], ['#c9552d', '#fff3dc'], ['#3c6b73', '#fdf1d6']];
function shopSigns() {
  const c = document.createElement('canvas'); c.width = c.height = 2048; const g = c.getContext('2d')!, next = seeded(8);
  SHOPS.forEach((name, i) => {
    const x = (i % 3) * 682, y = Math.floor(i / 3) * 128, [back, ink] = PALETTE[(i * 5 + Math.floor(i / 8)) % PALETTE.length]; g.save(); g.beginPath(); g.rect(x, y, 680, 126); g.clip(); g.fillStyle = back; g.fillRect(x, y, 682, 128); g.strokeStyle = ink; g.lineWidth = 5; if (i % 3) g.strokeRect(x + 12, y + 12, 656, 102); g.fillStyle = ink; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = [`800 68px "Archivo", sans-serif`, `italic 700 72px Georgia, serif`, `700 74px "Arial Narrow", "Archivo", sans-serif`][i % 3]; g.fillText(name, x + 341, y + 68, 610);
    // Sol, lluvia y años.
    for (let k = 0; k < 60; k++) { g.fillStyle = `rgba(${next() < 0.5 ? '30,24,18' : '240,230,210'},${next() * 0.09})`; g.fillRect(x + next() * 680, y + next() * 60, 1 + next() * 5, 30 + next() * 90); } g.restore();
  });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
/** Murales de prueba dibujados por código; los definitivos los hará quien ilustre. */
export function murals() {
  const c = document.createElement('canvas'); c.width = 2048; c.height = 1536; const g = c.getContext('2d')!, next = seeded(77), W = 1024, H = 512;
  const sets = [['#e8b04a', '#c4482f', '#23495a', '#f5e6c8', '#3f7d6b'], ['#26304f', '#e46a45', '#f3c65b', '#8fb8a8', '#f6ead2'], ['#d98a7a', '#7a2f45', '#f2d9a6', '#2f6f73', '#1f2a38'], ['#3f7d6b', '#f0c04e', '#b83a2c', '#efe3c8', '#253a44'], ['#7a86b8', '#f2a65a', '#392f5a', '#f7e7ce', '#c9483b'], ['#c9552d', '#f4d58d', '#2b5a57', '#fbf0da', '#5d2a35']];
  sets.forEach((p, i) => {
    g.save(); g.translate((i % 2) * W, Math.floor(i / 2) * H); g.beginPath(); g.rect(0, 0, W, H); g.clip(); g.fillStyle = p[0]; g.fillRect(0, 0, W, H);
    for (let k = 0; k < 5; k++) { g.fillStyle = p[(k % 4) + 1]; g.globalAlpha = 0.9; g.beginPath(); const y = H * (0.45 + k * 0.12); g.moveTo(0, y); for (let x = 0; x <= W; x += 64) g.quadraticCurveTo(x + 32, y - 40 - next() * 120, x + 64, y - next() * 50); g.lineTo(W, H); g.lineTo(0, H); g.fill(); } g.globalAlpha = 1;
    if (i % 3 === 0) { // Copetón
      g.save(); g.translate(380 + next() * 240, 280); g.scale(1.9, 1.9); g.fillStyle = '#8a5a3a'; g.beginPath(); g.ellipse(0, 20, 92, 66, -0.25, 0, 7); g.fill(); g.fillStyle = '#5a3a28'; g.beginPath(); g.ellipse(-34, 26, 66, 34, 0.2, 0, 7); g.fill(); g.beginPath(); g.moveTo(-80, 30); g.lineTo(-190, 72); g.lineTo(-176, 40); g.fill(); g.fillStyle = '#e9dcc0'; g.beginPath(); g.ellipse(34, 44, 44, 36, -0.4, 0, 7); g.fill(); g.fillStyle = '#c0602f'; g.beginPath(); g.ellipse(66, -12, 30, 12, -0.5, 0, 7); g.fill(); g.fillStyle = '#9aa0a0'; g.beginPath(); g.arc(84, -34, 42, 0, 7); g.fill(); g.beginPath(); g.moveTo(54, -64); g.quadraticCurveTo(70, -120, 96, -74); g.fill(); g.fillStyle = '#1d1a18'; for (const y of [-52, -24]) { g.beginPath(); g.ellipse(92, y, 38, 6, 0.2, 0, 7); g.fill(); } g.beginPath(); g.arc(100, -38, 7, 0, 7); g.fill(); g.fillStyle = '#33302c'; g.beginPath(); g.moveTo(122, -42); g.lineTo(152, -30); g.lineTo(122, -22); g.fill(); g.restore();
    } else if (i % 3 === 1) for (let f = 0; f < 5; f++) { // Frailejones
      const x = 90 + f * 200 + next() * 40, y = 420 - next() * 60, s = 0.8 + next() * 0.7; g.fillStyle = p[2]; g.fillRect(x - 13 * s, y - 110 * s, 26 * s, 230 * s); for (let l = 0; l < 26; l++) { g.save(); g.translate(x, y - 116 * s); g.rotate((l / 26) * 6.283); g.fillStyle = l % 2 ? '#dfe0b4' : '#a9b982'; g.beginPath(); g.ellipse(58 * s, 0, 56 * s, 11 * s, 0, 0, 7); g.fill(); g.restore(); } g.fillStyle = '#f0c03e'; for (let l = 0; l < 8; l++) { g.beginPath(); g.arc(x + (next() - 0.5) * 80 * s, y - (150 + next() * 60) * s, 9 * s, 0, 7); g.fill(); } }
    else { for (let k = 0; k < 40; k++) { g.fillStyle = p[1 + Math.floor(next() * 4)]; const x = next() * W, y = next() * H * 0.8, r = 20 + next() * 70; g.beginPath(); g.moveTo(x, y - r); g.lineTo(x + r * 0.8, y); g.lineTo(x, y + r); g.lineTo(x - r * 0.8, y); g.fill(); } g.font = '900 230px "Archivo", sans-serif'; g.textAlign = 'center'; g.lineWidth = 34; g.lineJoin = 'round'; g.strokeStyle = p[4]; g.fillStyle = p[3]; const word = i === 2 ? 'BOGOTÁ' : 'LA NEVERA'; g.strokeText(word, W / 2, 340, 940); g.fillText(word, W / 2, 340, 940); }
    for (let k = 0; k < 500; k++) { g.fillStyle = `rgba(${next() < 0.5 ? '20,16,12' : '235,225,205'},${next() * 0.12})`; g.fillRect(next() * W, next() * H, 2 + next() * 6, 2 + next() * 46); } g.restore();
  });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
/** Avisos de esquina: se pintan a medida que aparecen por la calle y se reciclan los que quedaron atrás. */
class Placas {
  private static readonly COLUMNAS = 4; private static readonly FILAS = 12;
  readonly textura: THREE.CanvasTexture; private g: CanvasRenderingContext2D; private textos: string[] = []; private numeros = new Map<string, number>(); private casillas = new Map<number, number>(); private turno: number[] = []; private vuelta = 0;
  constructor() { const c = document.createElement('canvas'); c.width = 2048; c.height = 1536; this.g = c.getContext('2d')!; this.textura = new THREE.CanvasTexture(c); this.textura.colorSpace = THREE.SRGBColorSpace; this.textura.anisotropy = 8; }
  numero(nombre: string, barrio: string) { const k = `${nombre}|${barrio}`; let n = this.numeros.get(k); if (n === undefined) { n = this.textos.push(k) - 1; this.numeros.set(k, n); } return n; }
  empezar() { this.vuelta++; }
  /** Casilla donde está pintado un aviso; si no hay libre, toma la que lleva más tiempo sin usarse. */
  casilla(n: number) {
    let s = this.casillas.get(n); if (s === undefined) {
      const total = Placas.COLUMNAS * Placas.FILAS; s = 0; for (let i = 0; i < total; i++) { if (this.turno[i] === undefined) { s = i; break; } if (this.turno[i] < this.turno[s]) s = i; }
      for (const [k, v] of this.casillas) if (v === s) this.casillas.delete(k); this.casillas.set(n, s); this.pintar(this.textos[n], s);
    }
    this.turno[s] = this.vuelta; return s;
  }
  private pintar(texto: string, s: number) {
    const { g } = this, [nombre, barrio] = texto.split('|'), x = (s % Placas.COLUMNAS) * 512, y = Math.floor(s / Placas.COLUMNAS) * 128, corto = nombre.length > 21 ? nombre.replace('Avenida', 'Av.') : nombre, next = seeded(texto.length * 97 + texto.charCodeAt(texto.length >> 1));
    g.save(); g.beginPath(); g.rect(x, y, 512, 128); g.clip(); g.fillStyle = '#17573c'; g.fillRect(x, y, 512, 128); g.strokeStyle = '#e9ece2'; g.lineWidth = 3.5; g.beginPath(); g.roundRect(x + 9, y + 9, 494, 110, 9); g.stroke();
    g.fillStyle = '#f4f5ec'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '700 60px "Archivo Variable", "Archivo", sans-serif'; g.fillText(corto, x + 256, y + 52, 462); g.font = '520 24px "Archivo Variable", "Archivo", sans-serif'; g.globalAlpha = 0.85; g.fillText(barrio, x + 256, y + 98, 440); g.globalAlpha = 1;
    // Sol, llovizna y los años a la intemperie.
    for (let k = 0; k < 46; k++) { g.fillStyle = `rgba(${next() < 0.5 ? '18,30,22' : '214,220,200'},${next() * 0.1})`; g.fillRect(x + next() * 512, y + next() * 70, 1 + next() * 4, 20 + next() * 60); }
    g.restore(); this.textura.needsUpdate = true;
  }
  recorte(s: number): [number, number, number, number] { return [(s % Placas.COLUMNAS) / Placas.COLUMNAS, 1 - (Math.floor(s / Placas.COLUMNAS) + 1) / Placas.FILAS, 1 / Placas.COLUMNAS, 1 / Placas.FILAS]; }
}
/** Lámina del aviso: se lee por los dos lados y el canto sale del verde del borde. */
function lamina() { const g = new THREE.BoxGeometry(1, 1, 1), uv = g.getAttribute('uv') as THREE.BufferAttribute; for (let i = 0; i < 16; i++) uv.setXY(i, 0.01, 0.03); return g; }
/** Plano con un recorte del atlas por copia. */
function printed(map: THREE.Texture, glow: number) {
  const m = new THREE.MeshLambertMaterial({ map });
  m.onBeforeCompile = (shader) => { shader.uniforms.uNight = air.uNight; shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 crop;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvMapUv = crop.xy + uv * crop.zw;'); shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uNight;').replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\ntotalEmissiveRadiance += diffuseColor.rgb * (.04 + ${glow.toFixed(2)} * uNight);`); };
  m.customProgramCacheKey = () => `impreso${glow}`; dress(m); return m;
}

// Piezas ------------------------------------------------------------------------
const white = '#ffffff';
/** Todas miran hacia +z y apoyan en y = 0, salvo las que van centradas en su vano. */
const PIECES: Record<string, () => THREE.Group> = {
  bloque: () => one((s) => s.box(1, 1, 1, [white, MATTE], [0, 0, 0])),
  puerta: () => one((s) => { s.box(1.16, 2.3, 0.1, ['#d9d0bf', MATTE], [0, 1.15, 0.02]).box(0.96, 2.14, 0.08, [white, PAINT], [0, 1.08, 0.06]); for (const [x, y, h] of [[-0.22, 1.55, 0.8], [0.22, 1.55, 0.8], [-0.22, 0.6, 0.72], [0.22, 0.6, 0.72]]) s.box(0.32, h, 0.03, ['#c9c9c9', PAINT], [x, y, 0.105]); s.ball(0.035, 0.035, 0.035, ['#d0a646', METAL], [0.4, 1.05, 0.13]).box(1.3, 0.14, 0.42, ['#b7b0a2', MATTE], [0, 0.03, 0.16]); }),
  garaje: () => one((s) => { s.box(2.7, 2.32, 0.08, [white, PAINT], [0, 1.16, 0.03]); for (let i = 0; i < 9; i++) s.box(2.62, 0.035, 0.05, ['#8d8d8d', PAINT], [0, 0.22 + i * 0.25, 0.075]); s.box(2.9, 0.16, 0.16, ['#d2cab9', MATTE], [0, 2.4, 0.05]); }),
  cortina: () => one((s) => { for (let i = 0; i < 14; i++) s.box(1, 0.13, 0.05, [i % 2 ? '#e8e8e8' : '#bdbdbd', METAL], [0, 0.12 + i * 0.165, 0.02 + (i % 2) * 0.02]); s.box(1.02, 0.3, 0.26, ['#a5a5a5', PAINT], [0, 2.5, 0.08]); }),
  toldo: () => one((s) => { for (let i = 0; i < 9; i++) { const x = (i - 4) / 9; s.box(1 / 9, 0.03, 1.2, [i % 2 ? '#efe6d2' : white, MATTE], [x, 0.22, 0.56], [0.36, 0, 0]).box(1 / 9, 0.2, 0.02, [i % 2 ? '#e6dcc6' : '#e8e8e8', MATTE], [x, -0.08, 1.12]); } for (const x of [-0.48, 0.48]) s.box(0.012, 0.025, 1.1, ['#55585a', METAL], [x, 0.02, 0.55]); }),
  reja: () => one((s) => { for (let i = 0; i < 9; i++) s.box(0.013, 1, 0.022, [white, METAL], [(i - 4) / 8.2, 0, 0.12]); for (const y of [-0.49, -0.12, 0.24, 0.49]) s.box(1, 0.022, 0.03, [white, METAL], [0, y, 0.115]); }),
  balcon: () => one((s) => { s.box(1, 0.16, 1, ['#c9c2b4', MATTE], [0, -0.08, 0.5]); for (let i = 0; i <= 14; i++) s.box(0.008, 0.86, 0.018, [white, METAL], [(i / 14 - 0.5) * 0.98, 0.45, 0.97]); for (const x of [-0.49, 0.49]) for (let i = 0; i < 6; i++) s.box(0.008, 0.86, 0.018, [white, METAL], [x, 0.45, 0.1 + i * 0.16]); s.box(1, 0.05, 0.05, [white, METAL], [0, 0.9, 0.97]); for (const x of [-0.49, 0.49]) s.box(0.02, 0.05, 0.96, [white, METAL], [x, 0.9, 0.5]); }),
  // Balcón de madera de La Candelaria: antepecho torneado, pies derechos y su tejadillo.
  'balcon-colonial': () => one((s) => { s.box(1, 0.14, 0.9, ['#d8d8d8', PAINT], [0, -0.07, 0.45]); for (let i = 0; i < 5; i++) s.box(0.045, 0.16, 0.84, ['#a8a8a8', PAINT], [(i - 2) * 0.23, -0.2, 0.4]); for (let i = 0; i < 17; i++) s.box(0.022, 0.72, 0.035, [white, PAINT], [(i - 8) / 16.6, 0.4, 0.86]); s.box(1, 0.08, 0.09, [white, PAINT], [0, 0.8, 0.86]).box(1, 0.08, 0.08, [white, PAINT], [0, 0.1, 0.86]); for (const x of [-0.485, 0, 0.485]) s.box(0.03, 2.2, 0.075, [white, PAINT], [x, 1.1, 0.86]); s.box(1.02, 0.1, 0.1, [white, PAINT], [0, 2.22, 0.86]); for (let i = 0; i < 12; i++) s.add(new THREE.CylinderGeometry(0.044, 0.044, 1.16, 7, 1, false).rotateX(Math.PI / 2 + 0.34), ['#a4553a', MATTE], [(i - 5.5) / 11.4, 2.44, 0.5]); }),
  tanque: () => one((s) => { s.add(new THREE.LatheGeometry([[0, 0], [0.5, 0], [0.54, 0.1], [0.5, 0.35], [0.54, 0.42], [0.5, 0.7], [0.5, 0.95], [0.24, 1.14], [0.24, 1.22], [0, 1.22]].map(([x, y]) => new THREE.Vector2(x, y)), 14), [white, PAINT]); }),
  antena: () => one((s) => { s.tube([[0, 0, 0], [0, 2.3, 0]], 0.02, ['#9ba0a2', METAL], 5); for (let i = 0; i < 6; i++) s.box(0.9 - i * 0.11, 0.014, 0.014, ['#aeb3b5', METAL], [0, 2.16, i * 0.16 - 0.4]); s.box(0.014, 0.014, 1, ['#aeb3b5', METAL], [0, 2.16, 0]); }),
  ropa: () => one((s) => { for (const x of [-1.6, 1.6]) s.box(0.05, 1.7, 0.05, ['#7b6a55', MATTE], [x, 0.85, 0]); s.box(3.2, 0.012, 0.012, ['#dcdcd4', MATTE], [0, 1.62, 0]); ['#c9d3d8', '#b8443a', '#e6dcc4', '#3f5f7a', '#d9a441', '#efe9dc'].forEach((c, i) => s.box(0.36, 0.5 + (i % 3) * 0.16, 0.02, [c, MATTE], [-1.3 + i * 0.52, 1.34 - (i % 3) * 0.08, 0])); }),
  // Andén --------------------------------------------------------------------
  sardinel: () => one((s) => s.box(0.22, 0.3, 1, ['#b4ada0', MATTE], [0, 0, 0])),
  poste: () => one((s) => { s.add(new THREE.CylinderGeometry(0.11, 0.17, 9.4, 8), ['#a39d92', MATTE], [0, 4.7, 0]).box(1.9, 0.1, 0.1, ['#6b5a48', MATTE], [0, 8.9, 0]).box(1.4, 0.09, 0.09, ['#6b5a48', MATTE], [0, 8.2, 0]); for (const x of [-0.85, 0, 0.85]) s.add(new THREE.CylinderGeometry(0.05, 0.07, 0.18, 7), ['#5a3d30', PAINT], [x, 9.04, 0]); s.tube([[0, 7, 0], [0, 7.5, 0.9], [0, 7.6, 1.7]], 0.035, ['#8b9093', METAL], 6).box(0.24, 0.12, 0.62, ['#888d90', PAINT], [0, 7.6, 1.9]).box(0.18, 0.03, 0.46, ['#ffd9a0', LAMP], [0, 7.53, 1.92]); }),
  transformador: () => one((s) => s.add(new THREE.CylinderGeometry(0.3, 0.3, 0.86, 12), ['#8c9294', PAINT], [0.44, 7, 0]).box(0.2, 0.1, 0.1, ['#5a5d5f', MATTE], [0.2, 7.2, 0])),
  cables: () => one((s) => { for (const [x, y] of [[-0.85, 9.1], [0, 9.1], [0.85, 9.1], [-0.6, 8.26], [0.6, 8.26], [0.15, 7.7]]) { const n = 8; for (let i = 0; i < n; i++) { const a = i / n, b = (i + 1) / n, f = (t: number) => y - 4 * t * (1 - t) * (y < 8 ? 1.15 : 0.7); s.tube([[x, f(a), a], [x, f(b), b]], 0.012, ['#17181a', MATTE], 4); } } }),
  farol: () => one((s) => { s.add(new THREE.CylinderGeometry(0.06, 0.1, 6.6, 9), ['#3d4245', PAINT], [0, 3.3, 0]).add(new THREE.CylinderGeometry(0.17, 0.2, 0.5, 9), ['#3d4245', PAINT], [0, 0.25, 0]).tube([[0, 6.5, 0], [0, 6.95, 0.5], [0, 7, 1.5]], 0.045, ['#3d4245', PAINT], 6).box(0.26, 0.09, 0.7, ['#3d4245', PAINT], [0, 7, 1.75]).box(0.2, 0.03, 0.56, ['#ffd9a0', LAMP], [0, 6.94, 1.78]); }),
  'farol-colonial': () => one((s) => { s.tube([[0, 3, 0], [0, 3.35, 0.35], [0, 3.1, 0.62]], 0.022, ['#23211f', METAL], 6).box(0.24, 0.34, 0.24, ['#ffd79a', LAMP], [0, 2.86, 0.62]).box(0.32, 0.05, 0.32, ['#23211f', PAINT], [0, 3.06, 0.62]).box(0.28, 0.04, 0.28, ['#23211f', PAINT], [0, 2.67, 0.62]); }),
  bolardo: () => one((s) => s.add(new THREE.LatheGeometry([[0.12, 0], [0.12, 0.5], [0.09, 0.54], [0.09, 0.58], [0.13, 0.64], [0.1, 0.76], [0, 0.8]].map(([x, y]) => new THREE.Vector2(x, y)), 10), ['#8f8a80', MATTE])),
  caneca: () => one((s) => s.add(new THREE.CylinderGeometry(0.21, 0.18, 0.62, 12), ['#9aa1a4', METAL], [0, 0.72, 0]).add(new THREE.CylinderGeometry(0.225, 0.225, 0.04, 12), ['#5f6669', METAL], [0, 1.03, 0]).box(0.5, 0.05, 0.05, ['#4d5356', PAINT], [0, 1, 0]).box(0.05, 1.05, 0.05, ['#4d5356', PAINT], [-0.26, 0.52, 0]).box(0.05, 1.05, 0.05, ['#4d5356', PAINT], [0.26, 0.52, 0])),
  banca: () => one((s) => { for (let i = 0; i < 4; i++) s.box(1.7, 0.04, 0.09, ['#7a5232', PAINT], [0, 0.45, -0.17 + i * 0.115]); for (let i = 0; i < 3; i++) s.box(1.7, 0.09, 0.035, ['#7a5232', PAINT], [0, 0.6 + i * 0.125, -0.25]); for (const x of [-0.68, 0.68]) s.box(0.06, 0.88, 0.06, ['#2f3335', PAINT], [x, 0.44, -0.24]).box(0.06, 0.44, 0.06, ['#2f3335', PAINT], [x, 0.22, 0.16]); }),
  semaforo: () => one((s) => { s.tube([[0, 0, 0], [0, 5.3, 0], [0, 5.6, 0.7], [0, 5.65, 3.6]], 0.075, ['#d8a520', PAINT], 8); for (const z of [2, 3.5]) { s.box(0.3, 0.95, 0.24, ['#d8a520', PAINT], [-0.05, 5.15, z]); (['#4a1512', '#4d3a12', '#143a22'] as const).forEach((c, i) => s.add(new THREE.CylinderGeometry(0.1, 0.1, 0.06, 12).rotateZ(Math.PI / 2), [c, MATTE], [0.12, 5.43 - i * 0.28, z]).add(new THREE.CylinderGeometry(0.125, 0.125, 0.16, 12, 1, true, Math.PI * 0.5, Math.PI).rotateZ(-Math.PI / 2), ['#1d1f20', MATTE], [0.19, 5.43 - i * 0.28, z])); } s.box(0.26, 0.8, 0.26, ['#d8a520', PAINT], [0, 2.7, 0]); }),
  paradero: () => one((s) => { s.box(0.08, 2.9, 0.08, ['#2d6aa3', PAINT], [0, 1.45, 0]).box(0.62, 0.86, 0.05, ['#2566a0', PAINT], [0, 2.6, 0]).box(0.5, 0.2, 0.06, ['#f0efe8', PAINT], [0, 2.84, 0]).box(0.5, 0.42, 0.06, ['#e8b52d', PAINT], [0, 2.44, 0]); for (const x of [-1.3, 1.3]) s.box(0.07, 2.4, 0.07, ['#565c60', METAL], [x + 2.4, 1.2, -0.5]); s.box(3.1, 0.07, 1.3, ['#5a6165', PAINT], [2.4, 2.42, -0.15]).box(2.5, 1.5, 0.03, ['#8fa6ad', GLASS], [2.4, 1.35, -0.52]).box(2, 0.06, 0.34, ['#8c9194', METAL], [2.4, 0.48, -0.3]); }),
  placa: () => one((s) => { s.add(new THREE.CylinderGeometry(0.029, 0.029, 3.06, 12), ['#7d8385', METAL], [0, 1.53, 0]).add(new THREE.SphereGeometry(0.036, 12, 8), ['#7d8385', METAL], [0, 3.07, 0]).add(new THREE.CylinderGeometry(0.085, 0.1, 0.05, 14), ['#8d8a82', MATTE], [0, 0.025, 0]); for (const y of [2.62, 2.78, 2.86, 3.02]) s.add(new THREE.CylinderGeometry(0.036, 0.036, 0.022, 12), ['#5c6163', METAL], [0, y, 0]); }),
  matera: () => one((s) => { s.box(1.5, 0.5, 0.6, ['#b7afa0', MATTE], [0, 0.25, 0]); for (let i = 0; i < 12; i++) s.ball(0.19, 0.16, 0.17, [['#4f7a3a', '#6a9244', '#3e6431'][i % 3], MATTE], [-0.6 + (i % 6) * 0.24, 0.6 + (i % 3) * 0.05, i < 6 ? 0.12 : -0.12]); for (let i = 0; i < 9; i++) s.ball(0.045, 0.045, 0.045, [i % 2 ? '#d8452f' : '#e9bd3c', PAINT], [-0.6 + i * 0.15, 0.78, (i % 3) * 0.1 - 0.1]); }),
};
function one(make: (s: Shell) => unknown) { const s = new Shell(), g = new THREE.Group(); make(s); g.add(s.mesh()); return g; }
const ROOM: Record<string, number> = { bloque: 16000, reja: 900, balcon: 520, sardinel: 3600, puerta: 320, cables: 320, poste: 320, farol: 320, bolardo: 520, placa: 260, matera: 260, tanque: 260, 'balcon-colonial': 260 };
const DOORS = ['#5b3a24', '#2f4a3c', '#6d2a22', '#1f3a52', '#3a3633', '#7a5a34'], TOLDOS = ['#a5342a', '#2b6650', '#c98a2b', '#2b5784', '#7a3b52'];
const NEAR = 66;
/** Vehículo quieto: `tramos` lleva la matriz de cada cuerpo. */
export type Parqueado = { modelo: string; traje: Traje; tramos: THREE.Matrix4[]; dobla?: number; x: number; y: number; rumbo: number; solid: [number, number, number][] };

export class Detail {
  readonly group = new THREE.Group();
  /** Dónde van las personas quietas: vendedoras, porteros y quien espera el bus. */
  readonly standing: Stand[] = [];
  /** Lámparas de las manzanas de teja levantadas. */ vivos: Farol[] = [];
  private meshes = new Map<string, THREE.InstancedMesh>(); private crops = new Map<string, THREE.InstancedBufferAttribute>();
  private placas = new Placas(); readonly calles: Nomenclatura;
  private houses = new Map<string, Building[]>(); private kerbs = new Map<string, number[]>(); private cache = new Map<string, Chunk>(); private last = new THREE.Vector2(9e9, 9e9);
  constructor(private plan: Plan, private world: SolidWorld, private faroles: Farol[] = [], private postes: Frame[] = []) {
    for (const [name, make] of Object.entries(PIECES)) this.mesh(name, new THREE.InstancedMesh(merge(make()), bodywork, ROOM[name] ?? 160));
    this.calles = new Nomenclatura(plan.avenues, plan.districts, plan.perimeters.slice(1), plan.tramas);
    { const g = lamina(), crop = new THREE.InstancedBufferAttribute(new Float32Array(520 * 4), 4); g.setAttribute('crop', crop); this.crops.set('letrero', crop); this.mesh('letrero', new THREE.InstancedMesh(g, printed(this.placas.textura, 0.16), 520)); }
    for (const [name, map, glow, room] of [['aviso', shopSigns(), 0.4, 150], ['mural', murals(), 0.05, 40]] as const) { const g = new THREE.PlaneGeometry(1, 1), crop = new THREE.InstancedBufferAttribute(new Float32Array(room * 4), 4); g.setAttribute('crop', crop); this.crops.set(name, crop); this.mesh(name, new THREE.InstancedMesh(g, printed(map, glow), room)); }
    const push = <T>(m: Map<string, T[]>, k: string, v: T) => void (m.get(k) ?? m.set(k, []).get(k)!).push(v), key = (x: number, y: number) => `${Math.floor(x / 40)},${Math.floor(y / 40)}`;
    const { casas: deBarrio } = vecindario(plan); for (const [i, b] of plan.buildings.entries()) if (!b.autor && !deBarrio.has(i) && !esDeTeja(plan.districts[b.district].tipologia) && !esDeTorres(plan.districts[b.district].tipologia) && !esRepublicano(plan.districts[b.district].tipologia)) push(this.houses, key(...centroid(b.ring)), b);
    // Cada manzana aparece en todas las celdas que toca su borde.
    plan.blocks.forEach((b, i) => { if (b.autor) return; const seen = new Set<string>(), r = b.rings[0]; r.forEach((p, k) => { const q = r[(k + 1) % r.length], n = Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / 30); for (let s = 0; s <= n; s++) seen.add(key(p[0] + ((q[0] - p[0]) * s) / Math.max(1, n), p[1] + ((q[1] - p[1]) * s) / Math.max(1, n))); }); for (const k of seen) push(this.kerbs, k, i); });
    const casas = plan.blocks.flatMap((b, i) => (!b.autor && plan.districts[b.district].tipologia === 'casa' ? [i] : [])), desde = Math.floor(casas.length * 0.618); this.gris = casas.find((n, i) => i >= desde && this.aparcar(n).length > 2) ?? -1;
  }
  private mesh(name: string, mesh: THREE.InstancedMesh) { mesh.frustumCulled = false; mesh.count = 0; mesh.castShadow = !['cables', 'sardinel', 'aviso', 'mural', 'reja', 'letrero'].includes(name); mesh.receiveShadow = true; mesh.setColorAt(0, C.set(white)); mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.meshes.set(name, mesh); this.group.add(mesh); }
  private put(scene: Scene, name: string, f: Frame, [x, y, z]: [number, number, number], [sx, sy, sz]: [number, number, number] = [1, 1, 1], color = white, crop?: number[], turn = 0) {
    const b = scene.get(name) ?? scene.set(name, { m: [], c: [], u: crop ? [] : undefined }).get(name)!; const { dx, dy } = f, X = f.x + dx * x + dy * z, Y = f.y + dy * x - dx * z, c = Math.cos(turn), s = Math.sin(turn);
    // Ejes: x a lo largo de la pared, y arriba, z hacia la calle.
    const ax = dx * c - dy * s, az = -dy * c - dx * s, bx = dx * s + dy * c, bz = -dy * s + dx * c;
    b.m.push(ax * sx, 0, az * sx, 0, 0, sy, 0, 0, bx * sz, 0, bz * sz, 0, X, f.z + y, -Y, 1); C.set(color); b.c.push(C.r, C.g, C.b); if (crop) b.u!.push(...crop);
  }

  private house(b: Building): Chunk {
    const scene: Scene = new Map(), type = this.plan.districts[b.district].tipologia, k = traits(b, type), next = seeded(Math.floor(b.tint * 7919 + b.ring[0][0] * 31 + b.ring[0][1] * 17)), sloped = b.roof === 'teja' || b.roof === 'aguda', solid: [number, number, number][] = [], people: Stand[] = [];
    const wall = `#${new THREE.Color().setRGB(...k.wall).getHexString()}`, pale = `#${new THREE.Color().setRGB(...k.wall).lerp(C.set('#cfc3aa'), 0.6).getHexString()}`, dark = `#${new THREE.Color().setRGB(...k.wall).multiplyScalar(0.72).getHexString()}`, door = DOORS[Math.floor(next() * DOORS.length)], iron = next() < 0.6 ? '#2a2c2e' : '#d8d4c8';
    let entry = false, painted = false;
    for (const w of wallsOf(b.ring, k.seed)) {
      if (w.size < 2) continue; const dx = (w.b[0] - w.a[0]) / w.size, dy = (w.b[1] - w.a[1]) / w.size, f: Frame = { x: w.a[0], y: w.a[1], z: b.base, dx, dy }, mx = (w.a[0] + w.b[0]) / 2, my = (w.a[1] + w.b[1]) / 2, off = (d: number): Point => [mx + dy * d, my - dx * d];
      if (this.world.roof(...off(1.1)) > b.base + 2) continue;
      const street = [3, 5, 7].some((d) => this.world.at(...off(d)) !== 3), [cw, ch] = bay(k.kind, w.luck, w.size, Math.max(1, b.height)), columns = Math.round(w.size / cw), floors = Math.min(7, Math.round(b.height / ch)), o = OPENINGS[k.kind], put = (name: string, at: [number, number, number], size?: [number, number, number], color?: string, crop?: number[]) => this.put(scene, name, f, at, size, color, crop), H = b.height;
      // Remate: alero de teja, cornisa o borde de placa.
      if (!sloped) { put('bloque', [w.size / 2, H + 0.72, 0.05], [w.size + 0.2, 0.12, 0.42], pale); } else put('bloque', [w.size / 2, H - 0.07, 0.24], [w.size + 0.3, 0.1, 0.5], '#5d4433');
      if (k.kind === 2 || k.kind === 5) for (let j = 1; j < floors; j++) put('bloque', [w.size / 2, j * ch + 0.02, 0.05], [w.size, k.kind === 2 ? 0.2 : 0.13, 0.2], k.kind === 2 ? wall : pale);
      if (type === 'colonial' || type === 'pueblo') put('bloque', [w.size / 2, 0.42, 0.02], [w.size, 0.86, 0.06], ['#3f6b62', '#7a3a2c', '#4d5a6e', '#8a6a3c'][Math.floor(k.seed * 4)]);
      if (next() < 0.7) put('bloque', [w.size - 0.18, H / 2, 0.07], [0.1, H, 0.1], sloped ? '#6d5a44' : '#b6b0a2');
      const doorAt = street && !entry && k.kind !== 4 ? Math.floor(next() * columns) : -1; if (doorAt >= 0) entry = true;
      const shop = street && k.kind === 5, homely = ['casa', 'popular', 'ladera', 'conjunto'].includes(type), balcony = (homely && next() < 0.55) || type === 'colonial';
      const tag = Math.floor(next() * SHOPS.length), toldo = TOLDOS[Math.floor(next() * TOLDOS.length)];
      for (let i = 0; i < columns; i++) for (let j = 0; j < floors; j++) {
        const cx = (i + 0.5) * cw, y0 = (j + o[1]) * ch, y1 = (j + o[3]) * ch, ow = (o[2] - o[0]) * cw, pick = next();
        if (j === 0 && i === doorAt) { if (homely && cw > 2.8 && pick < 0.45) put('garaje', [cx, 0, 0.02], [Math.min(1, (cw * 0.96) / 2.9), Math.min(1, (ch * 0.86) / 2.45), 1], door); else put('puerta', [cx, 0, 0.02], type === 'colonial' ? [1.5, 1.14, 1.2] : k.kind === 3 ? [2, 1.1, 1.4] : [1.05, 1, 1.1], door); if (type === 'colonial') put('farol-colonial', [cx + 1.3, 0, 0.02]); continue; }
        if (shop && j === 0) { if (pick < 0.3) put('cortina', [cx, 0, 0.03], [cw * 0.86, Math.min(1, (ch * 0.86) / 2.65), 1], ['#8a9296', '#5f7d86', '#a5907a'][Math.floor(next() * 3)]); else if (pick < 0.66) put('toldo', [cx, Math.min(2.7, ch * 0.9), 0.05], [cw * 0.94, 1, 1], toldo); if (i % 2 === 0 && next() < 0.85) { const n = (tag + i) % SHOPS.length, col = n % 3, row = Math.floor(n / 3), wide = Math.min(cw * 1.7, 5.2); put('aviso', [Math.min(w.size - wide / 2 - 0.1, cx + cw * 0.3), ch + 0.46, 0.19], [wide, wide * 0.188, 1], white, [(col * 682) / 2048, 1 - ((row + 1) * 128 - 2) / 2048, 680 / 2048, 126 / 2048]); put('bloque', [Math.min(w.size - wide / 2 - 0.1, cx + cw * 0.3), ch + 0.46, 0.1], [wide + 0.08, wide * 0.188 + 0.08, 0.16], '#2f2c29'); } continue; }
        if (k.kind === 1 || k.kind === 5) {
          put('bloque', [cx, y0 - 0.05, 0.08], [ow + 0.3, 0.09, 0.26], pale); put('bloque', [cx, y1 + 0.08, 0.05], [ow + 0.3, 0.15, 0.16], pale); for (const s of [-1, 1]) put('bloque', [cx + s * (ow / 2 + 0.06), (y0 + y1) / 2, 0.035], [0.12, y1 - y0, 0.12], pale);
          if (homely && j === 0) put('reja', [cx, (y0 + y1) / 2, 0.04], [ow + 0.12, y1 - y0 + 0.1, 1], iron);
          if (j > 0 && balcony && (type === 'colonial' ? j === 1 && street : pick < 0.5)) put(type === 'colonial' ? 'balcon-colonial' : 'balcon', [cx, j * ch + 0.02, 0.02], [type === 'colonial' ? cw * 0.96 : ow + 0.9, type === 'colonial' ? Math.min(1, ch / 2.75) : 1, type === 'colonial' ? 1 : 0.85], type === 'colonial' ? ['#3f6350', '#6b4226', '#2f5a6b', '#7c2f24'][Math.floor(k.seed * 4)] : iron);
          else if (j > 0 && pick > 0.86) put('matera', [cx, y0 - 0.02, 0.22], [Math.min(1, ow / 1.6), 0.5, 0.42]);
        } else if (k.kind === 2) { put('bloque', [cx, y0 - 0.04, 0.07], [ow, 0.1, 0.2], pale); if (pick < 0.32 && j > 0) put('balcon', [cx, j * ch + 0.1, 0.02], [cw * 0.62, 1, 0.95], iron); }
        else if (k.kind === 3 && j < 7) put('bloque', [i * cw, (j + 0.5) * ch, 0.07], [0.07, ch, 0.16], dark);
      }
      // Murales sobre muros largos del primer piso.
      if (!painted && street && w.size > 7 && (type === 'bodega' ? next() < 0.7 : ['comercio', 'popular'].includes(type) && next() < 0.07)) { painted = true; const wide = Math.min(w.size - 1, 13), tall = Math.min(wide / 2, H * 0.62), n = Math.floor(next() * 6); put('mural', [w.size / 2, tall / 2 + 0.25, type === 'bodega' ? 0.05 : 0.32], [wide, tall, 1], white, [(n % 2) / 2, 1 - (Math.floor(n / 2) + 1) / 3, 0.5, 1 / 3]); if (type !== 'bodega') put('bloque', [w.size / 2, tall / 2 + 0.25, 0.14], [wide + 0.1, tall + 0.1, 0.32], pale); }
    }
    if (b.roof === 'terraza' || (b.roof === 'plana' && b.height < 24)) { const c = centroid(b.ring), at = (p: Point, u: number): Frame => ({ x: c[0] + (p[0] - c[0]) * u, y: c[1] + (p[1] - c[1]) * u, z: b.base + b.height, dx: 1, dy: 0 }); if (next() < 0.75) this.put(scene, 'tanque', at(b.ring[1 % b.ring.length], 0.55), [0, 0, 0], [1.1, 1.1, 1.1], next() < 0.6 ? '#1f2224' : '#2a5f8c'); if (next() < 0.5) this.put(scene, 'antena', at(b.ring[0], 0.6), [0, 0, 0]); if (['popular', 'ladera', 'casa'].includes(type) && next() < 0.5) this.put(scene, 'ropa', at(b.ring[2 % b.ring.length], 0.4), [0, 0, 0], [1, 1, 1], white, undefined, next() * 3); }
    return { scene, solid, people, lamps: [] };
  }
  /** Marcos, repisas y cornisas para los muros de un lugar emblemático. */
  private place(p: (typeof placeWalls)[number]): Chunk {
    const scene: Scene = new Map(), pale = `#${C.set(p.color).lerp(new THREE.Color('#e9e0cc'), 0.35).getHexString()}`, dark = `#${C.set(p.color).multiplyScalar(0.7).getHexString()}`;
    for (const w of wallsOf(p.ring, p.seed)) {
      if (w.size < 2) continue; const dx = (w.b[0] - w.a[0]) / w.size, dy = (w.b[1] - w.a[1]) / w.size, f: Frame = { x: w.a[0], y: w.a[1], z: p.base, dx, dy }, H = p.height, put = (at: [number, number, number], size: [number, number, number], color = pale) => this.put(scene, 'bloque', f, at, size, color);
      put([w.size / 2, H - 0.16, 0.14], [w.size + 0.5, 0.34, 0.5]); put([w.size / 2, H - 0.5, 0.06], [w.size + 0.24, 0.14, 0.26]); if (!p.from) put([w.size / 2, 0.4, 0.05], [w.size + 0.16, 0.8, 0.18], dark);
      if (!p.kind) { const n = Math.max(1, Math.round(w.size / 6)); if (H - p.from > 6) for (let i = 0; i <= n; i++) put([(i / n) * w.size, (H + p.from) / 2, 0.04], [0.5, H - p.from, 0.2]); continue; }
      if (p.kind > 5) continue; const [cw, ch] = bay(p.kind, w.luck, w.size, H), columns = Math.round(w.size / cw), floors = Math.min(9, Math.round(H / ch)), o = OPENINGS[p.kind];
      for (let j = 0; j < floors; j++) { if (j * ch < p.from - 0.2) continue; if (j) put([w.size / 2, j * ch + 0.02, 0.06], [w.size + 0.1, 0.16, 0.24]); if (p.kind === 3) continue; for (let i = 0; i < columns; i++) { const cx = (i + 0.5) * cw, y0 = (j + o[1]) * ch, y1 = (j + o[3]) * ch, ow = (o[2] - o[0]) * cw; put([cx, y0 - 0.06, 0.1], [ow + 0.36, 0.11, 0.3]); put([cx, y1 + 0.12, 0.09], [ow + 0.44, 0.2, 0.28]); if (p.kind !== 2) for (const s of [-1, 1]) put([cx + s * (ow / 2 + 0.09), (y0 + y1) / 2, 0.05], [0.17, y1 - y0, 0.16]); } }
    }
    return { scene, solid: [], people: [], lamps: [] };
  }

  private kerb(index: number): Chunk {
    const lamps: [number, number, number][] = [], scene: Scene = new Map(), solid: [number, number, number][] = [], people: Stand[] = [], block = this.plan.blocks[index], type = this.plan.districts[block.district].tipologia, t = this.plan.terrain, raw = block.rings[0], ring: Ring = area(raw) > 0 ? raw : [...raw].reverse(), next = seeded(index * 131 + 7), teja = esDeTeja(type), wired = ['popular', 'casa', 'ladera', 'comercio', 'bodega', 'pueblo'].includes(type), busy = ['comercio', 'republicano', 'torres', 'colonial', 'popular'].includes(type), puestos = ambulantes(this.plan, index, this.callejera);
    ring.forEach((a, i) => {
      const b = ring[(i + 1) % ring.length], size = Math.hypot(b[0] - a[0], b[1] - a[1]); if (size < 1) return; const dx = (b[0] - a[0]) / size, dy = (b[1] - a[1]) / size;
      const at = (d: number, out = 0): Frame => { const x = a[0] + dx * d + dy * out, y = a[1] + dy * d - dx * out; return { x, y, z: t.height(x, y) + 0.14, dx, dy }; };
      // El andén suelto de una ladera solo se viste por el lado de la calzada.
      if (block.orilla) { const f = at(size / 2, 1.6); if (size < 4 || !this.plan.avenues.some((v) => Math.abs(v.line[0][0] - f.x) < 6000 && new Path(v.line).nearest(f.x, f.y).distance < v.ancho / 2)) return; }
      // Junto a una franja verde no hay sardinel ni postes: los pone la franja, contra la calzada.
      else if ([0.3, 0.5, 0.7].every((k) => { const f = at(size * k, 1.4); return this.world.at(f.x, f.y) === 3 || this.world.at(f.x, f.y) === 0; }) && this.nearAvenue(at(size / 2).x, at(size / 2).y)) return;
      const n = Math.ceil(size / 3), step = size / n, stones = scene.get('sardinel') ?? scene.set('sardinel', { m: [], c: [] }).get('sardinel')!;
      // En los barrios de teja el andén, los faroles y los cables vienen con la manzana.
      if (!teja) for (let k = 0; k < n; k++) { const p = at(k * step), q = at((k + 1) * step); /* Bajo la losa de una plaza no hay sardinel que mostrar. */ if ([0.7, -0.7].every((o) => { const c = at((k + 0.5) * step, o); return losa(this.world.at(c.x, c.y)) || t.parches.some((r) => r.en(c.x, c.y) !== undefined); })) continue; const rise = q.z - p.z, len = Math.hypot(step, rise), ux = (dx * step) / len, uy = rise / len, uz = (-dy * step) / len; stones.m.push(-dy, 0, -dx, 0, -ux * uy, Math.hypot(ux, uz), -uz * uy, 0, ux * len, uy * len, uz * len, 0, (p.x + q.x) / 2, (p.z + q.z) / 2 - 0.13, -(p.y + q.y) / 2, 1); const g = 0.82 + ((k * 7) % 5) * 0.06; stones.c.push(g, g, g); }
      const middle = at(size / 2, 6), wide = this.plan.avenues.length && this.nearAvenue(middle.x, middle.y), post = (name: string, d: number, r: number) => { if (teja) return false; const f = at(d, -0.45); if (this.world.at(f.x, f.y) !== 3 && this.world.at(f.x, f.y) !== 1) return false; this.put(scene, name, f, [0, 0, 0]); if (r) solid.push([f.x, f.y, r]); if (name === 'poste' || name === 'farol') lamps.push([f.x + dy * 1.8, f.z + 6.8, -(f.y - dx * 1.8)]); return true; };
      if (size > 14) {
        const count = Math.max(1, Math.round(size / 27)), gap = size / count, name = wired && !wide ? 'poste' : 'farol';
        for (let k = 0; k < count; k++) { const d = (k + 0.5) * gap; if (!post(name, d, 0.2)) continue; if (name !== 'poste') continue; if (next() < 0.18) post('transformador', d, 0); if (k + 1 < count) { const f = at(d, -0.45), g = at(d + gap, -0.45), b = scene.get('cables') ?? scene.set('cables', { m: [], c: [] }).get('cables')!; b.m.push(-dy, 0, -dx, 0, 0, 1, 0, 0, dx * gap, g.z - f.z, -dy * gap, 0, f.x, f.z, -f.y, 1); b.c.push(1, 1, 1); } }
        if (busy) for (let d = 3; d < size - 3; d += 1.9) if ((d < 9 || d > size - 9) && next() < 0.94) post('bolardo', d, 0.13);
        const libre = (d: number, w: number) => !puestos.some((s) => s.lado === i && !s.calzada && Math.abs(s.d - d) < s.ancho + w); { const d = 7 + next() * (size - 14); if (next() < 0.55 && libre(d, 0.5)) post('caneca', d, 0.25); } { const d = 6 + next() * (size - 12); if (next() < 0.3 && libre(d, 1.1)) post('banca', d, 0.5); } if (post('placa', 1.2, 0.08)) this.rotular(scene, block.district, ring, i, at(1.2, -0.45));
        if (wide && size > 34 && next() < 0.4) { post('paradero', size * 0.3, 0.1); const f = at(size * 0.3 + 2.4, -1.1); people.push({ x: f.x, y: f.y, turn: Math.atan2(dy, -dx), hace: 'bus' }); }
      }
    });
    return { scene, solid, people, lamps };
  }
  /** Carros parqueados contra el andén de una manzana, solo en calles de barrio. */
  private aparcar(index: number): Parqueado[] {
    const out: Parqueado[] = [], block = this.plan.blocks[index], t = this.plan.terrain, raw = block.rings[0], ring: Ring = area(raw) > 0 ? raw : [...raw].reverse(), next = seeded(index * 197 + 41), puestos = ambulantes(this.plan, index, this.callejera), teja = esDeTeja(this.plan.districts[block.district].tipologia);
    ring.forEach((a, i) => {
      const b = ring[(i + 1) % ring.length], size = Math.hypot(b[0] - a[0], b[1] - a[1]); if (size < 16) return; const dx = (b[0] - a[0]) / size, dy = (b[1] - a[1]) / size, sitio = (d: number, fuera: number): Point => [a[0] + dx * d + dy * fuera, a[1] + dy * d - dx * fuera];
      for (let d = 7; d < size - 7; d += 5.5) {
        const gris = index === this.gris && !out.length; if (!gris && next() > (teja ? 0.12 : 0.34)) continue; const [x, y] = sitio(d, 1.15); if (puestos.some((s) => s.calzada && s.lado === i && s.d - d > -2 - s.ancho && s.d - d < 5.4 + s.ancho)) continue; if (this.world.at(x, y) !== 1 || this.nearAvenue(...sitio(d, 4))) continue;
        const dado = next(), modelo = gris ? 'familiar' : dado < 0.22 ? 'moto' : dado < 0.49 ? 'compacto' : dado < 0.72 ? 'sedan' : dado < 0.92 ? 'campero' : dado < 0.965 ? 'zapatico' : dado < 0.998 ? 'ye' : 'amigo', traje = vestir(modelo, next);
        // Casi todos miran con el tránsito; siempre hay uno al revés.
        const moto = modelo === 'moto', con = next() < 0.88 ? -1 : 1, rumbo = Math.atan2(dx * con, dy * con) + (moto ? 0.75 : (next() - 0.5) * 0.045), s = Math.sin(rumbo), c = Math.cos(rumbo), medio = moto ? 1 : 2.1, alto = (e: number, l = 0) => t.height(x + s * e + c * l, y + c * e - s * l) + 0.04;
        const m = postura(new THREE.Matrix4(), x + s * medio, y + c * medio, alto(medio), rumbo, Math.atan2(alto(1.3) - alto(-1.3), 2.6), moto ? -0.13 : Math.atan2(alto(0, 0.8) - alto(0, -0.8), 1.6));
        out.push({ modelo, traje, tramos: [m], x, y, rumbo, solid: (moto ? [0] : [-1.3, 0, 1.3]).map((e) => [x + s * e, y + c * e, moto ? 0.5 : 0.95]) });
      }
    }); return out;
  }
  /** La camioneta gris: hay una sola en toda la ciudad. */ private gris = -1;
  private aparcados = new Map<number, Parqueado[]>(); private dejados: Parqueado[] = []; private visibles: Parqueado[] = [];
  /** El parqueado que quedó al alcance de la mano. */
  alcance(x: number, y: number) { let mejor: Parqueado | undefined, d = 2.6; for (const p of this.visibles) { if (Math.abs(p.x - x) + Math.abs(p.y - y) > 14) continue; const q = Math.min(...p.solid.map(([a, b]) => Math.hypot(a - x, b - y))); if (q < d) { d = q; mejor = p; } } return mejor; }
  /** Los que siempre están en el mismo sitio: taxis de un aeropuerto, carros de un parqueadero. */ private fijos: Parqueado[] = [];
  fijar(lista: { modelo: string; x: number; y: number; rumbo: number }[]) {
    const next = seeded(2611), t = this.plan.terrain; this.fijos = lista.map(({ modelo, x, y, rumbo }) => { const s = Math.sin(rumbo), c = Math.cos(rumbo), medio = modelo === 'zonal' ? 5.6 : 2.1; return { modelo, traje: vestir(modelo, next), tramos: [postura(new THREE.Matrix4(), x + s * medio, y + c * medio, t.height(x, y) + 0.03, rumbo, 0, 0)], x, y, rumbo, solid: (modelo === 'zonal' ? [-4.6, -3, -1.5, 0, 1.5, 3, 4.6] : [-1.3, 0, 1.3]).map((e): [number, number, number] => [x + s * e, y + c * e, modelo === 'zonal' ? 1.25 : 0.95]) }; });
  }
  sacar(p: Parqueado) { for (const l of [...this.aparcados.values(), this.dejados, this.fijos]) { const i = l.indexOf(p); if (i >= 0) l.splice(i, 1); } this.last.set(9e9, 9e9); }
  dejar(p: Parqueado) { this.dejados.push(p); if (this.dejados.length > 14) this.dejados.shift(); this.last.set(9e9, 9e9); }
  dibujar(flota: Flota) { for (const p of this.visibles) p.tramos.forEach((m, n) => { flota.tramo(p.modelo, n, m, p.traje); if (n) flota.fuelle(p.modelo, m, p.dobla ?? 0, 0, p.traje.suerte); }); }
  private roads?: Map<string, { a: Point; b: Point; reach: number }[]>;
  /** Los dos letreros de una esquina, en bandera: cada uno sale del poste a lo largo de la calle que nombra. */
  private rotular(scene: Scene, barrio: number, ring: Ring, i: number, f: Frame) {
    const n = ring.length, lado = (k: number) => { const a = ring[(k + n) % n], b = ring[(k + 1 + n) % n], size = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return { a, b, size, dx: (b[0] - a[0]) / size, dy: (b[1] - a[1]) / size }; };
    const este = lado(i), poner = (l: ReturnType<typeof lado>, d: number, alto: number, hacia: 1 | -1) => {
      const x = l.a[0] + l.dx * d + l.dy * 4, y = l.a[1] + l.dy * d - l.dx * 4, nombre = this.calles.de(barrio, x, y, [l.dx, l.dy]); if (!nombre) return;
      this.put(scene, 'letrero', { ...f, dx: l.dx, dy: l.dy }, [0.5 * hacia, alto, 0], [0.92, 0.23, 0.014], white, [this.placas.numero(nombre, this.plan.districts[barrio].nombre), 0, 0, 0]);
    };
    poner(este, Math.min(14, este.size / 2), 2.7, 1);
    // Las esquinas ochavadas traen un lado corto entre las dos calles: se salta.
    for (let k = 1, camino = 0; k < n && camino < 14; k++) { const l = lado(i - k); if (l.size > 12 && Math.abs(l.dx * este.dx + l.dy * este.dy) < 0.8) { poner(l, l.size - Math.min(14, l.size / 2), 2.94, -1); break; } camino += l.size; }
  }
  /** Calzada de barrio, lejos de las vías por donde pasa el tránsito. */
  callejera = (x: number, y: number) => this.world.at(x, y) === 1 && !this.nearAvenue(x, y);
  private nearAvenue(x: number, y: number) {
    if (!this.roads) { this.roads = new Map(); for (const v of this.plan.avenues) for (let i = 1; i < v.line.length; i++) { const a = v.line[i - 1], b = v.line[i], r = v.ancho / 2 + (v.jardin ?? 0) + 5, s = { a, b, reach: v.ancho / 2 + (v.jardin ?? 0) + 3 }; for (let cx = Math.floor((Math.min(a[0], b[0]) - r) / 60); cx <= Math.floor((Math.max(a[0], b[0]) + r) / 60); cx++) for (let cy = Math.floor((Math.min(a[1], b[1]) - r) / 60); cy <= Math.floor((Math.max(a[1], b[1]) + r) / 60); cy++) { const k = `${cx},${cy}`; (this.roads.get(k) ?? this.roads.set(k, []).get(k)!).push(s); } } }
    return (this.roads.get(`${Math.floor(x / 60)},${Math.floor(y / 60)}`) ?? []).some(({ a, b, reach }) => { const dx = b[0] - a[0], dy = b[1] - a[1], k = Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy || 1))); return Math.hypot(x - a[0] - dx * k, y - a[1] - dy * k) < reach; });
  }

  private lamps: [number, number, number][] = [];
  /** Escoge las lámparas que más se notan. Bajo techo solo cuentan las del cuarto. */
  alumbrar(x: number, y: number, z?: number) {
    const dentro = this.world.encerrado(x, y), /* En un edificio de varios pisos, las del piso de arriba pesan como si quedaran lejos. */ nivel = (f: Farol) => (dentro && z !== undefined ? Math.max(0, Math.abs(f[1] - z - 2.5) - 2.5) * 5 : 0), peso = (f: Farol) => ((f[0] - x) ** 2 + (f[2] + y) ** 2 + nivel(f) ** 2 + 4) / f[3], todas: Farol[] = [...(dentro ? [] : this.lamps.map(([a, b, c]): Farol => [a, b, c, 1, false])), ...[...this.faroles, ...this.vivos].filter((f) => f[4] === dentro && Math.abs(f[0] - x) < 45 && Math.abs(f[2] + y) < 45)].sort((a, b) => peso(a) - peso(b));
    air.uAdentro.value = dentro ? 1 : 0; air.uLamps.value.forEach((v, n) => { const f = todas[n]; if (f) v.set(f[0], f[1], f[2], f[3]); else v.set(0, -9e3, 0, 0); });
  }

  update(x: number, y: number, active: boolean) {
    this.group.visible = active; if (!active || this.last.distanceTo(new THREE.Vector2(x, y)) < 9) return; this.last.set(x, y);
    const used = new Map<string, number>(), i = Math.floor(x / 40), j = Math.floor(y / 40), blocks = new Set<number>(), solids: [number, number, number][] = [], lamps: [number, number, number][] = []; this.standing.length = 0;
    const lay = (key: string, make: () => Chunk) => {
      const it = this.cache.get(key) ?? this.cache.set(key, make()).get(key)!; solids.push(...it.solid); this.standing.push(...it.people); lamps.push(...it.lamps);
      for (const [name, b] of it.scene) { const mesh = this.meshes.get(name)!, from = used.get(name) ?? 0, n = Math.min(b.c.length / 3, mesh.instanceMatrix.count - from); if (n <= 0) continue; (mesh.instanceMatrix.array as Float32Array).set(n * 16 < b.m.length ? b.m.slice(0, n * 16) : b.m, from * 16); (mesh.instanceColor!.array as Float32Array).set(n * 3 < b.c.length ? b.c.slice(0, n * 3) : b.c, from * 3); if (b.u) (this.crops.get(name)!.array as Float32Array).set(b.u.slice(0, n * 4), from * 4); used.set(name, from + n); }
    };
    const near: [number, Building][] = []; for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) { const k = `${i + a},${j + b}`; for (const h of this.houses.get(k) ?? []) { const c = centroid(h.ring), d = Math.hypot(c[0] - x, c[1] - y); if (d < NEAR + 14) near.push([d, h]); } for (const n of this.kerbs.get(k) ?? []) blocks.add(n); }
    for (const n of blocks) lay(`m${n}`, () => this.kerb(n)); near.sort((a, b) => a[0] - b[0]); for (const [, h] of near) lay(`e${h.ring[0][0]},${h.ring[0][1]}`, () => this.house(h));
    placeWalls.forEach((p, n) => { if (p.ring.some((q) => Math.hypot(q[0] - x, q[1] - y) < 105)) lay(`l${n}`, () => this.place(p)); });
    lay(`s${i},${j}`, () => { const scene: Scene = new Map(), solid: [number, number, number][] = []; for (const f of this.postes) if (Math.hypot(f.x - x, f.y - y) < 130) { this.put(scene, 'semaforo', f, [0, 0, 0], [1, 1, 1], white, undefined, Math.PI); solid.push([f.x, f.y, 0.2]); } return { scene, solid, people: [], lamps: [] }; });
    this.lamps = lamps;
    // Los parqueados se ven mucho más allá que el resto del detalle: son los que alargan la calle.
    const lejos = new Set<number>(); for (let a = -5; a <= 5; a++) for (let b = -5; b <= 5; b++) for (const n of this.kerbs.get(`${i + a},${j + b}`) ?? []) lejos.add(n);
    this.visibles = [...this.dejados, ...this.fijos.filter((p) => Math.abs(p.x - x) < 190 && Math.abs(p.y - y) < 190)]; for (const n of lejos) this.visibles.push(...(this.aparcados.get(n) ?? this.aparcados.set(n, this.aparcar(n)).get(n)!));
    this.world.obstacles = solids; if (this.cache.size > 2600) this.cache.clear();
    { const crop = this.crops.get('letrero')!.array as Float32Array, n = used.get('letrero') ?? 0; this.placas.empezar(); for (let k = 0; k < n; k++) crop.set(this.placas.recorte(this.placas.casilla(crop[k * 4])), k * 4); }
    for (const [name, mesh] of this.meshes) { mesh.count = used.get(name) ?? 0; mesh.instanceMatrix.needsUpdate = true; mesh.instanceColor!.needsUpdate = true; const crop = this.crops.get(name); if (crop) crop.needsUpdate = true; }
  }
}
