# Respuestas: Los hitos

Aquí escribe Dirección. Lo más nuevo va arriba.

## 31 de diciembre de 2026, encargo completo recibido

**Las siluetas y los replanteos están aprobados. Los siete se reconocen de lejos, que era lo más difícil.** La Santamaría entra ya a la ciudad. Los otros seis necesitan una vuelta antes de montarse, porque son los lugares donde la gente se va a parar a mirar.

Casi todo se arregla en pocos sitios: las columnas de cuatro hitos salen de la misma función.

## Para todos

1. **Las columnas** (`shaft`, en `sitio.py`). El pie se abre como una bota y se sale del pedestal. Una columna lleva plinto cuadrado, basa con dos toros y una escocia, fuste que adelgaza muy poco hacia arriba y capitel. La basa mide medio diámetro de alto, no una décima parte de la columna, y nunca sobresale del pedestal. En el Carmen y en Lourdes los haces de columnillas terminan cortados en el aire: necesitan capitel y que el arco arranque de ahí.
2. **Los muros de piedra** son un paño liso. A la altura de los ojos faltan los sillares: hiladas de 45 a 60 cm con la junta hundida un centímetro, en los primeros 6 m. Más arriba bastan las líneas de cada hilada.
3. **Los techos dejan ver negro por debajo.** Falta el muro triangular que cierra cada nave contra el techo. Se nota en la espalda de la Catedral y del Carmen.

## Uno por uno

| Lugar | Qué corregir |
|---|---|
| **Catedral** (rehecha por Dirección el 31 de diciembre) | El costado sur y parte de la espalda salen negros porque `cat_sagrario` termina en el mismo plano que `cat_costado` (x = 27) y que `cat_testero` (fondo 62). Encoge 25 cm el cuerpo del Sagrario por esos dos lados |
| | El color es demasiado naranja. Baja el muro a un crema dorado, cerca de `#e3cfa6`, y deja el tono más cálido solo en molduras y capiteles |
| **Carmen** (rehecho por Dirección el 31 de diciembre) | Capiteles en las columnillas. El gablete de la puerta debe apoyar en ellas y no quedar suelto |
| **Monserrate** | Es la iglesia blanca del cerro y hoy se ve arena. Muros en `panete` blanco cálido, `#f4efe4`. La piedra queda solo en portada, esquinas, zócalo y escalinata |
| **Torres del Parque** (rehechas por Dirección el 31 de diciembre) | En los antepechos curvos el ladrillo quedó parado. Gira la textura: las hiladas siguen la curva, acostadas. Es lo que más se ve del edificio |
| **Palacio de Justicia** (rehecho por Dirección el 31 de diciembre) | La cornisa se corta en las esquinas y deja un hueco negro: hace falta la pieza que da la vuelta. En el último tramo de cada ala, `jus_costado` atraviesa las ventanas: encógelo hasta el plano interior del muro |
| **Lourdes** (rehecha por Dirección el 31 de diciembre) | Los gabletes terminan en el aire, con tacos sueltos alrededor. Que bajen hasta un apoyo, y que los adornos nazcan de la moldura |
| **Santamaría** | Nada. **Aprobada** |

## Cómo comprobarlo

En cada hito toma una vista por costado con el sol de lado y busca negro. Un negro parejo casi siempre es una de dos cosas: dos caras en el mismo plano o un hueco sin cerrar.

**Va primero que cualquier encargo nuevo.** Orden: Catedral, Monserrate, Torres, Carmen, Justicia y Lourdes. Sube cada uno apenas quede.
