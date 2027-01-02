# Producción

Cómo se reparte el trabajo para que varias personas o equipos avancen a la vez sin pisarse.

## Frentes

| Frente | Responde por | Carpetas | Entrega |
|---|---|---|---|
| **Dirección** | Que todo se sienta parte de la misma ciudad. Aprueba o devuelve | Todas | Decisiones, encargos y revisiones |
| **Plano** | Composición, vías, relieve, límites | `datos/`, `herramientas/plano/` | Plano que pasa las pruebas |
| **Piezas** | Biblioteca modular por familia | `piezas/` | glTF con sus tres versiones |
| **Lugares** | Los 40 principales, uno por uno | `piezas/lugares/` | Modelo final y su ficha |
| **Imagen** | Texturas pintadas, murales, avisos, láminas del álbum | `piezas/materiales/`, `imagenes/` | PNG con su ficha |
| **Motor** | Carga por zonas, dibujo, rendimiento | `src/arte/`, `src/mundo/`, `src/piezas/` | Código y medidas |
| **Calle** | Vehículos, gente, tránsito, rutinas | `src/calle/` | Sistemas que se pueden recorrer |
| **Sonido** | Ambientes, pregones, vehículos | `src/sonido/`, `sonidos/` | OGG con su ficha |

Las carpetas `imagenes/` y `sonidos/` se crean con la primera entrega.

**Regla de oro:** un frente no edita las carpetas de otro. Si necesita un cambio, lo pide.

## Hitos

| Hito | Termina cuando | Frentes |
|---|---|---|
| 0. La ciudad existe ✔ | Se recorre completa en todos los medios y el estilo está elegido | Dirección, Plano, Motor |
| 1. Cuadra patrón ✔ | El Chorro de Quevedo pasa la prueba de arte y se conocen el costo y el presupuesto por pieza | Piezas, Lugares, Imagen, Motor |
| 2. Carga por zonas | La memoria no crece al recorrer la ciudad de punta a punta | Motor |
| 3. El Centro | Un distrito completo, sin zonas a medias | Todos |
| 4. Chapinero y Los Mercados | La Caracas y el metro, de 1.º de Mayo a la 72 | Todos |
| 5. El Sur y La Loma | La subida en cable aguanta que se mire hacia abajo | Todos |
| 6. El Norte, Suba y Los Parques | Agua y vegetación finales | Todos |
| 7. Kennedy, El Dorado y los bordes | Ninguna salida se siente sin terminar | Todos |
| 8. Vida | Rutinas, clima, sonido y coleccionables | Calle, Sonido, Imagen |

El detalle de cada etapa está en [construcción del mundo](construccion-del-mundo.md).

## Contrato de una pieza modelada

| Punto | Regla |
|---|---|
| Formato | `.glb` de trabajo y `.pza` compacto, que es el que lee el juego |
| Medida | Metros reales. Una puerta mide 2,1 m |
| Orientación | Mira hacia −Y en Blender, con Z arriba |
| Origen | Abajo y al centro, sobre el plano de la pared |
| Módulo | Anchos de 1,2, 1,5, 2,4 o 3,0 m. Pisos de 2,6 m en vivienda, 3,4 m en comercio y 4,2 m en colonial |
| Cantos | Ningún canto vivo a menos de 60 m: siempre un bisel de 1 a 3 cm |
| Versiones | `_a` completa y `_b` sencilla. Las personas llevan además `_c` |
| Presupuesto de `_a` | Pequeña hasta 1.000, ventana o puerta 1.500 a 7.500, persona 13.000, árbol 18.000 |
| Primer color, `COLOR_0` | Rojo: sombra propia. Verde: canto gastado. Azul: azar. Alfa: número del material dividido entre 255 |
| Segundo color, `COLOR_1` | Color propio que multiplica al del barrio. Alfa: 1 menos la luz de lámpara |
| Materiales | Pañete, madera pintada, madera, teja, piedra, empedrado, laja, tablón de gres, adobe, hierro, tela, tierra, vidrio, hoja, luz, liso, agua, impreso, ladrillo, bloque, concreto, enchape, lámina, esmalte, cantería, estuco, cocido, lona, arena, ventanal, metal, aluminio y vitral, numerados de 0 a 32 |
| Nombre | Un archivo por familia. Dentro, `tipo_version`, por ejemplo `balcon_tramo_a` en `colonial` |
| Prueba | Captura de frente, a 45° y a contraluz |

Los presupuestos salen de la cuadra patrón.

### Contrato de una persona

Cambia tres cosas frente a una pieza:

- El segundo color guarda en su alfa la prenda: 0 piel, 1 arriba, 2 abajo, 3 pelo, 4 acento, 5 color fijo. Así cada copia escoge su ropa.
- El atributo `_HUESO` dice qué mueve cada punto: parte del cuerpo, lado, cuánto sigue al hombro o la cadera, y cuánto al codo o la rodilla.
- Mira hacia +Y en Blender y mide entre 1,70 y 1,75 m.

## Cómo se hacen las piezas

Cada familia es un programa que se corre con Blender y deja su archivo en `public/arte/piezas/`:

```bash
blender -b -P piezas/colonial/fachada.py
```

```bash
blender -b -P piezas/calle/menudo.py
```

```bash
blender -b -P piezas/lugares/chorro.py
```

```bash
blender -b -P piezas/gente/personas.py
```

Una pieza modelada a mano sirve igual, siempre que cumpla el contrato.

## Cómo se hacen los vehículos

```bash
node herramientas/vehiculos/autos.ts compacto
```

Con `BORRADOR=1` sale en segundos y con menos detalle, para probar formas. El archivo queda en `public/arte/vehiculos/`. Cada carro es una ficha en `herramientas/vehiculos/modelos/`: medidas del real, contornos de vidrios y luces, y herrajes. Los que se hacen con el taller común se anotan en `modelos/carros.ts` y necesitan Blender instalado.

Para uno nuevo, copia la ficha del que más se parezca y cambia primero las medidas y los ejes. Compara de lado contra una foto antes de tocar los detalles: si la silueta falla, nada de lo demás la arregla.

Un eléctrico pide tres cosas en la ficha: `escape=None` en `bajos` para dejar el piso plano, `pantalla=True` en `salon` para el tablero sin perillas, y su renglón con `zumba` en `src/sonido/ambiente.ts`. Si aparece una tira cruzando un vidrio, casi siempre es la lata doblada: en `z_tope`, el primer número tiene que quedar más atrás que la esquina del panorámico.

Los buses usan además `colectivo.py`: costados distintos, porque la puerta va de un solo lado, ventanas corredizas, salón con sillas y tubos, y franjas de color que siguen la lata. La primera ficha es `modelos/buseta.py`. Una malla más densa de lo que pide la forma empeora el resultado: al bajarla de peso se rompe cerca de los cortes finos.

## Contrato de una imagen

| Punto | Regla |
|---|---|
| Formato | PNG, sin texto quemado salvo en avisos |
| Texturas repetibles | 2.048 × 2.048, sin costura, sin luz ni sombra pintada de un lado |
| Murales | 2.048 px en el lado mayor, con la proporción del muro |
| Láminas del álbum | 1.024 × 1.365 |
| Nombre | `tipo_barrio_nombre.png` |
| Derechos | Trabajo propio. Sin marcas, logos ni obras de artistas reales |

### Guía base para cualquier imagen

> Ilustración pintada con materia: pinceladas visibles pero controladas, formas limpias, color escogido. Luz de Bogotá a 2.600 metros: sol frío y lateral, sombra azulada, aire húmedo. Nada fotográfico, nada de vóxel, plastilina ni juguete. Sin texto, sin logos, sin marca de agua.

A esa guía se le suma el encargo:

| Encargo | Texto |
|---|---|
| Teja de barro | Textura repetible vista de frente. Teja española vieja, hileras un poco torcidas, tonos entre naranja apagado y café, musgo en las juntas del lado norte |
| Ladrillo bogotano | Textura repetible. Ladrillo a la vista de los años setenta, aparejo de soga, pega clara y pareja, algunos ladrillos más quemados |
| Pañete colonial | Textura repetible. Cal sobre adobe, blanco cálido, capas de pintura vieja que se asoman, humedad que sube desde abajo |
| Piedra del Chorro | Textura repetible. Canto rodado y laja gris, gastada en el centro del paso, con agua en las juntas |
| Mural de los cerros | Muro de 12 × 6 m. Una mujer con ruana cuyo tejido se vuelve los cerros orientales, colibríes y flores de sietecueros. Paleta de rojo ladrillo, verde monte y amarillo |
| Mural del páramo | Muro de 9 × 9 m. Un oso de anteojos entre frailejones, neblina que sale del muro y se vuelve agua |
| Aviso de tienda | Letrero pintado a mano sobre lata, 4 × 0,8 m. Letra gorda con sombra, dos colores, bordes golpeados. Texto: "Donde Don Jaime" |
| Lámina del álbum: Monserrate | Vertical. El santuario blanco sobre el filo del cerro, visto desde abajo, con neblina en la mitad de la montaña y el teleférico llegando |

## Cómo se entrega y se revisa

Los encargos, con sus reglas y cómo quedó cada uno, están en [encargos](encargos/LEEME.md). Hoy no hay ninguno abierto.

1. Dirección abre un encargo con el lugar, las referencias, el contrato y la prueba que debe pasar.
2. Quien lo toma trabaja en una rama propia y solo toca sus carpetas.
3. La entrega incluye capturas dentro del mundo, no solo de la pieza aislada.
4. Se corre `npm test`. Si falla, no se revisa.
5. Dirección compara con la [prueba de arte](direccion-de-arte.md#prueba-de-aceptación) y aprueba o devuelve con razones.

## Primer encargo, cumplido

**La cuadra patrón.** Lugar: `chorro-quevedo`. Área: 150 × 150 m. Queda como modelo para los que siguen; solo falta el pregón.

| Parte | Frente | Contenido |
|---|---|---|
| 1 | Piezas | 25 piezas coloniales: 6 ventanas, 4 puertas, 4 balcones, 3 aleros, 3 zócalos, 5 remates |
| 2 | Lugares | La fuente, la ermita y el callejón del Embudo |
| 3 | Imagen | Teja, pañete, piedra y dos murales |
| 4 | Motor | Leer piezas en glTF y repartirlas con las reglas del barrio |
| 5 | Calle | Cuenteros, un corrillo, palomas y un perro |
| 6 | Sonido | Pasos en piedra, música detrás de una puerta, un pregón |

Las partes 1, 2, 3 y 6 pueden ir a la vez. La 4 empieza con las primeras cinco piezas y la 5 al final.

## Segundo encargo, terminado

**Los barrios de teja.** La Candelaria, Egipto, Usaquén, Usme y La Calera se arman solos con las piezas del Chorro. El Museo Botero ya es casona de patio, y la Luis Ángel Arango y el centro García Márquez tienen su forma propia.

## Tercer encargo, terminado

**Los vehículos.** Catálogo con puntaje, 17 modelos, tránsito por carriles, parqueados y manejo. Todos los que ruedan por la calle ya están hechos a partir de los reales; la camioneta eléctrica fue la última. Faltan los de oficio: bicitaxi, carreta de reciclaje, carrito de tintos, camión de la basura, chiva, willys y trasteo.

## Vías, en curso

**Listas:** la 26 hundida, los deprimidos y la Circunvalar, con su muro de piedra, la baranda y dos miradores. El [catálogo de vías](vias.md) dice qué falta en las demás.

## La Ciudad Universitaria, terminada

El campus ocupa el recinto entre la 26, la NQS y el parque, y su planta dibuja un búho: el anillo vial es la silueta, las dos pistas son los ojos, una plazoleta de ladrillo es el pico y las alamedas son las alas. Adentro hay 17 edificios blancos con galería, una sede de ladrillo con patio redondo, el auditorio, la concha acústica, la plaza con el mural y tres porterías. De noche se encienden los ojos. El trazado vive en `src/mundo/campus.ts` y lo usan el plano, el piso, los árboles, las colisiones y los dos mapas; el modelado está en `src/piezas/campus.ts`. Es una interpretación a escala, no un levantamiento.

## La sede La Macarena, terminada

La sede de la Universidad Distrital es un solo techo rojo que baja con el cerro, abierto en patios con materas y cruzado por vigas de concreto. Se entra por la portería de la Circunvalar, se sube el camino de descansos hasta la plaza y de ahí la escalinata de veinte peldaños lleva al pórtico, entre dos murales propios. El generador talla la ladera para que la tierra nunca tape un piso ni rompa el techo, y el bosque la cierra por detrás. En la ciudad real la vía pasa por arriba de la sede; aquí pasa por el frente, para que se vea entera al llegar. El trazado vive en `src/mundo/macarena.ts` y el modelado en `src/piezas/macarena.ts`.

## El mapa, terminado

La hoja del mapa (`src/mapa/carta.ts`) es una sola escena que usan el mapa grande y el minimapa. La niebla (`src/mapa/niebla.ts`) lleva una cuadrícula de 32 m con tres estados: tapado, visto de lejos y recorrido. Un mirador destapa lo que ninguna loma esconde, calculado sobre el terreno. Las mallas grandes se parten en baldosas de 1.300 m que comparten vértices, para que el minimapa dibuje solo lo que alcanza a ver. Al acercar el mapa la niebla se vuelve translúcida y deja adivinar las calles que hay debajo, sin regalar el color.

## Los barrios de todos los días, terminados

Cerca de 33.000 edificios del plano se arman ya con las piezas de los encargos 3, 4, 5, 7 y 8:

| Familia | Edificios | Qué se ve |
|---|---|---|
| Casa de barrio y de ladera | 27.453 | Rejas, contadores, enchape, fachadas sin terminar, terrazas con ropa y varillas |
| Comercio popular | 2.461 | Locales abiertos con mercancía, avisos, toldos y pasajes |
| Casa inglesa | 1.957 | Hastiales con madera, miradores, porches y antejardín |
| Edificio de ladrillo | 1.347 | Portería, balcones, terrazas y azotea |

Los vendedores se reparten según el barrio: verduras y reciclaje en la calzada, arepas y frutas en la esquina, libros y lustrabotas en el Centro. En las lomas, las calles suben con el terreno y se pueden caminar.

**Sin usar todavía:** `bar_losa`, `bar_antepecho`, `bar_caracol`, `bar_muro_tabla`, `bar_muro_zinc`, `bar_llantas`, `bar_peldanos`, `bar_pasamanos`, `ing_alero`, `lad_losa`, `ofi_carpa`, `ofi_sombrilla_cerrada` y `com_pasacalle`.

## Estaciones, portales, metro y cable, terminados

Las estaciones de TransMilenio tienen las medidas de las reales: vagones angostos entre los dos carriles, puertas de vidrio a la altura del bus, rampa, torniquetes, plano de la red y el nombre en la culata. Se entra caminando. En los portales esperan buses junto a los andenes, el metro tiene su estación elevada y el cable sus terminales en la loma. El tren de la Sabana corre por la franja verde y no por la calzada.

## Árboles, gente y animales, terminados

Los árboles llevan hojas pintadas en ramitas, con luz que las atraviesa. Los cerros tienen monte, el pasto se mece y el agua refleja. En la calle hay quince vecinos más según el barrio y la hora, perros con correa y bandadas de palomas que alzan vuelo. Las palomas están modeladas pluma por pluma, paradas y con las alas abiertas: caminan a golpes de cabeza, picotean, miran a los lados y las hay grises, oscuras, cafés, pintadas y blancas. El copetón y la mirla comparten el mismo vuelo (`piezas/aves/aves.py` y `src/arte/fauna.ts`).

## Qué hace la gente, terminado

La regla es que la silueta cuente qué hace cada quien y se lea a treinta metros. Importa más el gesto que el detalle del modelo.

- **Gestos.** `src/arte/gestos.ts` guarda más de sesenta: esperar de brazos cruzados, frotarse las manos por el frío, tomar tinto, mirar el celular, asomarse a ver si viene el bus, señalar, rezar, barrer, dar maíz. Cada uno dice dónde queda la mano y hacia dónde mira la palma, y un solucionador encuentra el hombro, el codo y la muñeca. Se resuelven todos mientras carga la ciudad.
- **Oficios.** `src/arte/oficios-gente.ts` decide cuáles le tocan a cada quien según quién es, dónde está y qué lleva. Un lugar lo pide con `hace`: `'bus'`, `'reza'`, `'mesa'`, `'contempla'`, `'atiende'`, `'vende'`, `'publico'`… Si no lo dice y hay alguien al lado, conversan.
- **Cosas de mano.** Tinto, celular, periódico, libro, bastón, bolsa, tiple, escoba y empanada. Se modelan derechas en el sitio de la mano y siguen un solo hueso:

```bash
blender -b --factory-startup -P piezas/gente/enseres.py
```

- **Escenas.** `src/piezas/escenas.ts` arma grupos en la Plaza de Bolívar: el maíz y las palomas, la foto, el tiple y su corrillo, el recorrido guiado.
- **Asientos.** `EN_BANCA` es la altura corriente; en una grada baja, `pies` dice cuánto más arriba queda el piso.
- **Ropa.** Las costuras, los dobladillos y los dobleces los pinta el sombreado sobre la figura en reposo, así que no cuestan triángulos.
- **Piso.** Cada quien pisa la altura que se dibuja: `LIFT`, en `src/calle/mundo-solido.ts`, tiene una por clase de piso, y quien rodea una manzana avisa que va por el andén. Una mancha suave bajo los zapatos lo pega al suelo.

La prueba `pruebas/gestos.test.ts` revisa que cada mano llegue a su sitio, que los codos no entren al pecho y que los pies queden en el piso.

## Las torres y las oficinas, terminadas

Colpatria, Avianca, Bacatá, Atrio y Avenida Chile se levantan con sus piezas, y cerca de 180 edificios de oficinas se arman por módulos. Los datos viven en `src/mundo/torres.ts` y el montaje en `src/piezas/torres.ts`. El generador empareja cada lote a la altura de su entrada.

## Las plazas de mercado, terminadas

Doce plazas se caminan por dentro: Paloquemao, La Perseverancia, Restrepo, La Concordia, Samper Mendoza, Siete de Agosto, Doce de Octubre, Las Ferias, Quirigua, Las Cruces, Fontibón y La Victoria. El tamaño del lote decide cuántas naves, arcos y puestos lleva cada una (`src/mundo/mercado.ts`), y el generador abre una plazoleta entre la portada y la calle más cercana. Falta Corabastos, que es de bodegas y no de plaza.

## La Santamaría, terminada

Es el primer hito del encargo 6 que entra a la ciudad. Se entra caminando por la puerta grande, el túnel lleva hasta la arena y por las escaleras se sube a las gradas. De noche hay copla en el ruedo, con sillas y bombillos. El trazado vive en `src/mundo/santamaria.ts` y el montaje en `src/piezas/santamaria.ts`. El generador le hace una explanada en la ladera.

## Monserrate, terminado

La cima se camina completa: el sendero llega a la escalera de piedra con el viacrucis, de ahí a la plaza, por la escalinata al pórtico y por la nave hasta el altar. Hay corredor de puestos, mirador con catalejos y dos estaciones. El funicular sube por su propia vía, con viaducto donde la montaña se abre, y el teleférico cuelga de tres torres. Las medidas viven en `src/mundo/monserrate.ts`, el montaje en `src/piezas/monserrate.ts` y las piezas en `piezas/hitos/monserrate.py`. Abajo, sobre la Circunvalar, está la estación de donde salen las dos vías.

## La estación de Monserrate, terminada

La casona blanca de donde se sube al cerro, sobre la Circunvalar. Desde el andén se llega a la terraza por la escalera de ladrillo o por la rampa de la punta norte; ahí están los puestos, el tablero de los caminos, las bancas y la cruz de los peregrinos. Por los arcos se entra al corredor de la taquilla, y de ahí a la sala, donde quedan la polea vieja y los torniquetes. Al fondo, el andén del funicular sube peldaño a peldaño al lado del vagón. Por la escalera de adentro se llega al café del balcón y a la estación del teleférico, que está girada para mirar derecho a la cima. Las dos vías arrancan de verdad en su andén: el riel sale de su foso y el cable, de su rueda.

El conjunto sigue la idea del edificio real (arcadas, balcones verdes con banderas, el tramo de ladrillo, el tercer piso retirado y la espadaña), pero la planta, las medidas y el interior son una versión propia. El lote se corrió unos metros y se aplanó a una altura fija (`cota` en `datos/lugares.json`) para que la terraza quede a ras de la calle por el norte y con muro de piedra hacia el sur. Las medidas viven en `src/mundo/estacion-baja.ts`, el montaje en `src/piezas/estacion-baja.ts`, las piezas en `piezas/hitos/funicular.py` y la prueba que la camina en `pruebas/estacion-baja.test.ts`.

## La Quinta de Bolívar, terminada

Se llega por la plazoleta de la fuente, se cruza la portada de piedra y un camino empedrado sube entre jardines hasta la casa. Por dentro se recorren el salón, la alcoba, el despacho, la cocina y el comedor; detrás están el patio del aljibe, los cañones, la alberca y la escalera al mirador. El jardín es una sola superficie que se amolda a la ladera y a los muros. Las medidas viven en `src/mundo/quinta-bolivar.ts`, el montaje en `src/piezas/quinta-bolivar.ts` y las piezas en `piezas/hitos/quinta.py`.

## La Catedral, terminada

Se sube por las gradas del atrio, se entra por la puerta mayor y se camina hasta el altar por la nave del centro o por las de los lados, con sus capillas de reja. La cúpula se abre sobre el crucero, hay gente en las bancas y de noche alumbran las arañas. Al lado quedan la casa del Cabildo y la Capilla del Sagrario con sus espadañas. Las medidas viven en `src/mundo/catedral.ts`, el montaje en `src/piezas/catedral.ts` y las piezas en `piezas/hitos/catedral.py` y `naves.py`. Los sillares, las columnas y las cornisas salen de `piezas/hitos/cantera.py`, que sirve para los demás hitos de piedra.

## El Palacio de Justicia, terminado

Se rehízo desde cero mirando el edificio real: la portada cuadrada con la frase de Santander, las dos alas de piedra con su balcón, el puente que las une, la cúpula de vidrio y el bloque alto con galería. Se entra a ras por el oriente o por las gradas del centro, se cruza la portada y se camina el patio hasta la vidriera del fondo. La escalera del centro es una licencia: el real no la tiene. Las medidas viven en `src/mundo/palacio.ts`, el montaje en `src/piezas/palacio.ts` y las piezas en `piezas/hitos/justicia.py`, con los muros aplacados de `muros.py`.

## El Santuario del Carmen, terminado

La iglesia a franjas rojas y blancas, completa por fuera y por dentro. De la plazoleta se sube por la escalinata a cualquiera de las tres puertas; adentro están el coro, las tres naves de bóvedas estrelladas, las capillas, el púlpito, el crucero con su linterna y el altar mayor. Los vitrales se encienden con el cielo de día y se apagan de noche. La plazoleta del frente es una licencia: la iglesia real da a una calle angosta y ahí no se alcanza a ver la torre. Las medidas viven en `src/mundo/carmen.ts`, el montaje en `src/piezas/carmen.ts` y las piezas en `piezas/hitos/carmen.py` y `carmen_nave.py`. El oficio gótico (franjas, gabletes, columnas torcidas, vitrales y pinturas por capas) está en `piezas/hitos/gotico.py` y sirve también para Lourdes.

## La basílica de Lourdes, terminada

La torre de piedra dorada, sus agujas y las tres portadas miran otra vez a su plaza: el lote estaba una manzana más arriba y se corrió hasta quedar frente a ella. Se sube por seis gradas, se entra por cualquiera de las tres puertas y se camina la nave blanca y dorada con su triforio, las naves laterales con el viacrucis, las dos capillas de cinco lados, la girola que da la vuelta por detrás del altar y, al fondo, la capilla azul de la Virgen. La plaza tiene piso de ladrillo con cintas de losa, urapanes y nogales, bancas, farolas de dos brazos y sus vendedores. El largo de la iglesia y el dibujo de las vidrieras son una versión propia. Las medidas viven en `src/mundo/lourdes.ts`, el montaje en `src/piezas/lourdes.ts` y las piezas en `piezas/hitos/lourdes.py` y `lourdes_nave.py`; ahí está `casco`, que tiende una bóveda de crucería sobre cualquier planta.

## Las Torres del Parque, terminadas

Tres torres de ladrillo que giran alrededor de una plaza y bajan en gradas, cada una hacia un lado. Se armaron por gajos de quince grados: cada gajo sube hasta su propia altura y de ahí salen las terrazas sembradas, los quiebres de la fachada y los balcones en punta. A la plaza se sube por la escalinata de occidente o se entra por el norte y por el sur; hay un patio hundido con cafés, un teatrino de gradas curvas con su fuente, jardineras, faroles de tres globos y tres pasajes abovedados que cruzan por debajo de los edificios hasta el jardín. La planta es una versión propia de la idea de Rogelio Salmona, no una copia del plano: las torres están más juntas y el número de pisos es aproximado. Las medidas viven en `src/mundo/torres-parque.ts`, el montaje en `src/piezas/torres-parque.ts` y las piezas en `piezas/hitos/torres.py`.

De paso cambiaron dos cosas en toda la ciudad. Las ventanas de noche ya no brillan todas igual: cada casa tiene su intensidad, su tono y a veces el azul de un televisor. Y los charcos solo se forman en lo llano; antes las calles en loma reflejaban el cielo como si fueran espejos.

## El Museo del Oro, terminado

Un cofre de mármol sin apenas ventanas que vuela quince metros sobre su plaza, encima de un vestíbulo de vidrio que de noche alumbra como una linterna. Se sube por las gradas, se cruza la puerta y adentro están la taquilla, la tienda y el café. La escalera de mármol se angosta a medida que sube, y por eso parece más larga de lo que es; arriba llega a una sala blanca de tres pisos de alto con el poporo en su nicho. De ahí se pasa a las cuatro salas oscuras: los metales, la gente que se vestía de oro, el vuelo y la balsa.

En el centro está la Ofrenda, un cuarto redondo que recibe a oscuras. A los pocos segundos el oro empieza a encenderse desde la entrada, pieza por pieza, hasta rodear a quien está adentro, con un canto grave, semillas y agua que crecen con la luz. Se queda así un rato, se apaga y vuelve a empezar.

Cada pieza de oro es una malla propia: discos repujados, narigueras, pectorales, tunjos, bastones de filigrana, caracoles, máscaras y la balsa con su cacique. El oro no refleja el cielo sino una sala con focos, así que brilla igual a cualquier hora. La idea del edificio sigue la de Germán Samper (la caja cerrada sobre la caja de vidrio, la escalera en perspectiva, el paso de lo blanco a lo oscuro), leída en [el boletín del Museo del Oro](https://publicaciones.banrepcultural.org/index.php/bmo/article/download/21730/21851/42924) y en [ArchDaily](https://www.archdaily.com/1003685/architecture-classics-gold-museum-german-samper). La planta, las medidas, el montaje de las salas y las piezas son una versión propia, y los textos de las fichas no se leen. Las medidas viven en `src/mundo/museo-oro.ts`, el montaje en `src/piezas/museo-oro.ts`, el edificio en `piezas/hitos/museo.py`, la orfebrería en `piezas/hitos/orfebre.py` y la prueba que lo camina en `pruebas/museo-oro.test.ts`.

Con esto quedan rehechos todos los hitos del encargo 6; lo que se corrigió está en su [respuesta](encargos/respuestas/06-hitos.md).

## El Parque Santander, terminado

La plaza que da la cara al Museo del Oro era una losa vacía. El real tiene su estatua, su fuente, bancas y árboles grandes ([Parque Santander](https://en.wikipedia.org/wiki/Santander_Park)); aquí todo eso se ordena sobre un solo eje. Desde la Séptima se ven, una detrás de otra, las letras de la ciudad, una escalinata, la fuente, Santander con su capa y el cofre de mármol del museo.

El terreno cae más de cinco metros entre la carrera sexta y la Séptima, así que el ladrillo baja con la loma y en el centro se levanta una terraza a nivel, con muros que sirven de baranda. Se entra caminando por arriba o subiendo las gradas. A los lados hay cauchos, urapanes y nogales en sus alcorques, con bancas a la sombra.

La gente hace lo que se hace en un parque del Centro: partidas de ajedrez con mirones, una lustrada en silla con toldo, la foto en las letras, maíz para las palomas, un tiple con corrillo, y quien se sienta en la fuente o en las gradas a ver pasar. Las medidas y los estorbos viven en `src/mundo/santander.ts`, el montaje en `src/piezas/parque-santander.ts` y las piezas propias (pedestal, fuente, letras, mesa y capa) en `piezas/hitos/santander.py`.

## San Victorino, terminado

La plaza del comercio era un cuadro de losa con unas vigas rojas en el centro. Ahora la preside una mariposa de láminas azules plegadas y atornilladas, con ojos rojos y lunas verdes, parada sobre un espejo de agua. Es una versión propia de la idea de Édgar Negret, cuya [Gran Mariposa](https://bogota.gov.co/mi-ciudad/cultura-recreacion-y-deporte/escultura-en-san-victorino-del-maestro-negret-fue-recuperada) está en San Victorino desde el año 2000; el agua en la mitad de la plaza también es [de la real](https://www.semana.com/nacion/articulo/bogota-el-deplorable-estado-de-la-plaza-de-san-victorino/429566-3). Alrededor, el piso rosado se abre en ondas claras y un muro bajo sirve de banca.

Lo que la hace San Victorino es el comercio. Al occidente hay una calle entera de toldos de colores y al norte otra hilera: unos venden ropa, otros tenis y bolsos, otros cobijas y loza, y nunca quedan dos iguales juntos. En la plaza están los percheros, las mesas de remate, los maniquíes, las gorras, los juguetes con sus globos, las maletas y las mantas en el piso. Hay quien ofrece, quien regatea, quien se mide una gorra y quien empuja una zorra cargada de bultos, mientras un parlante pone una cumbia compuesta para este mundo. De noche cada toldo prende su bombillo.

Las medidas y los estorbos viven en `src/mundo/victorino.ts`, el montaje en `src/piezas/victorino.ts` y las piezas (la mariposa, tres toldos y nueve puestos) en `piezas/hitos/victorino.py`.

## El Museo Nacional, terminado

Es el primer edificio de Bacatá con varios pisos que se caminan uno encima del otro. El de verdad fue cárcel antes que museo: una cruz griega [de Thomas Reed](https://en.wikipedia.org/wiki/National_Museum_of_Colombia), con [forma de panóptico y muros de piedra y ladrillo](https://www.metrocuadrado.com/noticias/actualidad/el-museo-nacional-de-colombia-una-obra-arquitectonica-con-mucha-historia-2689). Esa idea manda en la versión de acá: desde la rotonda se ven los cuatro brazos, los dos balcones corridos y la luz de la linterna.

De [una visita contada por El Tiempo](https://www.eltiempo.com/cultura/arte-y-teatro/museo-nacional-de-colombia-que-objetos-hay-y-cuantas-salas-tiene-en-sus-200-anos-790651) vienen la entrada por la Séptima, la fachada de piedra con doce columnas y arco de rejas negras, el escudo, las letras doradas, los bustos de la entrada y el aerolito en el centro del primer piso.

Lo demás es invención de este mundo, y conviene no tomarlo por el museo real: la explanada con gradas y palmas, las garitas, los cuatro jardines, el color de los muros, el número de celdas, el reparto de las salas y todo lo que se exhibe. Ninguna pieza copia una obra con autor.

- **Primer piso:** naves con bóvedas de ladrillo entre machones de piedra. Un brazo lleva guardianes de piedra y un jaguar; otro, barro y tejidos; detrás de la escalera hay un café que da al jardín.
- **Segundo piso:** cuarenta y ocho celdas con su reja. Unas tienen el catre, el balde y los días contados en la pared; otras, un herbario, un mapa a medio hacer o los hilos de un telar.
- **Tercer piso:** una sola sala bajo cerchas de madera, con quince cuadros, máscaras de carnaval, instrumentos, una bicicleta, una chiva y mesas para leer.

Para que los pisos se apilen, un hito puede decir con `altos` qué alturas se pisan en cada punto además de la planta baja, y quien camina se queda en la que viene pisando. Los cielos rasos, las lámparas y la gente también miran la altura. Las medidas y los estorbos viven en `src/mundo/panoptico.ts`, el montaje en `src/piezas/panoptico.ts`, el edificio en `piezas/hitos/panoptico.py` y lo que se exhibe en `piezas/hitos/acervo.py`.

De paso, el sorteo de edificios ahora sale del sitio de cada manzana y no de su número de orden: abrirle campo a un lugar ya no cambia los edificios del resto de la ciudad. Y las vistas de `datos/vistas.json` quedaron protegidas: un edificio que cruce una de esas líneas se queda con menos pisos.

## La plaza de Usaquén y Santa Bárbara, terminadas

Usaquén fue pueblo antes que barrio, y la plaza tenía que sentirse así: piedra, teja, jardín y una torre blanca contra el cerro. La iglesia toma como base la [parroquia de Santa Bárbara](https://visitbogota.co/en/what-to-do-in-bogota/culture/santa-barbara-de-usaquen-parish), de 1665: la torre con su cúpula amarilla, la fachada sencilla, las casas a los lados y la nave larga con cerchas de madera. Los jardines de flores vienen de la [renovación que hizo el Jardín Botánico](https://bogota.gov.co/mi-ciudad/ambiente/plaza-fundacional-de-usaquen-se-renovo-con-jardin-botanico-bogota).

Lo demás es invención de este mundo. Aquí el cerro baja hasta la plaza, así que ella sube con él en tres terrazas: abajo el mercado, en la mitad la fuente y arriba el atrio, unidos por una escalinata donde la gente se sienta a ver caer la tarde. El mercado de las pulgas ocupa la misma plaza, la torre es más alta de lo que le tocaría y el retablo, los óleos y las letras son versiones propias.

- **El mercado:** dieciséis carpas blancas de cinco oficios (tejidos, cuadros, cerámica, antigüedades y joyas) bajo una guirnalda de bombillos. Hay quien atiende, quien regatea, quien mira un cuadro con las manos atrás y un tiple con su corrillo.
- **La fuente y los jardines:** un redondel de ladrillo y piedra, bancas, sietecueros y urapanes, y setos que frenan justo donde se ven.
- **La iglesia:** se entra por el pie de la torre, se pasa bajo el coro y se llega al altar por el pasillo de piedra. De noche la torre queda iluminada y la nave, encendida.

Para que la plaza cupiera, el relieve aprendió a ser manso: `datos/relieve.json` puede señalar un sitio donde la loma se recorta hasta una pendiente máxima sin rellenar nada. Las medidas y los estorbos viven en `src/mundo/usaquen.ts` y `src/mundo/santa-barbara.ts`, el montaje en `src/piezas/usaquen.ts` y `src/piezas/santa-barbara.ts`, y las piezas en `piezas/hitos/pulgas.py` y `piezas/hitos/barbara.py`.

## La biblioteca Virgilio Barco, terminada

A esta biblioteca se llega bajando. Rogelio Salmona la hundió en el parque, usó la tierra de la excavación para levantar los taludes que tapan la ciudad y dejó que lo único que se viera por encima fueran los cerros. Lo que se tomó de la obra real, leída en [ArchDaily](https://www.archdaily.com/1000228/architecture-classics-virgilio-barco-library-rogelio-salmona), [Hidden Architecture](https://hiddenarchitecture.net/25471-2/) y la [Alcaldía de Bogotá](https://bogota.gov.co/en/node/255461): el ladrillo tostado con concreto a la vista, el canal que la rodea, la pasarela de entrada, el vestíbulo redondo, la sala en abanico con los estantes apuntando a las ventanas, los mezanines, la luz que cae del techo, la rampa que sube a la terraza, los caminos por la cubierta y el teatro al aire libre.

Lo demás es invención de este mundo. Tiene cerca de seis décimas del radio real, las alturas se acomodaron a esa medida, los dos ojos redondos miran al patio, el café y el teatro comparten ese patio, hay tres puentes sobre el canal y los muebles son propios.

- **La entrada:** la pasarela cruza el patio hundido, con el café de sombrillas a un lado y el teatro al otro, y llega al vestíbulo redondo con su banca y su jardín bajo la claraboya.
- **La sala:** diecisiete gajos alrededor del vestíbulo. Las ventanas no son un dibujo: desde las de abajo se ven el canal y su muro, y desde el mezanine, los árboles y la calle. Hay quien lee, quien busca un libro, quien atiende y quien mira por la baranda.
- **El techo:** la rampa le da la vuelta al vestíbulo y sale a la cubierta, entre lucernarios y jardines. De ahí se baja por dos escaleras a la terraza de flores, con Monserrate al fondo.

La planta, los niveles y los estorbos viven en `src/mundo/virgilio-barco.ts`; el montaje, en `src/piezas/virgilio-barco.ts`, y las piezas, en `piezas/hitos/barco.py`.

## El Monumento a las Banderas, terminado

Las Américas y la Carrera 80 ya no le pasan por encima: el monumento volvió a ser una glorieta. Lo que se tomó del real, leído en la Alcaldía ([cinco datos del monumento](https://bogota.gov.co/mi-ciudad/localidades/kennedy/cinco-datos-historicos-del-monumento-las-banderas-de-bogota-kennedy), [los jardines de 2024](https://bogota.gov.co/mi-ciudad/gobierno/el-monumento-las-banderas-en-bogota-estrena-jardines-y-espacio) y [la restauración](https://bogota.gov.co/asi-vamos/obras/restauracion-del-monumento-las-banderas)) y en [El Tiempo](https://www.eltiempo.com/bogota/restauracion-al-monumento-a-las-banderas-369832): veinte columnas en corona, seis mujeres de concreto en cada una con su atributo (la justicia, la educación, el maíz, la rueda), las hojas de acanto, las astas altas, veintiuna banderas y veinte jardineras en amarillo, rojo, naranja y rosado.

Lo demás es invención de este mundo. Las figuras son propias y van vestidas con túnica; no copian las del escultor Alonso Neira Martínez. Qué país va en cada asta, la bandera de Colombia en la del medio, el tamaño de la isla, las bancas, los reflectores y los pasos pintados también se decidieron aquí. Los escudos de las banderas van resumidos.

- **La isla:** un sol de flores con caminos entre rayo y rayo, un disco de piedra clara con el asta mayor y cuatro bancas, y la corona de columnas al borde. Las banderas ondean todas hacia el mismo lado, cada una a su ritmo.
- **La vuelta:** carros, buses y articulados llegan derecho, rodean la isla por la derecha y siguen por donde iban. Cada carril tiene su propia curva, de más de diez metros de radio para que doble un articulado, y a la glorieta no se entra mientras quede alguien de la otra vía dando la vuelta.
- **La noche:** la luz sube desde el piso a las columnas y deja las banderas contra el cielo.

La glorieta es un dato de la avenida (`glorietas`, en `datos/avenidas.json`): de ahí salen la calzada redonda, las manzanas que le dan la curva, los semáforos corridos y el camino de cada carril (`src/calle/glorieta.ts`). Sirve para las que vengan. La planta vive en `src/mundo/banderas.ts`; el montaje, en `src/piezas/banderas.ts`, y las piezas, en `piezas/hitos/banderas.py`.

## El Santuario del 20 de Julio, terminado

El santuario del Divino Niño ya no es un volumen blanco: tiene su plazoleta, su templo, el camarín y el patio de la casa, y por todo eso se camina sin cortes. Lo que se tomó del real se leyó en la [ficha del patrimonio distrital](https://mail.culturarecreacionydeporte.gov.co/sites/default/files/2026-02/20243300349113_anexo_ficha_de_valoracion_individual-iglesia_20_de_julio.pdf) y en [El Tiempo](https://www.eltiempo.com/bogota/la-iglesia-del-nino-jesus-sera-remodelada-277864): la fachada de ladrillo con hileras de dos tonos y adornos de cemento, el porche amarillo, la torre del reloj con su aguja, las tres naves, la capilla de la imagen detrás del altar, la Casa Salesiana de tres pisos con galerías de arcos, el colegio de cuatro y la cubierta redonda en panal.

Lo demás es invención de este mundo. Las medidas van cerca de nueve décimas de las reales. El panal cubre aquí el patio, con una fuente debajo. También son propios la forma del camarín, el mural, los vitrales, los puestos en calle de honor, la cancha pintada, la carpa y el muro que sostiene la loma. La casa y el colegio se ven por fuera; adentro no se entra, salvo por el zaguán.

- **La plazoleta:** diez puestos de imágenes, velas y estampas hacen calle hasta la puerta, con carritos de comida alrededor. El andén sube tres gradas y corre parejo frente al templo, la casa y el colegio.
- **El templo:** columnas grises de capitel dorado, bancas con gente rezando y el mural de planos al fondo. A cada lado del altar hay un paso al camarín de vidrio, donde el Niño recibe de cara a la luz.
- **El patio:** se entra por el zaguán o por las dos puertas del costado derecho de la nave.
- **La llegada:** quien escoge el santuario en el mapa arranca en la plazoleta, con la fachada al frente. Cada hito puede decir dónde se arranca (`llegada`); también lo hacen Lourdes, el Carmen, el Museo del Oro y el Palacio de Justicia. El buscador encuentra además los lugares por el nombre de su barrio.

La planta vive en `src/mundo/veinte-julio.ts`; el montaje, en `src/piezas/veinte-julio.ts`, y las piezas, en `piezas/hitos/julio.py`.

## El Campín, terminado

El estadio ya no es una caja con una cancha pintada: es un óvalo de gradas que se recorre entero y adentro se está jugando un partido. Lo que se tomó del real salió de la [historia que publicó la Alcaldía](https://bogota.gov.co/mi-ciudad/cultura-recreacion-y-deporte/historia-del-estadio-el-campin-en-sus-82-anos), de la del [IDRD](https://idrd.gov.co/noticias/estadio-el-campin-82-anos-marcando-la-historia-del-deporte-colombiano) y de mirar las fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Estadio_Nemesio_Camacho_El_Camp%C3%ADn): el anillo de concreto sobre patas en V, las costillas inclinadas, el vientre claro de las gradas, las escaleras amarillas por fuera, la plazoleta de ladrillo, la tribuna occidental más alta y techada, las cuatro torres de luz y las sillas de colores por tribuna.

Lo demás es invención de este mundo. Mide cerca de nueve décimas del real y el óvalo se arma con cuatro arcos. También son propios los palcos, los ascensores de vidrio, el nombre de la ciudad escrito con sillas, los trapos, las vallas, los puestos, el canto de la barra y los dos equipos, que solo llevan color.

- **La entrada:** se entra por cuatro bocas a ras de piso, derecho hasta la cancha. Ocho escaleras suben de la plazoleta a la galería, y de ahí los vomitorios salen al corredor que parte las dos gradas. Cada pasillo tiene sus medios escalones y cada fila se camina.
- **El partido:** veintidós jugadores corren, marcan, pasan, quitan y rematan sin libreto (`src/calle/juego.ts`), con un juez que los sigue. El tablero lleva la cuenta y el que camine por la cancha puede patear el balón.
- **La hinchada:** norte de azul y sur de rojo no dejan de brincar; las demás tribunas se paran cuando hay gol. Hay bufandas, bombos, trapos y banderas, y se oye el coro desde varias cuadras.
- **La previa:** camisetas, gorros y banderas en la plazoleta, casetas de empanada y tinto bajo las gradas y la taquilla con su fila.
- **La noche:** las torres alumbran la cancha, las sillas y a los jugadores.

Las personas pueden ir ahora de pantaloneta y medias (`medias`, en `src/arte/gente.ts`). La planta vive en `src/mundo/campin.ts`; el montaje, en `src/piezas/campin.ts` y `src/piezas/partido.ts`, y las piezas, en `piezas/hitos/campin.py`.

## Salitre Mágico, terminado

El parque de diversiones es el primer lugar donde no solo se mira: uno se sube. Siete atracciones se montan con la tecla F y se vive la vuelta completa desde la silla. Lo que se tomó del real salió de mirar las fotos de [Wikimedia Commons](https://commons.wikimedia.org/w/index.php?search=Salitre+M%C3%A1gico): la rueda blanca sobre patas en A, la montaña amarilla de dos rizos, el avión rojo y blanco parqueado en el prado y las carpas blancas.

Lo demás es invención de este mundo: la distribución, las medidas, los nombres de las atracciones, la aerolínea del avión, las casetas, el pórtico y el vals del organillo.

- **La montaña rusa:** 365 metros de riel que suben a 26 y dan dos rizos. La velocidad sale de la pendiente y del roce, no de un libreto (`src/mundo/montana.ts`), y las pruebas revisan que las fuerzas queden dentro de lo que aguanta una persona y que ningún paral se atraviese.
- **La rueda:** desde arriba se ven los cerros, el coliseo, el lago del Simón Bolívar y los carros de la 63.
- **Las demás:** el trencito le da la vuelta al parque, pasa frente a los torniquetes y para en su estación; el carrusel sube y baja sus caballos; las sillas voladoras se abren con el giro; el galeón se mece hasta casi pararse, y los carros chocones se manejan.
- **El turno:** cada atracción carga, arranca, frena y descarga. Si no está en la plataforma, el aviso dice que ya viene.
- **El avión:** se sube por la escalerilla y se recorre el pasillo entre las sillas.
- **La gente:** hace fila, grita con las manos arriba, pesca patos, lanza argollas, come bajo la carpa y se toma fotos.
- **La noche:** bombillos en los rayos de la rueda, en el carrusel, en el pórtico y en las guirnaldas.

Los prados del parque Salitre y sus senderos se recortan ahora alrededor de los lugares que traen todo su piso. La planta vive en `src/mundo/salitre.ts`; el movimiento, en `src/calle/parque.ts`; el montaje, en `src/piezas/salitre.ts` y `src/piezas/atracciones.ts`, y las piezas, en `piezas/hitos/salitre.py`.

## Distrito Graffiti, terminado

Una manzana entera de bodegas en Puente Aranda, partida por un pasaje que se camina de la calle 13 a la calle de atrás. Del real se tomó la idea, no las obras: la [guía de turismo de la ciudad](https://visitbogota.co/en/what-to-do-in-bogota/urban/graffiti-district-puente-aranda) lo describe como una zona industrial con 24 muros pintados por 25 artistas, llena de animales y rostros.

Todos los murales son propios y se dibujan por código. También son inventados la distribución de la manzana, el taller, los silos, la venta de tintos y el nombre de cada bodega.

- **Los murales:** Bachué con sus serpientes, el jaguar, la ballena que carga la ciudad, el campesino de las papas, la buseta de los noventa, el astronauta de ruana, la pelada de los audífonos, la orquídea y el cóndor. Se pintan en un hilo aparte mientras el mundo carga, para que nada se trabe (`src/arte/murales.ts` y `src/piezas/aerosol.ts`).
- **Las persianas:** seis dibujos que se doblan lama por lama sobre la lámina.
- **Los silos:** una lata de aerosol, una mazorca y un poporo de 18 metros.
- **El patio:** un sol pintado en el piso, mesas hechas con carretes de cable, guirnaldas y tinto en un contenedor.
- **El taller:** se entra por el portón del pasaje o por la puerta del patio. Tiene estantes de latas, caballetes y una pared de muestras enmarcadas.
- **El muro libre:** en el patio, la tecla F deja una bomba o una firma donde uno esté parado. El trazo aparece por pasadas, suena el aerosol y lo pintado queda guardado en el navegador (`src/piezas/muro-libre.ts`).
- **La gente:** pinta desde el andamio, la plataforma y el piso; un guía cuenta los muros y los demás miran, toman fotos o tintean.

La planta vive en `src/mundo/graffiti.ts`, el montaje en `src/piezas/graffiti.ts` y las piezas en `piezas/hitos/graffiti.py`. Las pruebas revisan que ningún mural se salga de su muro ni se monte en otro.

## Aeropuerto El Dorado, terminado

La planta es una «h» minúscula, como la del terminal verdadero. [Wikipedia la describe así](https://en.wikipedia.org/wiki/El_Dorado_International_Airport) y el trazo se comparó con [OpenStreetMap](https://www.openstreetmap.org/#map=17/4.69780/-74.14150) (© colaboradores de OpenStreetMap). Un muelle largo sigue de largo hacia la ciudad, el salón queda atravesado y otro muelle más corto sale en paralelo. Entre los dos hay una bahía de aviones enfrentados, y en el rincón de afuera, el parqueadero donde termina la calle 26.

El techo ondulado, los interiores, las tres aerolíneas, los destinos del tablero y la cantidad de puertas son propios: no buscan copiar el edificio.

- **Salidas:** de la bahía de taxis se pasa al salón, al registro de las aerolíneas Cóndor, Muisca y Páramo, a las escaleras eléctricas, al filtro y a las diecinueve puertas.
- **El avión de la puerta 1:** está abierto. Se cruza el puente y se camina por el pasillo hasta la última fila.
- **Llegadas:** tres bandas dan vueltas con maletas detrás de la pared del salón.
- **La plataforma:** catorce aviones en sus puestos, tractores con carritos y gente de pista que los guía. Se puede bajar a pie por los costados.
- **Los que vuelan:** dos aviones aterrizan, ruedan frente al terminal y vuelven a despegar, uno por cada pista. Se ven bajar desde los barrios vecinos.
- **El parqueadero:** los taxis y los carros parqueados se pueden tomar.
- **La gente:** hace fila, lee, se despide, toma tinto y mira los aviones por el ventanal.
- **La noche:** la madera del techo queda encendida y los mástiles alumbran la plataforma.
- **La torre de control:** sesenta y dos metros, al norte del terminal.

La planta vive en `src/mundo/dorado.ts`, los vuelos en `src/calle/vuelos.ts`, el montaje en `src/piezas/dorado.ts` y las piezas en `piezas/hitos/dorado.py`. Las pruebas recorren los dos muelles de punta a punta, entran por los diecinueve puentes y revisan que ningún avión se monte en otro.

## Mirador de aviones, terminado

Al otro lado de la pista sur hay una loma de pasto donde la gente parquea, se sienta y mira bajar los aviones. El lugar se corrió hasta el borde de la pista, porque antes quedaba metido entre las bodegas.

La forma de la loma, la tarima, el letrero y los puestos de comida son propios: recogen la costumbre de ir a ver aviones, no un sitio puntual.

- **Las gradas:** seis escalones de pasto y cuatro filas de tablones para sentarse. Se sube desde los carros y se baja por cualquier parte hasta el prado.
- **La tarima:** plataforma de madera a tres metros, con escalera, baranda, catalejos y una vela que da sombra.
- **Los aviones:** son los mismos del aeropuerto. Llegan desde la ciudad, tocan tierra casi al frente y se oyen pasar.
- **Las cometas:** cinco, cada una con su viento y su cuerda.
- **La comida:** tinto en un contenedor, perros calientes, helados y mesas con sombrilla. De noche alumbran los bombillos.
- **El parqueadero:** los carros parqueados se pueden tomar.
- **La gente:** toma fotos, saluda a los pilotos, hace paseo en manta y eleva cometas con los niños.

La planta vive en `src/mundo/mirador.ts`, el montaje en `src/piezas/mirador.ts` y las piezas en `piezas/hitos/mirador.py`. Las pruebas suben la loma por cuatro partes, bajan las gradas, recorren la tarima y revisan que los aviones lleguen por el aire y pasen al frente.

## Planetario, terminado

El edificio redondo de piedra junto al parque de la Independencia, con su alero, la escalinata de ladrillo y la cúpula blanca en la mitad de la terraza. La planta circular se tomó de [OpenStreetMap](https://www.openstreetmap.org/#map=19/4.61206/-74.06882) y la pantalla mide los 23 metros que publica [Visit Bogotá](https://visitbogota.co/en/what-to-do-in-bogota/culture/bogota-planetarium). El museo del espacio de cinco salas, la biblioteca de astronomía y los telescopios de la terraza salen de [Wikipedia](https://es.wikipedia.org/wiki/Planetario_de_Bogot%C3%A1).

La distribución de adentro, lo que muestra cada sala, las gradas que suben a la terraza y la función son propias. El edificio quedó algo más pequeño que el real.

- **El teatro:** más de trescientas butacas reclinadas alrededor del proyector.
- **La función:** dura cerca de dos minutos y se repite. Cae la tarde, salen las estrellas, aparecen las constelaciones con su nombre, gira la noche y amanece.
- **El cielo:** es el de Bogotá. Las estrellas brillantes van en su posición aproximada y salen por el oriente, sobre la silueta de los cerros.
- **El museo:** una luna con cráteres, un explorador de seis ruedas, un cohete, trajes espaciales y meteoritos.
- **La biblioteca y el café:** quedan al final del corredor, a lado y lado de las gradas.
- **La terraza:** se sube desde el parque, hay cuatro telescopios y se ven las Torres del Parque y los cerros.
- **La noche:** el alero se enciende con una retícula de luces.

La planta vive en `src/mundo/planetario.ts`, las estrellas en `src/arte/cielo-real.ts`, el montaje en `src/piezas/planetario.ts` y las piezas en `piezas/hitos/planetario.py`. Las pruebas entran por las tres puertas, le dan la vuelta al proyector, recorren el museo, suben a la terraza y comprueban que las estrellas salgan por donde deben.

## Encargo en curso

**El Centro republicano.** Cerca de 1.100 edificios de la Plaza Mayor, El Cañón y Chapinero ya se arman por piezas, con vitrinas, avisos, balcones y azotea, y la Catedral se recorre por dentro. El Liévano, el Capitolio y el Colón se levantan con sus propias piezas: se camina por la galería de arcos, se sube por las gradas hasta el patio y de noche los reflectores encienden las cornisas. Su replanteo vive en `src/mundo/emblemas.ts` y el montaje en `src/piezas/emblemas.ts`. Las piezas que faltan por modelar tienen una suplente sencilla que se retira sola cuando llega la buena. Queda esto:

| Parte | Frente | Contenido |
|---|---|---|
| 1 | Piezas | Completa: vanos, balcones, primer piso, pilastras, áticos, mansardas, cupulines y marquesinas ya están en la calle |
| 2 | Lugares | Egipto. Ya están la Catedral, el Santuario del Carmen, el Liévano, el Capitolio y el Colón |
| 3 | Plano | Mobiliario y vida de la Séptima peatonal. Las reglas de las manzanas ya están |
| 4 | Interiores | Patio y salas del Museo Botero, para entrar caminando |
| 5 | Sonido | Voces para tres pregones |
