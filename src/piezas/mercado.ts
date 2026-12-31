// Plazas de mercado que se caminan por dentro: naves, puestos surtidos, quien vende y quien viene a mercar.
import * as THREE from 'three';
import { dress } from '../arte/aire.ts';
import type { Farol } from '../arte/detalle.ts';
import { CONVERSA, DE_PIE, type Quien, type Quieto } from '../arte/gente.ts';
import type { Collider } from '../mundo/ciudad.ts';
import { dado, type Point, type Ring } from '../mundo/lote.ts';
import { NAVE, plazas } from '../mundo/mercado.ts';
import type { Plan } from '../mundo/plano.ts';
import { planta } from '../mundo/torres.ts';
import { color, Marco, Masa, Tanda, type Kit, type Reparto } from './kit.ts';
import type { Pintura } from './pintura.ts';
import { solar } from './torres.ts';
import { Hojas } from './transmi.ts';

const alcance = (nombres: string, cerca: number, lejos: number, sombra = true) => Object.fromEntries(nombres.split(' ').map((n) => [`mer_${n}`, { cerca, lejos, sombra }]));
export const ALCANCES_MERCADO = {
  ...alcance('techo muro', 20, 1400), ...alcance('portada', 34, 1400), ...alcance('columna', 17, 260), ...alcance('cercha', 15, 170, false), ...alcance('piso', 12, 130, false), ...alcance('descargue', 22, 220),
  ...alcance('frutas flores hierbas verduras artesanias', 7, 52, false), ...alcance('carnes pescado quesos granos cocina jugos', 7, 52, false), ...alcance('persiana', 12, 70, false), ...alcance('mesa_larga butaca', 9, 40, false), ...alcance('plato_ajiaco plato_bandeja plato_caldo plato_lechona', 6, 22, false),
};
const VENDEN: Quien[] = ['vendedora', 'campesino', 'senora', 'vendedora', 'abuela', 'campesino', 'madre'], MERCAN: Quien[] = ['senora', 'abuela', 'madre', 'abuelo', 'universitaria', 'oficinista', 'artista', 'estudiante', 'ejecutiva', 'obrero'], TINTES = ['#2f6d5a', '#a5462f', '#c98a2a', '#2f5f8a', '#8a3a4a', '#4c7a3a'], HIERROS = ['#2f6d5a', '#2f5f7a', '#7a3a30', '#3f6a4a'];

/** Nombres de las plazas en letra de molde, para el tablero de la portada. */
function letreros(nombres: string[]) {
  const c = document.createElement('canvas'), W = 1024, H = 128, g = c.getContext('2d')!, sitio = new Map<string, [number, number, number, number]>(); c.width = W; c.height = H * nombres.length; g.textAlign = 'center'; g.textBaseline = 'middle';
  nombres.forEach((n, i) => { const y = i * H; g.fillStyle = '#ead9b4'; g.fillRect(0, y, W, H); g.strokeStyle = '#8a4a30'; g.lineWidth = 5; g.strokeRect(12, y + 12, W - 24, H - 24); g.font = '700 76px Georgia, "Times New Roman", serif'; const t = n.replace(/^Plaza de Mercado de /, 'Plaza de ').toUpperCase(); g.fillStyle = 'rgba(70,30,14,.35)'; g.fillText(t, W / 2 + 3, y + H / 2 + 7, W - 90); g.fillStyle = '#7a2f1d'; g.fillText(t, W / 2, y + H / 2 + 4, W - 90); sitio.set(n, [0.002, 1 - (y + H - 1) / c.height, 0.998, 1 - (y + 1) / c.height]); });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const material = new THREE.MeshLambertMaterial({ map: t }); dress(material); return { sitio, material };
}

export type Mercados = { grupo: THREE.Group; faroles: Farol[]; gente: Quieto[]; choques: Collider[]; rutas: Ring[]; techos: { ring: Ring; z: number }[] };
export function mercados(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto): Mercados {
  const o: Mercados = { grupo: new THREE.Group(), faroles: [], gente: [], choques: [], rutas: [], techos: [] }, lista = plazas(plan), piso = new Masa(), avisos = new Hojas(), letras = letreros(lista.map((p) => p.nombre)), cajas = new Map<string, THREE.Box3>(); o.grupo.name = 'mercados';
  const caja = (n: string) => { let b = cajas.get(n); if (!b) { const g = kit.formas.get(n)!.b; g.computeBoundingBox(); cajas.set(n, (b = g.boundingBox!)); } return b; };
  for (const p of lista) {
    const tanda = new Tanda(kit), k = new Marco(p.origen, planta(p, 1, 0), p.z), azar = dado(`plaza ${p.id}`), uno = <T,>(l: readonly T[]) => l[Math.floor(azar() * l.length)], ring = (x0: number, x1: number, f0: number, f1: number): Ring => [planta(p, x0, f0), planta(p, x1, f0), planta(p, x1, f1), planta(p, x0, f1)], mira = (a: Point, b: Point) => -Math.atan2(b[0] - a[0], b[1] - a[1]);
    // La estructura va de un solo color en toda la plaza; cada puesto se pinta como quiere su dueño.
    const hierro = color(uno(HIERROS)), LUZ: Record<string, number> = { mer_techo: 0.05, mer_cercha: 0.05, mer_columna: 0.05, mer_piso: 0.06, mer_muro: 0, mer_portada: 0 };
    for (const a of p.apoyos) tanda.poner(a.pieza, k.m(a.x, a.z, a.f, { giro: (a.giro * Math.PI) / 180 }), { a: a.pieza in LUZ ? hierro : color(uno(TINTES)), b: color('#efe6d2'), suerte: azar(), luz: LUZ[a.pieza] ?? 0.1 });
    for (const a of p.apoyos) if (a.pieza === 'mer_butaca') o.choques.push({ ring: ring(a.x - 0.17, a.x + 0.17, a.f - 0.17, a.f + 0.17), top: p.z + 0.5 });
    solar(piso, p, k, 0.6, color('#c9bfae'), [-p.medio, p.medio, -p.inicio - p.prof, -p.inicio]);
    for (const [x0, x1, f0, f1] of p.muros) o.choques.push({ ring: ring(x0, x1, f0, f1), top: p.z + 5 }); for (const [x, f] of p.columnas) o.choques.push({ ring: ring(x - 0.24, x + 0.24, f - 0.24, f + 0.24), top: p.z + 5 });
    // Cada puesto frena con su propio tamaño; quien atiende se para en la esquina y quien compra, al frente.
    for (const q of p.puestos) {
      const b = caja(q.pieza), hondo = Math.max(0.3, -b.min.z), ancho = b.max.x - b.min.x, x = [q.x - q.s * b.max.z, q.x + q.s * hondo]; o.choques.push({ ring: ring(Math.min(...x), Math.max(...x), q.f - ancho / 2, q.f + ancho / 2), top: p.z + (q.pieza === 'mer_mesa_larga' ? 0.85 : 2.4) }); if (q.pieza === 'mer_persiana') continue;
      if (q.pieza === 'mer_mesa_larga') { for (const u of [-0.7, 0.4]) if (azar() < 0.55) { const a = planta(p, q.x - q.s * 0.72, q.f + u); o.gente.push({ x: a[0], y: a[1], turn: mira(a, planta(p, q.x + q.s, q.f + u)), quien: uno(MERCAN), pose: DE_PIE }); } continue; }
      const medio = ancho / 2, lado = azar() < 0.5 ? 1 : -1; if (azar() < 0.62) { const a = planta(p, q.x - q.s * 0.36, q.f + lado * (medio - 0.35)), c = planta(p, q.x - q.s * 3, q.f - lado * 0.6); o.gente.push({ x: a[0], y: a[1], turn: mira(a, c), quien: uno(VENDEN), pose: azar() < 0.5 ? CONVERSA : DE_PIE, hace: 'vende' }); if (azar() < 0.55) { const d = planta(p, q.x - q.s * 0.72, q.f - lado * 0.35); o.gente.push({ x: d[0], y: d[1], turn: mira(d, azar() < 0.5 ? a : planta(p, q.x + q.s, q.f)), quien: uno(MERCAN), pose: azar() < 0.4 ? CONVERSA : DE_PIE }); } }
    }
    for (const x of p.ejes) { for (let y = 6; y < p.prof; y += 12) { const q = k.p(x, 4.4, -p.inicio - y); o.faroles.push([q[0], q[1], q[2], 1.05, false]); } o.techos.push({ ring: ring(x - NAVE / 2, x + NAVE / 2, -p.inicio - p.prof, -p.inicio), z: p.z + 5 }); }
    // Vueltas de mercado: se baja por un pasillo y se sube por el otro.
    const f0 = -p.inicio - p.calles[0], f1 = -p.inicio - p.calles[p.calles.length - 1]; for (let i = 0; i + 1 < p.ejes.length; i++) { const a = p.ejes[i], b = p.ejes[i + 1], r: Ring = []; for (let f = f0; f > f1; f -= 6) r.push(planta(p, a + 0.45, f)); r.push(planta(p, a + 0.45, f1)); for (let f = f1; f < f0; f += 6) r.push(planta(p, b - 0.45, f)); r.push(planta(p, b - 0.45, f0)); o.rutas.push(r); }
    for (const x of p.puertas) for (const w of [1, -1]) { const f = w > 0 ? -p.inicio + 0.388 + 0.072 : -p.inicio - p.prof - 0.388 - 0.072, h = 2.42 * w; avisos.letrero([k.p(x - h, 5.52, f), k.p(x + h, 5.52, f), k.p(x + h, 6.11, f), k.p(x - h, 6.11, f)], letras.sitio.get(p.nombre)!); const q = k.p(x, 4.2, w > 0 ? -p.inicio + 1.4 : -p.inicio - p.prof - 1.4); o.faroles.push([q[0], q[1], q[2], 0.55, false]); }
    reparto.sumar(`mercado ${p.id}`, tanda);
  }
  const m = piso.malla(pinta.suelo); m.castShadow = false; m.name = 'plazas de mercado'; o.grupo.add(m, avisos.malla(letras.material)); return o;
}
