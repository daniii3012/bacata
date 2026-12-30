# Producción

Cómo se reparte el trabajo para que varias personas o equipos avancen a la vez sin pisarse.

## Frentes

| Frente | Responde por | Carpetas | Entrega |
|---|---|---|---|
| **Dirección** | Que todo se sienta parte de la misma ciudad. Aprueba o devuelve | Todas | Decisiones, encargos y revisiones |
| **Plano** | Composición, vías, relieve, límites | `datos/`, `herramientas/plano/` | Plano que pasa las pruebas |
| **Piezas** | Biblioteca modular por familia | `piezas/` | glTF con sus tres versiones |
| **Lugares** | Los 40 principales, uno por uno | `piezas/lugares/` | Modelo final y su ficha |
| **Imagen** | Texturas pintadas, murales, avisos, láminas del álbum | `imagenes/` | PNG con su ficha |
| **Motor** | Carga por zonas, dibujo, rendimiento | `src/arte/`, `src/mundo/` | Código y medidas |
| **Calle** | Vehículos, gente, tránsito, rutinas | `src/calle/` | Sistemas que se pueden recorrer |
| **Sonido** | Ambientes, pregones, vehículos | `sonidos/` | OGG con su ficha |

Las carpetas `piezas/`, `imagenes/` y `sonidos/` se crean con la primera entrega.

**Regla de oro:** un frente no edita las carpetas de otro. Si necesita un cambio, lo pide.

## Hitos

| Hito | Termina cuando | Frentes |
|---|---|---|
| 0. La ciudad existe ✔ | Se recorre completa en todos los medios y el estilo está elegido | Dirección, Plano, Motor |
| 1. Cuadra patrón | El Chorro de Quevedo pasa la prueba de arte y se conocen el costo y el presupuesto por pieza | Piezas, Lugares, Imagen, Motor |
| 2. Carga por zonas | La memoria no crece al recorrer la ciudad de punta a punta | Motor |
| 3. El Centro | Un distrito completo, sin zonas a medias | Todos |
| 4. Chapinero y Los Mercados | La Caracas y el metro, de 1.º de Mayo a la 72 | Todos |
| 5. El Sur y La Loma | La subida en cable aguanta que se mire hacia abajo | Todos |
| 6. El Norte, Suba y Los Parques | Agua y vegetación finales | Todos |
| 7. Kennedy, El Dorado y los bordes | Ninguna salida se siente sin terminar | Todos |
| 8. Vida | Rutinas, clima, sonido y coleccionables | Calle, Sonido, Imagen |

El detalle de cada etapa está en [construcción del mundo](construccion-del-mundo.md).

## Contrato de una pieza modelada

| Punto | Regla |
|---|---|
| Formato | `.glb`, más el `.blend` de origen |
| Medida | Metros reales. Una puerta mide 2,1 m |
| Orientación | Mira hacia −Y en Blender, con Z arriba |
| Origen | Abajo y al centro, sobre el plano de la pared |
| Módulo | Anchos de 1,2, 1,5, 2,4 o 3,0 m. Pisos de 2,6 m en vivienda, 3,4 m en comercio y 4,2 m en colonial |
| Cantos | Ningún canto vivo a menos de 60 m: siempre un bisel de 1 a 3 cm |
| Versiones | `_a` completa, `_b` al 25 % y `_c` al 5 % de los triángulos |
| Presupuesto de `_a` | Pequeña 300 a 800, ventana o puerta 800 a 2.500, balcón o portada 2.500 a 6.000 |
| Color | Tres zonas pintadas en los vértices: principal, secundario y desgaste. El tono lo pone el barrio |
| Nombre | `familia_tipo_variante_version`, por ejemplo `colonial_balcon_03_a.glb` |
| Prueba | Captura de frente, a 45° y a contraluz |

Los presupuestos son de partida. Los corrige la cuadra patrón.

## Contrato de una imagen

| Punto | Regla |
|---|---|
| Formato | PNG, sin texto quemado salvo en avisos |
| Texturas repetibles | 2.048 × 2.048, sin costura, sin luz ni sombra pintada de un lado |
| Murales | 2.048 px en el lado mayor, con la proporción del muro |
| Láminas del álbum | 1.024 × 1.365 |
| Nombre | `tipo_barrio_nombre.png` |
| Derechos | Trabajo propio. Sin marcas, logos ni obras de artistas reales |

### Guía base para cualquier imagen

> Ilustración pintada con materia: pinceladas visibles pero controladas, formas limpias, color escogido. Luz de Bogotá a 2.600 metros: sol frío y lateral, sombra azulada, aire húmedo. Nada fotográfico, nada de vóxel, plastilina ni juguete. Sin texto, sin logos, sin marca de agua.

A esa guía se le suma el encargo:

| Encargo | Texto |
|---|---|
| Teja de barro | Textura repetible vista de frente. Teja española vieja, hileras un poco torcidas, tonos entre naranja apagado y café, musgo en las juntas del lado norte |
| Ladrillo bogotano | Textura repetible. Ladrillo a la vista de los años setenta, aparejo de soga, pega clara y pareja, algunos ladrillos más quemados |
| Pañete colonial | Textura repetible. Cal sobre adobe, blanco cálido, capas de pintura vieja que se asoman, humedad que sube desde abajo |
| Piedra del Chorro | Textura repetible. Canto rodado y laja gris, gastada en el centro del paso, con agua en las juntas |
| Mural de los cerros | Muro de 12 × 6 m. Una mujer con ruana cuyo tejido se vuelve los cerros orientales, colibríes y flores de sietecueros. Paleta de rojo ladrillo, verde monte y amarillo |
| Mural del páramo | Muro de 9 × 9 m. Un oso de anteojos entre frailejones, neblina que sale del muro y se vuelve agua |
| Aviso de tienda | Letrero pintado a mano sobre lata, 4 × 0,8 m. Letra gorda con sombra, dos colores, bordes golpeados. Texto: "Donde Don Jaime" |
| Lámina del álbum: Monserrate | Vertical. El santuario blanco sobre el filo del cerro, visto desde abajo, con neblina en la mitad de la montaña y el teleférico llegando |

## Cómo se entrega y se revisa

1. Dirección abre un encargo con el lugar, las referencias, el contrato y la prueba que debe pasar.
2. Quien lo toma trabaja en una rama propia y solo toca sus carpetas.
3. La entrega incluye capturas dentro del mundo, no solo de la pieza aislada.
4. Se corre `npm test`. Si falla, no se revisa.
5. Dirección compara con la [prueba de arte](direccion-de-arte.md#prueba-de-aceptación) y aprueba o devuelve con razones.

## Primer encargo

**La cuadra patrón.** Lugar: `chorro-quevedo`. Área: 150 × 150 m.

| Parte | Frente | Contenido |
|---|---|---|
| 1 | Piezas | 25 piezas coloniales: 6 ventanas, 4 puertas, 4 balcones, 3 aleros, 3 zócalos, 5 remates |
| 2 | Lugares | La fuente, la ermita y el callejón del Embudo |
| 3 | Imagen | Teja, pañete, piedra y dos murales |
| 4 | Motor | Leer piezas en glTF y repartirlas con las reglas del barrio |
| 5 | Calle | Cuenteros, un corrillo, palomas y un perro |
| 6 | Sonido | Pasos en piedra, música detrás de una puerta, un pregón |

Las partes 1, 2, 3 y 6 pueden ir a la vez. La 4 empieza con las primeras cinco piezas y la 5 al final.
