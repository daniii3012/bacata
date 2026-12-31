**Estado:** para revisar

**Última entrega:** Muestra de ladrillo · Cinco pisos y 12 m de frente. Siguen las demás piezas de fachada, los accesos y las cubiertas.

**Dudas:** ninguna pendiente.

## Muestra de ladrillo · Cinco pisos y 12 m de frente

Probé el edificio junto al árbol del archivo de mobiliario urbano y una persona de 1,72 m. El balcón alterna su posición entre pisos. La ventana tiene 28 ladrillos de canto a paso de 6,8 cm y alfajía con goterón. El ventanal llega al piso y deja despejado el vidrio del centro. El balcón contiene siete grupos de matas con flores y frondas caídas.

Recorrí los tres puntos de El Chicó, Rosales y Salitre antes de componer la prueba. Las vistas dentro de la ciudad usan un montaje temporal. Para hornear se usa `blender -b -P piezas/ladrillo/ladrillo.py` y para ver el edificio, `blender -b -P piezas/ladrillo/muestra.py`.

| Sol lateral y escala | Desde el andén |
| --- | --- |
| ![Conjunto](04-ladrillo/muestra-conjunto.jpg) | ![Detalle](04-ladrillo/muestra-detalle.jpg) |

| Prueba en la ciudad de día | De noche |
| --- | --- |
| ![Montaje provisional de día](04-ladrillo/muestra-dia.jpg) | ![Montaje provisional de noche](04-ladrillo/muestra-noche.jpg) |

[Frente y versión sencilla](04-ladrillo/muestra-frente.jpg) · [Giro de 45°](04-ladrillo/muestra-giro.jpg) · [Contraluz](04-ladrillo/muestra-silueta.jpg). En el frente, la pieza completa va a la izquierda de su pareja. Las láminas siguen el orden de la tabla por filas.

| Pieza | Vano en m | Triángulos de cerca | De lejos |
| --- | --- | ---: | ---: |
| `lad_ventana` | 1,8 × 1,5 | 2.330 | 114 |
| `lad_ventanal` | 3 × 2,2 | 1.442 | 98 |
| `lad_balcon` | — | 2.960 | 190 |

[Archivo del juego](../../../public/arte/piezas/ladrillo.glb) · [Fuente](../../../piezas/ladrillo/ladrillo.blend) · [Muestra](../../../piezas/ladrillo/muestra.py). En esta subida el archivo del juego reúne 3 piezas y pesa 420.812 bytes.
