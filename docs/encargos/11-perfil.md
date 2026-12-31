# Encargo 11. El perfil de la ciudad

**Meta:** las torres que se ven desde todas partes. Con Monserrate al fondo y el sol de la tarde encima, el perfil del Centro tiene que ser una postal, y también aguantar que uno entre por la puerta giratoria.

Hoy las cinco torres propias son volúmenes sencillos. Mira `#calle=289,647,180&en=pie` (Colpatria) y `#calle=694,2185,210&en=pie` (Avenida Chile).

## Tanda A. La caja de herramientas

Prefijo `per_`. Archivo `public/arte/piezas/perfil.glb`. Programa en `piezas/perfil/`. Módulo de 3,0 m de ancho por 3,4 m de piso a piso. Sirve para unos 180 edificios.

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `per_cortina` | 3,0 × 3,4 m | Vidrio con perfiles de aluminio, losa detrás y una hoja abierta de cada tantas |
| `per_franja` | 3,0 × 3,4 m | De los setenta: antepecho de concreto y ventana corrida |
| `per_reticula` | 3,0 × 3,4 m | Marco hondo de concreto, con 60 cm de sombra |
| `per_parasol` | 3,0 × 3,4 m | Aletas verticales sobre el vidrio |
| `per_ladrillo` | 3,0 × 3,4 m | Machón de ladrillo y ventana alta. La versión bogotana de la torre |
| `per_esquina` | 0,6 × 3,4 m | Una por cada sistema: `per_esquina_cortina`, `per_esquina_franja`, `per_esquina_reticula` |
| `per_vestibulo` | 6,0 × 6,8 m | Doble altura: puerta giratoria, recepción de piedra, matas y lámpara |
| `per_marquesina` | 6,0 × 2,4 m | Losa delgada con luces por debajo |
| `per_parqueadero` | 6,0 × 3,4 m | Rampa, talanquera y caseta |
| `per_plazoleta` | 6,0 × 3,0 m | Jardinera de concreto con banca |

## Tanda B. La azotea

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `per_antepecho` | tramo de 3,0 m | Remate con riel |
| `per_maquinas` | 6,0 × 4,5 × 3,5 m | Cuarto de ascensores con rejillas |
| `per_enfriador` | 2,4 × 2,4 m | Torre de enfriamiento con aspas |
| `per_antena` | 12 m | Mástil con parábolas y luz roja en la punta |
| `per_gondola` | 3,0 m | Brazo y canasta de limpiar vidrios |
| `per_valla` | 9,0 × 4,0 m | Estructura con cara lisa. El aviso lo pone Dirección |

## Tanda C. Cinco torres propias

Se trabajan como los [hitos](06-hitos.md): ritmo en las notas, tramos repetibles y replanteo en `piezas/perfil/montaje.py`. Un archivo por torre.

| # | Torre | Archivo y prefijo | Planta y alto | Lo que no puede faltar |
|---|---|---|---|---|
| 1 | Colpatria | `colpatria.glb`, `col_` | 43 × 43 × 163 m | Costillas claras de arriba abajo, base ancha, mirador en la cima y la fachada que se ilumina de noche |
| 2 | Avianca | `avianca.glb`, `avi_` | 38 × 38 × 134 m | Prisma oscuro, cuatro columnas de concreto en las esquinas y cuerpo que no toca el piso |
| 3 | BD Bacatá | `bacata.glb`, `bac_` | 51 × 46 × 177 m | Volúmenes de alturas distintas, vidrio y balcones a medio habitar |
| 4 | Atrio | `atrio.glb`, `atr_` | 46 × 46 × 166 m | Estructura blanca por fuera, en diagonal, y la plaza hundida debajo |
| 5 | Avenida Chile | `chile.glb`, `chi_` | 54 × 54 × 74 m | Torres de ladrillo y vidrio de los ochenta sobre una base de locales |

Las medidas son las del mundo. Están en `datos/lugares.json`, con `planta` y `giro`.

## Lo que cambia del contrato

| Punto | Regla |
|---|---|
| Triángulos | Tramo de fachada: hasta 2.500 y **60 la sencilla**. Se repite miles de veces. Vestíbulo: 9.000 y 900 |
| Torre completa | En sencillas, menos de 45.000 |
| Tres distancias | De lejos, silueta y ritmo. A media cuadra, sombra entre pisos. En la puerta, tornillos y huellas en el vidrio |
| Vidrio | Material `vidrio`. Refleja y se prende solo por cuarto: no le pintes luz |
| Uso | Chorreado de lluvia bajo cada antepecho, un vidrio cambiado de otro tono, silicona vieja |
| Marcas | Ninguna, tampoco en la cima |

## La muestra

Una torre de ocho pisos con vestíbulo y azotea que use tres sistemas distintos, desde la puerta y desde 300 m.

**Primera subida:** `per_franja`, `per_reticula`, `per_vestibulo` y el ritmo de la Colpatria.
