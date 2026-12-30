# Arquitectura

## La idea

La ciudad es **datos escritos a mano más un generador**. Los datos dicen qué hay y dónde. El generador arma manzanas, lotes, edificios y relieve. El navegador los viste y los pone en movimiento.

```
datos/*.json  →  herramientas/plano  →  public/mundo (plano.json, terreno.bin)  →  src/
 qué hay            cómo se arma              ciudad lista                       cómo se ve y se recorre
```

El mismo plano produce siempre la misma ciudad, así que cualquiera puede regenerarla y revisar los cambios.

## Carpetas

| Carpeta | Qué contiene |
|---|---|
| `datos/` | Lugares, barrios, avenidas, líneas, ríos, relieve, vistas y reglas de orientación. Es la fuente de verdad |
| `herramientas/plano/` | Generador y revisor del plano |
| `src/mundo/` | Relieve, suelo, edificios, lugares y metro |
| `src/arte/` | Luz, aire, materiales, árboles, gente, vehículos y detalle cercano |
| `src/calle/` | Conducción, choques, tránsito, cabinas y minimapa |
| `src/mapa/` | Etiquetas del mapa |
| `pruebas/` | Lo que no se puede romper |

## Convenciones

- Todo en metros. En los datos, `x` crece al oriente y `y` al norte. El origen es la Plaza de Bolívar.
- `giro` va en grados, en el sentido del reloj desde el norte.
- En la escena 3D: X es oriente, Y es altura y Z es sur.
- El código está en inglés y los datos y textos en español.

## Cómo se dibuja

- **Relieve y vías:** cada vía tiene una pendiente máxima según su tipo, las que se cruzan llegan a la misma altura y la ladera se corta o se rellena a los lados.
- **Edificios:** el casco de toda la ciudad está siempre. Los marcos, balcones, avisos y rejas aparecen alrededor de quien juega.
- **Materiales:** se calculan en la tarjeta gráfica a partir de la posición, sin fotos.
- **Imagen final:** sombra de contacto, resplandor, tono y viñeta se aplican al cuadro completo.

## Rendimiento

Está sin optimizar. Queda pendiente, en este orden:

1. Cargar la ciudad por celdas de 160 m.
2. Repartir de nuevo el presupuesto: menos en árboles, más en fachadas.
3. No dibujar lo que tapa otro edificio.
4. Medir en un equipo libre y fijar el equipo mínimo.

El plan completo está en [construcción del mundo](construccion-del-mundo.md).

## Enlaces directos

Sirven para revisar siempre el mismo punto:

| Enlace | Qué abre |
|---|---|
| `#lugar=monserrate` | El mapa sobre un lugar |
| `#calle=262,-44&en=bici` | La calle, en un punto y un vehículo |
| `#mapa=0,600,2500,0.9,0.4` | El mapa con una cámara exacta: x, y, distancia, inclinación y giro |
| `&hora=dia`, `atardecer` o `noche` | La hora |
