**Estado:** para revisar

**Última entrega:** B · Primer piso y tienda de esquina. Quedan los pisos altos, la terraza y la ladera.

**Dudas:** ninguna pendiente.

## B · Primer piso y tienda de esquina

El primer piso de la esquina abre una ventanilla entre los barrotes. El local necesita 1,53 m libres detrás del muro para los estantes y la nevera. El mostrador sale 8,6 cm y la bandeja, 23,2 cm. El toldo apoya a 2,57 m. En la prueba nocturna el bombillo se enciende y el estante queda en sombra. Propongo sumar una luz cálida bajo el techo en el montaje, a 58 cm hacia dentro y 2,06 m de altura.

El mismo vano admite la persiana abollada con dos candados. El umbral sube 30,7 cm hasta el origen de la puerta. La pieza de enchape deja ver el mortero donde se soltaron las baldosas, junto al guardaescoba.

| Sol lateral y escala | Desde el andén |
| --- | --- |
| ![Conjunto](03-casa-de-barrio/b-conjunto.jpg) | ![Detalle](03-casa-de-barrio/b-detalle.jpg) |

| Prueba en la ciudad de día | De noche |
| --- | --- |
| ![Montaje provisional de día](03-casa-de-barrio/b-dia.jpg) | ![Montaje provisional de noche](03-casa-de-barrio/b-noche.jpg) |

[Frente y versión sencilla](03-casa-de-barrio/b-frente.jpg) · [Giro de 45°](03-casa-de-barrio/b-giro.jpg) · [Contraluz](03-casa-de-barrio/b-silueta.jpg). En el frente, la pieza completa va a la izquierda de su pareja. Las láminas siguen el orden de la tabla por filas.

| Pieza | Vano en m | Triángulos de cerca | De lejos |
| --- | --- | ---: | ---: |
| `bar_tienda` | 2,4 × 2,5 | 7.156 | 1.032 |
| `bar_persiana` | 2,4 × 2,5 | 3.298 | 612 |
| `bar_zocalo` | — | 1.376 | 384 |
| `bar_umbral` | — | 144 | 44 |
| `bar_contadores` | — | 2.164 | 756 |
| `bar_toldo` | — | 1.664 | 872 |

[Archivo del juego](../../../public/arte/piezas/barrio.glb) · [Fuente](../../../piezas/barrio/barrio.blend) · [Muestra](../../../piezas/barrio/muestra.py). En esta subida el archivo del juego reúne 17 piezas y pesa 2.763.272 bytes.

## A · Corrediza, ventana de sala, rejas y garaje

La corrediza deja una hoja 12,6 cm corrida sobre su riel. La reja volada ofrece 43 cm de fondo para tres tarros reutilizados. La ventana de sala se divide en tres cuerpos. Los apoyos de las rejas coinciden con los de sus ventanas. La puerta enrejada incorpora la hoja de lámina. No se superpone otra puerta debajo. El paso peatonal del garaje queda en la hoja de la derecha.

| Sol lateral y escala | Desde el andén |
| --- | --- |
| ![Conjunto](03-casa-de-barrio/a-conjunto.jpg) | ![Detalle](03-casa-de-barrio/a-detalle.jpg) |

| Prueba en la ciudad de día | De noche |
| --- | --- |
| ![Montaje provisional de día](03-casa-de-barrio/a-dia.jpg) | ![Montaje provisional de noche](03-casa-de-barrio/a-noche.jpg) |

[Frente y versión sencilla](03-casa-de-barrio/a-frente.jpg) · [Giro de 45°](03-casa-de-barrio/a-giro.jpg) · [Contraluz](03-casa-de-barrio/a-silueta.jpg). En el frente, la pieza completa va a la izquierda de su pareja. Las láminas siguen el orden de la tabla por filas.

| Pieza | Vano en m | Triángulos de cerca | De lejos |
| --- | --- | ---: | ---: |
| `bar_ventana_corrediza` | 1,5 × 1,2 | 1.346 | 170 |
| `bar_ventana_larga` | 2,4 × 1,2 | 1.874 | 230 |
| `bar_reja_volada` | 1,5 × 1,2 | 2.940 | 280 |
| `bar_reja_larga` | 2,4 × 1,2 | 3.204 | 252 |
| `bar_puerta_reja` | 0,95 × 2,35 | 3.570 | 206 |
| `bar_garaje` | 2,7 × 2,35 | 3.874 | 302 |

[Archivo del juego](../../../public/arte/piezas/barrio.glb) · [Fuente](../../../piezas/barrio/barrio.blend) · [Muestra](../../../piezas/barrio/muestra.py). En esta subida el archivo del juego reúne 11 piezas y pesa 1.758.416 bytes.

## Muestra de la casa de barrio

En los tres frentes de 6 m probé enchape claro con reja verde de rombos, ladrillo con volutas de color vino y una esquina de sol azul. La casa del medio crece por etapas hasta el bloque visto. La tienda tiene reservado el hueco de 2,40 × 2,50 m para la tanda B. Las paredes y el mostrador de apoyo viven solo en la muestra.

La reja y la ventana comparten el origen. La platina sale 8,7 cm del muro y deja sitio para el basculante. Cada dibujo mantiene su contorno de lejos, incluidas las curvas en ese. La puerta lleva bocallave, buzón con visera inclinada, montante y golpes en la parte baja.

Revisé los tres recorridos indicados en el encargo. Para las diferencias de color y los herrajes miré [una cuadra del Quiroga](https://commons.wikimedia.org/wiki/File%3ABogota_Quiroga_bario_-_casas_calle_28_C_sur_con_carrera_19_B_bis.JPG) y [una casa de Kennedy](https://www.fincaraiz.com.co/casa-en-arriendo-en-kennedy-central-bogota/193423636). El montaje en la ciudad es temporal. Usé el espacio abierto de la ladera para comparar alturas sin modificar el plano.

Para hornear se ejecuta `blender -b -P piezas/barrio/barrio.py`. Con `blender -b -P piezas/barrio/muestra.py` se ven los tres frentes y la persona de 1,72 m.

| Sol lateral y escala | Desde el andén |
| --- | --- |
| ![Conjunto](03-casa-de-barrio/muestra-conjunto.jpg) | ![Detalle](03-casa-de-barrio/muestra-detalle.jpg) |

| Prueba en la ciudad de día | De noche |
| --- | --- |
| ![Montaje provisional de día](03-casa-de-barrio/muestra-dia.jpg) | ![Montaje provisional de noche](03-casa-de-barrio/muestra-noche.jpg) |

[Frente y versión sencilla](03-casa-de-barrio/muestra-frente.jpg) · [Giro de 45°](03-casa-de-barrio/muestra-giro.jpg) · [Contraluz](03-casa-de-barrio/muestra-silueta.jpg). En el frente, la pieza completa va a la izquierda de su pareja. Las láminas siguen el orden de la tabla por filas.

| Pieza | Vano en m | Triángulos de cerca | De lejos |
| --- | --- | ---: | ---: |
| `bar_ventana` | 1,5 × 1,2 | 1.696 | 218 |
| `bar_reja_rombos` | 1,5 × 1,2 | 2.560 | 300 |
| `bar_reja_volutas` | 1,5 × 1,2 | 3.924 | 292 |
| `bar_reja_sol` | 1,5 × 1,2 | 3.740 | 292 |
| `bar_puerta` | 0,95 × 2,35 | 3.098 | 326 |

[Archivo del juego](../../../public/arte/piezas/barrio.glb) · [Fuente](../../../piezas/barrio/barrio.blend) · [Muestra](../../../piezas/barrio/muestra.py). En esta subida el archivo del juego reúne 5 piezas y pesa 806.900 bytes.
