# Arquitectura

## La idea

La ciudad es **datos escritos a mano más un generador**. Los datos dicen qué hay y dónde. El generador arma manzanas, lotes, edificios y relieve. El navegador los viste y los pone en movimiento.

```
datos/*.json  →  herramientas/plano  →  public/mundo (plano.json, terreno.bin)  →  src/
 qué hay            cómo se arma              ciudad lista                       cómo se ve y se recorre
```

El mismo plano produce siempre la misma ciudad, así que cualquiera puede regenerarla y revisar los cambios.

## Carpetas

| Carpeta | Qué contiene |
|---|---|
| `datos/` | Lugares, barrios, avenidas, líneas, ríos, relieve, vistas y reglas de orientación. Es la fuente de verdad |
| `datos/cuadras/` | Fichas de las cuadras de autor: lotes, plaza, callejón y qué hay en cada casa |
| `herramientas/plano/` | Generador y revisor del plano |
| `herramientas/vehiculos/` | Taller y horno de los vehículos: del dibujo por medidas al archivo listo |
| `src/mundo/` | Relieve, suelo, edificios, lugares y metro |
| `piezas/` | Programas de Blender que modelan las piezas y pintan los materiales |
| `public/arte/` | Piezas y materiales ya hechos, listos para cargar |
| `src/piezas/` | Armado de casas: cuadras de autor, manzanas de teja, pisos, interiores, murales y reparto de piezas |
| `src/mundo/colonial.ts` | Convierte los edificios del plano en casas con ficha. No dibuja, así que se puede probar sin navegador |
| `src/mundo/republicano.ts` | Lo mismo para el Centro: decide pisos, vanos, portada, balcones y remate de cada edificio |
| `src/mundo/barrio.ts` | Lo mismo para los barrios de todos los días. Se apoya en `inglesa.ts`, `ladrillo.ts` y `comercio.ts`; `ambulantes.ts` reparte los vendedores |
| `src/mundo/torres.ts`, `src/mundo/mercado.ts` | Lote, pisos y replanteo de torres, oficinas y plazas de mercado. Tampoco dibujan |
| `src/mundo/transmi.ts`, `src/piezas/terminales.ts` | Estaciones de bus, portales, metro y cable: por dónde se camina, dónde frena y qué se arma |
| `src/vehiculos/` | Lectura, materiales, postura y dibujo de toda la flota, y la vitrina |
| `src/arte/` | Luz, aire, materiales, árboles, gente y detalle cercano |
| `src/calle/` | Conducción, choques, tránsito, cabinas y minimapa |
| `src/revision/` | Herramientas que solo existen al desarrollar, como la que compara lo que frena con lo que se ve |
| `src/sonido/` | Ambiente sintetizado |
| `src/mapa/` | El mapa del menú, en 2D y 3D, sus etiquetas y la niebla de lo no explorado |
| `pruebas/` | Lo que no se puede romper |

## Convenciones

- Todo en metros. En los datos, `x` crece al oriente y `y` al norte. El origen es la Plaza de Bolívar.
- `giro` va en grados, en el sentido del reloj desde el norte.
- En la escena 3D: X es oriente, Y es altura y Z es sur.
- El código está en inglés y los datos y textos en español.

## Cómo se dibuja

- **Relieve y vías:** cada vía tiene una pendiente máxima según su tipo, las que se cruzan llegan a la misma altura y la ladera se corta o se rellena a los lados.
- **Laderas:** `src/mundo/laderas.ts` dice dónde una vía pegada al cerro necesita muro, relleno, baranda o mirador. Solo hace cuentas; `src/piezas/circunvalar.ts` lo dibuja piedra por piedra y `src/calle/mundo-solido.ts` lo vuelve piso.
- **Terrazas:** un lugar en ladera se apoya en un corte a la altura de la calle por donde se entra. Lo hace el generador, en `herramientas/plano/terreno.ts`.
- **Parques con una calle por la mitad:** el plano guarda el contorno entero en `poligono` y los pedazos que quedan al lado de la calzada en `partes`. Lo que se pinta son los pedazos.
- **Edificios:** el casco de toda la ciudad está siempre. Los marcos, balcones, avisos y rejas aparecen alrededor de quien juega.
- **Cuadras de autor:** se arman con piezas modeladas cuando quien juega está a menos de 210 m. Más lejos se ve el casco sencillo.
- **Gente:** ocho personas modeladas, con tres niveles de detalle. El paso, los gestos y las posturas los calcula la tarjeta gráfica.
- **Vehículos:** cada modelo es un archivo `.bin` con tres niveles y la sombra de los rincones ya calculada. Tránsito, parqueados y el que se maneja pasan por la misma `Flota`, que junta en una sola orden todos los que son iguales.
- **Tránsito:** cada carril es una fila. Los de cerca guardan distancia, frenan y paran a recoger gente en cada cuadro. Los de lejos se mueven en cuentas gruesas y no se dibujan.
- **Cruces:** `src/mundo/cruces.ts` dice dónde se encuentran dos avenidas y a quién le toca. De ahí salen los semáforos, la cebra, el corte del separador y las paradas del tránsito.
- **Materiales:** en la ciudad se calculan a partir de la posición. En las cuadras de autor y los barrios de teja son texturas pintadas por programa. En ningún caso hay fotos.
- **Mapa:** `src/mapa/carta.ts` vuelve a dibujar la ciudad como mapa, con las mismas formas del mundo y una paleta corta por hora: manzanas claras, avenidas marcadas, verdes y agua planos, y color solo en los lugares. El 2D es la misma hoja aplanada. El aspecto pintado queda para cuando se recorre.
- **Centro republicano:** `src/mundo/republicano.ts` convierte cada edificio del plano en una fachada con ficha y `src/piezas/edificio.ts` la levanta: muro con los huecos abiertos, sillares, impostas, piezas, avisos, cornisa y azotea. De lejos queda el casco sencillo.
- **Barrios de todos los días:** cada familia tiene quien la decide en `src/mundo/` y quien la levanta en `src/piezas/`: casa de barrio en `vecindad.ts`, casa inglesa en `quinta.ts`, ladrillo en `ladrillera.ts` y comercio en `tendero.ts`. Todas comparten los muros con huecos de `muros.ts`.
- **Suelo de las obras propias:** la ciudad adelanta sus pisos para que no parpadeen con el terreno. Un piso hecho por piezas usa `pinta.suelo`, que se adelanta igual; con el material corriente, de lejos lo taparía la calle. Ese adelanto tiene tope (`topeDelSuelo`, en `src/arte/materia.ts`): sin él, una calle vista de canto se cuela por los muros. En una terraza elevada pasa lo contrario: adelantado se cuela por entre los muros, así que ahí va el corriente.
- **Piezas compactas:** el taller deja un `.glb` de trabajo, que no se sube, y `piezas/compacto.py` lo vuelve un `.pza` con posiciones en 16 bits, diferencias entre vértices vecinos y gzip. Queda en la décima parte y `src/piezas/compacto.ts` lo abre en el navegador sin librerías. Todo horneado lo escribe solo; para rehacerlos todos: `blender -b -P piezas/compacto.py`.
- **Piezas suplentes:** las que faltan por modelar las hace `src/piezas/suplentes.ts` con el mismo nombre. Apenas `republicana` trae la modelada, la suplente se retira sola.
- **Atrios:** un lugar puede apoyarse en su frente y dejar que la loma suba por detrás. La Catedral lo hace: `src/mundo/lugares.ts` le presta al terreno el piso de las gradas, del atrio y de las naves. Ese parche lleva `obra: true` para que la calle de al lado no se arrime a él: el andén pregunta con `terrain.calle`.
- **Luz rebotada:** `src/arte/lente.ts` toma el color de lo que hay alrededor de cada punto y se lo suma, así un muro naranja calienta el andén. En el mismo paso sale la sombra de los rincones.
- **Hitos:** los lugares nuevos con piezas propias comparten una base. `src/mundo/hito.ts` define qué es un hito (frente, cota, pisos, estorbos, paseos y bultos para la carta), `src/mundo/hitos.ts` los lista para que la ciudad los trate igual (y `claros` le dice al monte dónde no crecer), y `src/piezas/hito.ts` trae lo que todos repiten al montarse. `pruebas/andar.ts` los camina sin dibujarlos. Un hito con varios pisos dice con `altos` qué alturas se pisan en cada punto; `src/calle/mundo-solido.ts` escoge la que corresponde a la altura de quien camina.
- **Lugares con trazado propio:** el campus, la Plaza de Bolívar, la sede La Macarena, La Santamaría, la cima de Monserrate, la Quinta de Bolívar y la Catedral tienen un archivo solo de medidas en `src/mundo/` (`campus.ts`, `emblemas.ts`, `macarena.ts`, `santamaria.ts`, `monserrate.ts`, `quinta-bolivar.ts`, `catedral.ts`) y otro que los modela en `src/piezas/`. El generador, los árboles, las colisiones y los mapas leen el mismo trazado.
- **Peldaños:** a pie se sube un escalón de hasta 26 cm si lo que sigue no es una pared. Lo decide `src/calle/recorrido.ts`.
- **Bajo techo:** las lámparas de adentro alumbran también de día, a media fuerza. Lo decide `src/arte/detalle.ts` cuando uno entra a un recinto de `world.techos`.
- **Rayos de sol:** la neblina se ilumina donde le llega el sol y queda oscura donde lo tapa un edificio. De noche hacen lo mismo los faroles. La fuerza de cada hora está en `src/mundo/tema.ts`.
- **Luces de lejos:** de noche, `src/arte/luces.ts` pone un punto por cada poste, por muchas ventanas y por los carros de las avenidas. Solo aparecen a más de 240 m, donde ya no se dibujan las lámparas de verdad. La bruma se aclara con la altura para que la ciudad se lea desde la cima.
- **Filos:** en `datos/relieve.json` se marcan los bordes donde el terreno da al vacío, como el mirador de Monserrate.
- **Imagen final:** la sombra de contacto, el rebote, los rayos, el resplandor, el tono y la viñeta se aplican al cuadro completo.

## Lo que frena y lo que se ve

Lo que detiene a quien juega tiene que medir lo mismo que lo que se dibuja. `src/calle/mundo-solido.ts` guarda cuatro formas:

- **Muros:** contornos convexos con altura. Una casa en escuadra frena por pedazos, y en una ladera su tope se mide desde la calle más alta.
- **Cajas giradas:** vehículos, verjas, setos y portones (`src/calle/bultos.ts`). El vehículo que se maneja choca con los demás caja contra caja; contra los muros lleva una fila de círculos de la trompa a la cola.
- **Círculos:** postes, troncos y materas.
- **Gente:** quien camina cede el paso cuando alguien se le acerca.

Todo lo que pasa de 45 cm frena; lo más bajo se sube. En desarrollo, `bogota.choques('sitio')` en la consola recorre el lugar y pinta la diferencia: en rojo lo que se ve y se atraviesa, en azul lo que frena y no se ve. Un lugar no se da por terminado mientras le quede azul.

## Rendimiento

Está sin optimizar. Queda pendiente, en este orden:

1. No dibujar las piezas que quedan detrás de la cámara.
2. Cargar la ciudad por celdas de 160 m.
3. Repartir de nuevo el presupuesto: menos en árboles, más en fachadas.
4. No dibujar lo que tapa otro edificio.
5. Medir en un equipo libre y fijar el equipo mínimo.

El plan completo está en [construcción del mundo](construccion-del-mundo.md).

## Enlaces directos

Sirven para revisar siempre el mismo punto:

| Enlace | Qué abre |
|---|---|
| `#lugar=monserrate` | El mapa sobre un lugar |
| `#calle=262,-154&en=bici` | La calle, en un punto y un vehículo |
| `#mapa=0,600,2500,0.9,0.4` | El mapa con una cámara exacta: x, y, distancia, inclinación y giro |
| `&vista=2d` o `3d` | El mapa plano o en relieve |
| `&vista=mundo` | El mundo pintado visto desde arriba, para revisar |
| `#vitrina` | Los vehículos, uno por uno |
| `&hora=dia`, `atardecer` o `noche` | La hora |
