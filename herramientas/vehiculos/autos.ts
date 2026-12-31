// Hornea los vehículos hechos en el taller. Uso: node herramientas/vehiculos/autos.ts [id ...]
import { writeFileSync } from 'node:fs';
import type { Ficha, Rueda } from '../../src/vehiculos/formato.ts';
import type { Obra } from './auto.ts';
import { cuenta, hornear, Paquete, vacia, type Meta } from './malla.ts';
import carros from './modelos/carros.ts';
import motos from './modelos/motos.ts';
import zapatico from './modelos/zapatico.ts';

type Pedido = { id: string; nombre: string; hacer: () => Obra; ruedas: Rueda[]; meta: Meta; metaRueda: Meta };
const TALLER: Pedido[] = [zapatico, ...carros, ...motos];
const ids = process.argv.slice(2);
for (const { id, nombre, hacer, ruedas, meta, metaRueda } of TALLER.filter((t) => !ids.length || ids.includes(t.id))) {
  const t0 = performance.now(), o = hacer(), p = new Paquete(), m = o.m, t1 = performance.now();
  const r = hornear(p, o.rueda, vacia(), metaRueda, -m.llanta.r, 0.35, undefined, { salon: vacia() });
  const niveles = hornear(p, o.opaca, o.vidrio, meta, 0, 0.6, o.adorno, { salon: o.salon, sobre: o.sobre });
  const letreros = o.letreros.map((l) => ({ que: l.que, vertices: [p.meter(new Uint8Array(new Float32Array(l.v).buffer)), l.v.length / 8] as [number, number], indices: [p.meter(new Uint8Array(new Uint16Array(l.i).buffer)), l.i.length, 2] as [number, number, 2] }));
  const ficha: Ficha = { publico: id === 'zonal' || id === 'buseta', id, nombre, credito: 'Hecho para este mundo', largo: m.largo, ancho: m.ancho, alto: m.alto, tramos: [{ largo: m.largo, niveles, ruedas, letreros }], ruedas: { rin: { a: r.a, b: r.b } } }, b = p.cerrar(ficha); writeFileSync(`public/arte/vehiculos/${id}.bin`, b);
  console.log(id, `${(b.length / 1e6).toFixed(2)} MB`, `${((o.opaca.idx.length + o.salon.idx.length + o.vidrio.idx.length) / 3000).toFixed(0)}k → ${(['a', 'b', 'c'] as const).map((k) => cuenta(niveles[k])).join('/')}`, niveles.a.map((q) => `${q.nombre} ${q.indices[1] / 3}`).join(', '), `rueda ${cuenta(r.a)}`, `${((t1 - t0) / 1000).toFixed(1)} + ${((performance.now() - t1) / 1000).toFixed(1)} s`);
}
