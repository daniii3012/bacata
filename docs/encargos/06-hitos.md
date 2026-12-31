# Encargo 6. Los hitos

**Meta:** los lugares con los que uno se orienta. Cada uno se tiene que reconocer por la silueta, de noche y a un kilómetro, y aguantar que alguien se pare en la puerta.

Es el mismo trabajo de la entrega D del Centro, que quedó muy bien: **ritmo en las notas, tramos repetibles, `montaje.py` con el replanteo**.

## Orden

| # | Lugar | Archivo y prefijo | Planta y alto | Lo que no puede faltar |
|---|---|---|---|---|
| 1 | Catedral Primada | `catedral.glb`, `cat_` | 54 m de frente, 62 de fondo, 59 de alto | Dos torres con campanario y cúpula, tres portadas de piedra dorada, balaustrada con santos sin rostro definido y la Capilla del Sagrario pegada al costado sur |
| 2 | Santuario del Carmen | `carmen.glb`, `car_` | 29 × 62 × 51 m | Franjas rojas y blancas en todo, torre delgada, rosetón y portal con arcos apuntados |
| 3 | Monserrate | `monserrate.glb`, `mon_` | 46 × 29 × 32 m | Iglesia blanca de piedra, torre central, escalinata, barandas y mirador hacia la ciudad |
| 4 | Plaza de La Santamaría | `santamaria.glb`, `san_` | 92 m de diámetro, 21 de alto | Ladrillo mudéjar, arcos de herradura, almenas y portada. Un gajo que se repite en círculo |
| 5 | Torres del Parque | `torres.glb`, `tor_` | 125 × 105 m, 102 de alto | Tres torres de ladrillo que giran y se escalonan. Módulo por piso y por gajo: terrazas, celosías y escaleras |
| 6 | Palacio de Justicia | `justicia.glb`, `jus_` | 129 × 62 × 32 m | Piedra clara, columnas altas en el frente a la plaza y cubierta de cobre |
| 7 | Basílica de Lourdes | `lourdes.glb`, `lou_` | 32 × 59 × 48 m | Gótico gris, torre con aguja, contrafuertes y rosetón |

Las medidas son las finales del mundo, ya agrandadas. Están en `datos/lugares.json`: `planta` da ancho y fondo, y `giro` la orientación. Si la silueta real pide otra proporción, dilo en las notas con la medida que propones.

El atrio de la Catedral ya existe y se puede subir caminando: las puertas quedan a nivel del atrio.

## Cómo se entrega cada uno

1. **Ritmo.** En las notas: ejes, alturas de cada línea y cuántos tramos distintos. Antes de modelar.
2. **Tramos.** `piezas/hitos/<lugar>.py` y su `glb`, de hasta 5 MB.
3. **Replanteo.** En `piezas/hitos/montaje.py`, con el mismo formato del Centro: nombre, x, salida, altura y giro, en metros del mundo.
4. **Los cuatro costados.** A diferencia del Liévano, a estos se les da la vuelta. Los laterales y la espalda pueden ser más sencillos, pero no lisos.
5. **Vistas:** frente, tres cuartos, silueta a contraluz desde 300 m, puerta con una persona y noche.

## Lo que cambia del contrato

| Punto | Regla |
|---|---|
| Triángulos | Tramo grande: hasta 8.000 y 1.200 la sencilla. **El lugar completo en sencillas, menos de 60.000** |
| Sencilla | Se ve a 600 m: conserva torres, cornisas y huecos con sombra |
| Curvas | Arcos de 24 lados o más. Al que está a la altura de los ojos no se le cuentan |
| Noche | Deja en las notas dónde irían las luces: a qué altura, hacia dónde y de qué tono |

**Primera subida:** el ritmo de la Catedral y su portada central.
