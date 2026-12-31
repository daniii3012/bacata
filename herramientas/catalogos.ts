// Pasa los catálogos de `datos/` a tablas de `docs/`: vehículos y vías. Uso: `npm run catalogos`.
import { readFileSync, writeFileSync } from 'node:fs';

type Ficha = { id: string; nombre: string; puntajes: [number, number, number, number, number]; esencia: string; dato?: string; fuente?: [string, string][]; estado: string };
type Vehiculo = Ficha & { familia: string; modelo?: string }; type Via = Ficha & { tipo: string; donde: string; como: string };
const PESOS = [0.3, 0.2, 0.2, 0.2, 0.1], leer = <T>(n: string) => JSON.parse(readFileSync(new URL(`../datos/${n}.json`, import.meta.url), 'utf8')) as T[];
const puntaje = (f: Ficha) => f.puntajes.reduce((s, p, i) => s + p * PESOS[i], 0), coma = (n: number) => n.toFixed(1).replace('.', ','), orden = <T extends Ficha>(l: T[]) => [...l].sort((a, b) => puntaje(b) - puntaje(a));
const fuentes = (f: Ficha) => (f.fuente ?? []).map(([n, u]) => `[${n}](${u})`).join(', '), dato = (f: Ficha) => [f.dato, fuentes(f)].filter(Boolean).join(' ') || '';

const v = orden(leer<Vehiculo>('vehiculos')), familias = [...new Set(v.map((x) => x.familia))];
writeFileSync(new URL('../docs/vehiculos.md', import.meta.url), `# Vehículos de la ciudad

Igual que los lugares: primero se mira qué reconoce la gente y después se modela. Datos en [datos/vehiculos.json](../datos/vehiculos.json); esta página sale de \`npm run catalogos\`.

El puntaje va de 1 a 5: 30 % qué tanto se ve en la calle, 20 % silueta, 20 % identidad bogotana, 20 % gusto al manejarlo y 10 % contraste con los demás.

${familias.map((f) => `## ${f}\n\n| Vehículo | Puntaje | Por qué está | Lo que dicen los datos | Estado |\n|---|---|---|---|---|\n${v.filter((x) => x.familia === f).map((x) => `| ${x.nombre} | ${coma(puntaje(x))} | ${x.esencia} | ${dato(x)} | ${x.estado} |`).join('\n')}`).join('\n\n')}

## Cómo se hacen

- **Buses troncales y metro** vienen del simulador de TransMilenio del mismo autor. \`herramientas/vehiculos/simulador.ts\` los lee, tira lo que nadie ve y les calcula la sombra de los rincones.
- **Todo lo demás es modelado propio.**
- **Los carros de todos los días** (taxi, compacto, sedán, campero y la camioneta familiar) y el **amigo fiel** salen de una sola piel de lata, como la de un carro de verdad. Una ficha con las medidas del real la dobla; después se cortan los huecos de vidrios, farolas y rejillas, y encima van empaques, juntas y herrajes. El taller común es \`herramientas/vehiculos/coche.py\`, con \`salon.py\` para el interior y \`rines.py\` para las ruedas. \`salon.py\` trae tres tableros: el moderno, uno clásico, plano y con la palanca saliendo del centro, y el de pantalla.
- **La buseta y el zonal azul** comparten \`colectivo.py\`: salón completo, puertas de dos hojas y tablero de ruta.\n- **Las motos** se arman pieza por pieza en \`modelos/moto.py\`; quien las maneja sale de \`quien.py\`, con su ropa cosida en \`cuerpos.py\`.\n- **La camioneta eléctrica** sale del mismo taller, con lo suyo: trompa cerrada, techo de vidrio de punta a punta, manijas al ras, piso plano sin exhosto y un tablero que es casi solo pantalla. Al andar no ruge: zumba.
- **Tres niveles por modelo**: de cerca unos 100.000 triángulos con salón, timón y sillas en los carros; a media distancia unos 5.000; al fondo unos 600.
- **Cuando llovizna**, la lata y los vidrios se llenan de gotas con relieve. De lejos solo queda la pintura más lustrosa.
- **Sin marcas.** Se respetan las proporciones, no los emblemas.
- Para mirarlos con calma está la **vitrina**: botón «Ver los vehículos» en el mapa, o \`#vitrina\` en la dirección.
`);

const c = orden(leer<Via>('vias')), tipos = [...new Set(c.map((x) => x.tipo))];
writeFileSync(new URL('../docs/vias.md', import.meta.url), `# Vías y cruces reconocibles

Una ciudad también se reconoce por dónde se pasa. Datos en [datos/vias.json](../datos/vias.json); esta página sale de \`npm run catalogos\`.

El puntaje usa los mismos pesos de los lugares: 30 % reconocimiento, 20 % silueta, 20 % identidad, 20 % gusto al pasar y 10 % contraste. «Por confirmar» quiere decir que la forma sale de memoria y falta cotejarla con fotos o planos.

${tipos.map((t) => `## ${t}\n\n| Vía o cruce | Puntaje | Qué se siente | Cómo entra al mundo | Dato | Estado |\n|---|---|---|---|---|---|\n${c.filter((x) => x.tipo === t).map((x) => `| ${x.nombre} | ${coma(puntaje(x))} | ${x.esencia} | ${x.como} | ${dato(x)} | ${x.estado} |`).join('\n')}`).join('\n\n')}
`);
console.log(`${v.length} vehículos y ${c.length} vías`);
