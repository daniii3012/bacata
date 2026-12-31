**Estado:** para revisar

**Última entrega:** Muestra · Ritmo de la Catedral y portada central. Faltan el resto de la Catedral y seis hitos.

**Dudas:** ninguna pendiente.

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
