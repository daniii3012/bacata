# Encargo 2. Piezas del Centro republicano

**Meta:** que caminar por la Séptima y la Plaza de Bolívar se sienta como estar entre edificios de verdad: piedra tallada, sombra bajo las cornisas, balcones de hierro y ventanas con fondo.

La familia colonial ya existe y es el nivel de referencia. Mírala en `#calle=296,-62,90&en=pie`, y su programa en [`piezas/colonial/fachada.py`](../../piezas/colonial/fachada.py). Falta la republicana: hoy esas fachadas salen de un relieve sencillo.

Tú haces las piezas. Dirección las coloca en la ciudad.

## Qué es lo republicano bogotano

De finales del siglo XIX a los años treinta. Tres partes que siempre se leen: **zócalo** de piedra, **cuerpo** con ventanas en ritmo y **remate** con cornisa, ático o mansarda. Influencia francesa e italiana hecha con manos de aquí: piedra arenisca amarilla, ladrillo, pañete ocre y hierro forjado.

Mira fotos del Palacio Liévano, el Teatro Colón, el Capitolio, la avenida Jiménez y la carrera Séptima entre calles 10 y 24. De ahí salen perfiles, proporciones y ritmo.

## Piezas

Todas llevan el prefijo `rep_`, para no chocar con las que ya existen.

**Primera tanda**

| Pieza | Medida del vano o tramo | Lo que la hace |
|---|---|---|
| `rep_ventana_fronton` | 1,2 × 2,2 m | Frontón triangular sobre ménsulas, jambas molduradas, dos hojas y montante |
| `rep_ventana_arco` | 1,2 × 2,3 m | Medio punto con clave tallada |
| `rep_ventana_recta` | 1,2 × 2,1 m | Dintel con cornisa corta y antepecho |
| `rep_puerta_balcon` | 1,2 × 2,7 m | Dos hojas con vidrio abajo y arriba |
| `rep_balcon` | 1,8 m de frente, 0,55 m de fondo | Losa sobre ménsulas y baranda de hierro forjado con centro distinto |
| `rep_balcon_tramo` | 3,0 m | Tramo repetible de balcón corrido |
| `rep_zocalo` | 1,5 × 0,9 m | Sillares con junta hundida y una reja de ventilación |
| `rep_cornisa` | 3,0 m | Capas, dentículos y ménsulas. Es la pieza que más sombra da |
| `rep_cornisa_esquina` | — | Cierra dos tramos a 90° |
| `rep_imposta` | 3,0 m | La línea que separa pisos |

**Segunda tanda**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `rep_portada` | 2,2 × 3,2 m de vano | Portón de madera tallada entre pilastras, con escudo sin emblema |
| `rep_vitrina` | 2,4 × 2,8 m | Local de comercio con montante de vidrio y persiana enrollable |
| `rep_pilastra_base`, `rep_pilastra_fuste`, `rep_pilastra_capitel` | Ancho 0,6 m; el fuste mide 1,0 m y se repite | Capitel de hojas |
| `rep_almohadillado` | 1,5 × 1,75 m | Muro de sillares para el primer piso |
| `rep_balaustrada` | 1,5 m | Remate de azotea |
| `rep_atico`, `rep_fronton` | 3,0 m | Remates del centro de la fachada |
| `rep_copa` | 0,9 m de alto | Copa de piedra sobre las esquinas |
| `rep_mansarda`, `rep_buhardilla` | 3,0 m | Techo inclinado de lámina con ventana |
| `rep_cupulin` | 3,0 m de diámetro | Remate de esquina en chaflán |
| `rep_marquesina` | 3,0 m | Hierro y vidrio sobre una entrada |
| `rep_farol`, `rep_reloj` | — | De pared |

**Tercera tanda, en `centro.glb`:** los tramos propios de tres lugares, con el prefijo `cen_`: Palacio Liévano (galería de arcos, mansarda y pabellones), Teatro Colón (portada y remate) y Capitolio (columnata y patio). Medidas en `datos/lugares.json`. Antes de esta tanda, espera respuesta.

## Contrato

El [contrato general](../produccion.md#contrato-de-una-pieza-modelada) manda. Lo que cambia o conviene tener a la mano:

| Punto | Regla |
|---|---|
| Programa | `piezas/republicana/fachada.py`, con el taller de `piezas/taller.py`. El taller es de todos: si le falta algo, haz la función en tu carpeta y propónla en tus notas |
| Archivo | `public/arte/piezas/republicana.glb`, un solo archivo de hasta 5 MB |
| Ritmo | Módulo de 3,0 m y pisos de 3,5 m. Así los arma el generador |
| Origen | Abajo y al centro del vano, sobre el plano del muro. En tramos, al centro del tramo |
| Tramos | Encajan sin hueco ni salto al repetirse |
| Vano | En ventanas y puertas, `{'datos': {'vano': [ancho, alto]}}` |
| Triángulos | Hasta 7.500 la completa y 1.500 la sencilla. La sencilla conserva la silueta y la sombra grande |
| Cantos | Biselados, y gastados donde la gente toca o el agua cae |
| Color | La madera `pintada` y el `panete` se tiñen por edificio: déjalos claros. Piedra y hierro llevan su propio color |
| Vidrio | Material `vidrio`: el interior falso y la luz de noche salen solos |

## Cómo se hornea y se mira

```bash
blender -b -P piezas/republicana/fachada.py
```

Haz también `piezas/republicana/muestra.py`: arma con tus piezas una fachada de cinco módulos y tres pisos, con una persona de 1,72 m al lado, y la dibuja con sol de lado. Esa imagen es la que dice si la familia funciona junta.

## Primera entrega

**`rep_ventana_fronton`, `rep_balcon` y un tramo de `rep_cornisa`, terminados.** Con estas capturas:

1. Cada pieza de frente, a 45° y a contraluz.
2. Un detalle a menos de un metro.
3. La completa junto a la sencilla.
4. Las tres montadas sobre un muro de dos módulos, con la persona al lado.

Pasa cuando aguantan junto a las coloniales sin verse más pobres, y cuando a diez metros la sombra de la cornisa ya dice que es el Centro.
