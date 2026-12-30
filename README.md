# Bogotá

Una Bogotá propia para recorrer desde el navegador: a pie, en bici, en buseta, en TransMilenio, en cable o en metro.

![Ciudad Bolívar desde el cable](docs/capturas/transmicable.jpg)

No copia la ciudad real ni la encoge. La compone de nuevo, con los cerros al oriente, 168 lugares, 83 barrios y suficiente ladrillo, neblina y cables para que un bogotano la reconozca apenas la ve.

| | |
|---|---|
| ![Mapa](docs/capturas/mapa.jpg) | ![Metro sobre la Caracas](docs/capturas/metro.jpg) |
| ![Chapinero de noche](docs/capturas/chapinero-noche.jpg) | ![Vía a La Calera](docs/capturas/via-calera.jpg) |

## Estado

Primera etapa terminada: la ciudad completa existe, se recorre en once medios de transporte y tiene su estilo definido. Lo que sigue es subir el detalle, cuadra por cuadra. El plan está en [construcción del mundo](docs/construccion-del-mundo.md).

Está pensada para computador. En celular hoy abre, pero no se prueba ni se promete.

## Abrirla

Necesitas [Node](https://nodejs.org) 22.18 o más reciente.

```bash
npm install
```

```bash
npm run dev
```

La primera vez tarda unos segundos en generar la ciudad.

## Controles

| Tecla | Acción |
|---|---|
| WASD o flechas | Moverse o conducir |
| Mayús | Correr |
| Espacio | Freno de mano |
| 1 a 0 | Cambiar de medio |
| Arrastrar | Mirar alrededor |
| M o Esc | Abrir el mapa |

## Documentos

| Documento | De qué trata |
|---|---|
| [Visión](docs/vision.md) | Qué es y qué no es |
| [Análisis de la ciudad](docs/analisis-de-la-ciudad.md) | Cómo se eligió lo que entra |
| [Plano maestro](docs/plano-maestro.md) | Tamaño, composición, límites y metro |
| [Lugares](docs/lugares.md) | Los 168, por distrito |
| [Transporte y exploración](docs/transporte-y-exploracion.md) | Qué se puede hacer y dónde |
| [Dirección de arte](docs/direccion-de-arte.md) | Cómo se tiene que ver |
| [Construcción del mundo](docs/construccion-del-mundo.md) | Lo que sigue y en qué orden |
| [Producción](docs/produccion.md) | Frentes, hitos y contratos |
| [Arquitectura](docs/arquitectura.md) | Cómo está hecho |

## Comandos

| Comando | Qué hace |
|---|---|
| `npm run dev` | Genera la ciudad y la abre en local |
| `npm run build` | Prepara la versión para publicar |
| `npm test` | Comprueba el plano |
| `npm run revisar` | Muestra las medidas de la composición |
| `npm run fichas` | Actualiza la lista de lugares |

## Licencia

Código bajo [MIT](LICENSE). Datos y tipografías en [créditos](CREDITOS.md).

Obra de ficción inspirada en Bogotá. No sirve para ubicarse en la ciudad real.
