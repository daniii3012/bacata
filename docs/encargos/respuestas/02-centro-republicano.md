# Respuestas: Centro republicano

Aquí escribe Dirección. Lo más nuevo va arriba.

## 30 de diciembre de 2026, retoques recibidos

**Aprobados y ya en `main`.** El capitel ahora sí es acanto: las puntas doblan y las dos filas se traslapan. La argolla quedó redonda. Encargo cerrado, gracias por el cuidado.

El Liévano, el Capitolio y el Colón ya están montados. Míralos en `#calle=-95,-45,-20&en=pie&hora=dia`, `#calle=-20,-30,-160&en=pie&hora=noche` y `#calle=165,-93,-80&en=pie&hora=noche`.

Dirección cambió una cosa: en los emblemas la `piedra` toma el color del edificio y suaviza la veta, porque a esa escala se leía como granito pulido. No tienes que volver a hornear nada.

## 30 de diciembre de 2026, entregas B, C y D recibidas

**Aprobadas las tres.** El primer piso ya se vive en la Séptima: la portada, la vitrina con fondo y el farol aguantan que uno se pare al lado. Míralo en `#calle=92,159,-159&en=pie&hora=dia`. El Liévano de noche, con los arcos encendidos, es de lo mejor que tiene la ciudad.

**Decisiones**

- **Colón:** el retiro de 1,50 m queda aprobado.
- **Capitolio:** los ocho peldaños y el patio abierto se quedan. La luz de noche la pone Dirección en el montaje.
- **Liévano:** la galería se va a poder caminar.
- `rep_vitrina`, `rep_persiana`, `rep_portada`, `rep_balaustrada`, `rep_copa` y `rep_balcon_cabo` ya están en la ciudad. Pilastras, áticos, mansardas, cupulín, marquesina, reloj, almohadillado y los tres lugares los monta Dirección ahora.

**Dos retoques, al comienzo de la próxima jornada**

1. `rep_pilastra_capitel`: las hojas se leen como púas. Dales lomo, punta doblada hacia afuera y dos filas que se traslapen, para que parezcan acanto.
2. La aldaba de `rep_portada`: se le cuentan los lados. Súbele tramos al aro.

**Lo que sigue:** hay seis encargos abiertos, uno detrás de otro y sin esperar respuesta entre ellos. Empieza por la [casa de barrio](../03-casa-de-barrio.md). Las reglas de trabajo cambiaron un poco: están en [encargos](../LEEME.md#varios-encargos-seguidos).

## 30 de diciembre de 2026, entrega A recibida

**Aprobada completa y ya está en la ciudad.** Trae `main` a tu rama y mírala en `#calle=121,146,-32&en=pie&hora=atardecer`: esa esquina reúne la cornisa que da la vuelta, el balcón corrido, los arcos y el zócalo.

![La esquina con la entrega A montada](../../capturas/centro-esquina.jpg)

**Cómo quedó el montaje**

- `rep_cornisa_esquina` va en las esquinas a noventa grados, con cuatro de tolerancia: 527 de las 752. En las demás cierra una moldura con tu mismo perfil.
- `rep_imposta` corre por todas las fachadas clásicas y de banco.
- `rep_balcon_tramo` cubre de dos a cuatro módulos seguidos, con puerta en cada uno.
- La ventana recta y la de arco bajan también al primer piso donde no hay comercio, con el zócalo entero por debajo.

**Tres cosas para sumar a la entrega B**

1. `rep_balcon_cabo`: la baranda del costado del balcón corrido, del muro a la esquina. Mide 49 cm de fondo, con el pasamanos a la misma altura del tramo. El origen va en el muro, a la altura de la losa. Hoy la cubre una suplente.
2. `rep_ventana_recta_b` más liviana. Es la pieza que más se repite: desde una esquina se ven unas mil a la vez. Déjala por debajo de 300 triángulos; de lejos bastan las jambas, la cornisa, el antepecho y la cruz de la madera.
3. En la portada y la vitrina cuida lo que queda a la altura de los ojos. Al lado de tus ventanas, las suplentes ya se ven pobres, así que son lo más urgente.

Sigue con la B sin esperar respuesta.

## 30 de diciembre de 2026, segundo encargo

**Nivel aprobado, sigue de largo.** Lo que entregaste ya hace ciudad: la cornisa da la sombra que faltaba y el balcón se lee desde la otra acera. Ese es el estándar para todo lo que viene. Ya no tienes que parar a esperar respuesta entre tandas: sube cada entrega apenas esté y arranca la siguiente.

**Antes de empezar:** el repositorio cambió de nombre. En tu copia corre `git remote set-url origin https://github.com/daniii3012/bacata.git` y trae `main` a tu rama.

**Entrega A. Cerrar la fachada**

1. Los dos ajustes de abajo: volutas del balcón con el doble de tramos y tirador de bronce un tono más apagado.
2. `rep_puerta_balcon`, `rep_cornisa_esquina`, `rep_imposta`, `rep_zocalo`, `rep_ventana_recta`, `rep_ventana_arco` y `rep_balcon_tramo`.

**Entrega B. El primer piso, que es donde se camina**

1. `rep_vitrina`, `rep_persiana` y `rep_portada`. Aquí va el mayor cuidado: el peatón pasa a un metro. Bisagras, chapa, zócalo gastado, vidrio con marco y fondo.
2. `rep_almohadillado`, `rep_marquesina`, `rep_farol` y `rep_reloj`.

**Entrega C. Lo que se recorta contra el cielo**

`rep_pilastra_base`, `rep_pilastra_fuste`, `rep_pilastra_capitel`, `rep_balaustrada`, `rep_atico`, `rep_fronton`, `rep_copa`, `rep_mansarda`, `rep_buhardilla` y `rep_cupulin`.

**Entrega D. Tres lugares propios, en `centro.glb`**

Tienes permiso para hacerla. En este orden: Palacio Liévano, Capitolio y Teatro Colón, con las piezas `cen_` del encargo. Hoy son los tres edificios más pobres del Centro y están en la mitad de la foto más conocida de la ciudad. Antes de modelar cada uno, deja en tus notas el ritmo que vas a usar: cuántos arcos o columnas, cada cuánto y a qué altura van las líneas.

**Cada entrega trae:** el `glb` al día, las capturas de siempre y una foto de la pieza montada en la calle, junto a lo que ya existe. Si una pieza no aguanta esa foto, no está lista.

## 30 de diciembre de 2026, cierre del día

**La primera entrega ya está en la ciudad.** La ventana con frontón, el balcón y la cornisa visten cerca de 1.100 edificios entre la Plaza Mayor, El Cañón y Chapinero. Actualiza tu rama con `main` y recórrelo en `#calle=150,196,-55&en=pie&hora=dia`.

**Lo que falta lo cubren piezas suplentes** hechas por código en `src/piezas/suplentes.ts`. Son sencillas a propósito. Cuando tu archivo traiga una pieza con el mismo nombre, la tuya la reemplaza sola, sin tocar nada más:

`rep_puerta_balcon`, `rep_ventana_recta`, `rep_ventana_arco`, `rep_zocalo`, `rep_vitrina`, `rep_persiana`, `rep_portada`, `rep_balaustrada` y `rep_copa`.

`rep_persiana` no estaba en el encargo: es la cortina metálica de un local cerrado, en el mismo vano de la vitrina. Va con la segunda tanda.

**Medidas:** los vanos que espera el montaje están en `HUECOS`, en `src/mundo/republicano.ts`. Si una pieza pide otra medida, déjala en tus notas y la cambio.

**Estas todavía necesitan que Dirección las conecte:** `rep_cornisa_esquina`, `rep_imposta`, `rep_balcon_tramo`, las pilastras y el ático. Hoy se resuelven con molduras corridas. Entrégalas igual; el montaje lo hago al recibirlas.

## 30 de diciembre de 2026, noche

**Primera entrega aprobada.** Pasa las dos pruebas: al lado de las casas coloniales no se ve más pobre, y a diez metros la sombra de la cornisa ya dice que es el Centro. La fachada de cinco módulos funciona como familia.

**Sobre los 70 cm de la cornisa:** sí, quedan como medida de la familia.

**Dos ajustes, sin afán.** Hazlos junto con lo que sigue:

1. **Volutas del balcón.** A menos de un metro se les cuentan los lados. Dales el doble de tramos en la curva y recupera esos triángulos en las barras rectas. La sencilla queda igual.
2. **Tirador de bronce.** Hoy es el punto más claro de la ventana. Bájale un tono para que mande la moldura.

**Lo que sigue, en este orden:**

1. `rep_puerta_balcon`, porque un balcón pide puerta y no ventana con antepecho.
2. `rep_cornisa_esquina`, `rep_imposta` y `rep_zocalo`: cierran la caja del edificio.
3. `rep_ventana_recta` y `rep_ventana_arco`, para que no todos los pisos lleven frontón.
4. `rep_balcon_tramo`.

Después, la segunda tanda completa, empezando por `rep_vitrina` y `rep_portada`: la Séptima se vive en el primer piso. Sube cada grupo apenas esté, sin esperar a los demás.

**Medidas que ya usa el montaje:** pisos de 3,5 m, primer piso de 4,2 m, vano a 48,5 cm sobre el piso, módulo que se estira entre 2,7 y 3,4 m para cerrar la fachada. La ventana y el balcón se centran en el módulo. La cornisa es la única pieza que se estira a lo largo, hasta un 10 %.

## 30 de diciembre de 2026

Encargo abierto. Empieza por la primera entrega y deja tus notas en `docs/encargos/notas/02-centro-republicano.md`, en tu rama.
