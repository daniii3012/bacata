**Estado:** para revisar

**Última entrega:** A · Estación de bus completa. Siguen el portal, el metro y el cable.

**Dudas:** ninguna pendiente.

## A · Estación de bus completa

El [montaje](../../../piezas/estaciones/montaje.py) ocupa 86 m de extremo a extremo con los accesos. Cada `est_rampa` sube 23,75 cm hacia X positivo y encaja con las otras tres. La pasarela va de −3 a 3 m, a la cota 0,95 m del piso de lámina. Los dos vagones suman 51 instancias con accesos y cierres, 12.072 triángulos en sencillas. Cuatro pasajeros en la prueba. La taquilla abre una ventanilla central para que se vean el mostrador, las monedas y la persona en sombra. El tótem queda liso para el nombre.

| Sol lateral y escala | Desde el andén |
| --- | --- |
| ![Conjunto](10-estaciones/a-conjunto.jpg) | ![Detalle](10-estaciones/a-detalle.jpg) |

| Prueba en la ciudad de día | De noche |
| --- | --- |
| ![Montaje provisional de día](10-estaciones/a-dia.jpg) | ![Montaje provisional de noche](10-estaciones/a-noche.jpg) |

[Frente y versión sencilla](10-estaciones/a-frente.jpg) · [Giro de 45°](10-estaciones/a-giro.jpg) · [Contraluz](10-estaciones/a-silueta.jpg). En el frente, la pieza completa va a la izquierda de su pareja. Las láminas siguen el orden de la tabla por filas.

| Pieza | Vano en m | Triángulos de cerca | De lejos |
| --- | --- | ---: | ---: |
| `est_vagon_vidrio` | — | 1.968 | 368 |
| `est_vagon_cabo` | — | 696 | 192 |
| `est_taquilla` | — | 2.242 | 494 |
| `est_puente_vagon` | — | 912 | 156 |
| `est_rampa` | — | 1.024 | 132 |
| `est_totem` | — | 632 | 72 |

[Archivo del juego](../../../public/arte/piezas/estaciones.glb) · [Fuente](../../../piezas/estaciones/estaciones.blend) · [Muestra](../../../piezas/estaciones/muestra.py). En esta subida el archivo del juego reúne 9 piezas y pesa 941.748 bytes.

## Muestra · Dos vagones, puertas y torniquetes

El [replanteo](../../../piezas/estaciones/montaje.py) repite dieciséis tramos de 3,50 m en dos cuerpos de 28 m. La cota de piso queda en 0,95 m y el borde en 2,40 m desde el eje. La muestra suma 6.016 triángulos de lejos. Quedan huecos para paneles fijos y el enlace de 6 m. Los torniquetes se apoyan sobre el piso. Tinte A rojo y crema de color propio. Hay desgaste ante las puertas y óxido en la unión del poste con la base.

Revisé las cuatro referencias en el juego. En San Victorino y la 45 se ve bien el perfil de la estación. La cámara del cable abre hacia un muro. El material de vidrio del juego simula una habitación y tapa a quien queda justo detrás. Para ver los cuatro pasajeros conviene mirar por los accesos.

| Sol lateral y escala | Desde el andén |
| --- | --- |
| ![Conjunto](10-estaciones/muestra-conjunto.jpg) | ![Detalle](10-estaciones/muestra-detalle.jpg) |

| Prueba en la ciudad de día | De noche |
| --- | --- |
| ![Montaje provisional de día](10-estaciones/muestra-dia.jpg) | ![Montaje provisional de noche](10-estaciones/muestra-noche.jpg) |

[Frente y versión sencilla](10-estaciones/muestra-frente.jpg) · [Giro de 45°](10-estaciones/muestra-giro.jpg) · [Contraluz](10-estaciones/muestra-silueta.jpg). En el frente, la pieza completa va a la izquierda de su pareja. Las láminas siguen el orden de la tabla por filas.

| Pieza | Vano en m | Triángulos de cerca | De lejos |
| --- | --- | ---: | ---: |
| `est_vagon` | — | 2.064 | 180 |
| `est_vagon_puerta` | — | 3.376 | 344 |
| `est_torniquetes` | — | 2.072 | 192 |

[Archivo del juego](../../../public/arte/piezas/estaciones.glb) · [Fuente](../../../piezas/estaciones/estaciones.blend) · [Muestra](../../../piezas/estaciones/muestra.py). En esta subida el archivo del juego reúne 3 piezas y pesa 449.116 bytes.
