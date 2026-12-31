// Rasgos: el carácter que le toca a cada edificio por suerte. Lo leen el volumen lejano y la casa cercana para coincidir.
import * as THREE from 'three';
import { tone, type Facade } from './malla.ts';
import { seeded, type Building } from './plano.ts';
import { ROOFS, WALLS } from './tema.ts';

const FACADES: Record<string, Facade> = { colonial: 1, pueblo: 1, republicano: 5, torres: 2, comercio: 5, inglesa: 1, ladrillo: 2, 'ladrillo-ladera': 2, casa: 1, popular: 1, ladera: 1, conjunto: 1, 'conjunto-alto': 2, bodega: 4, oficinas: 3, campus: 2 };

/** Carácter de un edificio: color, cubierta y clase de fachada. Siempre sale igual para el mismo edificio. */
export function traits(b: Building, type: string) {
  const next = seeded(Math.floor(b.tint * 9973 + b.ring[0][0] * 7 + b.ring[0][1] * 13));
  const wall = tone(WALLS[type][Math.floor(next() * WALLS[type].length)], 0.92 + next() * 0.16);
  const roofs = ROOFS[b.roof === 'teja' ? 'teja' : b.roof === 'aguda' ? 'aguda' : b.roof === 'terraza' ? 'terraza' : b.roof === 'diente' ? 'diente' : 'plana'];
  const roof = tone(roofs[Math.floor(next() * roofs.length)], 0.94 + next() * 0.12);
  let kind = FACADES[type];
  if (type === 'torres' && next() < 0.5) kind = 3;
  if ((type === 'casa' || type === 'popular') && next() < 0.28) kind = 5;
  if (type.startsWith('ladrillo') && next() < 0.68) kind = 1;
  // Ladrillo a la vista solo si el tono es de ladrillo; lo demás va pañetado y pintado.
  const hsl = new THREE.Color().setRGB(...wall).getHSL({ h: 0, s: 0, l: 0 }), brick = !['colonial', 'pueblo'].includes(type) && hsl.h > 0.015 && hsl.h < 0.075 && hsl.s > 0.28;
  return { next, wall, roof, kind, seed: next(), plaster: !brick };
}
