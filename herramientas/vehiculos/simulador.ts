// Trae los buses y el metro del simulador de TransMilenio, proyecto hermano y privado, y los hornea para el mundo.
// Uso: SIMULADOR=<carpeta> <carpeta>/node_modules/.bin/tsx herramientas/vehiculos/simulador.ts [id ...]. Solo lee esa carpeta.
import { writeFileSync } from 'node:fs';
import { ACABADO as A, type Ficha, type Letrero, type Rueda, type Tramo } from '../../src/vehiculos/formato.ts';
import { cuenta, hornear, Paquete, unir, vacia, type Malla, type Meta } from './malla.ts';

const casa = process.env.SIMULADOR; if (!casa) throw new Error('Falta SIMULADOR=<carpeta del simulador>');
const trae = (ruta: string) => import(`${casa}/${ruta}`);
// El simulador dibuja sus letreros en un lienzo; aquí no hace falta ninguno.
const nada: unknown = new Proxy(() => nada, { get: (_, k) => (k === Symbol.toPrimitive ? () => 10 : nada), set: () => true });
Object.assign(globalThis, { document: { createElement: () => ({ getContext: () => nada }) } });
const T = await trae('node_modules/three/build/three.module.js'), { catalog, runningGear, endFrames } = await trae('src/vehicle/fleet'), { Section } = await trae('src/vehicle/parts'), { buildBus } = await trae('src/vehicle/bus'), { buildTrain } = await trae('src/vehicle/train');

const FLOTA: { id: string; de: string; nombre: string; meta: Meta }[] = [
  { id: 'articulado', de: 'brtart', nombre: 'Articulado de TransMilenio', meta: { a: 42000, b: 5200, c: 620 } },
  { id: 'biarticulado', de: 's5bi', nombre: 'Biarticulado de TransMilenio', meta: { a: 36000, b: 4600, c: 560 } },
  { id: 'electrico', de: 'attivi', nombre: 'Articulado eléctrico', meta: { a: 42000, b: 5200, c: 620 } },
  { id: 'dual', de: 'vhy', nombre: 'Dual de la Séptima', meta: { a: 46000, b: 5600, c: 680 } },
  { id: 'metro', de: 'crrc', nombre: 'Metro de la Línea 1', meta: { a: 34000, b: 4200, c: 520 } },
];
const tintas = new Map<string, { name: string }>(), tinta = (name: string) => tintas.get(name) ?? tintas.set(name, Object.assign(new T.MeshBasicMaterial(), { name })).get(name)!;
const paleta = new Proxy({ night: false, wet: false, led: () => tinta('led'), sign: (k: string) => tinta(`sign:${k}`), label: (s: string) => tinta(`label:${s}`) }, { get: (o: Record<string, unknown>, k: string) => o[k] ?? tinta(k) });
const VIDRIOS = new Set(['coachGlass', 'windshield', 'window', 'pane', 'trainGlass']);
const ACABADOS: Record<string, number> = { enamel: A.pintura, plastic: A.plastico, rubber: A.caucho, gasket: A.caucho, rubberfloor: A.caucho, metal: A.metal, rim: A.metal, lining: A.salon, light: A.salon, head: A.farola, brake: A.stop, indicator: A.direccional };
/** Lo que se vuelve a escribir con letra propia; los emblemas de fábrica se quedan por fuera. */
const que = (material: string, letrero?: string) => letrero ? ({ front: 'ruta', rear: 'ruta-atras', side: 'ruta-lado', code: 'ruta-atras' } as Record<string, string>)[letrero] : /^sign:(tmword|slimWord)|^label:T r a n s/.test(material) ? 'nombre' : /^sign:fleet/.test(material) ? 'numero' : /^sign:plate/.test(material) ? 'placa' : /^sign:metroLogo/.test(material) ? 'metro' : /^label:101\d\d/.test(material) ? 'numero' : undefined;
/** Ancho sobre alto con que se dibuja cada letrero en `materia.ts`. */
const FORMA: Record<string, number> = { ruta: 8, 'ruta-atras': 5.6, 'ruta-lado': 6.7, nombre: 6.4, numero: 2.8, placa: 2.3, metro: 3.6 };
const srgb = (v: number) => (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055);

type Nodo = { visible: boolean; matrixWorld: unknown; children: Nodo[]; geometry?: { index?: { array: ArrayLike<number> }; attributes: Record<string, { count: number; getX(i: number): number; getY(i: number): number; getZ(i: number): number }> }; material: { name: string }; position: { x: number; y: number; z: number } };
function meter(m: Malla, o: Nodo, base: unknown, fin: number, tono?: [number, number, number]) {
  const g = o.geometry!, M = new T.Matrix4().multiplyMatrices(base, o.matrixWorld), N = new T.Matrix3().getNormalMatrix(M), p = new T.Vector3(), desde = m.pos.length / 3, { position, normal, color } = g.attributes;
  for (let i = 0; i < position.count; i++) { p.fromBufferAttribute(position, i).applyMatrix4(M); m.pos.push(p.x, p.y, p.z); p.fromBufferAttribute(normal, i).applyMatrix3(N).normalize(); m.nor.push(p.x, p.y, p.z); if (tono) m.col.push(...tono); else if (color) m.col.push(srgb(color.getX(i)), srgb(color.getY(i)), srgb(color.getZ(i))); else m.col.push(1, 1, 1); m.fin.push(fin); }
  const ids = g.index?.array, alreves = M.determinant() < 0; for (let i = 0; i < (ids?.length ?? position.count); i += 3) { const [a, b, c] = [0, 1, 2].map((k) => (ids ? ids[i + k] : i + k) + desde); m.idx.push(a, ...(alreves ? [c, b] : [b, c])); }
}

const pedidos = process.argv.slice(2);
for (const { id, de, nombre, meta } of FLOTA.filter((f) => !pedidos.length || pedidos.includes(f.id))) {
  const v = catalog.find((c: { id: string }) => c.id === de), medidas = runningGear(v), tren = v.model === 'metro', p = new Paquete(), cortes: number[] = [...medidas.joints, medidas.length], ficha: Ficha = { publico: true, id, nombre, credito: 'Simulador de TransMilenio, proyecto hermano', largo: medidas.length, ancho: tren ? 2.9 : 2.6, alto: tren ? 3.9 : 3.5, tramos: [], ruedas: {} };
  let antes = 0, aviso = '';
  cortes.forEach((fin, n) => {
    const desde = antes; antes = fin; if (tren && n > 1 && n < cortes.length - 1) return;
    const s = new Section(paleta, v.model, desde, fin, n === 0, fin === medidas.length, v); if (tren) buildTrain(s); else buildBus(s); s.open(0, -1);
    s.lights.forEach((l: Nodo) => (l.visible = true)); s.root.updateMatrixWorld(true);
    const opaca = vacia(), vidrio = vacia(), ruedas: Rueda[] = [], quieto = new T.Matrix4(), avisos = new Map<string, Nodo[]>(), letra = new Map<unknown, string>(s.signs.map((g: { panel: unknown; kind: string }) => [g.panel, g.kind]));
    const recorrer = (o: Nodo, base: unknown, destino?: Malla) => {
      if (!o.visible) return;
      if (o.geometry) {
        const k = o.material.name, dicho = que(k, letra.get(o));
        if (dicho) avisos.set(dicho, [...(avisos.get(dicho) ?? []), o]);
        else if (letra.has(o) || /^(sign|label):|^(shadow|glow|glassInside|led|access|)$/.test(k)) void 0;
        else if (VIDRIOS.has(k) && !destino) meter(vidrio, o, base, A.vidrio, [0.07, 0.1, 0.11]);
        else meter(destino ?? opaca, o, base, ACABADOS[k] ?? A.mate);
      }
      for (const h of o.children) if (!s.axles.some((e: { node: Nodo }) => e.node === h)) recorrer(h, base, destino);
    };
    recorrer(s.root, quieto);
    for (const { node, front } of s.axles as { node: Nodo; front: boolean }[]) {
      const lado = node.position.x > 0 ? 1 : -1, modelo = front ? 'delantera' : 'trasera', m = vacia();
      ruedas.push({ x: node.position.x, y: node.position.y, z: node.position.z, r: node.position.y, giro: front, lado, modelo });
      if (lado < 0 || ficha.ruedas[modelo]) continue;
      recorrer(node, new T.Matrix4().copy(node.matrixWorld).invert(), m); const h = hornear(p, m, vacia(), { a: 2600, b: 420, c: 60 }, -node.position.y); ficha.ruedas[modelo] = { a: h.a, b: h.b };
    }
    const letreros = [...avisos].map(([dicho, nodos]): Letrero => {
      const datos: number[] = [], ids: number[] = [], q = new T.Vector3(), forma = FORMA[dicho];
      for (const o of nodos) {
        const g = o.geometry!, { position, normal, uv } = g.attributes, N = new T.Matrix3().getNormalMatrix(o.matrixWorld), base = datos.length / 8, lista = Array.from(g.index?.array ?? { length: position.count }, (v, i) => v ?? i), jefe = Array.from({ length: position.count }, (_, i) => i);
        const raiz = (i: number): number => (jefe[i] === i ? i : (jefe[i] = raiz(jefe[i])));
        for (let i = 0; i < lista.length; i += 3) for (const k of [1, 2]) jefe[raiz(lista[i + k])] = raiz(lista[i]);
        const pt = Array.from({ length: position.count }, (_, i) => { q.fromBufferAttribute(position, i).applyMatrix4(o.matrixWorld); return [q.x, q.y, q.z, uv.getX(i), uv.getY(i)]; }), cuadros = new Map<number, number[]>(); pt.forEach((_, i) => void (cuadros.get(raiz(i)) ?? cuadros.set(raiz(i), []).get(raiz(i))!).push(i));
        // Cada cuadro acomoda el texto a su forma sin estirarlo.
        for (const cuadro of cuadros.values()) {
          let ancho = 0, alto = 0; for (const i of cuadro) for (const j of cuadro.slice(0, 60)) { const [a, b] = [pt[i], pt[j]], d = Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); if (Math.abs(a[3] - b[3]) > 0.9 && Math.abs(a[4] - b[4]) < 0.05) ancho = Math.max(ancho, d); if (Math.abs(a[4] - b[4]) > 0.9 && Math.abs(a[3] - b[3]) < 0.05) alto = Math.max(alto, d); }
          const k = ancho && alto ? ancho / alto / forma : 1; for (const i of cuadro) { pt[i][3] = 0.5 + (pt[i][3] - 0.5) * Math.max(1, k); pt[i][4] = 0.5 + (pt[i][4] - 0.5) * Math.max(1, 1 / k); }
        }
        pt.forEach((w, i) => { q.fromBufferAttribute(normal, i).applyMatrix3(N).normalize(); datos.push(w[0], w[1], w[2], q.x, q.y, q.z, w[3], w[4]); }); for (const i of lista) ids.push(i + base);
      }
      return { que: dicho, vertices: [p.meter(new Uint8Array(new Float32Array(datos).buffer)), datos.length / 8], indices: [p.meter(new Uint8Array(new Uint16Array(ids).buffer)), ids.length, 2] };
    });
    const corte = tren || cortes.length === 1 ? undefined : endFrames(v), tramo: Tramo = { largo: fin - desde, niveles: hornear(p, unir([opaca]), vidrio, meta), ruedas, letreros, ...(corte && n > 0 ? { fuelle: { antes: corte.before, despues: corte.after } } : {}) };
    ficha.tramos.push(tramo); aviso += `  ${(opaca.idx.length / 3 / 1000).toFixed(0)}k→${(['a', 'b', 'c'] as const).map((k) => cuenta(tramo.niveles[k])).join('/')} [${letreros.map((l) => l.que).join(' ')}]`;
  });
  const b = p.cerrar(ficha); writeFileSync(`public/arte/vehiculos/${id}.bin`, b); console.log(id, `${(b.length / 1e6).toFixed(2)} MB`, aviso);
}
