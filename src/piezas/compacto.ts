// Abre los .pza: las piezas horneadas en 16 bits, por diferencias y con gzip (los escribe piezas/compacto.py).

export type Malla = { nombre: string; pos: Float32Array; nor: Int8Array; uv: Float32Array; dato: Uint8Array; propio: Uint8Array; ind: Uint16Array | Uint32Array };
type Ficha = { n: string; v: number; i: number; p: number[]; t: number[] };

export async function abrir(cuerpo: ReadableStream<Uint8Array<ArrayBuffer>>): Promise<Malla[]> {
  const crudo = new Uint8Array(await new Response(cuerpo.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), n = new DataView(crudo.buffer).getUint32(0, true), fichas = JSON.parse(new TextDecoder().decode(crudo.subarray(4, 4 + n))) as Ficha[]; let o = 4 + n;
  /** Suma los saltos guardados y deja cada valor en su sitio. */
  const canal = (hasta: Float32Array | Int8Array | Uint8Array | Uint16Array | Uint32Array, cuantos: number, bytes: number, cada = 1, corre = 0, lo = 0, paso = 1) => {
    const tope = 2 ** (bytes * 8) - 1; let v = 0;
    for (let i = 0; i < cuantos; i++) { let z = crudo[o + i]; if (bytes > 1) z |= crudo[o + cuantos + i] << 8; if (bytes > 2) z |= crudo[o + 2 * cuantos + i] << 16; v = (v + ((z >>> 1) ^ -(z & 1))) & tope; hasta[i * cada + corre] = paso === 1 ? v : lo + v * paso; }
    o += cuantos * bytes;
  };
  return fichas.map((f) => {
    const m: Malla = { nombre: f.n, pos: new Float32Array(f.v * 3), nor: new Int8Array(f.v * 4), uv: new Float32Array(f.v * 2), dato: new Uint8Array(f.v * 4), propio: new Uint8Array(f.v * 4).fill(255), ind: f.v < 65536 ? new Uint16Array(f.i) : new Uint32Array(f.i) };
    for (let j = 0; j < 3; j++) canal(m.pos, f.v, 2, 3, j, f.p[j], f.p[3 + j]); for (let j = 0; j < 2; j++) canal(m.uv, f.v, 2, 2, j, f.t[j], f.t[2 + j]);
    for (let j = 0; j < 3; j++) canal(m.nor, f.v, 1, 4, j); for (let j = 0; j < 4; j++) canal(m.dato, f.v, 1, 4, j); for (let j = 0; j < 3; j++) canal(m.propio, f.v, 1, 4, j); canal(m.ind, f.i, 3); return m;
  });
}
