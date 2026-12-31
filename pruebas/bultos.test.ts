import assert from 'node:assert/strict';
import test from 'node:test';
import { bultoDe, cajaEn, empuje, lejania, separar } from '../src/calle/bultos.ts';

const cerca = (a: number, b: number, e = 1e-6) => assert.ok(Math.abs(a - b) < e, `${a} no es ${b}`);

test('la caja de un vehículo va de la trompa hacia atrás y mira a donde mira el carro', () => {
  // Matriz de three por columnas: sin giro, con la trompa en (10, −20) y el cuerpo hacia +z, o sea al sur.
  const b = bultoDe([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 10, 3, 20, 1], 4.4, 1.8, 1.5);
  cerca(b.x, 10); cerca(b.y, -22.2); cerca(b.dx, 0); cerca(b.dy, 1); cerca(b.largo, 2.2); cerca(b.ancho, 0.9); cerca(b.z, 3); cerca(b.alto, 1.5);
});

test('quien se arrima al costado queda pegado a la lata y no a un círculo', () => {
  const b = cajaEn([0, 0], 0, [-2.2, 2.2, -0.9, 0.9], 0, 1.5), radio = 0.4;
  // En la esquina delantera, donde un círculo del largo del carro dejaría un hueco de más de un metro.
  const e = empuje(b, 2, 1.1, radio)!; cerca(e[0], 0); cerca(1.1 + e[1], 1.3); assert.equal(empuje(b, 2, 1.31, radio), undefined);
  cerca(lejania(b, 5.2, 0), 3); assert.equal(lejania(b, 1, 0.5), 0);
});

test('desde adentro sale por el lado más corto, sin importar el giro', () => {
  for (const giro of [0, 0.7, 2.4, -1.9]) {
    const b = cajaEn([50, 80], giro, [-3, 3, -1, 1], 0, 1), n = [Math.sin(giro), -Math.cos(giro)], x = 50 + n[0] * 0.6, y = 80 + n[1] * 0.6, e = empuje(b, x, y, 0.5)!;
    cerca(lejania(b, x + e[0], y + e[1]), 0.5, 1e-9); cerca(Math.hypot(...e), 0.9, 1e-9);
  }
});

test('la caja quieta respeta el largo, el frente y el sitio de la pieza', () => {
  // Un seto de 1,6 m puesto medio metro detrás de la línea de una verja que corre hacia el norte.
  const b = cajaEn([5, 5], Math.PI / 2, [-0.8, 0.8, -0.8, -0.2], 0, 0.95); cerca(b.x, 4.5); cerca(b.y, 5); cerca(b.largo, 0.8); cerca(b.ancho, 0.3);
});

test('dos carros que se montan se separan por donde menos se metieron y quedan tocándose', () => {
  const quieto = cajaEn([0, 0], 0.4, [-2.2, 2.2, -0.85, 0.85], 0, 1.5);
  for (const [x, y, giro] of [[3.6, 1.2, 0.4], [0.4, 1.4, 0.55], [-2.6, -1.1, 2], [1, -1.5, 1.2]]) {
    const yo = cajaEn([x, y], giro, [-2, 2, -0.8, 0.8], 0, 1.4), e = separar(yo, quieto); assert.ok(e, `no chocan en ${x},${y}`); const fuera = { ...yo, x: yo.x + e[0] * 1.0001, y: yo.y + e[1] * 1.0001 };
    assert.equal(separar(fuera, quieto), undefined); const casi = separar({ ...yo, x: yo.x + e[0] * 0.98, y: yo.y + e[1] * 0.98 }, quieto); assert.ok(casi && Math.hypot(...casi) < Math.hypot(...e) * 0.021);
  }
  assert.equal(separar(cajaEn([4.3, 1.9], 0.4, [-2, 2, -0.8, 0.8], 0, 1.4), quieto), undefined);
});
