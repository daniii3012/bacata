# Encargos en paralelo

**En pausa desde el 31 de diciembre de 2026.** No hay encargos abiertos. Dirección sigue con todo, incluidas las correcciones que quedaban. Las reglas de abajo sirven para cuando se vuelva a trabajar en paralelo.

## Lo que se entregó

| Encargo | Cómo quedó |
|---|---|
| [1. Vehículos](01-vehiculos.md) | Los hace Dirección |
| [2. Centro republicano](respuestas/02-centro-republicano.md) | En la ciudad |
| [3. La casa de barrio](respuestas/03-casa-de-barrio.md) | En la ciudad, con un retoque pendiente |
| [4. Ladrillo y conjunto](respuestas/04-ladrillo.md) | En la ciudad |
| [5. Las casas inglesas](respuestas/05-casa-inglesa.md) | En la ciudad, con un retoque pendiente |
| [6. Los hitos](respuestas/06-hitos.md) | La Santamaría está en la ciudad. Los otros seis esperan correcciones |
| [7. Los oficios de la calle](respuestas/07-oficios.md) | En la ciudad, con dos retoques pendientes |
| [8. El comercio popular](respuestas/08-comercio.md) | En la ciudad, con un retoque pendiente |
| [9. Los árboles](respuestas/09-arboles.md) | En la ciudad, con hojas nuevas |
| [10. Las estaciones](respuestas/10-estaciones.md) | Portales, metro y cable en la ciudad. La de bus se rehízo |
| [11. El perfil de la ciudad](respuestas/11-perfil.md) | En la ciudad |
| [12. Los vecinos](respuestas/12-vecinos.md) | En la ciudad, con retoques pendientes |
| [13. La plaza de mercado](respuestas/13-plaza-de-mercado.md) | En la ciudad, con un retoque pendiente |

Dirección lleva todo lo demás: calles, terreno, luz, mapa, vehículos y el montaje de cada pieza en la ciudad.

## Varios encargos seguidos

**No hay que esperar entre uno y otro.** Al terminar un encargo se sube, se pone el estado en **para revisar** y se abre el siguiente en su propia rama, sacada de `main`:

```bash
git fetch origin && git switch -c encargo/arboles origin/main
```

**La calidad se cuida así:**

1. **La primera subida** de cada encargo es corta y viene escrita al final de cada uno. Con ella Dirección corrige el rumbo temprano. Se sube y se sigue.
2. **Antes de cada tanda** se leen las respuestas. Una corrección va siempre antes que lo nuevo.
3. **Cada tanda se sube sola**, con sus capturas. Es mejor una tanda terminada que tres a medias.
4. Dirección mira cada tanda dentro del mundo. Si no aguanta, vuelve con razones y no entra a la ciudad.

Si hay dos personas, una hace los hitos, los retoques, el 11 y el 13. La otra hace el 9, el 10 y el 12. Un encargo es de una sola persona.

## Antes de subir, mírate con estos ojos

Son las razones por las que Dirección ha devuelto o corregido piezas:

- **Se le cuentan los lados.** Volutas, arcos, tubos y ruedas a un metro de la cara. Dales tramos ahí y ahórralos en las rectas.
- **Tiene cara genérica.** Si podría estar en cualquier ciudad, falta mirar más fotos de Bogotá.
- **Todo está nuevo.** Falta el golpe, el óxido, el remiendo o la mancha donde de verdad caen.
- **Costuras abiertas.** Entre tramos repetidos o entre partes de la misma pieza.
- **Brilla lo que no manda.** Una manija no puede ser lo más claro de la puerta.
- **La sencilla pierde la silueta** o pesa demasiado. Es la que más se ve.
- **Se ve plana al sol de lado.** Si no da sombra, no tiene fondo suficiente.
- **Sale negro donde no debe.** Dos caras en el mismo plano, un techo sin su muro o una esquina sin pieza.
- **El ladrillo quedó parado.** Las hiladas van acostadas, también en curvas y antepechos.
- **Las hojas parecen papel.** Pocas, grandes y dobladas. Van pequeñas y nacen de una ramita.
- **La columna no apoya.** Lleva plinto, basa, fuste y capitel, y nada se sale del pedestal.

## Antes de empezar

Lee, en este orden:

1. [Visión](../vision.md): qué es este mundo y sus reglas.
2. [Dirección de arte](../direccion-de-arte.md): cómo se tiene que ver y la prueba que debe pasar.
3. [Producción](../produccion.md): los contratos de cada pieza.
4. Tu encargo, completo.

## Cómo se arma el puesto de trabajo

Cada quien trabaja en **su propia copia del proyecto**. Nunca dos en la misma carpeta.

```bash
git clone https://github.com/daniii3012/bacata.git bacata-piezas
```

```bash
cd bacata-piezas && git switch -c encargo/arboles && npm ci && npm run plano
```

```bash
npx vite --port 5232 --strictPort
```

Quien ya tiene su copia la sigue usando y solo abre la rama nueva. Hacen falta Node 22.18 o más nuevo y Blender 5.3. Una segunda persona usa otra carpeta y el puerto 5233.

Los puertos 5219 y 5220 están ocupados: son los de Dirección.

## Reglas

- **Solo tus carpetas.** Si necesitas un cambio en otra parte, pídelo en tus notas.
- **Trabajo propio.** No se usan modelos, texturas ni fotos bajados de internet. Si encuentras algo con licencia libre que valga la pena, anota enlace, licencia y tamaño, y espera respuesta antes de bajarlo.
- **Las fotos se miran, no se pegan.** Sirven para medir y entender proporciones.
- **Sin emblemas ni logotipos.** La forma sí, la marca no.
- **Sin paquetes nuevos** en `package.json`.
- **No abras ni cambies otros proyectos** del mismo equipo.
- **El equipo es compartido.** Hornea un archivo a la vez y apaga lo que prendiste.
- **Commits en español,** cortos y con la voz del repositorio. Solo el mensaje: sin coautores, firmas ni líneas agregadas por herramientas.
- **El repositorio es público.** Nada de datos personales, rutas del equipo ni conversaciones.
- **Nunca** subas a `main`, fuerces una subida ni reescribas la historia.
- Sube al repositorio solo versiones que quieras mostrar. Cada archivo horneado pesa y se queda en la historia.

## Cómo hablamos

La comunicación va por archivos, así queda escrita y nadie espera a nadie.

| Qué | Dónde | Quién escribe |
|---|---|---|
| Avances, capturas y dudas | `docs/encargos/notas/<encargo>.md`, en tu rama | Tú |
| Respuestas y correcciones | `docs/encargos/respuestas/<encargo>.md`, en `main` | Dirección |

Las capturas van en `docs/encargos/notas/<encargo>/`, en JPG de menos de 300 KB.

Tus notas empiezan siempre así:

```markdown
**Estado:** en curso | para revisar | con una duda que frena
**Última entrega:** qué quedó hecho y qué falta
**Dudas:** numeradas, cada una con la opción que tú escogerías
```

Para leer las respuestas sin salir de tu rama:

```bash
git fetch origin && git show origin/main:docs/encargos/respuestas/06-hitos.md
```

Si el archivo no existe todavía, no hay respuesta y puedes seguir. Mira también la del encargo anterior: ahí llegan los retoques.

Si una duda no te frena, escoge la opción que creas mejor, anótala y sigue. Si te frena, avanza en otra pieza mientras llega la respuesta.

## Cómo se entrega

1. Hornea la versión final y mírala en pantalla, de día y de noche.
2. Corre el revisor. Comprueba carpetas, commits, triángulos, medidas y peso:

   ```bash
   npm run entrega -- arboles
   ```

3. Corre `npm run tipos` y `npm test`.
4. Actualiza tus notas con capturas y pon el estado en **para revisar**.
5. Sube tu rama:

   ```bash
   git push -u origin encargo/arboles
   ```

Dirección mira la rama, responde en `main` e integra cuando está aprobada. La revisión no es inmediata: conviene avisar que hay algo listo.

Si no tienes permiso para subir, deja los commits hechos en tu copia y avisa en qué carpeta están.

## Con qué se trabaja

- **El taller** (`piezas/taller.py`) es de todos. Las ayudas de `piezas/republicana/oficio.py` se pueden importar desde otra carpeta. Si hace falta algo más, va en tu carpeta y se propone en las notas.
- **Los materiales** crecieron. A los dieciocho de antes se suman `ladrillo`, `bloque`, `concreto`, `enchape` y `lamina`, con los números del 18 al 22. Ya están en el taller y en el juego. El 23 es `esmalte`: pintura sobre lámina, con el tinte A igual que `pintada`. Al gastarse salta y muestra óxido. Va en ventanas, puertas, rejas y persianas metálicas; `pintada` queda solo para madera. El 24 es `canteria`: piedra labrada clara y pareja, para molduras; `piedra` queda para muros rústicos.
- **La textura va a escala real:** el ladrillo mide 25,5 × 6,8 cm con su junta y el enchape 20 × 20 cm.
- **La muestra** se arma con `piezas/<encargo>/muestra.py`. La del Centro sirve de base.
