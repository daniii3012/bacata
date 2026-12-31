# Cómo se construye el mundo desde aquí

El mapa, las vías, el transporte y el estilo ya existen. Lo que sigue es el trabajo largo: que cada cuadra aguante que alguien se pare a mirarla. Este documento dice cómo, en qué orden y con qué límites.

## La meta

**Modelado muy detallado, acabado estilizado.** La vara de densidad son ciudades como el París de *Assassin's Creed Unity*, la Chicago de *Watch Dogs* o la Liberty City de *GTA IV*. No se busca que parezca una foto.

Las dos cosas no pelean, porque el detalle y el realismo son decisiones distintas:

| Detalle, que sí queremos | Realismo, que no buscamos |
|---|---|
| Marcos con fondo, cornisas en capas, cantos redondeados | Fotos pegadas como textura |
| Tejas una por una en los aleros cercanos | Imperfecciones copiadas de un escaneo |
| Cables, bajantes, contadores, macetas, avisos superpuestos | Iluminación medida físicamente |
| Desgaste puesto donde toca: zócalos, esquinas, juntas | Suciedad pareja por todas partes |
| Interiores que se adivinan detrás del vidrio | Rostros y piel hiperrealistas |

## Dónde estamos

Medido el 30 de diciembre de 2026, fuera de la cuadra patrón:

| Dato | Hoy | Qué significa |
|---|---|---|
| Triángulos del casco de cada edificio | Unos 18 | De lejos funciona; de cerca depende del relieve que se agrega alrededor de quien juega |
| Piezas sueltas cerca de quien juega | Unas 25.000 | El sistema para repetir piezas ya sirve |
| Geometría en memoria | 213 MB | Hay que cargar por zonas antes de subir el detalle |
| Triángulos por cuadro en la Caracas | 5,9 millones | Demasiados en árboles y pocos en arquitectura: hay que repartir mejor |

La conclusión: **el generador ya sabe dónde va cada cosa, pero las piezas que coloca son sencillas.** No hace falta rehacer la ciudad. Hace falta darle mejores piezas.

## El método

Ubisoft explicó que el París de *Assassin's Creed Unity* se armó con [construcción modular, automatizada en parte](https://advances.realtimerendering.com/s2015/aaltonenhaar_siggraph2015_combined_final_footer_220dpi.pdf), y con unas diez veces más piezas repetidas que los juegos anteriores de la serie. Los lugares únicos fueron otra historia: [Notre Dame tomó unos dos años](https://www.gamestar.de/artikel/assassins-creed-unity-nachbau-von-notre-dame-dauerte-zwei-jahre,3079035.html).

De ahí salen tres niveles de trabajo:

1. **Biblioteca de piezas.** Ventanas, puertas, balcones, cornisas, aleros, rejas, postes. Se modelan una vez, con mucho detalle, y se repiten por toda la ciudad.
2. **Reglas de barrio.** El generador arma cada edificio con las piezas, la altura, el color y el desgaste de su barrio.
3. **Mano humana.** Las esquinas, las plazas y los 40 lugares principales se componen uno por uno.

Una ciudad se siente viva cuando el tercer nivel aparece cada pocos pasos. Una ciudad generada se nota cuando falta.

## La biblioteca

| Familia | Barrios que cubre | Piezas |
|---|---|---|
| Colonial | La Candelaria, Egipto, Usaquén, Usme Pueblo, La Calera | 60 |
| Republicana | Plaza de Bolívar, El Centro, Chapinero | 60 |
| Inglesa | Teusaquillo, La Soledad, Quinta Camacho, El Polo | 45 |
| Ladrillo de media altura | La Macarena, Rosales, El Chicó, Cedritos | 50 |
| Popular y ladera | Ciudad Bolívar, San Cristóbal, Bosa, Suba, Soacha | 70 |
| Torre y comercio | Centro Internacional, San Victorino, Restrepo, Capellanía | 45 |
| Bodega e industria | Puente Aranda, El Dorado, Toberín | 35 |
| Conjunto | Ciudad Kennedy, La Colina, Castilla, El Tunal | 35 |
| Calle | Toda la ciudad: andenes, postes, cables, señales, puestos | 80 |
| Cubiertas | Toda la ciudad: tejas, tanques, antenas, claraboyas | 40 |

Son cerca de 520 piezas. Cada una lleva tres versiones: completa para verla a menos de 60 m, media hasta 200 m y sencilla hasta 1 km.

Con esas piezas, una fachada cercana pasa a tener entre 30.000 y 60.000 triángulos. Es la estimación de partida y se corrige con la cuadra patrón.

## Primero, una cuadra perfecta

No se modela la biblioteca completa a ciegas. Primero se termina **una zona pequeña con calidad final** y de ahí salen los presupuestos y los tiempos reales.

**La cuadra patrón: el Chorro de Quevedo y el callejón del Embudo**, con las cuatro manzanas que los rodean.

- Es de los lugares más reconocibles y cabe en unos 150 × 150 m.
- Se camina, así que obliga a que el detalle aguante de cerca.
- Tiene lo difícil junto: calle inclinada, teja, balcones, murales, piedra, gente y vista a los cerros.

| Se da por lista cuando | Cómo va |
|---|---|
| Una captura a la altura de los ojos pasa la [prueba de arte](direccion-de-arte.md#prueba-de-aceptación) | Sí en la plaza, el callejón y los interiores. Falta el fondo: los cerros y las torres vecinas siguen siendo sencillos |
| Dos fachadas vecinas nunca se ven iguales | Sí. Son 44 lotes, cada uno con su ficha |
| Se puede entrar al menos a tres sitios | Sí, a cuatro: la chichería, el café, la librería y la ermita |
| Suena | Sí: pasos, agua, voces, campana, tiple y copetones. Falta el pregón |
| Corre a 60 cuadros por segundo en un portátil reciente | Todavía no: entre 40 y 45 |

### Lo que enseñó

| Medida | Resultado |
|---|---|
| Piezas modeladas | 18 de fachada, 41 de calle y del lugar, y 8 personas |
| Copias colocadas en la cuadra | Cerca de 29.600 |
| Tiempo por cuadro | De 22 a 25 ms a 1944 × 1215, en un M3 Pro que tenía otro programa pesado abierto |
| Triángulos en escena | 7,6 millones. Ninguna pieza domina |
| Peso de todas las piezas | 9,5 MB |

Tres decisiones quedan para el resto de la ciudad:

- **Una cuadra se escribe, no se modela.** Una ficha en `datos/cuadras/` dice qué casa va en cada lote y el armador la construye. Modelar a mano queda para lo irrepetible, como la ermita.
- **La sombra suave va pintada en cada pieza.** Da más volumen que cualquier efecto de pantalla y no cuesta nada al dibujar.
- **El sonido se sintetiza.** Cubre bien el ambiente sin pesar un solo archivo. Los pregones sí necesitan voces grabadas.

## Los barrios de teja

Con las piezas del Chorro se levantaron cinco barrios completos. Nadie escribió sus casas una por una: `src/mundo/colonial.ts` toma cada edificio del plano y le da ficha propia, y el mismo armador de la cuadra patrón la construye.

![Una calle de La Candelaria con las torres del centro al fondo](capturas/candelaria-calle.jpg)

| Barrio | Casas | Con patio | Negocios | Carácter |
|---|---|---|---|---|
| La Candelaria | 206 | 85 | 68 | Todos los colores, ventanas voladas y balcones |
| Egipto | 158 | 58 | 16 | Más gastado, con rejas y murales |
| Usaquén | 356 | 28 | 144 | Cal limpia y muchos letreros |
| La Calera | 187 | 11 | 42 | Cal, madera oscura y piedra |
| Usme | 153 | 3 | 33 | Cal y dos o tres colores |

Reglas que le dan verdad:

- **El vecino manda.** Una casa evita el color de las que tiene pegadas.
- **La casa se acomoda a la loma.** El zócalo baja con la calle y, donde sobra muro, aparece un semisótano.
- **Las casas hondas se abren en patio**, con corredor, columnas y un árbol.
- **La calle también es del barrio.** Piedra en la calzada, andén de laja o de gres, sardinel, cuneta, cables y placas con nombres de calle a la manera colonial.

![Tejados y patios alrededor del Museo Botero](capturas/candelaria-tejados.jpg)

### Cómo se cargan

De lejos, cada manzana es un volumen sencillo. A 105 m se levanta casa por casa, sin pasar de unos milisegundos por cuadro, y a 165 m se suelta. Las piezas van en celdas de 9 m y solo se dibujan las que caben en la vista.

| Medida | Resultado |
|---|---|
| Manzanas levantadas a la vez | De 9 a 32 |
| Copias en memoria y dibujadas | Hasta 270.000 y cerca de 30.000 |
| Manejar a 90 km/h | Todo queda listo a unos 100 m |
| Tirón más largo al levantar | De 8 a 14 ms, una vez de cada muchas |
| Tiempo por cuadro | De 19 a 27 ms a 1944 × 1215, con otro programa pesado abierto |

## La calle se mueve

Una avenida vacía no parece Bogotá. El [catálogo de vehículos](vehiculos.md) escogió 26 y ya hay 17 modelos andando.

![La Séptima en Chapinero](capturas/septima-dia.jpg)

| Medida | Resultado |
|---|---|
| Vehículos en las avenidas | Unos 10.000 en toda la ciudad, uno cada 23 a 36 m de carril |
| Dibujados | Los que están a menos de 520 m |
| Parqueados visibles | Cerca de 460 en un barrio |
| Peso de los 17 modelos | 31 MB, se bajan mientras ya se puede caminar |
| Triángulos de toda la flota en la Caracas | Unos 700.000 |
| Lo que cuesta mover el tránsito | Unos 2 ms por cuadro |

Reglas que le dan verdad:

- **La mezcla dice dónde se está.** Articulados solo en las troncales, zonales azules en las avenidas y, muy de vez en cuando, una buseta vieja o un Amigo fiel.
- **Nadie anda solo.** Se guarda distancia, se frena, el bus para y pone la direccional, la moto se cuela.
- **El semáforo manda.** Son 104 cruces y en cada uno las vías se turnan. Se frena detrás de la cebra, no se bloquea la esquina y de ahí sale el trancón.
- **De noche la calle se pinta.** Haces tibios adelante, rojo atrás al frenar y el salón prendido en los buses.

![La Calle 80 de noche](capturas/ochenta-noche.jpg)

## Orden de construcción

| Etapa | Qué se construye | Qué queda resuelto |
|---|---|---|
| 1. Cuadra patrón ✔ | Chorro de Quevedo y el Embudo | Calidad y presupuesto por pieza. Queda pendiente llegar a 60 cuadros por segundo |
| 2. Carga por zonas ✔ | Manzanas que se levantan al acercarse, estrenadas en los barrios de teja | Subir el detalle sin llenar la memoria |
| 3. El Centro completo, en curso | Familia colonial ✔ y republicana, Plaza de Bolívar, la Séptima | El primer distrito terminado de punta a punta |
| 4. Chapinero y Los Mercados | Familias inglesa, de ladrillo y de bodega | La columna de la Caracas con el metro |
| 5. El Sur y La Loma | Familia popular y de ladera | La mejor vista de la ciudad, a la altura de lo que se ve |
| 6. El Norte, Suba y Los Parques | Torre, conjunto, agua y vegetación | El resto de la ciudad densa |
| 7. Kennedy, El Dorado y los bordes | Conjuntos, aeropuerto, Sabana, páramo | Los límites terminados |
| 8. Vida | Rutinas, clima, sonido, coleccionables | Razones para volver |

Cada etapa termina en algo que se puede recorrer y publicar. La vida de la calle se va sumando en cada una; la etapa 8 la completa.

## Celulares: no

**El mundo se construye para computador.** El celular deja de ser un objetivo.

| Razón | Dato |
|---|---|
| Memoria | La ciudad ya usa 213 MB solo en geometría, sin las piezas nuevas ni sus texturas |
| Estabilidad | Hay un [reporte abierto](https://bugs.webkit.org/show_bug.cgi?id=300782) de páginas 3D pesadas que el iPhone cierra por falta de memoria y Safari vuelve a cargar una y otra vez |
| Trabajo doble | Cada pieza necesitaría otra versión, otras texturas y otra prueba. Ese tiempo sale de la ciudad |
| Control | Conducir y mirar con el pulgar tapa justo lo que se quiere ver |

Lo que ya existe no se borra: hoy el mapa y el recorrido abren en una pantalla de celular simulada. Pero no se prueba en teléfonos reales, no se promete, y se retira el día que le quite detalle al mundo.

## Tecnología

- **Sigue siendo web.** Se abre con un enlace y no hay que instalar nada.
- **Three.js con WebGL 2, por ahora.** El [manual de Three.js](https://threejs.org/manual/pages/webgpurenderer) describe su motor WebGPU como experimental, y no acepta la forma en que hoy pintamos los materiales. Migrar costaría reescribir la carpeta `src/arte`.
- **Cuándo cambiar a WebGPU:** si la cuadra patrón muestra que el límite está en decidir qué se dibuja y no en dibujarlo. *Assassin's Creed Unity* resolvió ese mismo problema pasándole la decisión a la tarjeta gráfica, y WebGPU lo permite.
- **Las piezas se modelan en Blender** y se entregan en glTF, con geometría y texturas comprimidas.
- **Si la web se queda corta** aun con carga por zonas y WebGPU, los datos del plano y las piezas en glTF sirven igual en un motor de escritorio. Nada de lo construido se pierde.

## El límite honesto

Una ciudad con la densidad de *Assassin's Creed Unity* en toda su extensión no cabe hoy en una pestaña. Lo que sí cabe es esa clase de detalle en los primeros 60 m, bien repartido hasta los 200 m, y una silueta creíble hasta los cerros. Como siempre se juega dentro de esos primeros metros, ahí es donde se gasta.
