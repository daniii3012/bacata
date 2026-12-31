# Encargo 9. Los árboles

**Meta:** que el verde sea de Bogotá. El urapán de la avenida, el caucho que levanta el andén, el sietecueros morado contra el ladrillo y el eucalipto que huele a cerro después de llover.

Es el encargo que más se nota: hay árboles en cada calle, cada parque y todo el borde oriental. Hoy están hechos por código, con una sola forma por especie.

Míralos en `#calle=24,1526,0&en=pie` (Park Way), `#calle=-883,1723,0&en=pie` (parque Simón Bolívar) y `#calle=-1364,1746,0&en=pie` (Jardín Botánico).

## Piezas

Prefijo `flo_`. Archivo `public/arte/piezas/flora.glb`. Programa en `piezas/flora/`. Origen en el piso, al centro del tronco. El tronco baja 40 cm más, para que la raíz no flote en una pendiente.

**Tanda A. Los de la calle**

| Pieza | Alto | Lo que lo hace |
|---|---|---|
| `flo_urapan_1`, `flo_urapan_2` | 12 m | Tronco gris con surcos, copa abierta y hoja menuda. Uno redondo y otro cargado hacia un lado |
| `flo_caucho` | 9 m | Copa ancha y oscura, hoja gruesa que brilla, raíces que salen del piso |
| `flo_nogal` | 13 m | El árbol insignia de la ciudad. Hoja larga en abanico y tronco derecho |
| `flo_sietecueros` | 5 m | Morado y fucsia al tiempo, con corteza que se pela |
| `flo_chicala` | 5 m | Racimos amarillos y alfombra de flores en el piso |
| `flo_falso_pimiento` | 6 m | Ramas que cuelgan como cortina, con bolitas rojas |
| `flo_cerezo` | 5 m | De antejardín, con copa clara |

**Tanda B. El cerro y la sabana**

| Pieza | Alto | Lo que lo hace |
|---|---|---|
| `flo_eucalipto_1`, `flo_eucalipto_2` | 20 m | Tronco pálido con tiras de corteza colgando. Copa alta y rala, por la que se ve el cielo |
| `flo_pino` | 16 m | Oscuro, con ramas secas abajo |
| `flo_cipres` | 14 m | De cerca viva, cerrado hasta el piso |
| `flo_sauce` | 9 m | Al borde del agua, con las ramas caídas |
| `flo_acacia` | 10 m | Copa en capas y flor amarilla pálida |
| `flo_palma_cera` | 18 m | Tronco blanco con anillos, muy delgado, y penacho pequeño arriba |
| `flo_palma_yuca` | 4 m | De separador, con varios troncos |

**Tanda C. Lo bajo**

| Pieza | Medida | Lo que lo hace |
|---|---|---|
| `flo_frailejon_1`, `_2`, `_3` | 0,6, 1,4 y 2,4 m | Hoja de terciopelo plateado y falda de hojas secas en el tronco |
| `flo_chusque` | 3 m | Bambú de montaña que se arquea sobre el sendero |
| `flo_helecho` | 1,2 m | De quebrada |
| `flo_junco` | 1,5 × 1,5 m, 2 m de alto | De humedal. Se repite junto a sí mismo |
| `flo_buchon` | 1,5 × 1,5 m | Flota sobre el agua, con flor lila |
| `flo_seto` | tramo de 1,5 m | Podado, para antejardín y separador |
| `flo_hortensia`, `flo_agapanto`, `flo_novio` | 0,6 a 1,0 m | Las matas de los antejardines |
| `flo_raices` | 1,8 × 1,8 m | Andén roto y levantado por una raíz |

## Lo que cambia del contrato

| Punto | Regla |
|---|---|
| Triángulos | Árbol: hasta **10.000** y **600** la sencilla. Mata o frailejón: 2.500 y 200. La sencilla es la que manda: se ven cientos a la vez |
| Hojas | Material `hoja`. Las del taller (`mata`) tienen un solo pliegue y de cerca parecen papel. Haz tu propia ramita, con cuatro a siete hojas que nacen de un tallo, y reparte ramitas |
| Copa | Por masas, con huecos por donde pasa el cielo. Nunca una bola |
| Tronco | Con carácter: se tuerce, se abre, tiene cicatriz de poda. De 12 lados o más hasta los 2 m de alto |
| Luz | Hojas claras arriba y afuera, oscuras adentro. La normal de cada hoja sale del centro de su masa |
| Color | El verde de Bogotá es oscuro y un poco azulado, con hoja nueva amarillenta. Ninguna especie comparte tono con otra |
| Flores | Pocas y juntas. En el sietecueros y el chicalá sí cubren media copa |

El viento, la distancia y la siembra los pone Dirección.

## La muestra

Un andén de 20 m con tres árboles distintos, una persona de 1,72 m debajo y sol de lado. Además, cada especie en silueta contra el cielo: se debe saber cuál es sin color.

**Primera subida:** `flo_urapan_1`, `flo_sietecueros` y `flo_eucalipto_1`, completas y sencillas.
