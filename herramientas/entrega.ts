// Revisa una entrega antes de pedir que se integre. Uso: npm run entrega -- <encargo> [--todo]
// Mira tres cosas: que solo toque sus carpetas, que los commits vayan limpios y que cada archivo cumpla el contrato.
import { execFileSync } from 'node:child_process';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import type { Ficha } from '../src/vehiculos/formato.ts';

type Tope = { a: number; b: number };
type Encargo = { carpetas: string[]; notas: string; revisa: (archivos: string[]) => void; /** Triángulos normales, si el encargo pide otros. */ tope?: Tope };
/** Un encargo de piezas: su carpeta, sus archivos horneados y sus notas. */
const familia = (carpeta: string, notas: string, ...glb: string[]): Encargo => ({ carpetas: [`piezas/${carpeta}/`, ...glb.map((n) => `public/arte/piezas/${n}.glb`), `docs/encargos/notas/${notas}`], notas, revisa: piezas });
const ENCARGOS: Record<string, Encargo> = {
  vehiculos: { carpetas: ['herramientas/vehiculos/', 'src/vehiculos/', 'public/arte/vehiculos/', 'datos/vehiculos.json', 'docs/vehiculos.md', 'docs/encargos/notas/01-vehiculos'], notas: '01-vehiculos', revisa: vehiculos },
  republicano: familia('republicana', '02-centro-republicano', 'republicana', 'centro'),
  barrio: { ...familia('barrio', '03-casa-de-barrio', 'barrio'), tope: { a: 12_000, b: 1_500 } }, ladrillo: familia('ladrillo', '04-ladrillo', 'ladrillo'), inglesa: familia('inglesa', '05-casa-inglesa', 'inglesa'),
  hitos: { ...familia('hitos', '06-hitos', 'catedral', 'carmen', 'monserrate', 'santamaria', 'torres', 'justicia', 'lourdes'), tope: { a: 8_000, b: 1_200 } },
  oficios: { ...familia('oficios', '07-oficios', 'oficios'), tope: { a: 9_000, b: 1_500 } }, comercio: { ...familia('comercio', '08-comercio', 'comercio'), tope: { a: 12_000, b: 1_500 } },
  arboles: { ...familia('flora', '09-arboles', 'flora'), tope: { a: 10_000, b: 600 } }, estaciones: familia('estaciones', '10-estaciones', 'estaciones'),
  perfil: { ...familia('perfil', '11-perfil', 'perfil', 'colpatria', 'avianca', 'bacata', 'atrio', 'chile'), tope: { a: 9_000, b: 900 } },
  vecinos: { ...familia('vecinos', '12-vecinos', 'vecinos'), revisa: personas }, mercado: { ...familia('mercado', '13-plaza-de-mercado', 'mercado'), tope: { a: 12_000, b: 1_200 } },
};
const VEHICULO = { a: 120_000, b: 6_000, c: 700, mega: 4.2 }, PIEZA = { a: 7_500, b: 1_500, mega: 5 }, PERSONA = { a: 13_500, b: 2_300, c: 750 };
/** Archivos con gente: traen tres niveles y huesos, así que se revisan aparte. */
const GENTE = ['personas.glb', 'vecinos.glb'];
const fallas: string[] = [], avisos: string[] = [], [cual, ...resto] = process.argv.slice(2), encargo = ENCARGOS[cual];
if (!encargo) { console.error(`Encargos: ${Object.keys(ENCARGOS).join(', ')}`); process.exit(2); }
const git = (...a: string[]) => execFileSync('git', a, { encoding: 'utf8' }).trim(), lineas = (s: string) => s.split('\n').filter(Boolean);

const base = git('merge-base', 'HEAD', 'origin/main'), cambios = [...new Set([...lineas(git('diff', '--name-only', base)), ...lineas(git('ls-files', '--others', '--exclude-standard'))])];
for (const f of cambios) if (!encargo.carpetas.some((c) => f.startsWith(c))) fallas.push(`${f}: está fuera de tus carpetas`);
for (const c of lineas(git('log', '--format=%h', `${base}..HEAD`))) if (/^(co-authored-by|signed-off-by|generated)\b/im.test(git('log', '-1', '--format=%B', c))) fallas.push(`commit ${c}: quita las firmas y líneas agregadas del mensaje`);
encargo.revisa(resto.includes('--todo') ? [] : cambios);

function vehiculos(solo: string[]) {
  const ruta = 'public/arte/vehiculos/';
  for (const f of readdirSync(ruta).filter((f) => f.endsWith('.bin') && (!solo.length || solo.includes(ruta + f)))) {
    const b = readFileSync(ruta + f), mal = (s: string) => fallas.push(`${f}: ${s}`);
    if (b.readUInt32LE(0) !== 0x31564742) { mal('no tiene el formato de vehículo'); continue; }
    const largo = b.readUInt32LE(4), ficha = JSON.parse(b.toString('utf8', 8, 8 + largo)) as Ficha, desde = 8 + largo, cuenta = { a: 0, b: 0, c: 0 }, lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (const t of ficha.tramos) for (const k of ['a', 'b', 'c'] as const) for (const p of t.niveles[k]) {
      cuenta[k] += p.indices[1] / 3; let tope = 0;
      for (let i = 0; i < p.indices[1]; i++) tope = Math.max(tope, p.indices[2] === 2 ? b.readUInt16LE(desde + p.indices[0] + i * 2) : b.readUInt32LE(desde + p.indices[0] + i * 4));
      if (tope >= p.vertices[1]) mal(`${k}/${p.nombre} apunta a vértices que no existen`);
      if (k === 'a' && ficha.tramos.length === 1) for (let i = 0; i < p.vertices[1]; i++) for (let e = 0; e < 3; e++) { const v = b.readInt16LE(desde + p.vertices[0] + i * 16 + e * 2) / 1000; lo[e] = Math.min(lo[e], v); hi[e] = Math.max(hi[e], v); }
    }
    const n = ficha.tramos.length; for (const k of ['a', 'b', 'c'] as const) { if (!cuenta[k]) mal(`falta el nivel ${k}`); if (cuenta[k] > VEHICULO[k] * n) mal(`el nivel ${k} trae ${cuenta[k]} triángulos y el tope es ${VEHICULO[k] * n}`); }
    if (b.length / 1e6 > VEHICULO.mega) mal(`pesa ${(b.length / 1e6).toFixed(1)} MB y el tope es ${VEHICULO.mega}`);
    if (ficha.id !== 'metro' && !ficha.tramos.some((t) => t.ruedas.length)) mal('no tiene ruedas');
    if (n === 1 && Math.abs(hi[2] - lo[2] - ficha.largo) > 0.12) avisos.push(`${f}: la ficha dice ${ficha.largo} m de largo y el modelo mide ${(hi[2] - lo[2]).toFixed(2)}`);
    if (n === 1 && Math.abs(hi[0] + lo[0]) > 0.12) avisos.push(`${f}: no está centrado a lo ancho`);
    console.log(`${f.padEnd(20)} ${(b.length / 1e6).toFixed(2)} MB  ${cuenta.a} / ${cuenta.b} / ${cuenta.c}`);
  }
}

function piezas(solo: string[]) {
  const ruta = 'public/arte/piezas/', dueño = new Map<string, string>(), tope = encargo.tope ?? PIEZA;
  for (const f of readdirSync(ruta).filter((f) => f.endsWith('.glb') && !GENTE.includes(f))) {
    const b = readFileSync(ruta + f), doc = JSON.parse(b.toString('utf8', 20, 20 + b.readUInt32LE(12))), mal = (s: string) => fallas.push(`${f}: ${s}`), ver = !solo.length || solo.includes(ruta + f), nombres = new Set<string>(doc.meshes.map((m: { name: string }) => m.name));
    for (const m of doc.meshes) {
      const [, nombre, nivel] = /^(.+)_([ab])$/.exec(m.name) ?? []; if (!nivel) { mal(`${m.name} debe terminar en _a o _b`); continue; }
      if (nivel === 'a') { const otro = dueño.get(nombre); if (otro) mal(`${nombre} ya existe en ${otro}`); dueño.set(nombre, f); }
      if (!ver) continue; if (!nombres.has(`${nombre}_${nivel === 'a' ? 'b' : 'a'}`)) mal(`a ${nombre} le falta un nivel`);
      const p = m.primitives[0], at = p.attributes, pos = doc.accessors[at.POSITION], caras = doc.accessors[p.indices].count / 3; for (const k of ['NORMAL', 'TEXCOORD_0', 'COLOR_0', 'COLOR_1']) if (!(k in at)) mal(`a ${m.name} le falta ${k}`);
      if (caras > tope[nivel as 'a' | 'b']) avisos.push(`${f}: ${m.name} trae ${caras} triángulos; lo normal es hasta ${tope[nivel as 'a' | 'b']}`);
      if (nivel === 'a') console.log(`${nombre.padEnd(24)} ${String(caras).padStart(6)}  ${[0, 1, 2].map((i) => (pos.max[i] - pos.min[i]).toFixed(2)).join(' × ')} m`);
    }
    if (ver && b.length / 1e6 > PIEZA.mega) mal(`pesa ${(b.length / 1e6).toFixed(1)} MB y el tope es ${PIEZA.mega}`);
  }
}

/** Gente, animales y lo que se carga: tres niveles cada uno. Los de más de 1,5 m llevan huesos y la altura de todos. */
function personas() {
  const f = 'vecinos.glb', ruta = `public/arte/piezas/${f}`; if (!existsSync(ruta)) { fallas.push(`${ruta}: no existe todavía`); return; }
  const b = readFileSync(ruta), doc = JSON.parse(b.toString('utf8', 20, 20 + b.readUInt32LE(12))), mal = (s: string) => fallas.push(`${f}: ${s}`), nombres = new Set<string>(doc.meshes.map((m: { name: string }) => m.name));
  for (const m of doc.meshes) {
    const [, nombre, nivel] = /^(vec_.+)_([abc])$/.exec(m.name) ?? []; if (!nivel) { mal(`${m.name} debe empezar en vec_ y terminar en _a, _b o _c`); continue; }
    for (const n of 'abc') if (nivel === 'a' && !nombres.has(`${nombre}_${n}`)) mal(`a ${nombre} le falta el nivel ${n}`);
    const p = m.primitives[0], at = p.attributes, pos = doc.accessors[at.POSITION], caras = doc.accessors[p.indices].count / 3, alto = pos.max[1] - pos.min[1], gente = alto > 1.5; for (const k of ['NORMAL', 'TEXCOORD_0', 'COLOR_0', 'COLOR_1', ...(gente ? ['_HUESO'] : [])]) if (!(k in at)) mal(`a ${m.name} le falta ${k}`);
    if (caras > PERSONA[nivel as 'a' | 'b' | 'c']) avisos.push(`${f}: ${m.name} trae ${caras} triángulos; lo normal es hasta ${PERSONA[nivel as 'a' | 'b' | 'c']}`);
    if (gente && nivel === 'a' && (alto < 1.66 || alto > 1.86)) avisos.push(`${f}: ${nombre} mide ${alto.toFixed(2)} m; el cuerpo va entre 1,70 y 1,75`);
    if (nivel === 'a') console.log(`${nombre.padEnd(24)} ${String(caras).padStart(6)}  ${alto.toFixed(2)} m`);
  }
  if (b.length / 1e6 > PIEZA.mega) mal(`pesa ${(b.length / 1e6).toFixed(1)} MB y el tope es ${PIEZA.mega}`);
}

const notas = `docs/encargos/notas/${encargo.notas}.md`; if (!existsSync(notas) || !cambios.includes(notas)) avisos.push(`${notas}: cuenta ahí qué hiciste y qué falta`);
for (const a of avisos) console.log(`Aviso  ${a}`); for (const f of fallas) console.log(`Falla  ${f}`);
console.log(fallas.length ? `\n${fallas.length} por corregir.` : '\nLista para revisión.'); process.exit(fallas.length ? 1 : 0);
