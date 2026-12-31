// Saca de `flora.glb` lo que el juego necesita de cada árbol: tronco y ramas, y por cada ramita su arranque y su punta. Las hojas las pone `src/arte/flora.ts`.
// Uso: node herramientas/flora/esqueleto.ts
import { readFileSync, writeFileSync } from 'node:fs';

type Malla = { pos: number[]; nor: number[]; uv: number[]; col: number[]; mat: number[]; ix: number[] };
const HOJA = 13, RAIZ = new URL('../../', import.meta.url).pathname.replaceAll('%20', ' ');
function leer(ruta: string) {
  const b = readFileSync(ruta), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n).toString()), inicio = 28 + n, salida = new Map<string, Malla>();
  const TIPO: Record<number, [number, (o: number) => number, number]> = { 5120: [1, (o) => b.readInt8(o), 127], 5121: [1, (o) => b.readUInt8(o), 255], 5122: [2, (o) => b.readInt16LE(o), 32767], 5123: [2, (o) => b.readUInt16LE(o), 65535], 5125: [4, (o) => b.readUInt32LE(o), 1], 5126: [4, (o) => b.readFloatLE(o), 1] }, LADO: Record<string, number> = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
  const lista = (i: number) => { const a = j.accessors[i], v = j.bufferViews[a.bufferView], c = LADO[a.type], [ancho, lee, tope] = TIPO[a.componentType], o = inicio + (v.byteOffset ?? 0) + (a.byteOffset ?? 0), paso = v.byteStride ?? ancho * c, r: number[] = []; for (let q = 0; q < a.count; q++) for (let e = 0; e < c; e++) r.push(lee(o + q * paso + e * ancho) / (a.normalized ? tope : 1)); return r; };
  for (const nodo of j.nodes) { if (nodo.mesh === undefined) continue; const p = j.meshes[nodo.mesh].primitives[0], a = p.attributes, dato = lista(a.COLOR_0), col = lista(a.COLOR_1); salida.set(nodo.name, { pos: lista(a.POSITION), nor: lista(a.NORMAL), uv: lista(a.TEXCOORD_0), col: col.filter((_, i) => i % 4 < 3), mat: dato.filter((_, i) => i % 4 === 3).map((v) => Math.round(v * 255)), ix: lista(p.indices) }); }
  return salida;
}
/** Se queda con los triángulos que pasen y bota los vértices que sobran. */
function parte(m: Malla, deja: (mat: number) => boolean) {
  const nuevo = new Map<number, number>(), v: number[] = [], ix: number[] = [];
  for (let t = 0; t < m.ix.length; t += 3) if (deja(m.mat[m.ix[t]])) for (let e = 0; e < 3; e++) { const i = m.ix[t + e]; let k = nuevo.get(i); if (k === undefined) { nuevo.set(i, (k = nuevo.size)); v.push(...m.pos.slice(i * 3, i * 3 + 3), ...m.nor.slice(i * 3, i * 3 + 3), ...m.uv.slice(i * 2, i * 2 + 2), ...m.col.slice(i * 3, i * 3 + 3)); } ix.push(k); }
  return { v, ix };
}
/** Cada ramita es un triángulo muy delgado: el lado corto es el arranque, que nadie comparte, y la punta es el vértice opuesto. */
function ramitas(m: Malla) {
  const llave = (i: number) => [0, 1, 2].map((e) => Math.round(m.pos[i * 3 + e] * 1e3)).join(), veces = new Map<string, number>(), hojas: number[] = [];
  for (let t = 0; t < m.ix.length; t += 3) if (m.mat[m.ix[t]] === HOJA) { hojas.push(t); for (let e = 0; e < 3; e++) { const k = llave(m.ix[t + e]); veces.set(k, (veces.get(k) ?? 0) + 1); } }
  const r: number[] = [];
  for (const t of hojas) {
    const i = [0, 1, 2].map((e) => m.ix[t + e]), p = i.map((k) => m.pos.slice(k * 3, k * 3 + 3)), d = (a: number, b: number) => Math.hypot(...p[a].map((v, e) => v - p[b][e])), lados = [d(1, 2), d(0, 2), d(0, 1)].map((v, k) => [v, k]).sort((a, b) => a[0] - b[0]), punta = lados[0][1], [a, b] = [0, 1, 2].filter((k) => k !== punta);
    if (lados[0][0] < lados[1][0] * 0.13 && veces.get(llave(i[a])) === 1 && veces.get(llave(i[b])) === 1) r.push(...p[a].map((v, e) => (v + p[b][e]) / 2), ...p[punta]);
  }
  return r;
}

const flora = leer(`${RAIZ}public/arte/piezas/flora.glb`), numeros: number[] = [], indices: number[] = [], cabeza: Record<string, unknown> = {};
const guardar = (v: number[]) => { const de = numeros.length; numeros.push(...v); return [de, v.length]; }, guardarIx = (v: number[]) => { const de = indices.length; indices.push(...v); return [de, v.length]; };
for (const [nombre, m] of flora) {
  if (!nombre.endsWith('_a')) continue; const id = nombre.slice(4, -2), b = flora.get(`flo_${id}_b`)!; if (/junco|buchon|seto|hortensia|agapanto|novio|raices|chusque|helecho|palma/.test(id)) continue;
  const entera = id.startsWith('frailejon'), cerca = parte(m, (k) => entera || k !== HOJA), lejos = parte(b, (k) => entera || k !== HOJA), r = entera ? [] : ramitas(m);
  cabeza[id] = { cerca: [guardar(cerca.v), guardarIx(cerca.ix)], lejos: [guardar(lejos.v), guardarIx(lejos.ix)], ramitas: guardar(r), alto: Math.max(...m.pos.filter((_, i) => i % 3 === 1)) };
  console.log(id.padEnd(18), 'tronco', cerca.ix.length / 3, 'lejos', lejos.ix.length / 3, 'ramitas', r.length / 6, 'largo medio', r.length ? (Array.from({ length: r.length / 6 }, (_, i) => Math.hypot(r[i * 6] - r[i * 6 + 3], r[i * 6 + 1] - r[i * 6 + 4], r[i * 6 + 2] - r[i * 6 + 5])).reduce((a, v) => a + v, 0) / (r.length / 6)).toFixed(2) : '-');
}
const texto = Buffer.from(JSON.stringify(cabeza)), relleno = (4 - (texto.length % 4)) % 4, largo = Buffer.alloc(8); largo.writeUInt32LE(texto.length + relleno, 0); largo.writeUInt32LE(numeros.length, 4);
writeFileSync(`${RAIZ}public/arte/flora.bin`, Buffer.concat([largo, texto, Buffer.alloc(relleno, 32), Buffer.from(new Float32Array(numeros).buffer), Buffer.from(new Uint32Array(indices).buffer)]));
console.log('flora.bin', (readFileSync(`${RAIZ}public/arte/flora.bin`).length / 1024).toFixed(0), 'KB');
