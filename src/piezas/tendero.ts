// Tendero: levanta la cuadra comercial local por local, con sus avisos encendidos, y monta los puestos de la calle.
import { CONVERSA, DE_PIE, type Quien } from '../arte/gente.ts';
import type { Puesto } from '../mundo/ambulantes.ts';
import type { Lado } from '../mundo/barrio.ts';
import { BAJOS, type Local, type Negocio, type Oficio } from '../mundo/comercio.ts';
import { dado } from '../mundo/lote.ts';
import type { Taller } from './cuadra.ts';
import { color, Marco } from './kit.ts';
import { plantar } from './lugar.ts';
import { cara, pared, tinteDe } from './muros.ts';
import { BANDERAS, DEL_COMERCIO } from './pintadas.ts';

const AZOTEA = color('#bfb5a5'), CLARO = color('#f1e9da'), VECINOS: Quien[] = ['senora', 'oficinista', 'ejecutiva', 'abuelo', 'abuela', 'universitaria', 'estudiante', 'madre', 'artista', 'rapera', 'colegial', 'domiciliario', 'roquero', 'hincha'];
/** Quién atiende cada puesto. */
const ATIENDE: Record<string, Quien[]> = { ofi_reciclaje: ['reciclador'], ofi_verdulero: ['campesino', 'vendedora'], ofi_frutas: ['vendedora', 'campesino', 'vendedora'], ofi_lustrabotas: ['abuelo'], ofi_libros: ['artista', 'abuelo'], ofi_plastico: ['estudiante', 'rapera', 'vendedora'], ofi_periodicos: ['abuelo', 'vendedora'] };
const alcance = (nombres: string[], cerca: number, lejos: number, sombra = true) => Object.fromEntries(nombres.map((n) => [n, { cerca, lejos, sombra }]));
export const ALCANCES_COMERCIO = {
  ...alcance(['com_local_ropa', 'com_panaderia', 'com_local_zapatos', 'com_local_telas', 'com_cafeteria', 'com_ferreteria', 'com_pasaje'], 16, 100, false), ...alcance(['com_persiana', 'com_persiana_media'], 17, 130, false), ...alcance(['com_ventana_bodega', 'com_ventana_oficina'], 13, 112, false), ...alcance(['com_vidrio_espejo'], 14, 150, false), ...alcance(['com_aviso_caja', 'com_aviso_bandera', 'com_toldo'], 18, 150), ...alcance(['com_losa'], 12, 95, false), ...alcance(['com_aire', 'com_aviso_neon'], 15, 90), ...alcance(['com_pasacalle'], 18, 160), ...alcance(['com_maniqui', 'com_maniqui_media', 'com_perchero'], 14, 70),
  ...alcance(['ofi_tintos', 'ofi_frutas', 'ofi_arepas', 'ofi_obleas', 'ofi_jugos', 'ofi_dulces', 'ofi_perros', 'ofi_flores', 'ofi_periodicos', 'ofi_plastico', 'ofi_libros', 'ofi_lustrabotas', 'ofi_verdulero', 'ofi_carpa', 'ofi_reciclaje'], 17, 110), ...alcance(['ofi_bultos', 'ofi_basura', 'ofi_guacales', 'ofi_silla', 'ofi_mesa'], 14, 75), ...alcance(['ofi_sombrilla', 'ofi_sombrilla_cerrada'], 20, 130),
};
const PROPIOS = DEL_COMERCIO.reduce((m, [g], i) => m.set(g, [...(m.get(g) ?? []), i]), new Map<Oficio, number[]>());
/** El aviso que le toca a un local entre los de su gremio. */
const avisoDe = ({ oficio, aviso }: Local) => { const l = PROPIOS.get(oficio)!; return l[aviso % l.length]; };

export function* levantarNegocio(o: Taller, q: Negocio): Generator<void> {
  const { masa: m } = o, azar = dado(`mostrador ${q.id}`), pintura = color(['#3f5d6b', '#7a2f28', '#3d4a3a', '#4a4038'][Math.floor(azar() * 4)]), marco = (l: Lado) => new Marco(l.a, l.b, q.piso), alero = color(q.alero), pretil = 0.52;
  const bajo = (l: Lado, x: number) => o.suelo(...marco(l).planta(x, 0.4)) - q.piso;
  for (const p of q.plantas) {
    for (const l of p.lados) {
      if (l.largo < 0.05) continue; const k = marco(l), pie = Math.max(p.z0, Math.min(...[0, 0.25, 0.5, 0.75, 1].map((u) => bajo(l, u * l.largo))) - 0.35); if (pie > p.z1 - 0.02) continue; const muro = !p.nivel && l.clase !== 'calle' && q.plantas[1] ? q.plantas[1].muro : p.muro;
      pared(m, k, p.nivel ? p.z0 : Math.min(pie, -0.05 + Math.min(...[0, 0.5, 1].map((u) => bajo(l, u * l.largo)))), p.z1, l.vanos, (x, z) => Math.min(1, 0.55 + Math.max(0, z - bajo(l, x)) * 0.4), muro, q.semilla, pintura);
      const e = p.nivel ? Math.min(1, (p.z1 - p.z0) / 2.9) : 1; for (const v of l.vanos) if (!v.hueco) o.reparto.poner(v.pieza, k.m(v.x, v.z, 0, { escala: [1, v.pieza.startsWith('com_') ? e : 1, 1] }), { a: pintura, b: CLARO, suerte: azar() });
    }
    yield;
  }
  // Azotea con pretil.
  cara(m, q.plantas[0].anillo, q.piso + q.alto - pretil, 'concreto', AZOTEA, 0.9, 1); { const arriba = q.plantas[q.plantas.length - 1]; for (const l of arriba.lados) if (l.largo > 0.1) { const k = marco(l), c = tinteDe(arriba.muro), z = q.alto - pretil; m.cara([k.p(l.largo, z, -0.14), k.p(0, z, -0.14), k.p(0, q.alto, -0.14), k.p(l.largo, q.alto, -0.14)], arriba.muro.mat, c, { ao: [0.6, 0.6, 1, 1] }); m.caja(k, [l.largo / 2, q.alto + 0.03, -0.06], [l.largo + 0.06, 0.08, 0.26], 'concreto', alero, { canto: 0.35, suerte: q.semilla }); } }
  for (const c of q.cosas) o.reparto.poner(c.pieza, marco(c.l).m(c.x, c.z, c.f, { giro: c.giro ?? 0, escala: c.escala }), { a: c.pieza === 'com_aire' ? CLARO : pintura, b: alero, suerte: azar() });
  for (const { pieza, p } of q.encima) o.reparto.poner(pieza, new Marco(p, [p[0] + 1, p[1]], q.piso).m(0, q.alto - pretil - 0.02), { a: color('#2f5f8a'), b: CLARO, suerte: azar() }); yield;

  for (const t of q.locales) {
    const k = marco(t.l), tono = { a: color(t.tinte), b: CLARO, suerte: azar() }, alto = t.pieza === 'com_pasaje' ? 3.141 : 2.933, n = avisoDe(t), [u0, v0, u1, v1] = o.laminas.get(`comercio-${n}`)!, z = t.z + alto, enciende = t.abierto || azar() < 0.3;
    o.reparto.poner(t.pieza, k.m(t.x, t.z), { ...tono, luz: t.abierto ? 0.16 : 0 }); o.reparto.poner('com_aviso_caja', k.m(t.x, z, 0.047), { a: color(DEL_COMERCIO[n][5]), b: CLARO, suerte: azar() });
    const f = 0.047 + 0.272, w = 1.45, h = 0.35; m.cara([k.p(t.x - w, z + 0.4 - h, f), k.p(t.x + w, z + 0.4 - h, f), k.p(t.x + w, z + 0.4 + h, f), k.p(t.x - w, z + 0.4 + h, f)], 'impreso', [1, 1, 1], { uv: [[u0, v0], [u1, v0], [u1, v1], [u0, v1]], canto: 0.12, ao: 1, luz: enciende ? 0.55 : 0 });
    if (t.toldo) o.reparto.poner('com_toldo', k.m(t.x, t.z + 2.239), { ...tono, suerte: azar() }); else if (t.abierto && (t.oficio === 'cafeteria' || t.oficio === 'panaderia') && azar() < 0.6) o.reparto.poner('com_aviso_neon', k.m(t.x + (azar() < 0.5 ? -0.62 : 0.62), t.z + 2.083, 0.149), { ...tono, luz: 0.7 });
    if (!t.abierto) continue; const luz = k.planta(t.x, 0.5); o.faroles.push([luz[0], q.piso + t.z + 2.5, luz[1], 0.42, false]);
    if (azar() < 0.3) { const x = t.x + (azar() - 0.5) * 1.6; o.gente.push({ p: k.planta(x, t.oficio === 'cafeteria' ? 0.5 : -0.12), mira: k.planta(x + azar() - 0.5, 4), quien: VECINOS[Math.floor(azar() * VECINOS.length)], pose: DE_PIE, ...(t.oficio === 'cafeteria' ? {} : { z: q.piso + t.z + 0.02 }) }); }
  }
  for (const b of q.bandera) {
    const suyas = BANDERAS.flatMap(([g], i) => (g === b.de.oficio ? [i] : [])), n = suyas[b.de.aviso % suyas.length], k = marco(b.l), [u0, v0, u1, v1] = o.laminas.get(`bandera-${n}`)!; o.reparto.poner('com_aviso_bandera', k.m(b.x, b.z), { a: color(BANDERAS[n][2]), b: CLARO, luz: 0.3, suerte: azar() });
    for (const s of [-1, 1]) { const x = b.x + s * 0.128, [f, g] = s > 0 ? [0.93, 0.13] : [0.13, 0.93]; m.cara([k.p(x, b.z + 0.13, f), k.p(x, b.z + 0.13, g), k.p(x, b.z + 1.42, g), k.p(x, b.z + 1.42, f)], 'impreso', [1, 1, 1], { uv: [[u0, v0], [u1, v0], [u1, v1], [u0, v1]], canto: 0.1, ao: 1, luz: 0.5 }); }
  }
  yield;
  for (const a of q.anden) plantar(o, a.pieza, a.p, a.mira, { a: a.tinte ? color(a.tinte) : undefined, radio: a.radio, suerte: azar() });
  // Quien camina no atraviesa los muros de los locales: lo frena el lote, como en toda la ciudad.
  if (q.pisos === 1 && q.alto < BAJOS) yield;
}

/** Puestos de la calle: el carrito, quien vende, a veces quien compra, y su sombrilla. */
export function montarPuestos(o: Taller, puestos: Puesto[]) {
  for (const s of puestos) {
    const azar = dado(`puesto ${Math.round(s.p[0] * 10)} ${Math.round(s.p[1] * 10)}`), quien = () => VECINOS[Math.floor(azar() * VECINOS.length)]; plantar(o, s.pieza, s.p, s.mira, { a: s.tinte ? color(s.tinte) : undefined, z: s.z, suerte: azar(), luz: s.vende ? 0.12 : 0 }); for (const f of s.frena) o.fijos.push(f);
    if (s.sombrilla) plantar(o, 'ofi_sombrilla', s.sombrilla, azar() * 6, { z: s.z, suerte: azar() }); if (!s.vende) continue; o.faroles.push([s.p[0], o.suelo(...s.p) + 1.7, s.p[1], 0.32, false]);
    { const l = ATIENDE[s.pieza] ?? ['vendedora', 'vendedora', 'senora', 'vendedora']; o.gente.push({ p: s.vende, mira: s.compra ?? s.mira, quien: l[Math.floor(azar() * l.length)], pose: s.compra ? CONVERSA : DE_PIE, hace: s.compra ? 'atiende' : 'vende' }); } if (s.compra) o.gente.push({ p: s.compra, mira: s.p, quien: quien(), pose: DE_PIE });
  }
}
