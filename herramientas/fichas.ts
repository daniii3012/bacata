// Escribe docs/lugares.md: la lista de lugares por distrito, sacada de los datos para que nunca se desactualice.
// Uso: npm run fichas
import { writeFile } from 'node:fs/promises';
import { buildCity, type Place } from './plano/generar.ts';
import { inside } from './plano/geometria.ts';
import { readFile } from 'node:fs/promises';

const root = new URL('../', import.meta.url);
const districts: { id: string; nombre: string; promesa: string; contraste: string }[] = JSON.parse(await readFile(new URL('datos/distritos.json', root), 'utf8'));
const city = await buildCity();

/** Barrio de un lugar: el de la manzana que lo contiene o, si no hay, el de la semilla más cercana. */
function home(p: Place) {
  const block = city.blocks.find((b) => inside(p.pos, b.shape.outer)); if (block) return city.districts[block.district];
  const [x, y] = p.pos; let best = city.districts[0], near = Infinity;
  for (const d of city.districts) for (const s of d.semillas) { const q = Math.hypot(s[0] - x, s[1] - y); if (q < near) { near = q; best = d; } }
  return near < 520 ? best : undefined;
}
const outside = (p: Place) => (p.pos[0] > 600 ? 'cerros' : p.pos[1] < -1500 && p.pos[0] > -1500 ? 'paramo' : 'sabana');
const groups = new Map<string, { place: Place; barrio: string }[]>();
for (const place of city.places) { const h = home(place), id = h?.distrito ?? outside(place); (groups.get(id) ?? groups.set(id, []).get(id)!).push({ place, barrio: h?.nombre ?? 'Afueras' }); }

const out = [
  '# Lugares', '', `Los ${city.places.length} lugares del mapa, por distrito. Esta página se genera con \`npm run fichas\`; los datos viven en [datos/lugares.json](../datos/lugares.json).`, '',
  '- **A, principal:** modelo propio y silueta inconfundible. Orienta desde lejos.', '- **B, singular:** se arma con piezas del barrio y dos o tres rasgos propios.', '- **C, de barrio:** se resuelve con piezas existentes, avisos y vida en la calle.', '',
  'El puntaje va de 1 a 5: 30 % reconocimiento, 20 % silueta, 20 % identidad bogotana, 20 % valor para explorar y 10 % contraste con lo que lo rodea.', '',
];
for (const d of districts) {
  const list = (groups.get(d.id) ?? []).sort((a, b) => b.place.puntaje - a.place.puntaje); if (!list.length) continue;
  out.push(`## ${d.nombre}`, '', `${d.promesa}. ${d.contraste}.`, '', '| Lugar | Barrio | Nivel | Puntaje | Por qué está |', '|---|---|---|---|---|');
  for (const { place: p, barrio } of list) out.push(`| ${p.nombre} | ${barrio} | ${p.nivel} | ${p.puntaje.toFixed(1).replace('.', ',')} | ${p.esencia} |`);
  out.push('');
}
await writeFile(new URL('docs/lugares.md', root), out.join('\n'));
console.log(`Fichas: ${city.places.length} lugares en ${groups.size} distritos`);
