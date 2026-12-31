// Plaza de La Santamaría de cerca: 36 gajos de ladrillo, la puerta grande abierta, el túnel, las gradas y una noche de copla en el ruedo.
import * as THREE from 'three';
import type { Farol } from '../arte/detalle.ts';
import { CUENTA, DE_PIE, SENTADO, type Quien, type Quieto, type Hacer } from '../arte/gente.ts';
import { dado } from '../mundo/lote.ts';
import type { Plan, Point, Ring } from '../mundo/plano.ts';
import { ABIERTO, ANDEN, APOTEMA, CIELO, ESCALERA, GAJOS, GRADA, huella, MEDIA_PUERTA, NICHO, PASO, peldano, pisoEn, plaza, RUEDO } from '../mundo/santamaria.ts';
import type { Taller } from './cuadra.ts';
import { color, Marco, Masa, Tanda, type Color, type Kit, type Reparto } from './kit.ts';
import { cuerda } from './lugar.ts';
import { MATERIAL, type Pintura } from './pintura.ts';
import { losa, plano, type P3 } from './trazos.ts';

const RAD = Math.PI / 180, LADRILLO: Color = [0.579, 0.254, 0.127], PIEDRA: Color = [0.485, 0.296, 0.187], LAJA = color('#dcc7a8'), CANTO = color('#cdbb9f'), HIERRO = color('#3b3f42');
/** Reflectores: cuánta luz de noche le llega a cada pieza. */
const BANO: Record<string, number> = { san_gajo: -0.2, san_portada: -0.36, san_torreon: -0.34, san_tendido: -0.07, san_ruedo: -0.05 };
export const ALCANCES_SANTAMARIA = { ...Object.fromEntries(['san_gajo', 'san_portada', 'san_portada_abierta', 'san_torreon'].map((n) => [n, { cerca: 34, lejos: 1500, sombra: true }])), san_tendido: { cerca: 110, lejos: 1100, sombra: true }, san_hoja_i: { cerca: 26, lejos: 260, sombra: true }, san_hoja_d: { cerca: 26, lejos: 260, sombra: true } };

/** La portada llega con la puerta cerrada: aquí se le sacan las hojas, para abrirlas, y el muro macizo de atrás, que se vuelve a armar con su hueco. */
function abrir(kit: Kit) {
  const par = kit.formas.get('san_portada')!, parte = (g: THREE.BufferGeometry, pasa: (x: number, z: number, f: number, w: number, m: number, pie: number) => boolean) => {
    const p = g.getAttribute('position'), d = g.getAttribute('dato'), ix = g.getIndex()!, out: number[] = []; for (let i = 0; i < ix.count; i += 3) { const t = [0, 1, 2].map((k) => ix.getX(i + k)), xs = t.map((v) => p.getX(v)); if (pasa((xs[0] + xs[1] + xs[2]) / 3, (p.getY(t[0]) + p.getY(t[1]) + p.getY(t[2])) / 3, (p.getZ(t[0]) + p.getZ(t[1]) + p.getZ(t[2])) / 3, Math.max(...xs) - Math.min(...xs), Math.round(d.getW(t[0]) * 255), Math.min(...t.map((v) => p.getY(v))))) out.push(...t); }
    const n = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(g.attributes)) n.setAttribute(k, a); n.setIndex(out); return n;
  };
  /* Los barrotes suben de corrido hasta el arco: se van con las hojas y ahí se recortan. */ const hoja = (x: number, z: number, f: number, m: number, pie: number) => Math.abs(x) < 2.55 && f > 0.68 && (m === 9 ? pie < 5.7 : (m === 2 || m === 15) && z < 5.86), macizo = (w: number, m: number, f: number) => m === 18 && w > 7 && (Math.abs(f - 0.73) < 0.03 || Math.abs(f + 1.12) < 0.03);
  kit.formas.set('san_portada_abierta', { a: parte(par.a, (x, z, f, w, m, pie) => !hoja(x, z, f, m, pie) && !macizo(w, m, f)), b: parte(par.b, (x, z, f, w, m, pie) => !hoja(x, z, f, m, pie) && !macizo(w, m, f)) });
  // Cada hoja queda con su bisagra en el origen.
  for (const [nombre, s] of [['san_hoja_i', -1], ['san_hoja_d', 1]] as const) { const suya = (g: THREE.BufferGeometry) => { const n = parte(g, (x, z, f, _w, m, pie) => x * s > 0 && hoja(x, z, f, m, pie)), p = n.getAttribute('position').clone(); for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) - s * MEDIA_PUERTA, Math.min(5.84, p.getY(i)), p.getZ(i) - 0.8); n.setAttribute('position', p); n.computeBoundingSphere(); return n; }; kit.formas.set(nombre, { a: suya(par.a), b: suya(par.b) }); }
  // La arena es amarilla y pareja, no tierra de jardín.
  for (const g of Object.values(kit.formas.get('san_ruedo')!)) { const d = g.getAttribute('dato'), p = g.getAttribute('propio'); for (let i = 0; i < d.count; i++) if (Math.round(d.getW(i) * 255) === 11) { d.setW(i, MATERIAL.arena / 255); p.setXYZ(i, 0.74, 0.53, 0.29); } }
}

export function santamaria(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto) {
  const grupo = new THREE.Group(), faroles: Farol[] = [], gente: Quieto[] = [], techos: { ring: Ring; z: number }[] = [], q = plaza(plan); grupo.name = 'santamaria'; if (!q) return { grupo, faroles, gente, techos };
  abrir(kit); /* Los pisos van aparte: la ciudad adelanta los suyos en profundidad y de lejos los taparía. */ const m = new Masa(), bajo = new Masa(), t = new Tanda(kit), azar = dado('santamaria'), z = q.z;
  /** Marco del gajo `j`: `x` corre hacia la derecha de quien lo mira por fuera y `f` sale desde la apotema. */
  const gajo = (j: number) => { const a = j * 10 * RAD, N: Point = [q.F[0] * Math.cos(a) + q.U[0] * Math.sin(a), q.F[1] * Math.cos(a) + q.U[1] * Math.sin(a)], o: Point = [q.centro[0] + N[0] * APOTEMA, q.centro[1] + N[1] * APOTEMA]; return new Marco(o, [o[0] - N[1], o[1] + N[0]], z); }, frente = gajo(0), F = (f: number) => f - APOTEMA;
  const pon = (pieza: string, k: Marco, x = 0, f = 0, giro = 0, alto = 0) => t.poner(pieza, k.m(x, alto, f, { giro }), { luz: BANO[pieza.replace('_abierta', '')] ?? BANO.san_portada, suerte: 0.3 + azar() * 0.6 });
  for (let j = 0; j < GAJOS; j++) { const k = gajo(j), puerta = j % 18 === 0; pon(!puerta ? 'san_gajo' : j ? 'san_portada' : 'san_portada_abierta', k); if (j) pon('san_tendido', k); if (puerta) for (const s of [-1, 1]) pon('san_torreon', k, s * 4.424); }
  pon('san_hoja_i', frente, -MEDIA_PUERTA, 0.76, 92 * RAD); pon('san_hoja_d', frente, MEDIA_PUERTA, 0.76, -92 * RAD);

  // Muro de la portada con su hueco, por fuera y por dentro.
  const H = MEDIA_PUERTA, D = 5.8, muro = (k: Marco, x0: number, x1: number, z0: number, z1: number, f: number, ao: number | number[] = 0.9) => plano(m, k, x0, x1, z0, z1, f, 'ladrillo', LADRILLO, { ao, canto: 0.05, suerte: 0.4 });
  for (const [a, b, c, d] of [[-4.01, -H, 0, 18.04], [H, 4.01, 0, 18.04], [-H, H, 9.45, 18.04]]) muro(frente, a, b, c, d, 0.73); { const k = new Marco(frente.planta(4.01, -1.12), frente.planta(-4.01, -1.12), z); for (const [a, b, c, d] of [[0, 4.01 - H, 0, 18.04], [4.01 + H, 8.02, 0, 18.04], [4.01 - H, 4.01 + H, D, 18.04]]) muro(k, a, b, c, d, 0, 0.7); }
  const canto = (x: number, f0: number, f1: number, z0: number, z1: number, mira: number, mat: 'ladrillo' | 'panete' = 'ladrillo', ao = 0.75) => { const p: P3[] = [frente.p(x, z0, mira > 0 ? f1 : f0), frente.p(x, z0, mira > 0 ? f0 : f1), frente.p(x, z1, mira > 0 ? f0 : f1), frente.p(x, z1, mira > 0 ? f1 : f0)], u = mira > 0 ? [f1, f0] : [f0, f1]; m.cara(p, mat, LADRILLO, { uv: [[u[0], z0], [u[1], z0], [u[1], z1], [u[0], z1]], ao: [ao * 0.7, ao * 0.7, ao, ao], canto: 0.05, suerte: 0.4 }); };
  for (const s of [-1, 1]) canto(s * H, -1.12, 0.73, 0, D, -s); losa(m, frente, -H, H, -1.12, 0.73, D, 'canteria', CANTO, { ao: 0.6 }, true);

  // Túnel: nicho de las hojas, paso bajo las gradas y tramo a cielo abierto hasta la arena.
  const n0 = F(NICHO), a0 = F(ABIERTO), r0 = F(RUEDO), W = H + 0.12; for (const s of [-1, 1]) { canto(s * W, n0, -1.12, 0, D, -s); muro(frente, Math.min(s * PASO, s * W), Math.max(s * PASO, s * W), 0, D, n0, 0.6); canto(s * PASO, a0, n0, 0, CIELO, -s); }
  losa(m, frente, -W, W, n0, -1.12, D, 'panete', LAJA, { ao: 0.5 }, true); losa(m, frente, -PASO, PASO, a0, n0, CIELO, 'panete', LAJA, { ao: 0.55 }, true); muro(frente, -PASO, PASO, CIELO, D, n0, 0.6);
  for (let f = a0 + 1.4; f < n0; f += 2.7) { m.caja(frente, [0, CIELO - 0.16, f], [PASO * 2, 0.32, 0.42], 'ladrillo', LADRILLO, { ao: 0.7, canto: 0.2 }); for (const s of [-1, 1]) m.caja(frente, [s * (PASO - 0.09), CIELO / 2 - 0.1, f], [0.18, CIELO - 0.2, 0.42], 'ladrillo', LADRILLO, { ao: 0.75, canto: 0.2 }); }
  for (let f = r0 - 0.5; f < 1.2; f += 1.3) losa(bajo, frente, -(f > n0 ? W : PASO), f > n0 ? W : PASO, f, Math.min(1.2, f + 1.29), 0.02, 'laja', LAJA, { ao: f > a0 ? 0.75 : 1, suerte: (f * 0.37 + 20) % 1 });
  // Gradas del gajo de la puerta, enteras arriba del túnel y partidas en dos a los lados del paso.
  const { desde, fondo, n } = GRADA, G = (r: number) => r * Math.tan(5 * RAD); for (let i = 0; i < n; i++) {
    const r = desde + i * fondo, z1 = huella(r + 0.1), z0 = i ? huella(r - 0.1) : 0, s1 = r + fondo, corte = r < ABIERTO - 0.1, su = (i * 0.37) % 1; const tramo = (x0: number, x1: number, y0: number, y1: number) => { if (Math.max(x1 - x0, y1 - y0) < 0.03) return; const atras = new Marco(frente.planta(x1, F(r)), frente.planta(x0, F(r)), z); if (x1 - x0 > 0.03) plano(m, atras, 0, x1 - x0, z0, z1, 0, i ? 'laja' : 'madera', i ? PIEDRA : color('#7c2f22'), { ao: [0.65, 0.65, 1, 1], canto: 0.2, suerte: su }); m.cara([frente.p(y0, z1, F(s1)), frente.p(x0, z1, F(r)), frente.p(x1, z1, F(r)), frente.p(y1, z1, F(s1))], 'laja', PIEDRA, { uv: [[y0, s1], [x0, r], [x1, r], [y1, s1]], normal: [0, 1, 0], ao: [0.75, 1, 1, 0.75], canto: 0.15, suerte: su }); };
    if (corte) { tramo(-G(r), -PASO, -G(s1), -PASO); tramo(PASO, G(r), PASO, G(s1)); for (const s of [-1, 1]) if (s < 0 || r > 25.3 || r < 24.5) canto(s * PASO, F(r), F(s1), 0, z1, -s); } else tramo(-G(r), G(r), -G(s1), G(s1));
  }
  { const atras = new Marco(frente.planta(PASO, a0), frente.planta(-PASO, a0), z), alto = huella(ABIERTO + 0.1); muro(atras, 0, PASO * 2, CIELO, alto + 0.9, 0.02); m.caja(atras, [PASO, alto + 0.95, 0], [PASO * 2 + 0.1, 0.1, 0.3], 'canteria', CANTO, { canto: 0.4 }); losa(m, frente, -G(44.1), G(44.1), F(42.005), F(44.1), 12.22, 'laja', PIEDRA, { ao: 0.9 }); }
  // Escalera del túnel a las gradas.
  { const { x0, x1, abajo, arriba, z: Z, pasos } = ESCALERA, h = (abajo - arriba) / pasos; for (let i = 0; i < pasos; i++) { const f = abajo - i * h, alto = ((i + 1) * Z) / pasos; plano(m, frente, x0, x1, alto - Z / pasos, alto, F(f), 'canteria', CANTO, { ao: 0.85, canto: 0.3 }); losa(m, frente, x0, x1, F(f - h), F(f), alto, 'laja', LAJA, { ao: [1, 1, 0.7, 0.7], canto: 0.3, suerte: (i * 0.37) % 1 }); canto(x0, F(f - h), F(f), 0, alto, -1); } losa(m, frente, x0, x1, F(24.68), F(arriba), Z, 'laja', LAJA); canto(x0, F(24.68), F(arriba), 0, Z, -1); { const atras = new Marco(frente.planta(x1, F(24.68)), frente.planta(x0, F(24.68)), z); muro(atras, 0, x1 - x0, 0, Z + 0.9, 0); }
    for (let i = 0; i <= 5; i++) { const f = 24.8 + i * 1.15, b = peldano(f); m.caja(frente, [x0 + 0.05, b + 0.48, F(f)], [0.05, 0.96, 0.05], 'hierro', HIERRO); if (i < 5) { const g = f + 1.15, A = frente.p(x0 + 0.05, b + 0.96, F(f)), B = frente.p(x0 + 0.05, peldano(g) + 0.96, F(g)); for (const d of [0, 0.4]) for (const l of [0, 1]) m.cara(l ? [[A[0], A[1] - d, A[2]], [B[0], B[1] - d, B[2]], [B[0], B[1] - d + 0.05, B[2]], [A[0], A[1] - d + 0.05, A[2]]] : [[B[0], B[1] - d, B[2]], [A[0], A[1] - d, A[2]], [A[0], A[1] - d + 0.05, A[2]], [B[0], B[1] - d + 0.05, B[2]]], 'hierro', HIERRO); } } }

  // Andén de laja alrededor y basamento que esconde el encuentro con la tierra.
  for (let j = 0; j < GAJOS * 2; j++) { const a = (j - 0.5) * 5 * RAD, b = (j + 0.5) * 5 * RAD, P = (r: number, g: number, h: number): P3 => { const p = q.punto(r * Math.sin(g), r * Math.cos(g)); return [p[0], z + h, -p[1]]; }, su = (j * 0.37) % 1, uv = (r: number, g: number) => [r * g, r]; for (const [r, s] of [[45.4, 47.4], [47.4, ANDEN]]) bajo.cara([P(r, a, 0), P(r, b, 0), P(s, b, 0), P(s, a, 0)], 'laja', LAJA, { normal: [0, 1, 0], uv: [uv(r, a), uv(r, b), uv(s, b), uv(s, a)], ao: r < 46 ? [0.55, 0.55, 1, 1] : 1, suerte: su, canto: 0.08 }); m.cara([P(ANDEN, b, 0), P(ANDEN, a, 0), P(ANDEN, a, -0.7), P(ANDEN, b, -0.7)].reverse() as P3[], 'piedra', CANTO, { canto: 0.4, suerte: su }); }

  // Cables de bombillos de grada a grada y luces: ámbar en los arcos, tenue adentro.
  const o = { masa: m, reparto: t, faroles: [] } as unknown as Taller; for (let i = 0; i < 4; i++) { const a = (i * 45 + 22) * RAD, P = (s: number): P3 => { const p = q.punto(s * 42.9 * Math.sin(a), s * 42.9 * Math.cos(a)); return [p[0], z + 13.3, -p[1]]; }; cuerda(o, P(-1), P(1), 4.3 - i * 0.35, { bombillos: 1.35, grueso: 0.03 }); }
  const luz = (x: number, f: number, h: number, fuerza: number, dentro = false) => { const p = q.punto(x, f); faroles.push([p[0], z + h, -p[1], fuerza, dentro]); }; for (const s of [-1, 1]) luz(s * 3.4, 48.6, 2.6, 0.9); luz(0, 44, 4.3, 0.7, true); luz(0, 36, 4.2, 0.7, true); luz(0, 27.5, 3.6, 0.5); for (let j = 2; j < GAJOS; j += 3) luz(48 * Math.sin(j * 10 * RAD), 48 * Math.cos(j * 10 * RAD), 1.8, 0.7); for (let i = 0; i < 5; i++) luz(i ? 13 * Math.cos(i * 1.571) : 0, i ? 13 * Math.sin(i * 1.571) : 0, 8.4, 0.9);
  techos.push({ ring: [q.punto(-W, ABIERTO), q.punto(W, ABIERTO), q.punto(W, 45.2), q.punto(-W, 45.2)], z: z + CIELO });

  // Copla en la arena: alguien cuenta, los demás hacen rueda y otros miran desde la grada.
  const quien: Quien[] = ['senora', 'estudiante', 'abuelo', 'universitaria', 'artista', 'oficinista'], pone = (x: number, f: number, haciaX: number, haciaF: number, que: Quien, pose: number, hace?: Hacer) => { const p = q.punto(x, f), h = q.punto(haciaX, haciaF); gente.push({ x: p[0], y: p[1], turn: -Math.atan2(h[0] - p[0], h[1] - p[1]), quien: que, pose, hace, z: z + (pisoEn(x, f) ?? 0) + (pose !== SENTADO ? 0 : Math.hypot(x, f) < RUEDO ? -0.49 : -0.9) });
    if (pose === SENTADO && Math.hypot(x, f) < RUEDO) { const l = Math.hypot(h[0] - p[0], h[1] - p[1]), d: Point = [(h[0] - p[0]) / l, (h[1] - p[1]) / l]; t.poner('ofi_silla', new Marco(p, [p[0] - d[1], p[1] + d[0]], z).m(0, 0.05, 0.02), { a: color(['#c23a2b', '#e8e4da', '#1f6f8c', '#d99a26'][Math.floor(azar() * 4)]), suerte: azar() }); } };
  pone(0, -3, 0, 6, 'cuentero', CUENTA); for (let i = 0; i < 11; i++) { const a = (-75 + i * 15 + azar() * 6) * RAD, r = 5.4 + (i % 2) * 1.5; pone(r * Math.sin(a), -3 + r * Math.cos(a), 0, -3, quien[i % 6], i % 4 === 3 ? DE_PIE : SENTADO, 'publico'); }
  for (let i = 0; i < 34; i++) { const a = (18 + azar() * 324) * RAD, r = GRADA.desde + GRADA.fondo * (1 + Math.floor(azar() * 13)) + 0.2; pone(r * Math.sin(a), r * Math.cos(a), 0, 0, quien[Math.floor(azar() * 6)], SENTADO, 'publico'); if (azar() < 0.5) { const b = a + 0.95 / r; pone(r * Math.sin(b), r * Math.cos(b), 0, 0, quien[Math.floor(azar() * 6)], SENTADO, 'publico'); } }

  reparto.sumar('santamaria', t);
  const una = (g: THREE.BufferGeometry, material: THREE.Material, nombre: string, matriz: THREE.Matrix4, luz: number, sombra = true) => { const malla = new THREE.InstancedMesh(g, material, 1); malla.setMatrixAt(0, matriz); malla.name = nombre; malla.castShadow = sombra; malla.receiveShadow = true; malla.frustumCulled = false; for (const [k, w] of [['tinteA', luz], ['tinteB', 0.4]] as const) g.setAttribute(k, new THREE.InstancedBufferAttribute(new Float32Array([1, 1, 1, w]), 4)); grupo.add(malla); }, YA = new THREE.Matrix4();
  una(m.malla(pinta.material).geometry, pinta.material, 'santamaria', YA, -0.12); una(bajo.malla(pinta.suelo).geometry, pinta.suelo, 'santamaria pisos', YA, -0.05, false);
  una(kit.formas.get('san_ruedo')!.a.clone(), pinta.suelo, 'santamaria arena', new Marco(q.centro, [q.centro[0] - q.F[1], q.centro[1] + q.F[0]], z).m(0, 0), BANO.san_ruedo, false);
  return { grupo, faroles, gente, techos };
}
