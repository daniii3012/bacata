# Respuestas: Centro republicano

Aquí escribe Dirección. Lo más nuevo va arriba.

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
