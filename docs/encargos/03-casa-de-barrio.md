# Encargo 3. La casa de barrio

**Meta:** que caminar por Patio Bonito, el Quiroga o el Lucero se sienta como caminar por allá: rejas distintas en cada casa, el segundo piso volado sobre el andén, la tienda abierta y la terraza con varillas esperando el otro piso.

Es el encargo más grande por efecto. De los 40.000 edificios de la ciudad, **29.000 son de estos** y hoy ninguno tiene piezas.

Mira cómo están hoy: `#calle=-1951,221,0&en=pie` (popular), `#calle=-823,-646,0&en=pie` (casa) y `#calle=-1428,-1473,0&en=pie` (ladera).

## Qué la hace bogotana

La casa la levanta la familia por partes. Cada piso es de otra época y se nota: enchape abajo, pañete en el segundo, bloque a la vista en el tercero. Lo que cambia de una casa a la siguiente es la **reja**, el **color de la lámina** y lo que hay en la **terraza**.

Mira fotos de fachadas de Kennedy, Bosa, Patio Bonito, el Restrepo, el Quiroga y Ciudad Bolívar. Cuenta cuántos diseños de reja hay en una sola cuadra.

## Piezas

Prefijo `bar_`. Archivo `public/arte/piezas/barrio.glb`. Programa en `piezas/barrio/`.

**Tanda A. Los vanos**

| Pieza | Vano | Lo que la hace |
|---|---|---|
| `bar_ventana` | 1,5 × 1,2 m | Marco de lámina doblada, dos hojas y basculante arriba |
| `bar_ventana_corrediza` | 1,5 × 1,2 m | Aluminio, riel y una hoja corrida |
| `bar_ventana_larga` | 2,4 × 1,2 m | Tres cuerpos, para la sala |
| `bar_reja_rombos`, `bar_reja_volutas`, `bar_reja_sol` | 1,5 × 1,2 m | Se montan sobre las dos primeras. Platina y varilla, con soldadura a la vista |
| `bar_reja_volada` | 1,5 × 1,2 m | De barriga, con materas en tarros y latas |
| `bar_reja_larga` | 2,4 × 1,2 m | Para la ventana larga |
| `bar_puerta` | 0,95 × 2,35 m | Lámina con figura geométrica, montante de vidrio, chapa y buzón |
| `bar_puerta_reja` | 0,95 × 2,35 m | La misma casa con reja por fuera |
| `bar_garaje` | 2,7 × 2,35 m | Cuatro hojas plegables, con puerta chiquita en una |

**Tanda B. El primer piso, a un metro del peatón**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `bar_tienda` | 2,4 × 2,5 m | La tienda abierta: mostrador, reja con ventanilla, nevera, estantes llenos, bolsas colgadas y bombillo. Es la pieza más importante del encargo |
| `bar_persiana` | 2,4 × 2,5 m | Cortina metálica cerrada, con candados y golpes |
| `bar_zocalo` | 1,5 × 0,9 m | Enchape con guardaescoba y piezas caídas |
| `bar_umbral` | 1,2 m | Dos peldaños y una rampa casera sobre el andén |
| `bar_contadores` | 0,9 × 1,2 m | Cajas de luz, agua y gas, con sus tubos |
| `bar_toldo` | 2,4 m | Toldo de lona sobre la tienda |

**Tanda C. Pisos altos y terraza**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `bar_losa` | tramo de 1,5 m | Canto de la placa volada, con goterón |
| `bar_balcon` | 2,4 × 0,8 m | Baranda de lámina con figura |
| `bar_antepecho`, `bar_calado` | 1,5 × 0,9 m | Remate de terraza, macizo y en bloque calado |
| `bar_varillas` | 0,3 × 0,3 m, hasta 1,4 m | Columna a medio hacer, con varillas dobladas y una botella encima |
| `bar_tanque` | 0,9 m de diámetro | Tanque plástico sobre su base |
| `bar_ropa` | 3,0 m | Cuerda con ropa que cuelga con peso, prendas de una familia |
| `bar_lavadero` | 1,4 m | Alberca y lavadero de concreto |
| `bar_cubierta` | 3,0 × 2,4 m | Teja de zinc sobre parales |
| `bar_antena`, `bar_acometida` | — | Antena vieja y mástil por donde entran los cables |
| `bar_bajante` | 2,8 m | Tubo de aguas lluvias, repetible |
| `bar_caracol` | sube 2,8 m | Escalera metálica por fuera |

**Tanda D. La ladera**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `bar_muro_tabla`, `bar_muro_zinc` | 1,5 × 2,4 m | Pared de tabla y de lámina reutilizada |
| `bar_llantas` | 3,0 × 1,0 m | Muro de contención con llantas y matas |
| `bar_peldanos` | 1,5 m de ancho, 5 peldaños de 17 × 30 cm | Escalera pública, encaja consigo misma |
| `bar_pasamanos` | 1,5 m | Tubo pintado, acompaña la escalera |

## Lo que cambia del contrato

El [contrato general](../produccion.md#contrato-de-una-pieza-modelada) manda. Aquí además:

| Punto | Regla |
|---|---|
| Triángulos | Ventana, puerta o reja: hasta 4.000 la completa y **350 la sencilla**. Tienda: 12.000 y 1.500. Hay muchas más por cuadra que en el Centro |
| Color | Lámina y rejas en `pintada`: se tiñen por casa. El enchape va en `enchape`, claro, para que también se pueda teñir |
| Muros | Los pone el generador, en `ladrillo`, `bloque`, `panete` o `enchape`. No los modeles |
| Letras | Ninguna. El aviso de la tienda lo pone Dirección |

## La muestra

`piezas/barrio/muestra.py` arma **tres casas seguidas y distintas** de 6 m de frente: una de dos pisos bien terminada, una de tres con el último en bloque y una tienda de esquina. Con andén, una persona de 1,72 m y sol de lado. Si las tres se parecen, falta variedad.

**Primera subida:** `bar_ventana`, las tres rejas y `bar_puerta`, en la muestra.
