# Encargo 5. Las casas inglesas

**Meta:** que Teusaquillo, La Soledad y Quinta Camacho se reconozcan apenas se dobla la esquina: techos muy inclinados, chimeneas, ladrillo oscuro, madera cruzada y antejardín con verja.

Son unas 2.000 casas. Mira cómo están hoy: `#calle=-121,1167,0&en=pie`, `#calle=-308,1229,0&en=pie` y `#calle=399,1930,0&en=pie`.

## Qué las hace bogotanas

Son de los años treinta y cuarenta: arquitectos de aquí con revistas de allá. El ladrillo es santafereño, el portón es de cedro y la ventana emplomada mira a un urapán. Muchas ya son café, notaría o editorial. Mira fotos del Park Way, de la calle 39 y de la carrera novena entre calles 69 y 72.

## Piezas

Prefijo `ing_`. Archivo `public/arte/piezas/inglesa.glb`. Programa en `piezas/inglesa/`. Pisos de 3,1 m. Techo a **50 grados**.

**Tanda A. Fachada**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `ing_ventana` | vano de 1,2 × 1,5 m | Vidrio emplomado en rombos, jamba de piedra dentada en el ladrillo |
| `ing_ventana_triple` | vano de 2,4 × 1,5 m | Tres hojas con parteluces |
| `ing_ventana_redonda` | 0,8 m de diámetro | Para el hastial o la escalera |
| `ing_mirador` | 2,7 m de frente, sale 0,8 m, un piso | Cinco caras de vidrio, con falda de teja. Se puede repetir en dos pisos |
| `ing_puerta` | vano de 1,1 × 2,4 m | Arco rebajado, cedro, mirilla y aldaba |
| `ing_porche` | 2,4 × 1,2 m | Techito a dos aguas sobre pies de madera |
| `ing_garaje` | vano de 2,6 × 2,3 m | Dos hojas de madera con vidrio arriba |
| `ing_entramado` | 1,5 × 3,1 m | Madera cruzada sobre pañete claro. Dos dibujos: `ing_entramado` y `ing_entramado_aspa` |

**Tanda B. El techo**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `ing_hastial` | 5,0 m de ancho, a 50° | Triángulo del frente con entramado, tabla de borde tallada y ventanita |
| `ing_alero` | tramo de 3,0 m | Canes, canal y tabla |
| `ing_borde` | tramo de 3,0 m | Tabla inclinada que remata el techo |
| `ing_cumbrera` | tramo de 3,0 m | Caballete |
| `ing_buhardilla` | 1,8 m de ancho | Sale del techo a 50° con su propia agua |
| `ing_chimenea` | 1,2 × 0,8 × 3,5 m | Ladrillo trabajado, con dos cañones |

**Tanda C. El antejardín**

| Pieza | Medida | Lo que la hace |
|---|---|---|
| `ing_verja` | tramo de 3,0 × 1,3 m | Murete de ladrillo, pilares y hierro |
| `ing_portillo` | 1,1 m | Puerta de la verja |
| `ing_seto` | tramo de 1,5 × 0,9 m | Mata podada, tupida |
| `ing_enredadera` | 1,5 × 2,5 m | Sobre el ladrillo, repetible |
| `ing_farol` | — | Junto a la puerta |

El paño de teja lo pone el generador.

## Lo que cambia del contrato

| Punto | Regla |
|---|---|
| Triángulos | Los del contrato general: 7.500 y 1.500. La ventana sencilla, **400** |
| Rombos | Plomo como relieve fino en la completa. En la sencilla, solo el marco |
| Color | La madera cruzada va en `pintada`, oscura por casa. El pañete del entramado, en `panete` claro |

## La muestra

Dos casas pareadas de dos pisos y 8 m de frente cada una, con mirador, hastial, chimenea y antejardín, y una persona en el portillo.

**Primera subida:** `ing_ventana`, `ing_mirador` e `ing_hastial`, en la muestra.
