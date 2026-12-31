# Encargo 1. Vehículos con detalle real

**Meta:** que alguien que vive en Bogotá diga qué carro es sin leer el nombre, y que nadie lo llame caricatura.

Hoy los carros tienen buenas medidas, pero se ven blandos y de juguete. Hay que rehacerlos mucho más cerca de su contraparte real, con el acabado pintado de este mundo.

## Qué está mal hoy

Ábrelos en la vitrina con [`#vitrina=compacto&quieto=1`](http://localhost:5231/#vitrina=compacto&quieto=1) y compáralos con fotos del carro real:

| Se ve | Debería verse |
|---|---|
| Carrocería como de jabón: todo redondeado con el mismo radio | Planos tensos, aristas con radio propio y líneas de carácter que cortan la luz |
| Filo dentado donde el parabrisas se encuentra con la puerta | Paral limpio, con su empaque negro |
| Juntas de puerta y capó como rayas de tinta, unas más gruesas que otras | Ranura pareja de 4 a 5 mm, con fondo, que sigue la forma |
| Rayas sueltas en el guardabarros | Uniones que empiezan y terminan en otra pieza |
| Farolas planas con dos bolitas pegadas | Vidrio con fondo: reflector, bisel, direccional aparte y borde |
| Trompas casi iguales entre carros distintos | La cara de cada carro: parrilla, bóxer, entradas de aire y exploradoras propias |
| Vidrios sin borde | Empaque negro, bocel, película sombreada arriba y espesor en el canto |
| Rines sencillos | Rin del modelo, con tuercas, disco y mordaza detrás, y llanta con labrado y hombro |
| Costado liso abajo | Estribo, bocel, guardapolvo y paso de rueda con fondo oscuro |

## Vehículos y referencia

Usa una sola referencia por vehículo y no la mezcles. Busca en la ficha del fabricante largo, ancho, alto, distancia entre ejes y medida de llanta, y anota la fuente en tus notas.

| Orden | Archivo | Referencia sugerida | Lo que no puede faltar |
|---|---|---|---|
| 1 | `zapatico` | Hyundai Atos Prime, en versión taxi | Techo alto, farolas redondeadas, placa pintada en puertas y techo, amarillo gastado |
| 2 | `sedan` | Renault Logan de segunda generación | Baúl alto y cuadrado, cintura recta |
| 3 | `compacto` | Kia Picanto o Chevrolet Spark GT: escoge uno | Cola corta, stops verticales, manija trasera si le corresponde |
| 4 | `campero` | Renault Duster | Guardabarros marcados, rieles, plástico negro abajo |
| 5 | `familiar` | Pídela a quien te pasó el encargo | Siete puestos, gris oscuro. Hay una sola en la ciudad |
| 6 | `ye` | Tesla Model Y | Trompa cerrada, techo de vidrio, manijas al ras |
| 7 | `moto`, `motociclista`, `domicilio` | Moto de trabajo de 100 a 125 cm³ | Motor con aletas, cadena, guayas, exosto, posapiés |
| 8 | `amigo` | Renault 4 | Lámina plana, bisagras a la vista, parrilla ancha |
| 9 | `zonal` y `buseta` | Buseta de los noventa y bus azul del SITP | Tablas de ruta, registros, tornillería, puertas plegables |

Después siguen los que faltan: bicitaxi, carreta de reciclaje, carrito de tintos, camión de la basura, chiva, willys y camioncito de trasteos.

**No se tocan** `articulado`, `biarticulado`, `electrico`, `dual` ni `metro`, ni el programa `simulador.ts`.

## Libertad y límites

**Puedes cambiar el método.** El taller de hoy talla volúmenes con fórmulas y de ahí sale parte de lo blando. Si con superficies de subdivisión en Blender, o de otra forma, queda mejor, hazlo. Lo que no cambia:

- **El archivo de salida:** el formato de [`src/vehiculos/formato.ts`](../../src/vehiculos/formato.ts). `hornear()`, en `herramientas/vehiculos/malla.ts`, recibe las mallas, calcula la sombra de los rincones, saca los tres niveles y empaca.
- **Que se pueda volver a hacer:** el programa que lo genera va en `herramientas/vehiculos/` y sale igual cada vez.
- **Los nombres** de los archivos y lo que exporta `src/vehiculos/`. Las calles ya los usan.

| Punto | Regla |
|---|---|
| Medidas | Metros reales, con error de menos de 2 cm |
| Orientación | Mira hacia −Z, con Y arriba. El cero de Z es la trompa |
| Triángulos | Hasta 120.000 de cerca, 6.000 a media distancia y 700 al fondo |
| Peso | Hasta 4,2 MB por archivo |
| Color | La lata usa el acabado `propia`, para que cada copia salga de otro color |
| Luces | Farola, stop, reversa y direccional son piezas aparte con su acabado: se prenden solas |
| Interior | Sillas, timón, tablero, puertas por dentro y espejo. Se ve al manejar y a través del vidrio |
| Llantas | Pieza aparte, con su centro. Giran y se orientan |
| Placa | Amarilla para particulares y blanca para servicio público |

## Estilo

La **forma es real** y el **acabado es pintado**. Nada de deformar para que se vea simpático.

- La materia vive en `src/vehiculos/materia.ts`: pincelada suave, sombra con color y polvo de la calle. Puedes mejorarla, siempre que los buses sigan viéndose bien.
- El desgaste va donde toca: bómper, estribo, manijas y filo del capó.
- Dos carros iguales no salen iguales: color, mugre y placa cambian solos.

## Cómo se hornea y se mira

```bash
BORRADOR=1 node herramientas/vehiculos/autos.ts zapatico
```

```bash
node herramientas/vehiculos/autos.ts zapatico
```

Con `BORRADOR=1` sale en segundos y sirve para probar formas. El final tarda entre 25 y 40 segundos.

| Dirección | Qué muestra |
|---|---|
| `#vitrina=zapatico&quieto=1` | Un vehículo quieto |
| `#vitrina&fila=zapatico,sedan,campero&quieto=1` | Varios lado a lado |
| `&hora=noche` o `&hora=atardecer` | Las luces y los reflejos |
| `&timon=0.4` | Las llantas giradas |

## Primera entrega

**Solo el `zapatico`, terminado del todo.** Con estas capturas:

1. Tres cuartos de frente y tres cuartos de atrás, de día.
2. De lado, a la altura de la puerta.
3. Farola y rin, a menos de un metro.
4. Por la ventana del conductor.
5. De noche con luces.
6. En la calle, entre los demás: `#calle=556,1162,23&en=pie`.

Pasa cuando se reconoce sin leer el nombre, ningún filo sale dentado y aguanta mirarse a un metro.
