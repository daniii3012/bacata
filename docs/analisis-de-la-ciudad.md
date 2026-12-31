# Análisis de la ciudad

Antes de dibujar el mapa se eligió qué entra, qué se funde y qué se queda por fuera.

## Qué reconoce la gente

| Fuente | Lo más reconocido |
|---|---|
| Visitantes en 2024, Instituto Distrital de Turismo | Monserrate: 65,3 % de los internacionales y 29,3 % de los nacionales. La Candelaria: 60,5 % y 27,3 % |
| Sondeo del portal Bogotá, 1.380 votos | Monserrate 61 %, Plaza de Bolívar 18 %, Jardín Botánico 10 %, Museo Nacional 8 %, 20 de Julio 3 % |

La conclusión no es solo turística. Lo que un bogotano reconoce también está en la buseta, la tienda de esquina, el tanque negro en la terraza, el ladrillo a la vista y el aguacero de las tres.

## Cómo se puntúa un lugar

Cada candidato recibe cinco notas de 1 a 5:

| Criterio | Peso | Pregunta |
|---|---|---|
| Reconocimiento | 30 % | ¿Un bogotano lo nombra al verlo? |
| Silueta | 20 % | ¿Se distingue de lejos y a contraluz? |
| Identidad | 20 % | ¿Solo podría estar en Bogotá? |
| Exploración | 20 % | ¿Dan ganas de meterse, subir o rodearlo? |
| Contraste | 10 % | ¿Rompe con lo que tiene al lado? |

Salieron **228 lugares**: 40 principales, 150 singulares y 38 de barrio. La lista completa está en [lugares.md](lugares.md).

## Qué se fundió

Los barrios que se parecen se vuelven uno solo que los representa. Por ejemplo, el barrio Ciudad Universitaria reúne la Universidad Nacional y el CAN. El detalle está en el campo `fusiona` de [datos/barrios.json](../datos/barrios.json) y en [datos/fusionados.json](../datos/fusionados.json).

Resultado: **83 barrios** en **13 distritos**, cada uno con una promesa y un contraste.

## Lo que hace a Bogotá, por capas

| Capa | Rasgos |
|---|---|
| Geografía | Muro verde al oriente, sabana plana al occidente, ríos que bajan, páramo al sur |
| Trazado | Cuadrícula colonial pequeña, barrios ingleses curvos, supermanzanas de Kennedy, calles que trepan en Ciudad Bolívar |
| Materiales | Ladrillo, teja de barro, concreto manchado por la lluvia, latón y ladrillo sin pañetar en la loma |
| Calle | Andén roto, bolardos, postes llenos de cables, avisos pintados, carritos de fruta, urapanes |
| Clima | Sol frío, sombra azul, nubes rápidas, charcos, neblina que baja de los cerros |
| Movimiento | Articulados rojos, taxis amarillos, busetas, ciclovía, cabinas rojas sobre la loma |

## Otros proyectos parecidos

- [Bogotown](https://bogo.town) ([código](https://github.com/juliannunezbarrero/bogotown)) y [bogota3d.com](https://bogota3d.com) reconstruyen la ciudad real a partir de datos.
- Este proyecto va por otro lado: una ciudad compuesta, donde cada cuadra se puso ahí por una razón.
