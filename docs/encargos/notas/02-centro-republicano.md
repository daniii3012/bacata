**Estado:** para revisar

**Última entrega:** ventana con frontón, balcón y un tramo de cornisa, cada uno en dos niveles. El resto queda pendiente de aprobación.

**Dudas:**

1. ¿Tomamos los 70 cm de vuelo de la cornisa como medida de la familia? Propongo conservarlos. Desde el andén se distinguen la hilera de dentículos y la sombra de las ménsulas incluso a diez metros del muro.

## Primera entrega del Centro republicano

### En la ciudad

Prueba temporal en el Chorro, junto a las fachadas coloniales. La cámara está a 1,61 m del suelo y a 10 m del muro. El mapa y la colocación definitiva quedan en manos de Dirección.

| Día | Noche |
| --- | --- |
| ![Ventanas y tres tramos seguidos de cornisa al sol](02-centro-republicano/chorro-dia.jpg) | ![La baranda se recorta contra el cuarto iluminado](02-centro-republicano/chorro-noche.jpg) |

### Piezas y montaje

El [archivo de la familia](../../../public/arte/piezas/republicana.glb) pesa 982 176 bytes. La [fuente de Blender](../../../piezas/republicana/republicana.blend) deja las partes separadas en dos colecciones. Cada conjunto tiene su origen al centro, en el plano del muro.

| Pieza | Medida y anclaje | Triángulos en `_a` | Triángulos en `_b` |
| --- | --- | ---: | ---: |
| `rep_ventana_fronton` | Vano de 1,20 × 2,20 m. Origen en la base del vano | 4.320 | 642 |
| `rep_balcon` | 1,80 × 0,55 m. Origen a la altura de la cara pisable de la losa | 7.080 | 1.366 |
| `rep_cornisa` | Tramo de 3 m. Origen en el borde inferior, con 0,70 m de vuelo | 4.632 | 536 |

- **Ventana.** Las dos hojas y el montante comparten un vidrio a 15,5 cm detrás del plano del muro. El rombo y los travesaños se conservan a distancia. El edificio da color a la madera pintada y al pañete del tímpano.
- **Balcón.** La moldura de la losa vuelve por los costados. La baranda tiene cuatro paños de volutas y un óvalo con flor y botón color bronce. Abrí la separación entre las ménsulas para dejar libre el frontón del piso inferior.
- **Cornisa.** Cada tramo lleva cuatro ménsulas a 75 cm entre ejes y veinte dentículos a 15 cm. El perfil llega a ambos cortes sin redondear la junta. Se comprobaron los vértices de los extremos en ambos niveles, incluidos el color y las normales.

### A escala

El muro de dos módulos y la fachada de cinco usan pisos de 3,50 m y una persona de 1,72 m del elenco de la ciudad. El vano arranca 48,5 cm sobre cada piso. En la prueba, la losa queda 16,9 cm por debajo de ese arranque. Esta combinación sirve para revisar los vuelos mientras se aprueba la primera entrega.

| Dos módulos desde el andén | Cinco módulos y tres pisos con sol lateral |
| --- | --- |
| ![Dos módulos con un balcón y dos tramos de cornisa](02-centro-republicano/muro.jpg) | ![Ritmo de la fachada en tres pisos](02-centro-republicano/fachada.jpg) |

### Vistas del taller

Las imágenes de Blender se hicieron con el mismo GLB. El vidrio usa un reflejo de muestra. Las dos capturas del Chorro muestran los interiores y el encendido del motor.

| Pieza | Frente | 45° | Contraluz |
| --- | --- | --- | --- |
| Ventana | ![Ventana de frente](02-centro-republicano/ventana-frente.jpg) | ![Fondo de las jambas](02-centro-republicano/ventana-45.jpg) | ![Silueta del frontón](02-centro-republicano/ventana-contraluz.jpg) |
| Balcón | ![Paños de la baranda](02-centro-republicano/balcon-frente.jpg) | ![Losa y apoyos](02-centro-republicano/balcon-45.jpg) | ![Calados del hierro](02-centro-republicano/balcon-contraluz.jpg) |
| Cornisa | ![Ritmo de los dentículos](02-centro-republicano/cornisa-frente.jpg) | ![Perfil del vuelo](02-centro-republicano/cornisa-45.jpg) | ![Recorte del goterón](02-centro-republicano/cornisa-contraluz.jpg) |

| Detalles a menos de un metro | Completa a la izquierda y sencilla a la derecha |
| --- | --- |
| ![Palmeta y clave del frontón](02-centro-republicano/ventana-detalle.jpg) | ![Dos niveles de la ventana](02-centro-republicano/ventana-niveles.jpg) |
| ![Flor de hierro y volutas](02-centro-republicano/balcon-detalle.jpg) | ![Dos niveles del balcón](02-centro-republicano/balcon-niveles.jpg) |
| ![Nervios y rosetas bajo el vuelo](02-centro-republicano/cornisa-detalle.jpg) | ![Dos niveles de la cornisa](02-centro-republicano/cornisa-niveles.jpg) |

### Para reproducir la muestra

Desde la raíz del proyecto, con Blender 5.3. El primer comando hornea las tres piezas y el segundo dibuja la fachada de cinco módulos.

```bash
blender -b -P piezas/republicana/fachada.py
blender -b -P piezas/republicana/muestra.py
```

Añadir `-- fuente` al primer comando para regenerar el archivo editable, o `-- todo` al segundo para obtener todas las vistas del taller. Las dos vistas del juego se tomaron aparte.

### Avances y comprobaciones

- Se revisaron la cuadra colonial a pie, los perfiles de piedra y las proporciones de la herrería. La geometría se hizo en el taller del proyecto. La muestra reutiliza sus materiales y el personaje `universitaria_a`.
- Después de corregir los nervios de las ménsulas, las seis mallas pasaron la comprobación de normales, triángulos degenerados y caras duplicadas. Dos horneados consecutivos dieron un GLB idéntico.
- Pasaron `npm run entrega -- republicano`, `npm run tipos`, las 33 pruebas de `npm test` y `npm run build`. La compilación avisa del tamaño del paquete principal de JavaScript. El GLB se sirve por separado.
- Las 19 capturas están en JPG y pesan menos de 300 kB cada una.
