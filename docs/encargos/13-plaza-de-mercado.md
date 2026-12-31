# Encargo 13. La plaza de mercado

**Meta:** entrar. El pasillo mojado, las pirámides de fruta, las hierbas que cuelgan, el cuadro del Sagrado Corazón con bombillos y un caldo hirviendo a las seis de la mañana.

Hay doce plazas en la ciudad: Paloquemao, La Perseverancia, el Restrepo, Las Cruces, La Concordia, el Siete de Agosto, Samper Mendoza y las de barrio. Hoy son una caja con arcos. **Van a ser de los primeros edificios públicos a los que se entra caminando.**

Míralas en `#calle=-373,744,345&en=pie`, `#calle=-436,-266,180&en=pie` y `#calle=757,1002,180&en=pie`.

## Piezas

Prefijo `mer_`. Archivo `public/arte/piezas/mercado.glb`. Programa en `piezas/mercado/`. La retícula es de 3,0 m: puestos de 3,0 o 1,5 m de frente y pasillos de 2,4 m.

**Tanda A. Los puestos**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `mer_frutas` | 3,0 × 1,8 m | Pirámides de mango, lulo, granadilla, uchuva, curuba y guanábana, con una abierta para mostrar |
| `mer_verduras` | 3,0 × 1,8 m | Cilantro en atados, papa criolla, mazorca, cubios y ahuyama cortada |
| `mer_flores` | 3,0 × 1,8 m | Baldes en escalera y rosas envueltas en cartón |
| `mer_hierbas` | 1,5 × 1,5 m | Atados que cuelgan hasta la cabeza, velas de colores y sábila con cinta |
| `mer_carnes` | 3,0 × 1,8 m | Vitrina fría, balanza, tabla y ganchos. Sobria, sin sangre |
| `mer_pescado` | 3,0 × 1,8 m | Hielo, bocachico y mojarra |
| `mer_quesos` | 1,5 × 1,5 m | Campesino, paipa, cuajada y huevos en cubeta |
| `mer_granos` | 1,5 × 1,5 m | Bultos abiertos con su cuchara |
| `mer_artesanias` | 3,0 × 1,8 m | Canastos, ollas de barro y sombreros colgados |

**Tanda B. La cocina**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `mer_cocina` | 3,0 × 2,4 m | Barra, fogones, ollas enormes, platos secándose y menú sin letras |
| `mer_jugos` | 3,0 × 1,8 m | Licuadoras en fila y fruta en la repisa |
| `mer_mesa_larga` | 2,4 × 0,8 m | Mantel plástico, servilletero y ají |
| `mer_butaca` | 0,35 m | Un color por copia |
| `mer_plato` | 0,4 m | Cuatro versiones: `mer_plato_ajiaco`, `mer_plato_bandeja`, `mer_plato_caldo`, `mer_plato_lechona` |

**Tanda C. El edificio**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `mer_cercha` | luz de 12 m | Hierro remachado, para plazas viejas |
| `mer_techo` | tramo de 3,0 × 12 m | Teja con marquesina de vidrio en el centro, por donde entra la luz en chorro |
| `mer_columna` | 5,0 m | Hierro con pintura de muchos años hasta la altura de la mano |
| `mer_muro` | 3,0 × 5,0 m | Enchape abajo, calado arriba para que ventile |
| `mer_portada` | 6,0 × 8,0 m | Arco de entrada con frontis escalonado y cara lisa para el nombre |
| `mer_persiana` | 3,0 × 3,0 m | Puesto cerrado, con candado |
| `mer_descargue` | 6,0 m | Muelle con carretas y canastillas |
| `mer_piso` | 3,0 × 3,0 m | Baldosa de dos colores, gastada en el pasillo, con sumidero |
| `mer_altar` | 1,2 m | Imagen con flores y bombillos |

## Lo que cambia del contrato

| Punto | Regla |
|---|---|
| Triángulos | Puesto: hasta 12.000 y 1.200 la sencilla. Edificio: 5.000 y 400. **Se van a ver veinte puestos a la vez** |
| Comida | Que dé hambre. Fruta de tamaños distintos, algunas con mancha, brillo solo donde está mojada. De las de encima se hace la forma; las de adentro no existen |
| Color | Es el lugar más colorido de la ciudad. Lo que calma son el piso, el techo y la madera |
| Luz | Chorro frío de la marquesina y bombillo cálido en cada puesto, con material `luz` |
| No repitas | Guacales, bultos, carpa y pesa ya están en [los oficios](07-oficios.md) |
| Letras y marcas | Ninguna |

El replanteo va en `piezas/mercado/montaje.py`, con dos plantas: una grande de 90 × 70 m, para el Restrepo, y una pequeña de 48 × 38 m, para La Perseverancia. Deja libres los pasillos y las puertas.

## La muestra

Un pasillo de seis puestos con techo, dos personas y luz desde arriba. De día y de noche.

**Primera subida:** `mer_frutas`, `mer_hierbas` y `mer_techo`, en la muestra.
