# Encargo 12. Los vecinos

**Meta:** que uno se cruce con gente de Bogotá y no con la misma persona repetida. El celador que saluda, la señora de las flores, los del colegio a la una de la tarde, el que pasea cinco perros.

Hoy hay ocho personajes para toda la ciudad. Míralos en `#calle=92,159,-159&en=pie`.

## Cómo se hacen

El modelo es [`piezas/gente/personas.py`](../../piezas/gente/personas.py): cuerpos esculpidos por volumen, con prendas que se tiñen y puntos que saben a qué hueso siguen. **No cambies ese archivo.** Importa lo que sirva y escribe lo tuyo en `piezas/vecinos/`. El resultado va en `public/arte/piezas/vecinos.glb`, con prefijo `vec_`.

Se mueven con el mismo paso de los que ya están, así que las articulaciones van siempre a esta altura:

| Rodilla | Cadera | Codo | Hombro | Total |
|---|---|---|---|---|
| 0,50 m | 0,92 m | 1,14 m | 1,405 m | 1,70 a 1,75 m |

Los niños se modelan a esa misma altura, con proporciones de su edad: cabeza grande, hombros angostos y manos pequeñas. Dirección los encoge al ponerlos.

## Tanda A. Los que faltan en cada cuadra

| Pieza | Lo que lo hace |
|---|---|
| `vec_celador` | Chaqueta de uniforme, gorra, radio y linterna |
| `vec_vendedora` | Delantal con bolsillos, saco de lana y mangas recogidas |
| `vec_colegial`, `vec_colegiala` | Uniforme: saco con cuello, corbata floja, falda a cuadros o pantalón gris, morral pesado |
| `vec_obrero` | Casco, chaleco, botas con cemento |
| `vec_ejecutiva` | Sastre, bufanda, tenis para caminar y los zapatos en el bolso |
| `vec_domiciliario` | Impermeable, casco y maleta cuadrada |

## Tanda B. Los que uno recuerda

| Pieza | Lo que lo hace |
|---|---|
| `vec_reciclador` | Gorra, guantes gruesos y capas de ropa. Con dignidad: es un trabajo |
| `vec_abuela` | Saco tejido, falda, medias gruesas y bolsa de mercado |
| `vec_rapera` | Chaqueta ancha, trenzas y audífonos |
| `vec_roquero` | Chaqueta de cuero, pelo largo y botas |
| `vec_hincha` | Camiseta sin escudo, para teñir de azul o de rojo |
| `vec_deportista` | Ropa de ciclovía de domingo |
| `vec_madre` | Con un bebé en cargador |
| `vec_campesino` | Ruana, sombrero y botas de caucho |

## Tanda C. Los que van en cuatro patas y lo que se carga

| Pieza | Medida | Lo que lo hace |
|---|---|---|
| `vec_perro_criollo`, `vec_perro_grande`, `vec_perro_chiquito` | 0,3 a 0,7 m | Tres cuerpos distintos. El chiquito lleva saco de lana |
| `vec_copeton` | 0,14 m | El pájaro de la ciudad, con su copete y su collar rojizo |
| `vec_mirla` | 0,28 m | Negra, de pico y patas naranja |
| `vec_paraguas` | 1,1 m | Abierto y cerrado: `vec_paraguas` y `vec_paraguas_cerrado` |
| `vec_bolsa`, `vec_maletin`, `vec_coche` | — | Bolsa de mercado, maletín y coche de bebé |

## Lo que cambia del contrato

El [contrato de una persona](../produccion.md#contrato-de-una-persona) manda. Aquí además:

| Punto | Regla |
|---|---|
| Triángulos | `_a` 13.500, `_b` 2.300, `_c` 750. Animal: 3.000, 500 y 150 |
| Cara | Es lo más importante. Cada una con su nariz, su mandíbula, sus ojos y su edad. Hoy las ocho se parecen demasiado |
| Cuerpo | Altos, bajitos, gordos, flacos, encorvados. Si dos siluetas se confunden, una sobra |
| Piel y pelo | La piel la tiñe el juego. Los rasgos y el pelo tienen que representar a toda la ciudad: andinos, afro, mestizos, blancos |
| Ropa | Hace frío: capas, sacos, bufandas. Con peso, dobleces en codo y rodilla, y grosor en los bordes |
| Trato | Nadie es un chiste ni un estereotipo. Tampoco se parecen a una persona real |
| Marcas | Ninguna |

Los objetos sueltos y los animales van como pieza normal, con `_a`, `_b` y `_c`.

## La muestra

Una fila de los siete de la tanda A, de frente y de espaldas, más un primer plano de cada cara con luz de lado.

**Primera subida:** `vec_celador`, `vec_vendedora` y `vec_colegiala`, con su primer plano.
