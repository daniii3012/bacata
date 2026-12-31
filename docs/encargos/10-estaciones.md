# Encargo 10. Las estaciones

**Meta:** el lugar por donde pasa todo el mundo. Esperar el bus con la puerta de vidrio empañada, subir al andén del metro y ver los cerros, salir del portal con la lluvia sonando en la lámina.

Son 38 estaciones de bus, 10 de metro, 4 del cable y 9 portales. Hoy están hechas por código, con cajas de vidrio.

Míralas en `#calle=-26,280,255&en=pie` (San Victorino), `#calle=30,1327,180&en=pie` (Calle 45), `#calle=-395,-116,180&en=pie` (metro) y `#calle=-1874,-1918,210&en=pie` (cable).

## Piezas

Prefijo `est_`. Archivo `public/arte/piezas/estaciones.glb`. Programa en `piezas/estaciones/`.

**Tanda A. La estación de bus.** Dos vagones de 28 m con 6 m entre ellos. El piso va a 0,95 m de la calle, el ancho es de 4,8 m y el techo está entre 3,9 y 4,7 m.

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `est_vagon` | tramo de 3,5 m | Piso de lámina con antideslizante, columna, techo a dos aguas con canal y lámpara larga |
| `est_vagon_puerta` | 3,5 m | Puertas corredizas de vidrio a los dos lados, con su riel y su franja |
| `est_vagon_vidrio` | 3,5 m | Panel fijo de vidrio con marco, rayado y con calcomanías sin letras |
| `est_vagon_cabo` | 4,8 m | El cierre del extremo |
| `est_taquilla` | 2,4 × 2,2 m | Cabina con vidrio, monedas y persona adentro en sombra |
| `est_torniquetes` | 3,0 m | Tres pasos con brazo y validador que alumbra |
| `est_puente_vagon` | 6,0 m | Pasarela entre los dos vagones |
| `est_rampa` | tramo de 3,0 m | Con baranda doble y piso ranurado |
| `est_totem` | 0,5 × 5 m | Torre con cara lisa. El nombre lo pone Dirección |

**Tanda B. El portal.** Naves largas sobre andenes de 3,6 m, con 10 m de alto.

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `est_nave` | tramo de 12 × 24 m | Cubierta curva sobre cerchas, con franjas de teja traslúcida |
| `est_nave_cabo` | 24 m | Cierre de la nave, con la cercha a la vista |
| `est_columna` | 6 m | Tubo que se abre en ramas para recibir la cercha |
| `est_anden_portal` | tramo de 6,0 m | Plataforma con borde amarillo y baranda para hacer fila |
| `est_reloj` | 1,6 m | Reloj y tablero de llegadas, apagado de día y prendido de noche |

**Tanda C. El metro.** Andén de 96 m, en tramos de 12 m, a los dos lados del viaducto. El piso del andén va 1,12 m sobre la losa y ocupa de 4,7 a 8,5 m desde el eje.

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `est_metro_anden` | tramo de 12 m | Piso claro, franja amarilla y banca |
| `est_metro_puertas` | 12 m | Puertas de andén de media altura, de vidrio |
| `est_metro_fachada` | 12 m | Muro bajo, vidrio y quiebrasol hacia la calle |
| `est_metro_cubierta` | 12 m | Techo que cubre los dos andenes y deja una raya de cielo sobre las vías |
| `est_metro_escalera` | sube 4,2 m | Fija y eléctrica, una al lado de la otra. Se apila |
| `est_metro_cabo` | 17 m | Cierre de los extremos |

**Tanda D. El cable.**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `est_cable_techo` | 35 × 28 m | Cáscara liviana sobre patas, con la boca por donde entran las cabinas |
| `est_cable_rueda` | 5 m de diámetro | La polea grande con su motor, a la vista del pasajero |
| `est_cable_pilona` | 22 m | Torre con escalera, brazo y poleas |

## Lo que cambia del contrato

| Punto | Regla |
|---|---|
| Triángulos | Tramo: hasta 7.500 y 700 la sencilla. **Una estación de bus completa en sencillas, menos de 15.000** |
| Se camina | Pisos planos y parejos entre tramos: la gente va a entrar. Deja en las notas la cota de cada piso |
| Uso | Nada está nuevo. Piso gastado frente a las puertas, manos marcadas en el vidrio, óxido en la base de las columnas |
| Colores | Rojo y crema en los buses, blanco y azul grisáceo en el metro. Con `esmalte`, para poder teñirlos |
| Marcas y letras | Ninguna. Tableros, mapas y nombres van lisos |
| Noche | Las lámparas llevan material `luz`. Una estación encendida bajo la lluvia es de las fotos más bogotanas que hay |

El replanteo de cada tipo va en `piezas/estaciones/montaje.py`, con el formato del Centro: nombre, x, salida, altura y giro.

## La muestra

Una estación de bus completa con cuatro personas adentro, vista desde el andén de enfrente. De día y de noche.

**Primera subida:** `est_vagon`, `est_vagon_puerta` y `est_torniquetes`, en la muestra.
