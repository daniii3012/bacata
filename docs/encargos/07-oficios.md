# Encargo 7. Los oficios de la calle

**Meta:** que la calle esté ocupada. El tinto, la fruta picada, la arepa, el lustrabotas, el reciclador. Bogotá se reconoce tanto por sus carritos como por sus edificios.

## Qué ya existe

Bancas, canecas, bolardos, postes, faroles, paradero y semáforos ya están, hechos por código. Las piezas pequeñas del Chorro (guacales, bicicleta, canasto) están en [`piezas/calle/menudo.py`](../../piezas/calle/menudo.py). No las repitas.

## Piezas

Prefijo `ofi_`. Archivo `public/arte/piezas/oficios.glb`. Programa en `piezas/oficios/`. Origen en el piso, al centro. Miran al cliente, hacia −Y en Blender.

**Tanda A. Los carritos**

| Pieza | Tamaño | Lo que la hace |
|---|---|---|
| `ofi_tintos` | 0,9 × 0,5 m | Carrito de termos, vasos, cigarrillos sueltos y paraguas amarrado |
| `ofi_frutas` | 1,8 × 0,9 m | Mango, piña y sandía picados en vaso, vitrina de vidrio y sombrilla grande |
| `ofi_arepas` | 1,2 × 0,8 m | Parrilla con carbón encendido, arepas y mazorcas. De noche alumbra |
| `ofi_obleas` | 0,9 × 0,6 m | Canasto, frascos de arequipe y mora |
| `ofi_jugos` | 1,2 × 0,7 m | Naranjas apiladas y exprimidor de palanca |
| `ofi_dulces` | 0,8 × 0,5 m | Chaza de dulces, papas en paquete y minutos |
| `ofi_perros` | 2,0 × 1,0 m | Carro de perros y hamburguesas, con plancha, salsas y bombillo |

**Tanda B. Los puestos**

| Pieza | Tamaño | Lo que la hace |
|---|---|---|
| `ofi_flores` | 2,0 × 1,2 m | Baldes con rosas, cartuchos, girasoles y pompones |
| `ofi_periodicos` | 1,6 × 0,8 m | Caseta metálica con revistas colgadas |
| `ofi_plastico` | 1,8 × 1,2 m | Tela en el piso con gafas, gorras y medias |
| `ofi_libros` | 2,4 × 0,8 m | Mesón de libros usados |
| `ofi_lustrabotas` | 0,9 × 0,9 m | Silla alta con toldo, cajón y cepillos |
| `ofi_verdulero` | 2,2 × 1,1 m | Zorra de madera con papa, plátano, aguacate y pesa colgada |
| `ofi_carpa` | 3,0 × 3,0 m | Carpa de mercado campesino, con mesa |

**Tanda C. Los que se mueven y lo que queda**

| Pieza | Tamaño | Lo que la hace |
|---|---|---|
| `ofi_reciclaje` | 2,4 × 1,2 m | Carreta de reciclador, cargada de cartón, plástico y chatarra |
| `ofi_bultos` | 1,5 × 1,0 m | Bultos de papa y cebolla recién descargados |
| `ofi_basura` | 1,2 × 0,8 m | Bolsas en el andén la noche del camión |
| `ofi_guacales` | 1,0 × 1,0 m | Pila alta de plaza de mercado |
| `ofi_silla` | — | Silla plástica. Un color por copia |
| `ofi_mesa` | 0,8 × 0,8 m | Mesa de tienda con envases |
| `ofi_sombrilla` | 2,4 m | De colores, cerrada y abierta: `ofi_sombrilla` y `ofi_sombrilla_cerrada` |

## Lo que cambia del contrato

| Punto | Regla |
|---|---|
| Triángulos | Carrito: hasta 9.000 y 900 la sencilla. Objeto suelto: 2.000 y 200 |
| Color | Aquí sí va color fuerte: es lo que resalta sobre el ladrillo. Lona y toldo en `tela`, con su color propio |
| Marcas | Ninguna. Paquetes y envases con dibujos inventados, sin letras |
| Comida | Que dé hambre: brillo en la fruta y borde tostado en la arepa |
| Ruedas y mangos | Que se entienda cómo se empuja |

## La muestra

Una esquina con cinco puestos, tres personas y el piso de laja. De día y de noche.

**Primera subida:** `ofi_tintos`, `ofi_frutas` y `ofi_arepas`, en la muestra.
