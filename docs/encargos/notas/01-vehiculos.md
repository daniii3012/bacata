**Estado:** para revisar
**Última entrega:** Primera entrega completa: taxi `zapatico` (Hyundai Atos Prime 2004–2008) modelado por paneles en Blender 5.3 y horneado en `public/arte/vehiculos/zapatico.bin`. Quedan pendientes los demás vehículos hasta aprobar el nivel de esta primera pieza.
**Dudas:**
1. En las luces traseras modelé la cámara de reversa aparte con reflector cromado y bombillo claro, pero hoy `ACABADO` y `Gesto` no traen estado de reversa. Dejé la reversa lista como pieza separada sin prender al andar hacia adelante; si Dirección quiere agregar `reversa` a `formato.ts` y `materia.ts`, lo sumo en la siguiente entrega.
2. En `src/vehiculos/vitrina.ts` bajé `minDistance` a `0,45 m` (para poder inspeccionar farolas y rines a menos de un metro) y agregué parámetros opcionales en el hash (`limpio=1`, `cam`, `mira`, `freno`, `dir`) sin alterar ningún enlace existente. Me parece útil mantenerlos para revisar todo el catálogo.

---

## Referencia y medidas (`zapatico`)

Modelo tomado como referencia única: **Hyundai Atos Prime 1.1 MX (facelift 2004–2008)** en versión taxi de Bogotá, sin emblemas ni marcas.

- **Fuente de ficha técnica:** Auto-Data / Autoevolution (`Hyundai Atos Prime 1.1i 2004–2008`) y normativa colombiana de marcación de taxis (Resolución 2999 de 2003: placa en ambas puertas traseras y techo).
- **Largo:** 3,565 m (modelo horneado: 3,565 m).
- **Ancho (sin espejos):** 1,525 m.
- **Alto:** 1,570 m.
- **Distancia entre ejes:** 2,380 m (eje delantero en `z = 0,680 m`, eje trasero en `z = 3,060 m`).
- **Trocha:** 1,316 m adelante (`±0,658 m`) y 1,300 m atrás (`±0,650 m`).
- **Llanta y rin:** `155/70 R13` (`r = 0,274 m`, ancho `0,155 m`, rin de lámina de 13" con patrón real de 4 pernos `4×100`, 12 ventanas circulares, tapa central negra y válvula).

## Método y presupuesto

Se reemplazó el volumen continuo SDF del `zapatico` por un taller paramétrico reproducible en **Blender 5.3** (`herramientas/vehiculos/taller_blender.py`, `herramientas/vehiculos/modelos/zapatico.py` y puente `herramientas/vehiculos/blender.ts`), manteniendo el mismo flujo `node herramientas/vehiculos/autos.ts zapatico` (y `BORRADOR=1`) y el horneado de AO y niveles en `herramientas/vehiculos/malla.ts`:

- Dos superficies maestras Subsurf (cuerpo bajo con línea de carácter, nervaduras de capó y cejas de paso de rueda; cabina alta con paral A limpio) de las que todos los paneles heredan normales continuas.
- Cada panel físico (capó, bómper delantero, guardabarros, puertas delanteras y traseras, estribos, techo, portón trasero y bómper trasero) va separado con ranura pareja de ~4,5 mm, bisel de canto y fondo oscuro detrás de cada junta.
- Farolas delanteras 3D con empaque negro, bisel cromado, copa parabólica H4 con bombillo y capuchón, luz de posición y cámara aparte de direccional ámbar bajo lente cristal curvo; exploradoras redondas en el bómper y parrilla con marco cromado sin emblema.
- Stops verticales traseros de 4 cámaras recortadas al contorno exacto (freno rojo, direccional ámbar, reversa cromada, reflector rojo inferior) + tercer stop arriba de la luneta.
- Vidrios con empaque negro 3D, borde cerámico oscuro, lamevidrios, paral vertical divisor en la puerta trasera y película sombreada verdosa en la parte alta del parabrisas.
- Interior detallado: tablero con visera y 3 relojes analógicos, timón de 3 radios con palancas, consola central con radio, perillas, palanca de cambios, freno de mano y pedales, sillas esculpidas, carteras interiores con apoyabrazos y manivelas manuales, parales interiores, cielorraso, retrovisor con rosario, taxímetro digital, aviso luminoso en esquina del parabrisas y tarjetón detrás del asiento del pasajero.
- En `src/vehiculos/materia.ts`: soporte para coloración de desgaste sobre `propia` (sin alterar otros vehículos ni buses), brillo cromado en reflectores claros, acabado emisivo `led`, banda superior sombreada en `vidrio` y leyenda `BOGOTÁ D.C.` en placas públicas. Se verificó visualmente el `articulado` en vitrina para confirmar que los buses siguen intactos.

**Resultado del revisor (`npm run entrega -- vehiculos`):**
- `public/arte/vehiculos/zapatico.bin`: **2,08 MB** (tope 4,2 MB)
- Triángulos: **78.701 / 5.400 / 598** (topes 120.000 / 6.000 / 700), rueda: **14.000**
- `npm run tipos` y `npm test`: todo en verde.

## Capturas

### 1. Tres cuartos de frente y de atrás (día)
![Tres cuartos de frente de día](01-vehiculos/01-frente.jpg)
![Tres cuartos de atrás de día](01-vehiculos/02-atras.jpg)

### 2. De lado, a la altura de la puerta
![Vista lateral a la altura de la puerta](01-vehiculos/03-lado.jpg)

### 3. Farola y rin a menos de un metro
![Detalle de farola y rin](01-vehiculos/04-farola-rin.jpg)

### 4. Por la ventana del conductor
![Interior visto por la ventana del conductor](01-vehiculos/05-interior.jpg)

### 5. De noche con luces
![De noche con luces de frente](01-vehiculos/06-noche-frente.jpg)
![De noche con luces y freno de atrás](01-vehiculos/07-noche-atras.jpg)

### 6. En la calle, entre los demás (`#calle=556,1162,23&en=pie`)
![En la Carrera Séptima entre el tráfico](01-vehiculos/08-calle.jpg)
