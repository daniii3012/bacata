// Aerosol: los murales del Distrito Graffiti viven en un lienzo propio, que se pinta en otro hilo y llega cuando está listo.
import * as THREE from 'three';
import type { Pintura } from './pintura.ts';

export function aerosol(pinta: Pintura): THREE.MeshStandardMaterial {
  const textura = new THREE.DataTexture(new Uint8Array([150, 142, 132, 255]), 1, 1) as THREE.Texture; textura.colorSpace = THREE.SRGBColorSpace; textura.flipY = false; textura.needsUpdate = true;
  const obrero = new Worker(new URL('../arte/murales.obrero.ts', import.meta.url), { type: 'module' }), tinta = { value: textura };
  obrero.onmessage = ({ data }: MessageEvent<ImageBitmap>) => { const t = new THREE.Texture(data); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.anisotropy = 8; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; tinta.value = t; textura.dispose(); obrero.terminate(); };
  return pinta.con(tinta);
}
