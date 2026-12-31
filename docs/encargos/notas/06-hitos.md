**Estado:** para revisar

**Última entrega:** 2 · Santuario del Carmen. Quedan cinco hitos, sigue Monserrate.

**Dudas:** ninguna pendiente.

## 2 · Santuario del Carmen

La rosca de la puerta alterna dovelas claras y rojas sobre el arco apuntado. En los costados se repite la ventana doble y las franjas dan la vuelta a la cabecera. La versión lejana conserva las franjas del muro y aclara los nervios verticales. Los ocho pináculos se colocan en tres cotas distintas.

Luz blanca cálida desde los 0,35 m en los ejes de las columnas hacia arriba, una línea tenue a 12 m hacia el rosetón y cuatro focos miel a 25,50 m hacia los huecos de la torre. Mantendría la aguja oscura para que se lea la cruz.

| Sol lateral y escala | Desde el andén |
| --- | --- |
| ![Conjunto](06-hitos/carmen-conjunto.jpg) | ![Detalle](06-hitos/carmen-detalle.jpg) |

| Prueba en la ciudad de día | De noche |
| --- | --- |
| ![Montaje provisional de día](06-hitos/carmen-dia.jpg) | ![Montaje provisional de noche](06-hitos/carmen-noche.jpg) |

[Frente](06-hitos/carmen-frente.jpg) · [Tres cuartos](06-hitos/carmen-giro.jpg) · [Costado y espalda](06-hitos/carmen-espalda.jpg) · [Sencillas a contraluz a 300 m](06-hitos/carmen-silueta.jpg). [Replanteo](../../../piezas/hitos/montaje.py) en 35 apoyos. El montaje suma 126.164 triángulos de cerca y 16.964 de lejos.

| Pieza | Vano en m | Triángulos de cerca | De lejos |
| --- | --- | ---: | ---: |
| `car_portal` | — | 7.456 | 916 |
| `car_roseton` | — | 6.220 | 704 |
| `car_costado` | — | 3.961 | 519 |
| `car_aguja` | — | 244 | 84 |
| `car_campanas` | — | 7.312 | 832 |
| `car_pinaculo` | — | 412 | 140 |
| `car_nave` | — | 2.816 | 768 |
| `car_testero` | — | 5.442 | 654 |

[Archivo del juego](../../../public/arte/piezas/carmen.glb) · [Fuente](../../../piezas/hitos/carmen.blend) · [Muestra](../../../piezas/hitos/muestra.py). En esta subida el archivo del juego reúne 8 piezas y pesa 1.891.408 bytes.

## 1 · Catedral Primada y Capilla del Sagrario

La primera fila del replanteo conserva la portada de la muestra. La torre mira a la plaza y los cuatro tramos calados de campana cierran un cuadrado. Los santos quedan sin rasgos, con las manos sobre los pliegues del manto. La cúpula del crucero asoma detrás del frontón. La planta de `catedral-primada` se lee desde occidente, con 54 m a lo largo del atrio y 62 m hacia el fondo.

De noche propongo luz miel rasante desde los plintos a 0,20 m hacia las columnas, ocre suave a 30,5 m hacia las campanas y blanco cálido desde las cornisas a 48 m hacia los casquetes. Evitar luz directa sobre las hojas de madera. Las fotos nocturnas enseñan la luz ambiente del juego.

| Sol lateral y escala | Desde el andén |
| --- | --- |
| ![Conjunto](06-hitos/catedral-conjunto.jpg) | ![Detalle](06-hitos/catedral-detalle.jpg) |

| Prueba en la ciudad de día | De noche |
| --- | --- |
| ![Montaje provisional de día](06-hitos/catedral-dia.jpg) | ![Montaje provisional de noche](06-hitos/catedral-noche.jpg) |

[Frente](06-hitos/catedral-frente.jpg) · [Tres cuartos](06-hitos/catedral-giro.jpg) · [Costado y espalda](06-hitos/catedral-espalda.jpg) · [Sencillas a contraluz a 300 m](06-hitos/catedral-silueta.jpg). [Replanteo](../../../piezas/hitos/montaje.py) en 55 apoyos. El montaje suma 98.527 triángulos de cerca y 18.057 de lejos.

| Pieza | Vano en m | Triángulos de cerca | De lejos |
| --- | --- | ---: | ---: |
| `cat_portada` | — | 7.448 | 688 |
| `cat_lateral` | — | 5.464 | 788 |
| `cat_alto` | — | 1.781 | 293 |
| `cat_fronton` | — | 2.532 | 472 |
| `cat_santo` | — | 1.736 | 312 |
| `cat_torre` | — | 3.134 | 594 |
| `cat_campana` | — | 1.756 | 416 |
| `cat_reloj` | — | 976 | 496 |
| `cat_cupula` | — | 1.692 | 332 |
| `cat_sagrario` | — | 4.271 | 683 |
| `cat_costado` | — | 1.015 | 165 |
| `cat_testero` | — | 1.370 | 258 |
| `cat_nave` | — | 836 | 228 |
| `cat_crucero` | — | 1.388 | 382 |

[Archivo del juego](../../../public/arte/piezas/catedral.glb) · [Fuente](../../../piezas/hitos/catedral.blend) · [Muestra](../../../piezas/hitos/muestra.py). En esta subida el archivo del juego reúne 14 piezas y pesa 1.870.796 bytes.

## Muestra · Ritmo de la Catedral y portada central

Cota cero en el atrio. Paño de 12 × 14 m con columnas pareadas, arco de 42 segmentos, madera con seis tableros y aldabas a 44 pasos. Propongo dos bañadores ámbar al pie de los plintos, a 20 cm, hacia el intradós y los capiteles. La puerta queda en sombra.

Las vistas del juego de esta familia usan una plataforma temporal aislada del terreno para no superponer el hito existente. No incluyen iluminación local de Dirección. La persona de las láminas mide 1,72 m. Para hornear, `blender -b -P piezas/hitos/hitos.py -- catedral`. Para las láminas, `blender -b -P piezas/hitos/muestra.py -- muestra`. En las entregas completas se pasa el nombre del archivo sin extensión a los dos programas.

| Sol lateral y escala | Desde el andén |
| --- | --- |
| ![Conjunto](06-hitos/muestra-conjunto.jpg) | ![Detalle](06-hitos/muestra-detalle.jpg) |

| Prueba en la ciudad de día | De noche |
| --- | --- |
| ![Montaje provisional de día](06-hitos/muestra-dia.jpg) | ![Montaje provisional de noche](06-hitos/muestra-noche.jpg) |

[Frente](06-hitos/muestra-frente.jpg) · [Tres cuartos](06-hitos/muestra-giro.jpg) · [Costado y espalda](06-hitos/muestra-espalda.jpg) · [Sencillas a contraluz a 300 m](06-hitos/muestra-silueta.jpg). [Replanteo](../../../piezas/hitos/montaje.py) en 1 apoyos. El montaje suma 7.448 triángulos de cerca y 688 de lejos.

| Pieza | Vano en m | Triángulos de cerca | De lejos |
| --- | --- | ---: | ---: |
| `cat_portada` | — | 7.448 | 688 |

[Archivo del juego](../../../public/arte/piezas/catedral.glb) · [Fuente](../../../piezas/hitos/catedral.blend) · [Muestra](../../../piezas/hitos/muestra.py). En esta subida el archivo del juego reúne 1 piezas y pesa 358.628 bytes.

## Ritmo · Catedral Primada

Frente de 54 m al occidente. Al mirar desde la plaza el sur queda a la derecha. Reservo los últimos 10 m al Sagrario y centro la iglesia en x = −5. De norte a sur van 9 + 7 + 12 + 7 + 9 + 10 m. Las torres caen en −22,50 y 12,50. Los tres vanos en −14,50, −5 y 4,50. El arranque es el piso del atrio existente.

La portada central llega a 14 m. El segundo cuerpo llega a 25 m, la balaustrada a 28 y el frontón central a 34. En las torres marco 30, 41 y 48 m y cierro con la cúpula y la cruz a 59 m. Fondo de 62 m en ocho tramos de 7,75 m. Preveo catorce tramos distintos contando portada, lateral, cuerpo alto, frontón, remate con santo, torre baja, campanario, reloj, cúpula, Sagrario, costado, testero, nave y crucero.

## Ritmo · Santuario del Carmen

Eje de la torre en cero. Tres calles de 9 + 11 + 9 m. Ocho crujías de 7,75 m hasta los 62 m de fondo. Modulo la fábrica en franjas horizontales de 60 cm. Portal hasta 12 m, hombros a 18 m, rosetón al centro de la segunda calle a 18,6 m, arranque del cuerpo de campanas a 25,2 m. Aguja desde 38,4 m y cruz a 51 m. Ocho tramos distintos entre portada, rosetón, costado, aguja, campanas, pináculo, nave y testero.
