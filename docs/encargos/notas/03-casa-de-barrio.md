**Estado:** para revisar

**Última entrega:** Muestra de la casa de barrio. Quedan los otros seis vanos, la tienda y sus vecinos, las terrazas y la ladera.

**Dudas:** ninguna pendiente.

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
