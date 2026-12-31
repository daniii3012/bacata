# Encargo 8. El comercio popular

**Meta:** San Victorino, el Restrepo y Venecia en hora pico: maniquíes en la puerta, telas colgadas, un aviso encima de otro y ventanas de bodega en los pisos altos.

Son unos 2.500 edificios. Mira cómo están hoy: `#calle=-193,236,0&en=pie`, `#calle=-488,-293,0&en=pie` y `#calle=-1294,-1036,0&en=pie`.

## Piezas

Prefijo `com_`. Archivo `public/arte/piezas/comercio.glb`. Programa en `piezas/comercio/`. Primer piso de 3,6 m, los demás de 3,2 m.

**Tanda A. El local**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `com_local_ropa` | vano de 3,0 × 3,0 m | Sin vidrio, abierto a la calle: percheros, maniquíes y prendas hasta el techo |
| `com_local_zapatos` | vano de 3,0 × 3,0 m | Pared de zapatos en repisas |
| `com_local_telas` | vano de 3,0 × 3,0 m | Rollos parados y uno tendido |
| `com_panaderia` | vano de 3,0 × 3,0 m | Vitrina curva con pan, mesas y greca |
| `com_cafeteria` | vano de 3,0 × 3,0 m | Barra, sillas y menú sin letras |
| `com_ferreteria` | vano de 3,0 × 3,0 m | Todo colgado |
| `com_persiana` | vano de 3,0 × 3,0 m | Cerrada. Dos versiones: `com_persiana` y `com_persiana_media` |
| `com_pasaje` | vano de 3,0 × 3,2 m | Entrada a un pasaje comercial, con fondo iluminado |

**Tanda B. Pisos altos**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `com_ventana_bodega` | vano de 2,4 × 1,6 m | Vidrio en cuadrícula, con cajas detrás |
| `com_ventana_oficina` | vano de 1,5 × 1,5 m | Persiana torcida y un ventilador |
| `com_vidrio_espejo` | tramo de 3,0 × 3,2 m | Fachada de vidrio de los noventa |
| `com_losa` | tramo de 3,0 m | Canto con canal y manchas |
| `com_aire` | 0,9 × 0,6 m | Aparato con goteo |

**Tanda C. Avisos y calle**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `com_aviso_caja` | 3,0 × 0,8 m | Caja de luz. La cara va lisa: el texto lo pone Dirección |
| `com_aviso_bandera` | 0,8 × 1,6 m | Vertical, sale del muro |
| `com_aviso_neon` | 1,5 × 0,8 m | Tubo de neón con una figura, sin letras |
| `com_pasacalle` | 6,0 m | Tela que cruza la calle |
| `com_maniqui`, `com_maniqui_media` | 1,7 m | Para el andén |
| `com_perchero` | 1,5 m | Con ropa, para el andén |
| `com_toldo` | tramo de 3,0 m | Lona sobre brazos |

## Lo que cambia del contrato

| Punto | Regla |
|---|---|
| Triángulos | Local: hasta 12.000 y 1.200 la sencilla. Aviso o ventana: 3.000 y 300 |
| Fondo | Los locales tienen entre 60 cm y 1,2 m de mercancía real y detrás una pared pintada |
| Luz | Tubo frío en ropa y telas, bombillo cálido en panadería. Material `luz` |
| Repetición | Un local se ve muchas veces: deja las prendas en `pintada` para cambiarles el color por copia |

## La muestra

Una cuadra de tres locales y tres pisos con avisos lisos, de día y de noche.

**Primera subida:** `com_local_ropa`, `com_panaderia` y `com_aviso_caja`, en la muestra.
