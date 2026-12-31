// Puente entre Blender 5.3 y el horno de vehículos (`malla.ts`). Corre un guion en Blender y lee el binario resultante.
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, unlinkSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import type { Malla } from './malla.ts';
import type { Medidas, Obra } from './auto.ts';
import { Piel } from './taller.ts';

function blenderBin(): string {
  for (const ruta of [process.env.BLENDER, 'blender', '/opt/homebrew/bin/blender', '/Applications/Blender.app/Contents/MacOS/Blender']) {
    if (!ruta) continue;
    if (ruta === 'blender' || existsSync(ruta)) return ruta;
  }
  throw new Error('No se encontró Blender 5.3 para modelar el vehículo');
}

/** `sobre`: juntas, empaques y boceles. Van encima de la lata, no le hacen sombra ni se simplifican. */
export type ObraBlender = Obra & { salon: Malla; rueda: Malla; sobre: Malla };

export function correrBlender(guion: string, m: Medidas, extra: string[] = []): ObraBlender {
  const salida = join(tmpdir(), `bogota-vehiculo-${process.pid}-${Date.now()}.bmv`);
  const args = ['-b', '--factory-startup', '-P', resolve(guion), '--', salida, ...extra];
  if (process.env.BORRADOR) args.push('--borrador');
  try {
    execFileSync(blenderBin(), args, { stdio: ['ignore', 'inherit', 'inherit'] });
    const b = readFileSync(salida), dv = new DataView(b.buffer, b.byteOffset, b.byteLength);
    let o = 0;
    const magic = b.toString('ascii', 0, 4); o += 4;
    if (magic !== 'BMV1') throw new Error(`Formato inesperado desde Blender: ${magic}`);
    const nMallas = dv.getUint32(o, true); o += 4;
    const nLetreros = dv.getUint32(o, true); o += 4;
    const leerMalla = (): Malla => {
      const nv = dv.getUint32(o, true); o += 4;
      const ni = dv.getUint32(o, true); o += 4;
      const pos: number[] = new Array(nv * 3), nor: number[] = new Array(nv * 3), col: number[] = new Array(nv * 3), fin: number[] = new Array(nv), idx: number[] = new Array(ni);
      for (let i = 0; i < nv * 3; i++) { pos[i] = dv.getFloat32(o, true); o += 4; }
      for (let i = 0; i < nv * 3; i++) { nor[i] = dv.getFloat32(o, true); o += 4; }
      for (let i = 0; i < nv * 3; i++) { col[i] = dv.getFloat32(o, true); o += 4; }
      for (let i = 0; i < nv; i++) { fin[i] = b[o++]; }
      for (let i = 0; i < ni; i++) { idx[i] = dv.getUint32(o, true); o += 4; }
      return { pos, nor, col, fin, idx };
    };
    if (nMallas !== 6) throw new Error(`Se esperaban 6 mallas, llegaron ${nMallas}`);
    const [opaca, salon, vidrio, adorno, rueda, sobre] = [leerMalla(), leerMalla(), leerMalla(), leerMalla(), leerMalla(), leerMalla()];
    const letreros: Obra['letreros'] = [];
    for (let k = 0; k < nLetreros; k++) {
      const qLen = dv.getUint16(o, true); o += 2;
      const nv = dv.getUint32(o, true); o += 4;
      const ni = dv.getUint32(o, true); o += 4;
      const que = b.toString('utf8', o, o + qLen); o += qLen;
      const v: number[] = new Array(nv), idx: number[] = new Array(ni);
      for (let i = 0; i < nv; i++) { v[i] = dv.getFloat32(o, true); o += 4; }
      for (let i = 0; i < ni; i++) { idx[i] = dv.getUint16(o, true); o += 2; }
      letreros.push({ que, v, i: idx });
    }
    return { piel: new Piel(), zonas: [], opaca, salon, vidrio, adorno, rueda, sobre, letreros, m };
  } finally {
    if (existsSync(salida)) unlinkSync(salida);
  }
}
