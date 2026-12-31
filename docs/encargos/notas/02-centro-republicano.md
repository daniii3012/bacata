**Estado:** para revisar

**Última entrega:** ajustes de B sobre C. Se cierra el costado del balcón corrido y se aligera la ventana más repetida. Queda D.

**Dudas:** ninguna pendiente.

## Ajustes de B tras la aprobación de A

El [archivo de la familia](../../../public/arte/piezas/republicana.glb) reúne ahora 28 piezas y pesa 4.179.776 bytes. Actualicé las dos vistas de conjunto de B con los cabos puestos.

- [`rep_balcon_cabo`](02-centro-republicano/b-balcon-cabo.jpg) usa el mismo dibujo de liras en ambos costados. Origen en el muro, sobre la losa. Fondo de 49 cm y pasamanos de 93,9 a 98,8 cm. Son 1.308 triángulos en la completa y 244 en la sencilla.
- [`rep_ventana_recta`](02-centro-republicano/b-ventana-recta.jpg) conserva los 2.546 triángulos de la completa. La sencilla pasa de 486 a 166 con la silueta del dintel, la cruz, el vidrio y el antepecho. Son 320.000 triángulos menos por cada mil copias de ese nivel.

Revisé [la esquina indicada al atardecer](02-centro-republicano/b2-esquina.jpg) en `#calle=121,146,-32&en=pie&hora=atardecer`. Las dos vistas de abajo acercan la cámara a la misma baranda en el montaje de Dirección.

| De día | De noche |
| --- | --- |
| ![Cabo a la izquierda de las puertas](02-centro-republicano/b2-dia.jpg) | ![Liras laterales y pasamanos continuos](02-centro-republicano/b2-noche.jpg) |

## Ritmos previstos antes de modelar D

Tomo las plantas y alturas de `datos/lugares.json` en metros del mundo, ya con la escala aplicada. El origen de cada tramo va al centro de su borde bajo. La salida positiva mira a la plaza o la calle. Las cantidades y cotas son decisiones para el montaje del juego.

### Palacio Liévano

Frente oriental de 134 m, fondo de 32 m y altura máxima de 23 m. Voy a usar 25 arcos de medio punto a 5,36 m entre ejes. Los pabellones de tres ejes cierran los extremos y marcan el centro. Entre ellos quedan dos alas de ocho ejes. Desde la mitad de la fachada, los centros de los pabellones quedan en −58,96, 0 y 58,96 m.

El arco tendrá 4,16 m libres con arranque a 3,58 m y clave a 5,66 m. Dejo la carpintería del fondo a 3,75 m del frente para poder mirar a lo largo de la galería. El entresuelo queda a 6,48 m, el piso alto a 11,36 m, la cornisa a 16,50 m, el lomo de la mansarda a 20 m y los remates de los pabellones a 23 m.

### Capitolio Nacional

Frente norte de 129 m y fondo de 67 m. Voy a reservar 48 m en el centro para el pórtico. Tomo del [registro fotográfico del Banco de la República](https://babel.banrepcultural.org/digital/collection/hernan-diaz/id/437/) los seis ejes de columnas jónicas, cada uno con tres columnas en profundidad. Los ejes van cada 8 m, de −20 a 20 m, y las filas a 2, 8 y 14 m del borde. Las dos alas de 40,50 m llevan cinco tramos de 8,10 m por lado.

Ocho peldaños suben a 1,44 m. Las basas arrancan allí, el capitel termina a 18,40 m, el entablamento a 22,40 m y el antepecho a 23,50 m. El patio queda a cielo abierto detrás de la tercera fila, de 17 a 41 m de fondo, con tres ejes de 8 m en cada costado y seis al fondo. Reservo los 27 m de altura máxima para el volumen posterior.

### Teatro Colón

En el frente de 38 m sobre la calle 10 usaré tres arcos de acceso y, en el salón alto, tres puertas con abanico sobre los mismos ejes. Paso de 6,40 m. Una crujía lateral de 9,40 m a cada lado completa el ancho. Altura total de 20 m y fondo del predio de 54 m.

El umbral va a 0,36 m. Los tres arcos de entrada arrancan a 4,20 m y cierran a 6,10 m. El balcón corrido queda a 7,35 m. Las puertas altas arrancan a 7,55 m, con el medio punto entre 12,25 y 14,15 m. La cornisa va a 16,20 m y los dados laterales llegan a 17,55 m. Dejo los últimos 3,80 m al remate del centro.

## Entrega C · Pilastras, azotea y cubiertas

La base y el capitel ocupan juntos un metro. Para dos pisos altos de 3,50 m van seis fustes enteros. Para uno solo probé tres fustes de 83,33 cm. Las estrías de los seis canales siguen de una junta a otra. En el capitel los nervios se curvan hacia fuera entre las volutas.

Las copas arrancan sobre la balaustrada a 90 cm, como en el montaje actual. Para el resto de piezas, usar la cara alta de la cornisa como cota de azotea. El paño con buhardilla sustituye al de cubierta lisa y tiene el hueco recortado. Ambos comparten el paso de 50 cm entre pliegues. El cupulín se apoya por el centro de su base.

| Cubierta metálica en el Chorro | La buhardilla por la noche |
| --- | --- |
| ![Mansarda con cupulín a la izquierda](02-centro-republicano/c-techo-dia.jpg) | ![Ventana encendida sobre la cornisa](02-centro-republicano/c-techo-noche.jpg) |


El [GLB de esta entrega](../../../public/arte/piezas/republicana.glb) quedó en 4.117.260 bytes. La [fuente de Blender](../../../piezas/republicana/republicana.blend) separa las piezas completas y las sencillas.

| En la calle, de día | De noche |
| --- | --- |
| ![Prueba C en el Chorro](02-centro-republicano/c-dia.jpg) | ![Luces y reflejos en el mismo montaje](02-centro-republicano/c-noche.jpg) |

| Dos módulos y una persona de 1,72 m | Cinco módulos y tres pisos |
| --- | --- |
| ![Muro de seis metros](02-centro-republicano/c-muro2.jpg) | ![Fachada a escala con sol lateral](02-centro-republicano/c-muro5.jpg) |

### Láminas y medidas de montaje

Cada enlace abre cuatro vistas del GLB. Arriba van el frente con ambos niveles a la misma escala y la vista a 45°. Abajo están el contraluz y el detalle a 79 cm. La completa va a la izquierda o arriba en los tramos apaisados.

| Pieza y lámina | Medida o punto de apoyo | Triángulos en `_a` | En `_b` |
| --- | --- | ---: | ---: |
| [`rep_pilastra_base`](02-centro-republicano/c-pilastra-base.jpg) | Ancho de 0,60 m. Alto de 0,46 m desde la imposta | 96 | 64 |
| [`rep_pilastra_fuste`](02-centro-republicano/c-pilastra-fuste.jpg) | Tramo vertical de 1 × 0,60 m con estrías | 172 | 52 |
| [`rep_pilastra_capitel`](02-centro-republicano/c-pilastra-capitel.jpg) | Ancho de 0,60 m. Alto de 0,54 m | 1.678 | 316 |
| [`rep_balaustrada`](02-centro-republicano/c-balaustrada.jpg) | Tramo de 1,50 × 0,90 m. Cinco balaustres a 30 cm entre ejes | 1.856 | 406 |
| [`rep_atico`](02-centro-republicano/c-atico.jpg) | Ancho de 3 m. Cima de la cornisa a 1,18 m y del dado a 1,313 m | 836 | 486 |
| [`rep_fronton`](02-centro-republicano/c-fronton.jpg) | Tramo de 3 m y 1,12 m de alto. En la prueba arranca a 1,299 m sobre el ático | 1.018 | 410 |
| [`rep_copa`](02-centro-republicano/c-copa.jpg) | Altura de 0,90 m desde el apoyo plano | 1.784 | 218 |
| [`rep_mansarda`](02-centro-republicano/c-mansarda.jpg) | Ancho de 3 m. Quiebre a 2,385 m y faldón hasta 2,72 m | 400 | 184 |
| [`rep_buhardilla`](02-centro-republicano/c-buhardilla.jpg) | Mismo ancho y quiebre. Hueco centrado en el tramo | 1.088 | 544 |
| [`rep_cupulin`](02-centro-republicano/c-cupulin.jpg) | Diámetro de 3 m. Aguja a 2,68 m de altura | 3.616 | 502 |

Las láminas se regeneran con `blender -b -P piezas/republicana/laminas.py -- C`. Las vistas de calle usan el motor de la ciudad en una prueba temporal. El montaje definitivo queda a cargo de Dirección.

## Entrega B · El primer piso

La vitrina y la persiana usan el mismo hueco, umbral, guías y cajón de enrollado. La vitrina tiene dos planos de profundidad, libros sobre el mostrador y una hoja con tres pernios, tirador y chapa. El vidrio queda a 26,9 cm del muro. La otra versión baja 32 pliegues de hierro hasta los tiradores y el candado.

La portada tiene dos hojas de madera, tableros tallados, aldabas, trasluz en rombos y pilastras con hojas. La cartela queda limpia. Dejé el umbral y los cantos de los zócalos con desgaste. Las tres entradas respetan los vanos del montaje actual.

Probé el farol encendido y el reloj de dos caras en el Chorro. Esta segunda posición del reloj, junto al portón, permite comprobar la lectura a pie. La esfera es fija. La marquesina se coloca sobre el local cuando no lleva toldo. El reloj, el farol, la marquesina y el almohadillado quedan para conectar.

![Vista del reloj desde el lado de la persiana](02-centro-republicano/b-anden.jpg)


El [GLB de esta entrega](../../../public/arte/piezas/republicana.glb) quedó en 3.344.948 bytes. La [fuente de Blender](../../../piezas/republicana/republicana.blend) separa las piezas completas y las sencillas.

| En la calle, de día | De noche |
| --- | --- |
| ![Prueba B en el Chorro](02-centro-republicano/b-dia.jpg) | ![Luces y reflejos en el mismo montaje](02-centro-republicano/b-noche.jpg) |

| Dos módulos y una persona de 1,72 m | Cinco módulos y tres pisos |
| --- | --- |
| ![Muro de seis metros](02-centro-republicano/b-muro2.jpg) | ![Fachada a escala con sol lateral](02-centro-republicano/b-muro5.jpg) |

### Láminas y medidas de montaje

Cada enlace abre cuatro vistas del GLB. Arriba van el frente con ambos niveles a la misma escala y la vista a 45°. Abajo están el contraluz y el detalle a 79 cm. La completa va a la izquierda o arriba en los tramos apaisados.

| Pieza y lámina | Medida o punto de apoyo | Triángulos en `_a` | En `_b` |
| --- | --- | ---: | ---: |
| [`rep_vitrina`](02-centro-republicano/b-vitrina.jpg) | Vano de 2,40 × 2,80 m. Entrada a la derecha y cajón arriba | 3.262 | 522 |
| [`rep_persiana`](02-centro-republicano/b-persiana.jpg) | Mismo vano de 2,40 × 2,80 m. Cortina cerrada | 2.204 | 544 |
| [`rep_portada`](02-centro-republicano/b-portada.jpg) | Vano de 2,20 × 3,20 m. La cartela queda por debajo de la imposta a 3,88 m | 6.150 | 1.426 |
| [`rep_almohadillado`](02-centro-republicano/b-almohadillado.jpg) | Tramo de 1,50 × 1,75 m. Cuatro hiladas trabadas | 612 | 212 |
| [`rep_marquesina`](02-centro-republicano/b-marquesina.jpg) | Ancho de 3 m. Arranque de las tornapuntas a 2,39 m en la muestra | 2.884 | 556 |
| [`rep_farol`](02-centro-republicano/b-farol.jpg) | Punta inferior a 1,99 m. El foco queda a 54,4 cm del muro | 1.020 | 170 |
| [`rep_reloj`](02-centro-republicano/b-reloj.jpg) | Base a 2,03 m en la calle. Eje a 66,9 cm del muro | 2.752 | 1.210 |

Las láminas se regeneran con `blender -b -P piezas/republicana/laminas.py -- B`. Las vistas de calle usan el motor de la ciudad en una prueba temporal. El montaje definitivo queda a cargo de Dirección.

## Entrega A · Cierre de la fachada

La cornisa conserva los 70 cm aprobados. La vuelta a 90° comparte las cotas y los colores del perfil recto. En la baranda individual las eses pasan de 15 a 30 tramos y los roleos de 12 a 24. Los barrotes rectos tienen sección cuadrada. Comparé los índices y atributos de la sencilla con la versión aprobada y coinciden byte a byte. Apagué el bronce del tirador de la ventana.

Los tres vanos nuevos respetan las medidas de `HUECOS`. El vidrio queda a 17,4 cm detrás del muro. La puerta empieza 1 cm por encima de la losa. En el Chorro probé dos tramos de balcón contiguos sobre la imposta, junto a las casas coloniales. La esquina, la imposta y el balcón corrido requieren conexión en el montaje.


El [GLB de esta entrega](../../../public/arte/piezas/republicana.glb) quedó en 2.075.332 bytes. La [fuente de Blender](../../../piezas/republicana/republicana.blend) separa las piezas completas y las sencillas.

| En la calle, de día | De noche |
| --- | --- |
| ![Prueba A en el Chorro](02-centro-republicano/a-dia.jpg) | ![Luces y reflejos en el mismo montaje](02-centro-republicano/a-noche.jpg) |

| Dos módulos y una persona de 1,72 m | Cinco módulos y tres pisos |
| --- | --- |
| ![Muro de seis metros](02-centro-republicano/a-muro2.jpg) | ![Fachada a escala con sol lateral](02-centro-republicano/a-muro5.jpg) |

### Láminas y medidas de montaje

Cada enlace abre cuatro vistas del GLB. Arriba van el frente con ambos niveles a la misma escala y la vista a 45°. Abajo están el contraluz y el detalle a 79 cm. La completa va a la izquierda o arriba en los tramos apaisados.

| Pieza y lámina | Medida o punto de apoyo | Triángulos en `_a` | En `_b` |
| --- | --- | ---: | ---: |
| [`rep_puerta_balcon`](02-centro-republicano/a-puerta-balcon.jpg) | Vano de 1,20 × 2,70 m. Umbral a 8 cm sobre el piso | 2.902 | 562 |
| [`rep_cornisa_esquina`](02-centro-republicano/a-cornisa-esquina.jpg) | Vértice exterior del muro, en la base de la cornisa. Cubre el cuadrante de X y salida positivas | 722 | 326 |
| [`rep_imposta`](02-centro-republicano/a-imposta.jpg) | Tramo de 3 × 0,32 m. Arranca a 3,88 m del suelo | 592 | 208 |
| [`rep_zocalo`](02-centro-republicano/a-zocalo.jpg) | Tramo de 1,50 × 0,90 m con reja hundida | 932 | 272 |
| [`rep_ventana_recta`](02-centro-republicano/a-ventana-recta.jpg) | Vano de 1,20 × 2,10 m. El antepecho baja 44,8 cm | 2.546 | 486 |
| [`rep_ventana_arco`](02-centro-republicano/a-ventana-arco.jpg) | Vano rectangular de 1,20 × 2,30 m. El medio punto arranca a 1,70 m | 3.344 | 932 |
| [`rep_balcon_tramo`](02-centro-republicano/a-balcon-tramo.jpg) | Losa de 3 × 0,55 m. Origen en la cara pisable, cinco liras cada 3 m | 5.660 | 944 |
| [`rep_balcon`](02-centro-republicano/a-balcon.jpg) | Losa de 1,80 × 0,55 m. Volutas ajustadas | 7.208 | 1.366 |
| [`rep_ventana_fronton`](02-centro-republicano/a-ventana-fronton.jpg) | Vano de 1,20 × 2,20 m. Tirador ajustado | 4.320 | 642 |

Las láminas se regeneran con `blender -b -P piezas/republicana/laminas.py -- A`. Las vistas de calle usan el motor de la ciudad en una prueba temporal. El montaje definitivo queda a cargo de Dirección.

## Primera entrega del Centro republicano

### En la ciudad

Prueba temporal en el Chorro, junto a las fachadas coloniales. La cámara está a 1,61 m del suelo y a 10 m del muro. El mapa y la colocación definitiva quedan en manos de Dirección.

| Día | Noche |
| --- | --- |
| ![Ventanas y tres tramos seguidos de cornisa al sol](02-centro-republicano/chorro-dia.jpg) | ![La baranda se recorta contra el cuarto iluminado](02-centro-republicano/chorro-noche.jpg) |

### Piezas y montaje

El [archivo de la familia](../../../public/arte/piezas/republicana.glb) pesaba 982 176 bytes en la primera entrega. La [fuente de Blender](../../../piezas/republicana/republicana.blend) deja las partes separadas en dos colecciones. Cada conjunto tiene su origen al centro, en el plano del muro.

| Pieza | Medida y anclaje | Triángulos en `_a` | Triángulos en `_b` |
| --- | --- | ---: | ---: |
| `rep_ventana_fronton` | Vano de 1,20 × 2,20 m. Origen en la base del vano | 4.320 | 642 |
| `rep_balcon` | 1,80 × 0,55 m. Origen a la altura de la cara pisable de la losa | 7.080 | 1.366 |
| `rep_cornisa` | Tramo de 3 m. Origen en el borde inferior, con 0,70 m de vuelo | 4.632 | 536 |

- **Ventana.** Las dos hojas y el montante comparten un vidrio a 15,5 cm detrás del plano del muro. El rombo y los travesaños se conservan a distancia. El edificio da color a la madera pintada y al pañete del tímpano.
- **Balcón.** La moldura de la losa vuelve por los costados. La baranda tiene cuatro paños de volutas y un óvalo con flor y botón color bronce. Abrí la separación entre las ménsulas para dejar libre el frontón del piso inferior.
- **Cornisa.** Cada tramo lleva cuatro ménsulas a 75 cm entre ejes y veinte dentículos a 15 cm. El perfil llega a ambos cortes sin redondear la junta. Se comprobaron los vértices de los extremos en ambos niveles, incluidos el color y las normales.

### A escala

El muro de dos módulos y la fachada de cinco usan pisos de 3,50 m y una persona de 1,72 m del elenco de la ciudad. El vano arranca 48,5 cm sobre cada piso. En la prueba, la losa queda 16,9 cm por debajo de ese arranque. Esta combinación sirve para revisar los vuelos antes del ajuste de las puertas.

| Dos módulos desde el andén | Cinco módulos y tres pisos con sol lateral |
| --- | --- |
| ![Dos módulos con un balcón y dos tramos de cornisa](02-centro-republicano/muro.jpg) | ![Ritmo de la fachada en tres pisos](02-centro-republicano/fachada.jpg) |

### Vistas del taller

Las imágenes de Blender se hicieron con el mismo GLB. El vidrio usa un reflejo de muestra. Las dos capturas del Chorro muestran los interiores y el encendido del motor.

| Pieza | Frente | 45° | Contraluz |
| --- | --- | --- | --- |
| Ventana | ![Ventana de frente](02-centro-republicano/ventana-frente.jpg) | ![Fondo de las jambas](02-centro-republicano/ventana-45.jpg) | ![Silueta del frontón](02-centro-republicano/ventana-contraluz.jpg) |
| Balcón | ![Paños de la baranda](02-centro-republicano/balcon-frente.jpg) | ![Losa y apoyos](02-centro-republicano/balcon-45.jpg) | ![Calados del hierro](02-centro-republicano/balcon-contraluz.jpg) |
| Cornisa | ![Ritmo de los dentículos](02-centro-republicano/cornisa-frente.jpg) | ![Perfil del vuelo](02-centro-republicano/cornisa-45.jpg) | ![Recorte del goterón](02-centro-republicano/cornisa-contraluz.jpg) |

| Detalles a menos de un metro | Completa a la izquierda y sencilla a la derecha |
| --- | --- |
| ![Palmeta y clave del frontón](02-centro-republicano/ventana-detalle.jpg) | ![Dos niveles de la ventana](02-centro-republicano/ventana-niveles.jpg) |
| ![Flor de hierro y volutas](02-centro-republicano/balcon-detalle.jpg) | ![Dos niveles del balcón](02-centro-republicano/balcon-niveles.jpg) |
| ![Nervios y rosetas bajo el vuelo](02-centro-republicano/cornisa-detalle.jpg) | ![Dos niveles de la cornisa](02-centro-republicano/cornisa-niveles.jpg) |

### Para reproducir la muestra

Desde la raíz del proyecto, con Blender 5.3. El primer comando hornea las tres piezas y el segundo dibuja la fachada de cinco módulos.

```bash
blender -b -P piezas/republicana/fachada.py
blender -b -P piezas/republicana/muestra.py
```

Añadir `-- fuente` al primer comando para regenerar el archivo editable, o `-- todo` al segundo para obtener todas las vistas del taller. Las dos vistas del juego se tomaron aparte.

### Avances y comprobaciones

- Se revisaron la cuadra colonial a pie, los perfiles de piedra y las proporciones de la herrería. La geometría se hizo en el taller del proyecto. La muestra reutiliza sus materiales y el personaje `universitaria_a`.
- Después de corregir los nervios de las ménsulas, las seis mallas pasaron la comprobación de normales, triángulos degenerados y caras duplicadas. Dos horneados consecutivos dieron un GLB idéntico.
- Pasaron `npm run entrega -- republicano`, `npm run tipos`, las 33 pruebas de `npm test` y `npm run build`. La compilación avisa del tamaño del paquete principal de JavaScript. El GLB se sirve por separado.
- Las 19 capturas están en JPG y pesan menos de 300 kB cada una.
