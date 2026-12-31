# Vehículos de la ciudad

Igual que los lugares: primero se mira qué reconoce la gente y después se modela. Datos en [datos/vehiculos.json](../datos/vehiculos.json); esta página sale de `npm run catalogos`.

El puntaje va de 1 a 5: 30 % qué tanto se ve en la calle, 20 % silueta, 20 % identidad bogotana, 20 % gusto al manejarlo y 10 % contraste con los demás.

## Transporte público

| Vehículo | Puntaje | Por qué está | Lo que dicen los datos | Estado |
|---|---|---|---|---|
| Taxi zapatico | 4,9 | Amarillo, bajito y se mete por donde no cabe |  | En la calle |
| Articulado de TransMilenio | 4,8 | Rojo, larguísimo y con carril propio |  | En la calle |
| Buseta | 4,7 | Tabla en el parabrisas, franjas de colores y «siga que atrás hay puesto» | Los buses tradicionales salieron de servicio el 31 de diciembre de 2021. Aquí queda alguna, y verla es un hallazgo. | Rareza |
| TransMiCable | 4,7 | Cabinas rojas sobre los tejados |  | En la calle |
| Metro de la Línea 1 | 4,5 | Seis vagones en pruebas sobre el viaducto |  | En la calle |
| Biarticulado | 4,4 | Dos fuelles que se doblan en cada curva |  | En la calle |
| Zonal azul del SITP | 4,2 | El azul que une cada barrio con lo demás |  | En la calle |
| Dual de la Séptima | 4,1 | Sale de la troncal y sigue por la calle |  | En la calle |
| Articulado eléctrico | 3,6 | El mismo largo, sin el ruido |  | En la calle |

## Motos y bicis

| Vehículo | Puntaje | Por qué está | Lo que dicen los datos | Estado |
|---|---|---|---|---|
| Domiciliario | 4,8 | Maleta naranja y afán |  | En la calle |
| Moto de trabajo | 4,5 | La que más se ve y la que siempre llega primero | En el país, seis de cada diez vehículos son motos (RUNT, 2025). | En la calle |
| Bicitaxi | 4,5 | Techo de lona y parlante, a la salida del portal |  | Por modelar |
| Bicicleta de ciclovía | 4,4 | Los domingos la ciudad es suya |  | Con el modelo viejo |

## Carros

| Vehículo | Puntaje | Por qué está | Lo que dicen los datos | Estado |
|---|---|---|---|---|
| Amigo fiel | 4,7 | Palanca en el tablero y cuarenta años de paseos |  | Rareza |
| Campero | 4,2 | Alto para el hueco y para el puente festivo |  | En la calle |
| Compacto de cinco puertas | 3,7 | El primer carro de media ciudad |  | En la calle |
| Sedán | 3,5 | Baúl grande, siempre lleno de mercado |  | En la calle |
| Camioneta eléctrica | 3,5 | Hace poco no había ninguna |  | En la calle |
| Camioneta familiar gris | 2,9 | Hay una sola en toda la ciudad. Hay que encontrarla |  | Escondida |

## Oficios y memoria

| Vehículo | Puntaje | Por qué está | Lo que dicen los datos | Estado |
|---|---|---|---|---|
| Zorra | 4,2 | El caballo que ya no se ve, y que todos recuerdan | Se sustituyeron por carros desde 2013 (Decreto 040). | Por decidir |
| Chiva rumbera | 4,0 | Luces, vallenato y una curva muy cerrada |  | Por modelar |
| Carreta de reciclaje | 3,9 | Cartón más alto que quien la empuja |  | Por modelar |
| Carrito de tintos | 3,9 | Termos, cigarrillos y minutos |  | Por modelar |
| Willys | 3,9 | Baja de La Calera cargado de papa |  | Por modelar |
| Camioncito de trasteos | 3,9 | El colchón amarrado y el perro adelante |  | Por modelar |
| Camión de la basura | 3,6 | Dos corriendo atrás a las once de la noche |  | Por modelar |

## Cómo se hacen

- **Buses troncales y metro** vienen del simulador de TransMilenio del mismo autor. `herramientas/vehiculos/simulador.ts` los lee, tira lo que nadie ve y les calcula la sombra de los rincones.
- **Todo lo demás es modelado propio.**
- **Los carros de todos los días** (taxi, compacto, sedán, campero y la camioneta familiar) y el **amigo fiel** salen de una sola piel de lata, como la de un carro de verdad. Una ficha con las medidas del real la dobla; después se cortan los huecos de vidrios, farolas y rejillas, y encima van empaques, juntas y herrajes. El taller común es `herramientas/vehiculos/coche.py`, con `salon.py` para el interior y `rines.py` para las ruedas. `salon.py` trae tres tableros: el moderno, uno clásico, plano y con la palanca saliendo del centro, y el de pantalla.
- **La buseta y el zonal azul** comparten `colectivo.py`: salón completo, puertas de dos hojas y tablero de ruta.
- **Las motos** se arman pieza por pieza en `modelos/moto.py`; quien las maneja sale de `quien.py`, con su ropa cosida en `cuerpos.py`.
- **La camioneta eléctrica** sale del mismo taller, con lo suyo: trompa cerrada, techo de vidrio de punta a punta, manijas al ras, piso plano sin exhosto y un tablero que es casi solo pantalla. Al andar no ruge: zumba.
- **Tres niveles por modelo**: de cerca unos 100.000 triángulos con salón, timón y sillas en los carros; a media distancia unos 5.000; al fondo unos 600.
- **Cuando llovizna**, la lata y los vidrios se llenan de gotas con relieve. De lejos solo queda la pintura más lustrosa.
- **Sin marcas.** Se respetan las proporciones, no los emblemas.
- Para mirarlos con calma está la **vitrina**: botón «Ver los vehículos» en el mapa, o `#vitrina` en la dirección.
