// Hornea los vehículos hechos en el taller. Uso: node herramientas/vehiculos/autos.ts [id ...]
import { writeFileSync } from 'node:fs';
import type { Ficha, Rueda } from '../../src/vehiculos/formato.ts';
import { rueda, ruedas, type Obra, type Rin } from './auto.ts';
import { cuenta, hornear, Paquete, vacia, type Malla, type Meta } from './malla.ts';
import amigo from './modelos/amigo.ts';
import colectivos from './modelos/colectivos.ts';
import corrientes from './modelos/corrientes.ts';
import familiar from './modelos/familiar.ts';
import motos from './modelos/motos.ts';
import ye from './modelos/ye.ts';
import zapatico from './modelos/zapatico.ts';

type Pedido = { id: string; nombre: string; hacer: () => Obra & { salon?: Malla; rueda?: Malla; sobre?: Malla }; rin?: Rin; meta?: Meta; metaRueda?: Meta; llanta?: () => Malla; ruedas?: Rueda[] };
const TALLER: Pedido[] = [familiar, zapatico, amigo, ye, ...corrientes, ...motos, ...colectivos];
const ids = process.argv.slice(2);
for (const { id, nombre, hacer, rin, llanta, ruedas: donde, meta = { a: 34000, b: 3000, c: 340 }, metaRueda = { a: 5200, b: 480, c: 60 } } of TALLER.filter((t) => !ids.length || ids.includes(t.id))) {
  const t0 = performance.now(), o = hacer(), p = new Paquete(), m = o.m, t1 = performance.now();
  const rMalla = o.rueda ?? llanta?.() ?? rueda(m.llanta, rin!);
  const r = hornear(p, rMalla, vacia(), metaRueda, -m.llanta.r, 0.35, undefined, o.rueda ? { salon: vacia() } : undefined);
  const niveles = hornear(p, o.opaca, o.vidrio, meta, 0, 0.6, o.adorno, o.salon ? { salon: o.salon, sobre: o.sobre } : undefined);
  const letreros = o.letreros.map((l) => ({ que: l.que, vertices: [p.meter(new Uint8Array(new Float32Array(l.v).buffer)), l.v.length / 8] as [number, number], indices: [p.meter(new Uint8Array(new Uint16Array(l.i).buffer)), l.i.length, 2] as [number, number, 2] }));
  const ficha: Ficha = { publico: id === 'zonal' || id === 'buseta', id, nombre, credito: 'Hecho para este mundo', largo: m.largo, ancho: m.ancho, alto: m.alto, tramos: [{ largo: m.largo, niveles, ruedas: donde ?? ruedas(m), letreros }], ruedas: { rin: { a: r.a, b: r.b } } }, b = p.cerrar(ficha); writeFileSync(`public/arte/vehiculos/${id}.bin`, b);
  console.log(id, `${(b.length / 1e6).toFixed(2)} MB`, `${((o.opaca.idx.length + (o.salon?.idx.length ?? 0) + o.vidrio.idx.length) / 3000).toFixed(0)}k → ${(['a', 'b', 'c'] as const).map((k) => cuenta(niveles[k])).join('/')}`, niveles.a.map((q) => `${q.nombre} ${q.indices[1] / 3}`).join(', '), `rueda ${cuenta(r.a)}`, `${((t1 - t0) / 1000).toFixed(1)} + ${((performance.now() - t1) / 1000).toFixed(1)} s`);
}
