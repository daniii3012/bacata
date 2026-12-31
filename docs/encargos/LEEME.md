# Encargos en paralelo

Dos frentes pueden avanzar a la vez que el resto del mundo, porque no tocan las mismas carpetas:

| Encargo | Rama | Puerto para ver | Carpetas propias |
|---|---|---|---|
| [1. Vehículos con detalle real](01-vehiculos.md) | `encargo/vehiculos` | 5231 | `herramientas/vehiculos/`, `src/vehiculos/`, `public/arte/vehiculos/`, `datos/vehiculos.json`, `docs/vehiculos.md` |
| [2. Piezas del Centro republicano](02-centro-republicano.md) | `encargo/republicano` | 5232 | `piezas/republicana/`, `public/arte/piezas/republicana.glb`, `public/arte/piezas/centro.glb` |

Dirección lleva todo lo demás: calles, terreno, lugares, luz, mapa e integración.

## Antes de empezar

Lee, en este orden:

1. [Visión](../vision.md): qué es este mundo y sus reglas.
2. [Dirección de arte](../direccion-de-arte.md): cómo se tiene que ver y la prueba que debe pasar.
3. [Producción](../produccion.md): los contratos de cada pieza.
4. Tu encargo, completo.

## Cómo se arma el puesto de trabajo

Cada quien trabaja en **su propia copia del proyecto**. Nunca dos en la misma carpeta.

```bash
git clone https://github.com/daniii3012/bogota.git bogota-vehiculos
```

```bash
cd bogota-vehiculos && git switch -c encargo/vehiculos && npm ci && npm run plano
```

```bash
npx vite --port 5231 --strictPort
```

Para el segundo encargo cambian el nombre de la carpeta, la rama y el puerto. Hace falta Node 22.18 o más nuevo. Las piezas del Centro necesitan además Blender 5.3.

El puerto 5219 está ocupado: es la copia de Dirección.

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
git fetch origin && git show origin/main:docs/encargos/respuestas/01-vehiculos.md
```

Míralas al empezar cada jornada y antes de pasar a la pieza siguiente.

Si una duda no te frena, escoge la opción que creas mejor, anótala y sigue. Si te frena, avanza en otra pieza mientras llega la respuesta.

## Cómo se entrega

1. Hornea la versión final y mírala en pantalla, de día y de noche.
2. Corre el revisor. Comprueba carpetas, commits, triángulos, medidas y peso:

   ```bash
   npm run entrega -- vehiculos
   ```

3. Corre `npm run tipos` y `npm test`.
4. Actualiza tus notas con capturas y pon el estado en **para revisar**.
5. Sube tu rama:

   ```bash
   git push -u origin encargo/vehiculos
   ```

Dirección mira la rama, responde en `main` e integra cuando está aprobada. La revisión no es inmediata: conviene avisar que hay algo listo.

Si no tienes permiso para subir, deja los commits hechos en tu copia y avisa en qué carpeta están.

**La primera entrega es siempre una sola pieza terminada.** Con ella se acuerda el nivel. Las demás empiezan cuando esa esté aprobada.
