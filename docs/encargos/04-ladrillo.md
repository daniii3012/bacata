# Encargo 4. Ladrillo y conjunto

**Meta:** la otra mitad de la postal bogotana. Edificios de ladrillo entre urapanes, con ventanales, jardineras y portería, y conjuntos cerrados con su reja y su torre de escaleras.

Son unos 2.800 edificios, pero grandes: mandan en la silueta del Norte, los cerros y Salitre.

Mira cómo están hoy: `#calle=878,2518,0&en=pie` (El Chicó), `#calle=945,1932,0&en=pie` (Rosales) y `#calle=-937,1000,0&en=pie` (Salitre).

## Qué lo hace bogotano

El ladrillo no es un color, es un oficio: hiladas paradas sobre las ventanas, calados, esquinas escalonadas, alfajías en punta y jarillones de matas. Mira obras de Rogelio Salmona, Fernando Martínez Sanabria y Guillermo Bermúdez, y edificios corrientes de Rosales, El Nogal, Chapinero Alto y Ciudad Salitre. Interesa el edificio corriente tanto como el famoso.

## Piezas

Prefijo `lad_`. Archivo `public/arte/piezas/ladrillo.glb`. Programa en `piezas/ladrillo/`. Pisos de 3,0 m en edificio y 2,8 m en conjunto.

**Tanda A. La fachada**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `lad_ventana` | vano de 1,8 × 1,5 m | Hilada parada arriba, alfajía inclinada abajo y marco oscuro de aluminio |
| `lad_ventanal` | vano de 3,0 × 2,2 m | De piso a dintel, tres cuerpos |
| `lad_ventana_corrida` | tramo de 3,0 × 1,4 m | Encaja consigo misma y hace una cinta |
| `lad_ventana_esquina` | 1,5 m a cada lado, 1,5 m de alto | Vidrio que voltea sin columna |
| `lad_ventana_bano` | vano de 0,6 × 0,6 m | La que siempre está al lado de la escalera |
| `lad_balcon` | 3,0 × 1,4 m | Antepecho de ladrillo con jardinera sembrada |
| `lad_balcon_hierro` | 3,0 × 1,2 m | Baranda recta de tubo |
| `lad_jardinera` | tramo de 3,0 m | Volada, con matas que cuelgan |
| `lad_celosia` | 1,5 × 1,5 m | Calado de ladrillo, repetible hacia arriba |
| `lad_losa` | tramo de 3,0 m | Canto de concreto entre pisos |

**Tanda B. El primer piso**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `lad_porteria` | 3,6 × 2,6 m | Vidrio, mostrador, citófono, lámpara y silla del portero |
| `lad_garaje` | 5,0 × 2,3 m | Puerta de reja, rampa y espejo convexo |
| `lad_muro_bajo` | tramo de 3,0 × 0,8 m | Antejardín de ladrillo con mata |
| `lad_reja` | tramo de 3,0 × 2,2 m | Cerramiento de conjunto |
| `lad_reja_portal` | 3,6 m | Portón peatonal y vehicular |
| `lad_caseta` | 2,4 × 2,4 m | Portería de conjunto, con talanquera |

**Tanda C. Contra el cielo**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `lad_remate` | tramo de 3,0 × 1,1 m | Antepecho con hilada en punta |
| `lad_escalonado` | 3,0 × 3,0 m | Terraza retrocedida con mata, para el último piso |
| `lad_chimenea` | 1,2 × 2,4 m | Ducto de ladrillo con sombrero |
| `lad_cuarto` | 4,0 × 4,0 × 3,0 m | Cuarto de máquinas y tanque |
| `lad_claraboya`, `lad_ductos` | — | Lo que hay sobre una azotea |
| `lad_torre_escalera` | 3,0 m de ancho, módulo de un piso de 2,8 m | Calados del conjunto, repetible |

## Lo que cambia del contrato

| Punto | Regla |
|---|---|
| Triángulos | Ventana: hasta 3.500 y **300 la sencilla**. Un edificio de diez pisos lleva cien |
| Ladrillo | Material `ladrillo`, con hiladas de 6,8 cm y piezas de 25,5 cm. Las hiladas paradas y los calados sí se modelan pieza por pieza, solo en la completa |
| Vidrio | Más limpio y más grande que en el Centro: el cuarto iluminado de noche es la mitad de la imagen |
| Matas | Con `mata`, del taller. Que se note cuál es helecho y cuál es geranio |

## La muestra

Un edificio de cinco pisos y 12 m de frente con portería, garaje, balcones, una esquina de vidrio y la cubierta escalonada, con un árbol y una persona al lado.

**Primera subida:** `lad_ventana`, `lad_ventanal` y `lad_balcon`, en la muestra.
