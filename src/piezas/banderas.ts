// El Monumento a las Banderas de cerca: piso en rayos, eras de flores, las columnas con sus mujeres de piedra y las banderas al viento.
import { DE_PIE, EN_BANCA, SENTADO, type Hacer, type Quien } from '../arte/gente.ts';
import { cocido } from '../mundo/antejardin.ts';
import { angulo, ASTA, BANCO, BANCOS, BANDERAS, BORDE, CORONA, DISCO, FLORES, FOCOS, ISLA, N, PAISES, PASOS, piso, polar, RAD } from '../mundo/banderas.ts';
import type { Plan } from '../mundo/plano.ts';
import { Armado, grande, type Montado } from './hito.ts';
import { color, type Color, type Kit, type Reparto } from './kit.ts';
import type { Material, Pintura } from './pintura.ts';

const LADRILLO: Color[] = ['#bd955c', '#b28850', '#c8a26b', '#a67d48'].map((c) => cocido(color(c))), DISCOS: Color[] = ['#e9e1cf', '#ded4bf', '#f2ebdb'].map(color), BORDES = color('#d3ccbd'), FLORES_C: Color[] = ['#f2c230', '#d8382f', '#f08a2c', '#ee8fb0'].map(color), RAYA = color('#f1ede2'), FOCO = color('#3a3835');
export const ALCANCES_BANDERAS = { ban_asta: grande(27, 4000), ban_centro: grande(32, 4000), ban_era: { cerca: 15, lejos: 1400, sombra: false }, ...Object.fromEntries(['colombia', ...PAISES].map((p) => [`ban_${p}`, { cerca: 70, lejos: 2600, sombra: false }])) };
/** De dónde viene el viento: todas las banderas corren hacia el mismo lado. */
const VIENTO = 152 * RAD;

export function monumentoBanderas(plan: Plan, kit: Kit, pinta: Pintura, reparto: Reparto): Montado {
  const a = new Armado(plan, kit, BANDERAS, { ban_asta: -0.55, ban_centro: -0.6, ban_era: -0.12 }), { k, pisos, obra } = a, crudo = (x: number, f: number) => plan.terrain.crudo(...a.s.punto(x, f)) - a.s.z, tono = (c: Color, t: number): Color => [c[0] * t, c[1] * t, c[2] * t];
  /** Pedazo de anillo entre dos ángulos, a la altura que diga `z`. */
  const trozo = (r0: number, r1: number, g0: number, g1: number, z: (x: number, f: number) => number, mat: Material, c: Color, suerte = 0.5, canto = 0.05, m = pisos) => { const P = (r: number, g: number): [number, number, number] => { const [x, f] = polar(r, g); return k.p(x, z(x, f), f); }, l = ((g1 - g0) * RAD * (r0 + r1)) / 2; m.cara([P(r1, g0), P(r1, g1), P(r0, g1), P(r0, g0)], mat, c, { uv: [[0, r1], [l, r1], [l, r0], [0, r0]], ao: 0.95, canto, suerte }); };
  const anillos = (r0: number, r1: number, lado: number, z: (x: number, f: number) => number, mat: Material, tonos: Color[]) => { const n = Math.max(1, Math.round((r1 - r0) / lado)); for (let i = 0; i < n; i++) { const p = r0 + ((r1 - r0) * i) / n, q = r0 + ((r1 - r0) * (i + 1)) / n, m = Math.max(N, Math.round(((p + q) * Math.PI) / lado / N) * N); for (let j = 0; j < m; j++) trozo(p, q, (j * 360) / m, ((j + 1) * 360) / m, z, mat, tono(tonos[(i + j * 2 + ((i * j) % 3)) % tonos.length], 0.95 + ((i * 7 + j * 5) % 11) * 0.01), ((i * 5 + j * 3) % 17) / 17); } };
  const llano = () => 0, orilla = (x: number, f: number) => { const r = Math.hypot(x, f), e = Math.min(1, (ISLA - 1e-4) / r); return piso(x * e, f * e, crudo) ?? 0; };
  // Piso: disco de piedra clara, ladrillo amarillento entre las flores y alrededor, y una cinta clara al pie de las columnas.
  anillos(0.2, DISCO, 0.9, llano, 'canteria', DISCOS); anillos(DISCO, FLORES.r0, 0.5, llano, 'cocido', LADRILLO); anillos(FLORES.r1, CORONA - 1.9, 0.5, llano, 'cocido', LADRILLO); anillos(CORONA - 1.9, CORONA - 1.5, 0.4, llano, 'canteria', DISCOS); anillos(CORONA - 1.5, CORONA + 1.7, 0.53, llano, 'cocido', LADRILLO); anillos(CORONA + 1.7, ISLA - BORDE, 0.5, orilla, 'cocido', LADRILLO);
  for (let i = 0; i < N; i++) for (let j = 0; j < 13; j++) { const g0 = angulo(i) + FLORES.abre / 2, g1 = angulo(i + 1) - FLORES.abre / 2, r = FLORES.r0 + j * 0.5; for (let s = 0; s < 2; s++) trozo(r, r + 0.5, g0 + ((g1 - g0) * s) / 2, g0 + ((g1 - g0) * (s + 1)) / 2, llano, 'cocido', tono(LADRILLO[(i + j + s) % 4], 0.95 + ((i * 3 + j * 7 + s) % 9) * 0.01), ((i + j * 3) % 13) / 13); }
  // Sardinel de concreto hasta la calzada.
  for (let i = 0; i < 120; i++) { const g0 = i * 3, g1 = g0 + 3, t = 0.95 + ((i * 7) % 9) * 0.012, c = tono(BORDES, t); trozo(ISLA - BORDE, ISLA, g0, g1, (x, f) => orilla(x, f) + 0.012, 'concreto', c, (i % 7) / 7, 0.5); const [p, q] = [polar(ISLA, g0), polar(ISLA, g1)], z = [orilla(...p) + 0.012, orilla(...q) + 0.012]; obra.cara([k.p(p[0], z[0] - 0.6, p[1]), k.p(q[0], z[1] - 0.6, q[1]), k.p(q[0], z[1], q[1]), k.p(p[0], z[0], p[1])], 'concreto', c, { uv: [[0, 0], [1.1, 0], [1.1, 0.6], [0, 0.6]], ao: 0.9, canto: 0.4 }); }
  // En la calzada: la raya que separa los carriles del anillo y los pasos hasta la isla.
  const calle = (x: number, f: number) => crudo(x, f) + 0.065, enPaso = (g: number) => PASOS.some((p) => Math.abs(g - p) < 7);
  for (const r of [26.4, 30.2]) for (let g = 0; g < 360; g += 9) if (!enPaso(g)) trozo(r - 0.07, r + 0.07, g, g + 4.5, calle, 'pintada', RAYA, 0.5, 0.05, a.marcas); for (let g = 0; g < 360; g += 4) if (!enPaso(g)) trozo(21.5, 21.64, g, g + 4, calle, 'pintada', RAYA, 0.5, 0.05, a.marcas);
  for (const g of PASOS) for (let i = 0; i < 12; i++) { const r = 21.9 + i * 1.02, h = 1.7 / r / RAD; trozo(r, r + 0.5, g - h, g + h, calle, 'pintada', RAYA, 0.5, 0.05, a.marcas); }

  a.pon('ban_centro', 0, 0); a.pon('ban_colombia', ...polar(0.07, 90 - VIENTO / RAD), ASTA.centro - 0.15, VIENTO, { escala: [1.45, 1.45, 1.45], suerte: 1.4 });
  for (let i = 0; i < N; i++) { const g = angulo(i), [x, f] = polar(CORONA, g); a.pon('ban_asta', x, f, 0, g * RAD); a.pon('ban_era', ...polar((FLORES.r0 + FLORES.r1) / 2, g), 0, g * RAD, { a: FLORES_C[i % 4] }); a.pon(`ban_${PAISES[i]}`, x, f, ASTA.corona - 0.15, VIENTO + (a.azar() - 0.5) * 0.24, { luz: -0.5, suerte: 1.02 + a.azar() * 0.9 }); }
  for (const g of BANCOS) a.pon('lou_banco', ...polar(BANCO, g), 0, g * RAD, { luz: 0 });
  // De noche la luz sube desde el piso a cada columna.
  FOCOS.forEach(([x, f], i) => { obra.caja(k, [x, 0.03, f], [0.3, 0.07, 0.3], 'hierro', FOCO, { canto: 0.5 }); if (i % 2 === 0) a.luz(x, f, 1.1, 0.5); }); for (const g of BANCOS) a.luz(...polar(2.2, g), 1.4, 0.45);

  // Quien llega de paseo, quien toma la foto y quien cuida las flores.
  const quien: Quien[] = ['universitaria', 'abuelo', 'senora', 'viajera', 'estudiante', 'madre', 'deportista', 'oficinista', 'abuela', 'colegiala'], uno = () => quien[Math.floor(a.azar() * quien.length)], pie = (p: [number, number], q: [number, number], w: Quien, hace: Hacer) => a.quieto(...p, ...q, w, DE_PIE, piso(...p, crudo) ?? 0, false, hace);
  pie(polar(13.9, 12), polar(CORONA, 0), 'viajera', 'foto'); pie(polar(15.2, 6.5), polar(13.9, 12), 'estudiante', 'saluda'); pie(polar(14.6, 98), polar(CORONA, 90), 'abuelo', 'contempla'); pie(polar(14.9, 101), polar(CORONA, 90), 'colegiala', 'contempla'); pie(polar(13.7, 189), polar(CORONA, 198), 'universitaria', 'foto'); pie(polar(5.9, 27), polar(9, 20), 'campesino', 'agachado'); pie(polar(13.6, 250), polar(10, 252), 'obrero', 'barre'); pie(polar(14.4, 300), polar(15.1, 303), 'senora', 'charla'); pie(polar(15.1, 303), polar(14.4, 300), 'madre', 'charla'); pie(polar(5.9, 171), polar(0, 0), 'hincha', 'contempla');
  BANCOS.forEach((g, i) => { for (const s of i % 2 ? [-1, 1] : [0.4]) { const [x, f] = polar(BANCO, g), [X, F] = polar(20, g), c = Math.cos(g * RAD), e = Math.sin(g * RAD); a.quieto(x + c * s * 0.5, f - e * s * 0.5, X, F, uno(), SENTADO, EN_BANCA, false, i === 2 ? 'lee' : 'charla'); } });
  return a.cerrar(pinta, reparto);
}
