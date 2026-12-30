// Ubica los candidatos en OpenStreetMap (Nominatim). Uso: node herramientas/geocodificar.mjs
// Respeta la política de uso: una consulta por segundo y resultados guardados en disco.
import { readFile, writeFile } from 'node:fs/promises';

const SOURCE = new URL('../datos/fuente/candidatos.txt', import.meta.url);
const OUTPUT = new URL('../datos/fuente/coordenadas.json', import.meta.url);
const BOX = '-74.26,4.86,-73.98,4.44';

const known = JSON.parse(await readFile(OUTPUT, 'utf8').catch(() => '{}'));
const rows = (await readFile(SOURCE, 'utf8'))
  .split('\n')
  .filter((line) => line.trim() && !line.startsWith('#'))
  .map((line) => line.split('|').map((part) => part.trim()));

for (const [id, name, query] of rows) {
  if (known[id] || !query) continue;
  const url = new URL('https://nominatim.openstreetmap.org/search');
  url.search = new URLSearchParams({ q: query, format: 'jsonv2', limit: '1', viewbox: BOX, bounded: '1' });
  const response = await fetch(url, { headers: { 'User-Agent': 'plano-ciudad-condensada/0.1' } });
  if (!response.ok) throw new Error(`Nominatim respondió ${response.status} para ${name}`);
  const [hit] = await response.json();
  if (hit) known[id] = { lat: +(+hit.lat).toFixed(5), lon: +(+hit.lon).toFixed(5), osm: `${hit.osm_type}/${hit.osm_id}`, tipo: hit.type };
  else console.log('sin resultado:', id, '·', query);
  await new Promise((resolve) => setTimeout(resolve, 1100));
}
await writeFile(OUTPUT, JSON.stringify(known, null, 1) + '\n');
console.log(`${Object.keys(known).length} de ${rows.length} ubicados`);
