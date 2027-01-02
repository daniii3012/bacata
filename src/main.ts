import * as THREE from 'three';
import { MapControls } from 'three/examples/jsm/controls/MapControls.js';
import { Cabins } from './calle/cabinas.ts';
import { Minimap } from './calle/minimapa.ts';
import { BLOCK, FIELD, losa, SolidWorld, STREET } from './calle/mundo-solido.ts';
import { Drive, within, type Input } from './calle/recorrido.ts';
import { Semaforos } from './calle/semaforos.ts';
import { Traffic } from './calle/transito.ts';
import { VEHICLES } from './calle/vehiculos.ts';
import { Carta } from './mapa/carta.ts';
import { Labels, type Label } from './mapa/etiquetas.ts';
import { Niebla } from './mapa/niebla.ts';
import { lucesDeLejos } from './arte/luces.ts';
import { buildCity } from './mundo/ciudad.ts';
import { cespedDeHitos, llegadaDe, lugarEn } from './mundo/hitos.ts';
import { laderas } from './mundo/laderas.ts';
import { cableRoutes, funicularTrack } from './mundo/lugares.ts';
import { loadPlan, Path, type Place, type Point } from './mundo/plano.ts';
import { THEMES, type Theme } from './mundo/tema.ts';
import { air, dress, grain, skyDome } from './arte/aire.ts';
import { Grass } from './arte/arboles.ts';
import { alSendero } from './mundo/verdes.ts';
import { Detail, type Parqueado } from './arte/detalle.ts';
import { escenas, MAIZ } from './piezas/escenas.ts';
import { cargarGente, Crowd, sueltas, type Quieto } from './arte/gente.ts';
import type { Accion } from './arte/gestos.ts';
import { Fauna } from './arte/fauna.ts';
import { cristal, topeDelSuelo } from './arte/materia.ts';
import { ALCANCES_MERCADO, mercados } from './piezas/mercado.ts';
import { ALCANCES_TORRES, emblemasAltos } from './piezas/torres.ts';
import { ALCANCES_TERMINALES, terminales } from './piezas/terminales.ts';
import { ALCANCES_TRANSMI, Hojas, rotulos, transmilenio } from './piezas/transmi.ts';
import { Lens } from './arte/lente.ts';
import { circunvalar } from './piezas/circunvalar.ts';
import { Barrio } from './piezas/cuadra.ts';
import { campus } from './piezas/campus.ts';
import { emblemas } from './piezas/emblemas.ts';
import { Kit, Reparto } from './piezas/kit.ts';
import { macarena } from './piezas/macarena.ts';
import { Manzanas } from './piezas/manzanas.ts';
import { ALCANCES_LADRILLO } from './piezas/ladrillera.ts';
import { ALCANCES_INGLESA } from './piezas/quinta.ts';
import { ALCANCES_COMERCIO } from './piezas/tendero.ts';
import { ALCANCES_QUINTA, quintaBolivar } from './piezas/quinta-bolivar.ts';
import { ALCANCES_CATEDRAL, primada } from './piezas/catedral.ts';
import { ALCANCES_HITOS, hitos, PIEZAS_HITOS } from './piezas/hitos.ts';
import { aguaDelMuseo } from './piezas/panoptico.ts';
import { delParque } from './piezas/parque-santander.ts';
import { deUsaquen } from './piezas/usaquen.ts';
import { deJulio } from './piezas/veinte-julio.ts';
import { deCampin } from './piezas/campin.ts';
import { deSalitre } from './piezas/salitre.ts';
import { deDorado } from './piezas/dorado.ts';
import { deMirador } from './piezas/mirador.ts';
import { dePlanetario } from './piezas/planetario.ts';
import type { Oferta } from './piezas/hito.ts';
import { fiesta } from './piezas/pintura.ts';
import { focosDelBarco } from './piezas/virgilio-barco.ts';
import { deVictorino } from './piezas/victorino.ts';
import { ALCANCES_MONSERRATE, monserrate, vagonFunicular } from './piezas/monserrate.ts';
import { ALCANCES_SANTAMARIA, santamaria } from './piezas/santamaria.ts';
import { ALCANCES } from './piezas/vecindad.ts';
import { completar } from './piezas/suplentes.ts';
import { pintadas } from './piezas/pintadas.ts';
import { pintura } from './piezas/pintura.ts';
import { Ambiente } from './sonido/ambiente.ts';
import { BARRIO, CATALOGO, RUTAS } from './vehiculos/catalogo.ts';
import { Flota, type Traje } from './vehiculos/flota.ts';
import { avisos, materia } from './vehiculos/materia.ts';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const mobile = matchMedia('(pointer: coarse)').matches || innerWidth < 700;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
type Mode = 'mapa' | 'recorrer' | 'sobrevuelo';

async function start() {
  const piezas = new Kit().cargar('colonial', 'menudo', 'aves', 'chorro', 'republicana', 'centro', 'barrio', 'inglesa', 'ladrillo', 'comercio', 'oficios', 'santamaria', 'monserrate', 'quinta', 'catedral', 'estaciones', 'mercado', 'perfil', 'colpatria', 'avianca', 'bacata', 'atrio', 'chile', ...PIEZAS_HITOS).then((k) => (completar(k), k)), [plan] = await Promise.all([loadPlan(), cargarGente()]), t = plan.terrain;
  const canvas = $<HTMLCanvasElement>('escena');
  air.uGrain.value = grain();
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' }), lens = new Lens(renderer); topeDelSuelo(renderer);
  renderer.setPixelRatio(Math.min(devicePixelRatio, mobile ? 1.1 : 1.35)); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(34, 1, 20, 26000);
  const city = await buildCity(plan, (share, text) => { $<HTMLProgressElement>('carga-barra').value = share; $('carga-texto').textContent = text; }, { treeShare: mobile ? 0.4 : 1 });
  scene.add(city.group);
  city.trees.retratar(renderer);
  const [pinta, { textura, laminas }, kit] = await Promise.all([pintura(renderer, { color: 512, relieve: 1024 }), pintadas(), piezas]); pinta.impreso.value = textura;
  const tejado = { cerca: 18, lejos: 90, sombra: false }, reparto = new Reparto(kit, pinta.material, { ...ALCANCES, ...ALCANCES_INGLESA, ...ALCANCES_LADRILLO, ...ALCANCES_COMERCIO, ...ALCANCES_SANTAMARIA, ...ALCANCES_MONSERRATE, ...ALCANCES_QUINTA, ...ALCANCES_CATEDRAL, ...ALCANCES_HITOS, ...ALCANCES_TRANSMI, ...ALCANCES_TERMINALES, ...ALCANCES_TORRES, ...ALCANCES_MERCADO, tejas: tejado, tejas_filo: tejado, teja_una: { ...tejado, lejos: 60 }, caballete: tejado, arbol: { cerca: 36, lejos: 260 }, buganvilla: { cerca: 28, lejos: 150 }, hiedra: { cerca: 28, lejos: 150 }, ...Object.fromEntries(['rep_ventana_fronton', 'rep_ventana_recta', 'rep_ventana_arco', 'rep_puerta_balcon', 'rep_zocalo', 'rep_vitrina', 'rep_persiana', 'rep_portada'].map((n) => [n, { cerca: 20, lejos: 85 }])), ...Object.fromEntries(['rep_balcon', 'rep_balcon_tramo', 'rep_balcon_cabo'].map((n) => [n, { cerca: 20, lejos: 110 }])), rep_imposta: { cerca: 16, lejos: 80 }, rep_almohadillado: { cerca: 16, lejos: 85 }, ...Object.fromEntries(['rep_mansarda', 'rep_buhardilla', 'rep_cupulin', 'rep_atico', 'rep_fronton'].map((n) => [n, { cerca: 28, lejos: 170 }])), rep_cornisa: { cerca: 24, lejos: 130 }, rep_cornisa_esquina: { cerca: 24, lejos: 130 }, cam_aula: { cerca: 34, lejos: 340 }, cam_aula_persiana: { cerca: 34, lejos: 340 }, cam_vidriera: { cerca: 26, lejos: 160 }, cam_columna: { cerca: 26, lejos: 260 }, cam_pasarela: { cerca: 26, lejos: 260 }, cam_reja: { cerca: 22, lejos: 170 }, cam_farol: { cerca: 22, lejos: 200 }, mac_ventanal: { cerca: 30, lejos: 340 }, mac_puerta: { cerca: 30, lejos: 340 }, mac_mata: { cerca: 16, lejos: 130 }, mac_roja: { cerca: 16, lejos: 130 }, mac_cuelga: { cerca: 16, lejos: 130 }, mac_tanque: { cerca: 22, lejos: 300 }, mac_aire: { cerca: 22, lejos: 200 }, /* Lo que se mira desde el otro lado de la plaza. */ ...Object.fromEntries([...kit.formas.keys()].filter((n) => n.startsWith('cen_')).map((n) => [n, { cerca: n.endsWith('columna') ? 46 : 32, lejos: 420 }])) }), manzanas = new Manzanas(plan, kit, pinta, city.facades, laminas, reparto, city.casco);
  const barrios = plan.cuadras.map((q) => new Barrio(plan, q, kit, pinta, city.facades, laminas, reparto)); const loma = laderas(plan), ladera = circunvalar(plan, kit, pinta, reparto), emblema = emblemas(plan, kit, pinta, reparto), nacional = campus(plan, kit, pinta, reparto, laminas), sede = macarena(plan, kit, pinta, reparto, laminas), toros = santamaria(plan, kit, pinta, reparto), cerro = monserrate(plan, kit, pinta, reparto), casona = quintaBolivar(plan, kit, pinta, reparto), iglesia = primada(plan, kit, pinta, reparto), notables = hitos(plan, kit, pinta, reparto); VEHICLES.find((v) => v.id === 'funicular')!.build = () => vagonFunicular(kit, pinta); const letras = rotulos(plan, [...plan.stations.map((s) => ({ nombre: s.nombre, linea: s.linea })), ...plan.lines.flatMap((l) => l.paradas.filter((p) => l.modo === 'cable' || (p.tipo === 'portal' && !l.modo)).map((p) => ({ nombre: p.nombre, linea: l.id })))].map((s) => ({ ...s, tinta: plan.lines.find((l) => l.id === s.linea)?.color ?? '#3f5a72' }))), vidrios = new Hojas(), avisosTm = new Hojas(), transmi = transmilenio(plan, kit, pinta, reparto, letras, vidrios, avisosTm), terminal = terminales(plan, kit, pinta, reparto, letras, avisosTm), centro = emblemasAltos(plan, kit, pinta, reparto), plaza = mercados(plan, kit, pinta, reparto); { const v = vidrios.malla(cristal()), a = avisosTm.malla(letras.material); v.renderOrder = 4; scene.add(transmi.grupo, terminal.grupo, centro.grupo, plaza.grupo, v, a); }
  scene.add(emblema.grupo, nacional.grupo, sede.grupo, toros.grupo, cerro.grupo, casona.grupo, iglesia.grupo, notables.grupo, reparto.grupo, manzanas.grupo, ladera.grupo, ...barrios.map((b) => b.grupo)); city.colliders.push(...barrios.flatMap((b) => b.choques()), ...nacional.choques, ...sede.choques, ...transmi.choques, ...terminal.choques, ...plaza.choques);
  const world = new SolidWorld(plan, city.colliders), drive = new Drive(plan, world), flota = new Flota(materia(pinta, avisos(RUTAS, BARRIO))), semaforos = new Semaforos(plan), traffic = new Traffic(plan, flota, semaforos, mobile ? 0.45 : 1); traffic.arrimar(terminal.buses); world.bultos = flota.bultos; drive.fichas = (m) => flota.modelos.get(m)?.ficha;
  manzanas.conocer(world, (x, y) => detail.callejera(x, y)); world.fijos = [...barrios.flatMap((b) => b.fijos()), ...ladera.fijos, ...nacional.fijos, ...sede.fijos, ...cerro.fijos, ...casona.fijos]; world.techos = [...barrios.flatMap((b) => b.techos()), ...toros.techos, ...cerro.techos, ...casona.techos, ...iglesia.techos, ...notables.techos, ...[...transmi.techos, ...terminal.techos, ...centro.techos, ...plaza.techos].map((c) => ({ ...c, abierto: true }))];
  const vereda = alSendero(plan), cantero = cespedDeHitos(plan), grass = new Grass({ height: (x, y) => loma.suelo(x, y) ?? t.height(x, y) - (cantero(x, y) ? 0.15 : 0) }, (x, y) => { const v = vereda(x, y); if (v < 0.06) return false; const prado = (a: number, b: number) => { const s = world.at(a, b); return s === FIELD || (losa(s) && v < 3.4); }; return prado(x, y) && [[1, 0], [-1, 0], [0, 1], [0, -1]].every(([a, b]) => prado(x + a, y + b)) && !loma.mirador(x, y) && t.slope(x, y) < 0.8; }, mobile ? 16 : 30); scene.add(grass.mesh);
  for (const n of ['bolsa', 'maletin', 'coche', 'paraguas_cerrado']) kit.formas.set(`vec_${n}`, sueltas.get(n)!); for (const n of ['paloma', 'paloma_vuelo', 'copeton_vuelo', 'mirla_vuelo']) sueltas.set(n, kit.formas.get(n)!);
  const posa = (x: number, y: number) => { const libre = world.resolve(x, y, 0.3, t.height(x, y)); if (Math.hypot(libre.x - x, libre.y - y) > 0.02 || world.raso(x, y) !== undefined) return undefined; const s = world.at(x, y); return s === FIELD ? 'prado' : losa(s) ? (vereda(x, y) < 0.4 ? 'prado' : 'plaza') : s === BLOCK ? 'anden' : undefined; };
  const fauna = new Fauna(sueltas, (x, y) => (loma.suelo(x, y) ?? t.height(x, y)) + world.lift(x, y), posa), crowd = new Crowd(plan, mobile ? 0.5 : 1, (x, y, anden) => world.lift(x, y, Infinity, anden), fauna), vecinos: Quieto[] = [...barrios.flatMap((b) => b.gente()), ...ladera.gente, ...nacional.gente, ...sede.gente, ...toros.gente, ...cerro.gente, ...casona.gente, ...iglesia.gente, ...notables.gente, ...transmi.gente, ...terminal.gente, ...centro.gente, ...plaza.gente, ...escenas()]; crowd.rondar(transmi.rutas, 77, 'oficina'); crowd.rondar(terminal.rutas, 78, 'oficina'); crowd.rondar(centro.rutas, 79, 'oficina'); crowd.rondar(plaza.rutas, 80, 'casa'); crowd.rondar(cerro.rutas, 81, 'casa'); crowd.rondar(casona.rutas, 82, 'casa'); crowd.rondar(iglesia.rutas, 83, 'casa'); crowd.rondar(notables.rutas, 84, 'oficina'); for (const b of barrios) crowd.rondar(b.rutas(world)); crowd.rondar(nacional.rutas, 47); crowd.rondar(sede.rutas, 16); const detail = new Detail(plan, world, [...barrios.flatMap((b) => b.faroles()), ...city.faroles, ...ladera.faroles, ...emblema.faroles, ...nacional.faroles, ...sede.faroles, ...toros.faroles, ...cerro.faroles, ...casona.faroles, ...iglesia.faroles, ...notables.faroles, ...transmi.faroles, ...terminal.faroles, ...centro.faroles, ...plaza.faroles], semaforos.postes); scene.add(semaforos.luces, crowd.group, detail.group);
  world.gente = crowd.cuerpos; const parque = delParque(plan), victorino = deVictorino(plan), usaquen = deUsaquen(plan), julio = deJulio(plan), campin = deCampin(plan), salitre = deSalitre(plan), dorado = deDorado(plan), mirador = deMirador(plan), estelar = dePlanetario(plan); detail.fijar(notables.carros ?? []); fauna.comederos = [...MAIZ, parque.maiz, victorino.maiz, usaquen.maiz, julio.maiz, campin.maiz, salitre.maiz, dorado.maiz, mirador.maiz, estelar.maiz];
  const ambiente = new Ambiente([...barrios.flatMap((b) => b.focos()), ...casona.focos, parque.agua, aguaDelMuseo(plan), ...victorino.focos, ...usaquen.focos, ...julio.focos, ...campin.focos, ...salitre.focos, ...dorado.focos, ...mirador.focos, ...estelar.focos, ...focosDelBarco(plan)]);
  drive.group.visible = false; drive.convoy.visible = false;
  const clothe = (root: THREE.Object3D) => root.traverse((o) => { const m = (o as THREE.Mesh).material; if (m) for (const one of Array.isArray(m) ? m : [m]) if (!(one as THREE.MeshBasicMaterial).isMeshBasicMaterial) dress(one); });
  clothe(city.group);
  // Los vehículos llegan de a pocos: la ciudad abre sin esperarlos.
  for (const c of CATALOGO) void flota.cargar(c.modelo).then(() => (dirty = 3));
  const cabins = new Cabins(plan); scene.add(drive.group, drive.convoy, flota.grupo, cabins.group);
  // El mapa es otra hoja: el mundo pintado solo se dibuja cuando se recorre. `vista=mundo` lo muestra desde arriba para revisarlo.
  const album = new Set<string>(JSON.parse(localStorage.getItem('album') ?? '[]')), bruma = new Niebla(plan.limits, plan.perimeters), carta = new Carta(plan, city.group, bruma), minimap = new Minimap(plan, carta, $<HTMLCanvasElement>('minimapa')), pintado = new URLSearchParams(location.hash.slice(1)).get('vista') === 'mundo';
  // Niebla de exploración: quien ya tenía lugares visitados los encuentra despejados.
  if (!bruma.retomar(localStorage.getItem('niebla-mapa'))) for (const p of plan.places) if (album.has(p.id)) bruma.destapar(...p.pos, 210);
  let velada = localStorage.getItem('niebla') !== 'no' && !pintado, velo = velada ? 1 : 0; carta.velar(velo);
  const conocido = (p: Point) => !velada || bruma.sabe(...p) > 0;
  const zoneOf = new Map(plan.zones.map((z) => [z.id, z]));

  // Luz y cielo -------------------------------------------------------------
  const sun = new THREE.DirectionalLight(), ambient = new THREE.HemisphereLight(); scene.add(sun, sun.target, ambient);
  sun.castShadow = true; sun.shadow.mapSize.setScalar(mobile ? 1024 : 4096); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.12;
  lens.sol = sun; const dome = skyDome(); scene.add(dome);
  let theme: Theme = 'dia', mode: Mode = 'mapa';
  const light = (next: Theme) => {
    theme = next; const k = THEMES[next]; document.body.dataset.hora = next;
    air.uSky.value.set(k.sky); air.uHaze.value.set(k.haze); air.uGlow.value.set(k.glow); air.uSunTone.value.set(k.sun); air.uNight.value = k.night; air.uWet.value = k.wet; air.uClouds.value = k.clouds; air.uSun.value.set(...k.sunAt).normalize();
    sun.color.set(k.sun); sun.intensity = k.sunPower; ambient.color.set(k.ambient); ambient.groundColor.set(k.ground); ambient.intensity = k.ambientPower;
    Object.assign(lens.look, { exposure: k.exposure, bloom: k.bloom, split: k.split, saturation: k.saturation, haces: k.haces }); air.uRebote.value = k.rebote; lens.look.shade.set(k.shade); lens.look.light.set(k.light);
    carta.tema(next); renderer.setClearColor(carta.cielo); pinta.cielo(); haze(); for (const b of $('horas').querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.hora === next)); dirty = 3;
  };
  let bruma0 = 0; const haze = () => { air.uThick.value = bruma0 = THEMES[theme].thick * ({ mapa: 0.1, sobrevuelo: 0.55, recorrer: 1 } as Record<string, number>)[mode]; lens.look.contact = mode === 'mapa' ? 0.75 : 1; };
  let dirty = 3, /** Se arman la primera vez que cae la noche. */ lejanas: ReturnType<typeof lucesDeLejos> | undefined;

  // Transporte dibujado sobre el mapa ----------------------------------------
  const network = new THREE.Group(); network.visible = false; network.name = 'transporte'; (pintado ? scene : carta.hoja).add(network);
  const paths = new Map(plan.avenues.map((a) => [a.id, a.line]));
  const draw = (line: Point[], color: string, lift: number) => { const path = new Path(line), points: THREE.Vector3[] = []; for (let d = 0; d <= path.length + 20; d += 20) { const p = path.sample(d); points.push(new THREE.Vector3(p.x, t.height(p.x, p.y) + lift, -p.y)); } const mesh = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points), Math.max(8, points.length), 7, 6), new THREE.MeshBasicMaterial({ color, depthTest: false, transparent: true, opacity: 0.94 })); mesh.renderOrder = 20; network.add(mesh); };
  for (const l of plan.lines) for (const line of l.trazado ? [l.trazado] : (l.ejes ?? []).map((id) => paths.get(id)!)) draw(line, l.color, l.modo ? 24 : 12);
  draw(funicularTrack(plan), '#7a4a3a', 14); draw(cableRoutes(plan)[1].line, '#9a4b3c', 22);

  // Etiquetas ------------------------------------------------------------------
  const up = (p: Point, lift = 0) => new THREE.Vector3(p[0], t.height(...p) + lift, -p[1]);
  const labels: Label[] = [
    ...plan.zones.map((z): Label => { const s = plan.districts.filter((d) => d.distrito === z.id).flatMap((d) => d.semillas), c: Point = z.id === 'cerros' ? [1353, 965] : z.id === 'sabana' ? [-3457, 697] : z.id === 'paramo' ? [-442, -2399] : [s.reduce((a, p) => a + p[0], 0) / s.length, s.reduce((a, p) => a + p[1], 0) / s.length]; return { id: `z:${z.id}`, text: z.nombre, kind: 'distrito', color: z.color, at: up(c, 60), weight: 100, near: 2300, far: 99999 }; }),
    ...plan.districts.map((d): Label => ({ id: `b:${d.id}`, text: d.nombre, kind: 'barrio', at: up(d.semillas[0], 26), weight: 20, near: 350, far: 2900, sabe: () => d.semillas.some((p) => conocido(p)) })),
    ...plan.places.map((p): Label => ({ id: p.id, text: p.nombre, kind: 'lugar', level: p.nivel, color: p.nivel === 'A' ? '#a9472c' : p.nivel === 'B' ? '#c67a3c' : '#7e8a86', at: up(p.pos, (p.alto ?? 4) + 8), weight: p.nivel === 'A' ? 60 + p.puntaje : p.nivel === 'B' ? 30 + p.puntaje : 10 + p.puntaje, near: 0, far: p.nivel === 'A' ? (p.puntaje >= 4.6 ? 99999 : 4600) : p.nivel === 'B' ? 2700 : 1500, sabe: () => album.has(p.id) || conocido(p.pos) })),
    ...plan.lines.flatMap((l) => l.paradas.map((s): Label => ({ id: `t:${l.id}:${s.nombre}`, text: s.nombre, kind: 'parada', color: l.color, at: up(s.pos, 14), weight: s.tipo === 'portal' ? 80 : 50, near: 0, far: s.tipo === 'portal' ? 99999 : 3600 }))),
    ...plan.views.map((v): Label => ({ id: `v:${v.id}`, text: v.nombre, kind: 'mirador', at: up(v.desde, 12), weight: 70, near: 0, far: 99999, sabe: () => conocido(v.desde) })),
  ];
  const names = new Labels($('etiquetas'), labels, (l) => (l.kind === 'mirador' ? lookFrom(plan.views.find((v) => `v:${v.id}` === l.id)!) : select(plan.places.find((p) => p.id === l.id)!, true, !!l.velado)));

  // Cámara del mapa --------------------------------------------------------------
  const controls = new MapControls(camera, canvas); Object.assign(controls, { enableDamping: true, dampingFactor: 0.1, minDistance: 90, maxDistance: 13000, maxPolarAngle: 1.38, zoomToCursor: true, screenSpacePanning: false, rotateSpeed: 0.6, zoomSpeed: 1.1 });
  type Shot = { target: THREE.Vector3; distance: number; polar: number; azimuth: number };
  const read = (): Shot => ({ target: controls.target.clone(), distance: controls.getDistance(), polar: controls.getPolarAngle(), azimuth: controls.getAzimuthalAngle() });
  const pose = (s: Shot) => { controls.target.copy(s.target); camera.position.setFromSphericalCoords(s.distance, s.polar, s.azimuth).add(s.target); camera.lookAt(s.target); };
  let flight: { from: Shot; to: Shot; at: number; time: number } | undefined;
  const fly = (to: Partial<Shot>, time = 1.5) => { const from = read(), next = { ...from, ...to }; if (plana) { next.target = next.target.clone().setY(0); next.polar = 0.001; next.azimuth = 0; } next.azimuth = from.azimuth + Math.atan2(Math.sin(next.azimuth - from.azimuth), Math.cos(next.azimuth - from.azimuth)); if (calm) { pose(next); dirty = 3; return; } flight = { from, to: next, at: 0, time }; };
  // De entrada se mira de occidente a oriente: la ciudad contra los cerros.
  const home: Shot = { target: new THREE.Vector3(-563, 27, -442), distance: innerWidth < innerHeight ? 10200 : 7250, polar: 0.96, azimuth: -1.12 }, plano: Shot = { target: new THREE.Vector3(innerWidth < innerHeight ? -700 : -1500, 0, -900), distance: 11800, polar: 0.001, azimuth: 0 };
  controls.addEventListener('start', () => (flight = undefined)); controls.addEventListener('change', () => (dirty = 3));

  const card = $('ficha'), panels = ['cabecera', 'distritos', 'ficha', 'entrar', 'controles'].map((id) => $(id));
  let chosen: Place | undefined;
  const districtOf = (p: Point) => { let best = Infinity, found = plan.districts[0]; for (const b of plan.blocks) { const q = b.rings[0][0], d = Math.hypot(q[0] - p[0], q[1] - p[1]); if (d < best) { best = d; found = plan.districts[b.district]; } } return best < 260 ? found : undefined; };
  function select(place: Place, move = true, acertijo = false) {
    chosen = place; names.selected = acertijo ? '' : place.id; const d = districtOf(place.pos), z = d ? zoneOf.get(d.distrito)! : undefined;
    card.innerHTML = `<button type="button" class="cerrar" aria-label="Cerrar">×</button><h2></h2><p class="donde"></p><p class="esencia"></p><p class="visita">${album.has(place.id) ? 'Ya lo visitaste' : 'Te falta visitarlo'}</p><button type="button" class="principal">Empezar aquí</button>`;
    card.querySelector('h2')!.textContent = acertijo ? 'Por descubrir' : place.nombre; card.querySelector('.donde')!.textContent = d && z ? `${d.nombre} · ${z.nombre}` : 'Fuera de la ciudad'; card.querySelector('.esencia')!.textContent = `${place.esencia}.`;
    card.querySelector<HTMLElement>('.cerrar')!.onclick = close; card.querySelector<HTMLElement>('.principal')!.onclick = () => { const l = llegadaDe(plan, place.id); enter(l?.en ?? place.pos, l?.rumbo); };
    card.hidden = false; if (move) fly({ target: up(place.pos, (place.alto ?? 6) * 0.4), distance: Math.max(230, (place.alto ?? 10) * 4.2, Math.max(...(place.planta ?? [30, 30])) * 3.4), polar: 1.02 }); dirty = 3;
  }
  function close() { card.hidden = true; chosen = undefined; names.selected = ''; dirty = 3; }
  function lookFrom(view: (typeof plan.views)[number]) { const to = plan.places.find((p) => p.id === view.hacia)!; enter(view.desde, Math.atan2(to.pos[0] - view.desde[0], to.pos[1] - view.desde[1])); }

  for (const z of plan.zones) {
    const b = document.createElement('button'); b.type = 'button'; b.style.setProperty('--color', z.color); b.innerHTML = '<b></b><span></span>'; b.querySelector('b')!.textContent = z.nombre; b.querySelector('span')!.textContent = z.promesa;
    b.onclick = () => { for (const o of $('distritos').querySelectorAll('button')) o.removeAttribute('aria-current'); b.setAttribute('aria-current', 'true'); close(); const at = labels.find((l) => l.id === `z:${z.id}`)!.at; fly({ target: at.clone().setY(at.y - 60), distance: z.id === 'cerros' || z.id === 'sabana' ? 3300 : 1700, polar: 0.92 }); };
    $('distritos').append(b);
  }
  for (const [id, k] of Object.entries(THEMES)) { const b = document.createElement('button'); b.type = 'button'; b.dataset.hora = id; b.textContent = k.nombre; b.onclick = () => light(id as Theme); $('horas').append(b); }
  for (const b of $('capas').querySelectorAll('button')) b.onclick = () => { const on = b.getAttribute('aria-pressed') !== 'true'; b.setAttribute('aria-pressed', String(on)); const kind = { lugares: 'lugar', transporte: 'parada', miradores: 'mirador' }[b.dataset.capa!]!; if (on) names.layers.add(kind); else names.layers.delete(kind); if (b.dataset.capa === 'transporte') network.visible = on; dirty = 3; };
  // La niebla se puede quitar para mirar la ciudad completa, y vuelve donde iba.
  const velar = (on: boolean) => { velada = on; $('niebla').setAttribute('aria-pressed', String(on)); try { localStorage.setItem('niebla', on ? 'si' : 'no'); } catch { /* sin memoria no pasa nada */ } dirty = 3; };
  $('niebla').setAttribute('aria-pressed', String(velada)); $('niebla').onclick = () => velar(!velada);
  // 2D y 3D: la misma hoja, aplanada y vista desde arriba con el norte arriba, o levantada y mirando a los cerros.
  let plana = false, hojaDe = 1, hojaA = 1, hojaEn = 1;
  const suelo = (p: THREE.Vector3) => t.height(p.x, -p.z);
  const vista = (dosD: boolean, vuela = true) => {
    plana = dosD; controls.enableRotate = !dosD; for (const b of $('dimension').querySelectorAll('button')) b.setAttribute('aria-pressed', String((b.dataset.vista === '2d') === dosD)); try { localStorage.setItem('mapa', dosD ? '2d' : '3d'); } catch { /* sin memoria no pasa nada */ }
    hojaDe = carta.alto; hojaA = dosD ? 0 : 1; hojaEn = vuela && !calm ? 0 : 1; if (hojaEn === 1) carta.aplanar(hojaA); const target = controls.target.clone(); target.y = dosD ? 0 : suelo(target); const todo = Math.abs(controls.getDistance() - (dosD ? home : plano).distance) < 60;
    if (vuela) fly(todo ? (dosD ? plano : home) : { target, polar: dosD ? 0.001 : 0.96, azimuth: dosD ? 0 : home.azimuth }, 1.1); dirty = 3;
  };
  for (const b of $('dimension').querySelectorAll('button')) b.onclick = () => vista(b.dataset.vista === '2d');
  $('norte').onclick = () => fly(plana ? plano : home); $('recorrer').onclick = () => { const c = controls.target, cerca = controls.getDistance() < 2600; enter(chosen?.pos ?? (cerca ? [c.x, -c.z] : [-14, -30]), chosen || cerca ? undefined : 1.1); }; $('sobrevolar').onclick = () => tour(); $('volver').onclick = () => leave(); $('ver-vehiculos').onclick = () => { location.hash = 'vitrina'; location.reload(); };
  const callar = (suena: boolean) => { ambiente.poner(suena); $('sonido').setAttribute('aria-pressed', String(suena)); try { localStorage.setItem('sonido', suena ? 'si' : 'no'); } catch { /* sin memoria no pasa nada */ } };
  $('sonido').onclick = () => callar(!ambiente.encendido); try { if (localStorage.getItem('sonido') === 'no') callar(false); } catch { /* igual */ }
  for (const e of ['pointerdown', 'keydown']) addEventListener(e, () => { if (mode === 'recorrer' || e === 'pointerdown') ambiente.arrancar(); });

  // Buscador ----------------------------------------------------------------------
  const search = $<HTMLInputElement>('buscar'), list = $('resultados');
  const plain = (s: string) => s.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
  const entries = [...plan.places.map((p) => ({ text: p.nombre, note: districtOf(p.pos)?.nombre ?? 'Afueras', donde: districtOf(p.pos)?.nombre ?? '', dice: p.esencia, weight: p.puntaje + (p.nivel === 'A' ? 3 : 0), go: () => select(p) })), ...plan.districts.map((d) => ({ text: d.nombre, note: 'Barrio', donde: '', dice: '', weight: 3, go: () => { close(); fly({ target: up(d.semillas[0]), distance: 620, polar: 0.95 }); } }))];
  let cursor = 0, found: typeof entries = [];
  const paint = () => { list.replaceChildren(...found.map((e, i) => { const li = document.createElement('li'); li.role = 'option'; li.ariaSelected = String(i === cursor); const s = document.createElement('small'); s.textContent = e.note; li.append(e.text, s); li.onpointerdown = (ev) => { ev.preventDefault(); pick(i); }; return li; })); list.hidden = !found.length; search.setAttribute('aria-expanded', String(!!found.length)); };
  const pick = (i: number) => { const e = found[i]; if (!e) return; search.value = ''; found = []; paint(); search.blur(); e.go(); };
  search.oninput = () => { const q = plain(search.value.trim()); cursor = 0; /* Primero los que llevan ese nombre; después los que lo mencionan en su descripción y los de ese barrio. */ const orden = (e: (typeof entries)[number]) => { const t = plain(e.text); return t.startsWith(q) ? 3 : t.includes(q) ? 2 : q.length > 3 && plain(e.dice).includes(q) ? 1 : 0; }; found = q ? entries.filter((e) => orden(e) || plain(e.donde).includes(q)).sort((a, b) => orden(b) - orden(a) || b.weight - a.weight).slice(0, 8) : []; paint(); };
  search.onkeydown = (e) => { if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); cursor = (cursor + (e.key === 'ArrowDown' ? 1 : -1) + found.length) % Math.max(1, found.length); paint(); } else if (e.key === 'Enter') pick(cursor); else if (e.key === 'Escape') { found = []; paint(); search.blur(); } }; search.onblur = () => { found = []; paint(); };

  // Recorrer -------------------------------------------------------------------------
  const cifra = (n: number) => (n < 0.1 ? (n * 100).toFixed(1).replace('.', ',') : String(Math.round(n * 100)));
  const tally = () => { const n = bruma.parte(), parte = n < 0.0005 ? 'Una ciudad por descubrir' : `${cifra(n)} % de la ciudad recorrido`; $('album-cuenta').textContent = `${album.size} de ${plan.places.length} lugares visitados`; $('album-parte').textContent = $('avance').textContent = parte; };
  let anotada = bruma.version, desde = 0; const altos = new Set<string>(JSON.parse(localStorage.getItem('altos') ?? '[]')), ALTOS = [...plan.views.map((v) => ({ id: v.id, pos: v.desde })), ...plan.places.filter((p) => ['cerro', 'mirador'].includes(p.categoria) || /^mirador|^colpatria$/.test(p.id)).map((p) => ({ id: p.id, pos: p.pos }))];
  /** Lo que se va conociendo al andar: un poco más de lejos en vehículo, y el horizonte entero desde los altos. */
  const explorar = () => {
    bruma.destapar(drive.x, drive.y, drive.vehicle.manejo === 'pie' ? 92 : drive.vehicle.id === 'cable' ? 210 : 124);
    for (const a of ALTOS) if (!altos.has(a.id) && Math.hypot(a.pos[0] - drive.x, a.pos[1] - drive.y) < 46) { altos.add(a.id); const n = bruma.otear(drive.x, drive.y, drive.z + 3.2, (x, y) => t.height(x, y)); if (n > 150) notice('Se abrió la vista', 'Lo que alcanzas a ver desde aquí ya está dibujado en tu mapa.', 5200); }
    if (bruma.version !== anotada && performance.now() - desde > 2500) { anotada = bruma.version; desde = performance.now(); tally(); try { localStorage.setItem('niebla-mapa', bruma.guardar()); localStorage.setItem('altos', JSON.stringify([...altos])); } catch { /* sin memoria no pasa nada */ } }
  };
  let hide = 0; const notice = (title: string, text: string, time = 4200) => { $('aviso').innerHTML = '<b></b><span></span>'; $('aviso').querySelector('b')!.textContent = title; $('aviso').querySelector('span')!.textContent = text; $('aviso').classList.add('visible'); clearTimeout(hide); hide = window.setTimeout(() => $('aviso').classList.remove('visible'), time); };
  const keys = new Set<string>(); const stick = { x: 0, y: 0 }; const drag = { x: 0, y: 0 };
  const feria = notables.feria, pared = notables.muro; /** Deja la atracción sin moverse de donde está parado. */ const soltar = () => { if (feria?.montado) { feria.bajar(); drive.group.visible = true; } };
  const ride = (id: string, traje?: Traje) => { soltar(); drive.choose(id, traje); clothe(drive.group); clothe(drive.convoy); for (const b of $('medios').querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.id === id)); const v = drive.vehicle; $('teclas').textContent = v.manejo === 'pie' ? 'Muévete con WASD o las flechas. Shift para correr. Arrastra para mirar. F para subirte a lo que esté parqueado.' : v.manejo === 'riel' ? 'W avanza y S retrocede. Arrastra para mirar.' : 'W acelera, S frena, A y D giran. Espacio es el freno de mano y F, bajarse.'; $('teclas').classList.remove('fuera'); window.setTimeout(() => $('teclas').classList.add('fuera'), 9000); canvas.focus(); };
  VEHICLES.filter((v) => !v.oculto).forEach((v, i) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.id = v.id; b.title = v.frase; const k = document.createElement('kbd'); k.textContent = i < 10 ? String((i + 1) % 10) : ''; if (i < 10) b.append(k); b.append(v.nombre); b.onclick = () => ride(v.id); $('medios').append(b); });
  const setMode = (next: Mode) => { mode = next; document.body.dataset.modo = next; const map = next === 'mapa'; if (!map) close(); controls.enabled = map; $('hud').hidden = map; $('medios').hidden = $('tablero').hidden = $('minimapa').hidden = next !== 'recorrer'; $('palanca').hidden = next !== 'recorrer'; drive.group.visible = drive.convoy.visible = next === 'recorrer'; camera.near = map ? 20 : 0.35; camera.far = map ? 26000 : 14000; camera.fov = map ? 34 : 60; camera.updateProjectionMatrix(); haze(); const reach = next === 'recorrer' ? 120 : 1; sun.castShadow = next === 'recorrer'; Object.assign(sun.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: 10, far: 1400 }); sun.shadow.camera.updateProjectionMatrix(); dirty = 3; };
  let before: Shot = home;
  function enter(at: Point, heading?: number) { soltar(); if (mode === 'mapa') before = read(); setMode('recorrer'); minimap.medir(); if (!$('medios').querySelector('[aria-pressed="true"]')) ride('pie'); else ride(drive.vehicle.manejo === 'riel' ? 'pie' : drive.vehicle.id); drive.place(at[0], at[1], heading); tally(); lastDistrict = -2; }
  function leave() { tally(); const s = mode === 'recorrer' ? { ...before, target: new THREE.Vector3(drive.x, drive.z, -drive.y), distance: 900 } : before; setMode('mapa'); if (location.hash) history.replaceState(null, '', location.pathname + location.search); pose({ ...s, distance: Math.min(s.distance, 420) }); fly(s, 1.2); }
  // Sobrevuelo guiado: sale del helipuerto y muestra la ciudad de una vez.
  let flightTime = 0; const over = new THREE.CatmullRomCurve3(([['helipuerto', 90], ['simon-bolivar', 190], ['el-campin', 170], ['colpatria', 230], ['monserrate', 210], ['santuario-carmen', 260], ['veinte-julio', 200], ['transmicable', 230], ['banderas', 220], ['salitre-magico', 190], ['mirador-suba', 210], ['usaquen', 230], ['mirador-calera', 190], ['embalse-san-rafael', 210], ['la-calera', 260]] as [string, number][]).map(([id, h]) => { const p = plan.places.find((o) => o.id === id)!.pos; return new THREE.Vector3(p[0], t.height(...p) + h, -p[1]); }));
  function tour() { before = read(); flightTime = 0; setMode('sobrevuelo'); notice('Sobrevuelo', 'Dos minutos por encima de la ciudad. Abre el mapa cuando quieras bajar.', 6000); }

  addEventListener('keydown', (e) => { if (e.target instanceof HTMLInputElement) return; if (mode === 'mapa') { if (e.key === 'Escape') close(); return; } if (e.key === 'Escape' || e.key.toLowerCase() === 'm') { leave(); return; } if (mode === 'recorrer' && /^\d$/.test(e.key)) { ride(VEHICLES[(Number(e.key) + 9) % 10].id); return; } if (e.code === 'KeyF' && !e.repeat) { subir(); return; } keys.add(e.code); if (['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.code)) e.preventDefault(); });
  addEventListener('keyup', (e) => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
  let held: { id: number; x: number; y: number; moved: number } | undefined;
  canvas.addEventListener('pointerdown', (e) => { held = { id: e.pointerId, x: e.clientX, y: e.clientY, moved: 0 }; if (mode !== 'mapa') canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener('pointermove', (e) => { if (!held || held.id !== e.pointerId) return; const dx = e.clientX - held.x, dy = e.clientY - held.y; held.x = e.clientX; held.y = e.clientY; held.moved += Math.abs(dx) + Math.abs(dy); if (mode === 'recorrer') { drag.x += dx * 0.0052; drag.y += dy * 0.0035; } });
  addEventListener('pointerup', () => (held = undefined)); addEventListener('pointercancel', () => (held = undefined));
  const pad = $('palanca'), knob = pad.firstElementChild as HTMLElement; const push = (e: PointerEvent) => { const r = pad.getBoundingClientRect(), x = (e.clientX - r.left - r.width / 2) / (r.width / 2), y = (e.clientY - r.top - r.height / 2) / (r.height / 2), k = Math.max(1, Math.hypot(x, y)); stick.x = x / k; stick.y = -y / k; knob.style.transform = `translate(${stick.x * 38}px, ${-stick.y * 38}px)`; };
  pad.addEventListener('pointerdown', (e) => { pad.setPointerCapture(e.pointerId); push(e); }); pad.addEventListener('pointermove', (e) => { if (pad.hasPointerCapture(e.pointerId)) push(e); }); for (const type of ['pointerup', 'pointercancel']) pad.addEventListener(type, () => { stick.x = stick.y = 0; knob.style.transform = ''; });
  const input = (): Input => { const on = (...k: string[]) => (k.some((c) => keys.has(c)) ? 1 : 0); const i = { throttle: THREE.MathUtils.clamp(on('KeyW', 'ArrowUp') - on('KeyS', 'ArrowDown') + stick.y, -1, 1), steer: THREE.MathUtils.clamp(on('KeyD', 'ArrowRight') - on('KeyA', 'ArrowLeft') + stick.x, -1, 1), run: !!on('ShiftLeft', 'ShiftRight') || Math.hypot(stick.x, stick.y) > 0.92, handbrake: !!on('Space'), look: drag.x, tilt: drag.y }; drag.x = drag.y = 0; return i; };

  // Subirse a lo que esté parqueado y dejarlo donde uno se baje.
  let cerca: Parqueado | undefined, atraccion: Oferta | undefined; const boton = $('subir') as HTMLButtonElement;
  const ofrecer = () => {
    atraccion = feria?.montado || drive.vehicle.manejo !== 'pie' ? undefined : feria?.ofrece(drive.x, drive.y, drive.z) ?? pared?.ofrece(drive.x, drive.y, drive.z); boton.classList.toggle('espera', !!atraccion && !atraccion.lista); if (feria?.montado || atraccion) { cerca = undefined; boton.hidden = false; boton.lastElementChild!.textContent = atraccion ? atraccion.texto : 'Bajarse'; return; }
    const libre = drive.vehicle.manejo === 'libre' && !!drive.montura; cerca = drive.vehicle.manejo === 'pie' ? detail.alcance(drive.x, drive.y) : undefined; boton.hidden = !cerca && !(libre && Math.abs(drive.speed) < 1.2);
    if (!boton.hidden) boton.lastElementChild!.textContent = cerca ? `Subirse: ${CATALOGO.find((c) => c.id === cerca!.modelo)?.nombre ?? 'vehículo'}` : 'Bajarse';
  };
  const PINTANDO: Accion = { lista: ['pinta'] };
  const bajarse = () => { const p = feria!.bajar(); drive.place(p.x, p.y, p.rumbo); drive.group.visible = true; ofrecer(); };
  const subir = () => {
    if (mode !== 'recorrer') return; ofrecer(); if (boton.hidden) return; if (feria?.montado) { bajarse(); return; } if (atraccion) { if (!atraccion.lista) return; if (atraccion.id === 'muro') { const r = pared!.hacer(drive.x, drive.y); drive.heading = r.rumbo; notice(r.titulo, r.dice, 3600); ofrecer(); return; } const r = feria!.subir(atraccion.id, drive.x, drive.y); drive.group.visible = false; notice(r.titulo, `${r.dice} F para bajarte.`, 5200); ofrecer(); return; }
    if (cerca) { const p = cerca, v = VEHICLES.find((o) => o.modelo === (p.modelo === 'moto' ? 'motociclista' : p.modelo)); if (!v) return; flota.bultos.length = 0; detail.sacar(p); detail.update(drive.x, drive.y, true); ride(v.id, p.traje); drive.place(p.x, p.y, p.rumbo); if (v.id === 'familiar') notice('La camioneta gris', 'Solo hay una en toda la ciudad, y la encontraste.', 5200); }
    else { const q = drive.montura!, x = drive.x, y = drive.y, h = drive.heading, moto = q.modelo === 'motociclista', s = Math.sin(h), c = Math.cos(h); detail.dejar({ modelo: moto ? 'moto' : q.modelo, traje: q.traje, tramos: q.tramos.map((m) => m.clone()), dobla: q.dobla, x, y, rumbo: h, solid: (moto ? [0] : [-1.3, 0, 1.3]).map((e) => [x + s * e, y + c * e, moto ? 0.5 : 0.95]) }); ride('pie'); drive.place(x - c * 1.9, y + s * 1.9, h); }
    ofrecer();
  };
  boton.onclick = subir;

  let lastDistrict = -2, tick = 0;
  const report = () => {
    const s = drive.status(); $('velocidad').textContent = String(Math.round(s.speed)); $('recorrido').textContent = `${(s.travelled / 1000).toFixed(2).replace('.', ',')} km recorridos`; const sitio = lugarEn(plan, drive.x, drive.y), d = plan.districts[s.district], barrio = d?.nombre ?? (drive.x > 804 ? 'Los Cerros' : drive.y < -2010 ? 'El Páramo' : 'La Sabana');
    // Adentro de un lugar manda su nombre, y el barrio baja al renglón de la calle.
    $('barrio').textContent = sitio?.nombre ?? barrio; $('calle').textContent = sitio ? barrio : detail.calles.donde(s.district, drive.x, drive.y) ?? s.avenue;
    if (s.district !== lastDistrict) { lastDistrict = s.district; if (d) notice(d.nombre, d.lema, 2800); }
    for (const p of plan.places) if (!album.has(p.id) && within(p, drive.x, drive.y)) { album.add(p.id); localStorage.setItem('album', JSON.stringify([...album])); tally(); bruma.destapar(...p.pos, 190); notice(p.nombre, p.esencia); break; }
    explorar();
  };

  const resize = () => { const w = innerWidth, h = innerHeight; renderer.setSize(w, h, false); lens.size(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); minimap.medir(); dirty = 3; }; addEventListener('resize', resize); resize();
  light('dia'); pose(home); setMode('mapa'); tally();
  const query = new URLSearchParams(location.hash.slice(1));
  let guardada: string | null = null; try { guardada = localStorage.getItem('mapa'); } catch { /* igual */ }
  if ((query.get('vista') ?? guardada) === '2d') { vista(true, false); pose(plano); }
  if (query.get('hora')) light(query.get('hora') as Theme);
  if (query.get('lugar')) { const p = plan.places.find((o) => o.id === query.get('lugar')); if (p) { select(p, false); pose({ target: up(p.pos, (p.alto ?? 6) * 0.4), distance: Number(query.get('d') ?? 320), polar: Number(query.get('p') ?? 1.02), azimuth: Number(query.get('a') ?? home.azimuth) }); } }
  if (query.get('mapa')) { const [x, y, d, p, a] = query.get('mapa')!.split(',').map(Number); pose({ target: up([x, y]), distance: d, polar: p, azimuth: a }); }
  if (query.get('calle')) { const [x, y, g] = query.get('calle')!.split(',').map(Number); enter([x, y], Number.isFinite(g) ? (g * Math.PI) / 180 : undefined); if (query.get('en')) ride(query.get('en')!); }

  let last = performance.now(); const sunAt = new THREE.Vector3(), mira = new THREE.Vector3();
  /** Un cuadro de la flota: de cerca con todo el detalle y al fondo con lo justo. */
  const rodar = (anotar?: () => void) => { flota.abrir(camera, 13, 62); anotar?.(); flota.cerrar(); };
  const frame = (now: number) => {
    const dt = Math.min(0.05, (now - last) / 1000); let viaja = false; last = now; tick++; air.uTime.value += dt;
    sunAt.copy(air.uSun.value); air.uBase.value = mode === 'mapa' ? 0 : drive.z;
    semaforos.update(dt, mode === 'recorrer' ? drive : undefined);
    if (mode === 'mapa') {
      if (flight) { flight.at = Math.min(1, flight.at + dt / flight.time); const u = flight.at, e = u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2, a = flight.from, b = flight.to; pose({ target: a.target.clone().lerp(b.target, e), distance: a.distance * Math.pow(b.distance / a.distance, e), polar: a.polar + (b.polar - a.polar) * e, azimuth: a.azimuth + (b.azimuth - a.azimuth) * e }); if (u === 1) flight = undefined; dirty = 3; }
      else { controls.update(); const c = controls.target, [x0, y0, x1, y1] = plan.limits; c.x = THREE.MathUtils.clamp(c.x, x0, x1); c.z = THREE.MathUtils.clamp(c.z, -y1, -y0); }
      if (hojaEn < 1) { hojaEn = Math.min(1, hojaEn + dt / 1.1); const u = hojaEn; carta.aplanar(hojaDe + (hojaA - hojaDe) * u * u * (3 - 2 * u)); dirty = 3; }
      if (velo !== (velada ? 1 : 0)) { velo = calm ? (velada ? 1 : 0) : THREE.MathUtils.clamp(velo + (velada ? dt : -dt) / 0.7, 0, 1); dirty = 3; } carta.velar(velo, controls.getDistance());
      const floor = t.height(camera.position.x, -camera.position.z) * carta.alto + 26; if (camera.position.y < floor) camera.position.y = floor;
      const far = controls.getDistance(); camera.near = Math.max(2, far * 0.02); camera.updateProjectionMatrix();
      if (pintado) rodar(far < 3600 ? () => traffic.update(dt) : undefined);
      sun.position.copy(controls.target).addScaledVector(sunAt, 4000); sun.target.position.copy(controls.target);
      if (dirty > 0) { names.update(camera, far, innerWidth, innerHeight, panels, carta.alto); if (!pintado) lens.plano(carta.scene, camera, carta.tinta); dirty--; }
      if (!pintado) { ambiente.update(dt, { x: camera.position.x, y: -camera.position.z, z: camera.position.y, rumbo: 0, medio: 'pie', velocidad: 0, recorrido: 0, piso: 'anden', noche: air.uNight.value, gente: 0, bajoTecho: false, activo: false }); requestAnimationFrame(frame); return; }
    } else if (mode === 'recorrer') {
      // Montado en una atracción, el parque avanza primero para que la silla y la cámara vayan juntas.
      viaja = !!feria?.montado; if (viaja) { notables.mover?.(dt, drive.x, drive.y); if (feria!.ver(camera, input(), dt)) bajarse(); } else { drive.hace = pared?.pinta ? PINTANDO : undefined; drive.update(dt, input()); drive.aim(camera, dt); } rodar(() => { flota.estorbar(drive.x, drive.y); traffic.update(dt, drive, drive); flota.propio = true; drive.dibujar(flota); flota.propio = false; detail.dibujar(flota); }); flota.bultos.push(...cabins.cercanas(drive.x, drive.y), ...(feria?.bultos(drive.x, drive.y) ?? []));
      air.uPiso.value = drive.z; const centro = viaja ? camera.position : drive.group.position; sun.position.copy(centro).addScaledVector(sunAt, 600); sun.target.position.copy(centro);
      const s = Math.sin(drive.heading), c = Math.cos(drive.heading), lit = drive.vehicle.manejo !== 'pie' && drive.vehicle.id !== 'cable', nose = Math.min(9, drive.vehicle.wheelbase * 0.8 + 0.6); air.uHead.value.set(drive.x + s * nose, drive.z + 0.9, -(drive.y + c * nose), lit ? 1 : 0); air.uHeadWay.value.set(s, -0.07, -c).normalize();
      if (tick % 6 === 0) { report(); ofrecer(); }
    } else {
      flightTime += dt / 120; if (flightTime >= 1) { leave(); } else { const p = over.getPointAt(flightTime), q = over.getPointAt(Math.min(1, flightTime + 0.02)); camera.position.copy(p); camera.lookAt(q.x, q.y - 70, q.z); rodar(() => traffic.update(dt)); if (tick % 20 === 0) { const d = plan.districts[drive.districtAt(p.x, -p.z)]; $('barrio').textContent = d?.nombre ?? 'La Sabana'; lastDistrict = -2; } sun.position.copy(p).addScaledVector(sunAt, 4000); sun.target.position.copy(p); }
    }
    city.trees.update(camera.position.x, -camera.position.z, mode !== 'mapa'); detail.update(drive.x, drive.y, mode === 'recorrer'); if (mode === 'recorrer' && tick % 8 === 0) detail.alumbrar(drive.x, drive.y, drive.z); crowd.update(dt, drive.x, drive.y, mode === 'recorrer', [...detail.standing, ...vecinos, ...manzanas.gente], camera.position, Math.abs(drive.speed), drive.z, drive.vehicle.manejo === 'pie');
    ambiente.update(dt, { x: camera.position.x, y: -camera.position.z, z: camera.position.y, rumbo: Math.atan2(camera.getWorldDirection(mira).x, -mira.z), medio: drive.vehicle.id, velocidad: drive.speed, recorrido: drive.travelled, piso: world.at(drive.x, drive.y) === FIELD ? 'pasto' : world.at(drive.x, drive.y) === STREET ? 'piedra' : 'anden', noche: air.uNight.value, gente: crowd.cerca, bajoTecho: world.raso(drive.x, drive.y) !== undefined, activo: mode === 'recorrer', aletea: fauna.aletea, ofrenda: notables.ofrenda, aerosol: pared?.pinta, turbina: notables.turbina, gol: fiesta.value }); grass.update(drive.x, drive.y, mode === 'recorrer' && drive.vehicle.manejo !== 'riel');
    for (const b of barrios) if (mode === 'recorrer') b.actualizar(drive.x, drive.y, 0); else if (mode === 'mapa') b.actualizar(controls.target.x, -controls.target.z, controls.getDistance()); else b.actualizar(camera.position.x, -camera.position.z, 500);
    { const mapa = mode === 'mapa', x = mapa ? controls.target.x : mode === 'recorrer' ? drive.x : camera.position.x, y = mapa ? -controls.target.z : mode === 'recorrer' ? drive.y : -camera.position.z; if (manzanas.actualizar(x, y, mode === 'recorrer' || (mapa && controls.getDistance() < 380))) { world.vivos = manzanas.fijos; world.cajas = manzanas.cajas; detail.vivos = manzanas.faroles; } reparto.actualizar(x, -y, camera); }
    // Desde la cima se mira por encima de la bruma: el aire se aclara con la altura.
    if (mode === 'recorrer') air.uThick.value = bruma0 * (1 - 0.58 * THREE.MathUtils.smoothstep(camera.position.y, 140, 440));
    if (theme === 'noche' && !lejanas) scene.add((lejanas = lucesDeLejos(plan, () => renderer.getPixelRatio()))); if (lejanas) lejanas.visible = theme === 'noche' && mode !== 'mapa';
    cabins.update(dt); cerro.mover(dt, mode === 'recorrer' && drive.vehicle.id === 'funicular', theme === 'noche', camera.position); if (!viaja) notables.mover?.(dt, drive.x, drive.y); dome.position.copy(camera.position); lens.render(scene, camera); if (mode === 'recorrer') minimap.pintar(renderer, dt, drive, drive.vehicle.manejo !== 'pie', album, theme === 'noche'); requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
  // El mundo pintado se prepara por detrás mientras se mira el mapa.
  if (!pintado) setTimeout(() => void renderer.compileAsync(scene, camera), 400);
  const loading = $('carga'); requestAnimationFrame(() => loading.classList.add('fuera')); setTimeout(() => loading.remove(), 900);
  // En desarrollo, `bogota.choques()` revisa si lo que frena coincide con lo que se ve alrededor de quien camina.
  const choques = async (sitio = '', op = {}) => (await import('./revision/choques.ts')).auditar({ scene, renderer, world, x: drive.x, y: drive.y, oculta: [drive.group], previo: (c) => reparto.actualizar(drive.x, -drive.y, c as THREE.PerspectiveCamera) }, sitio, op);
  if (import.meta.env.DEV) Object.assign(window, { bogota: { choques, cabins, trees: city.trees, crowd, flota, traffic, semaforos, ride, subir, feria, notables, detail, ambiente, barrios, manzanas, reparto, carta, bruma, minimap, pinta, air, lens, plan, drive, renderer, camera, scene, world, controls, pose, up, setMode, keys } });
}
const abrir = location.hash.startsWith('#vitrina') ? () => import('./vehiculos/vitrina.ts').then((v) => v.vitrina($<HTMLCanvasElement>('escena'))) : start;
abrir().catch((error: unknown) => { console.error(error); $('carga-texto').textContent = error instanceof Error ? error.message : 'No se pudo abrir el mapa.'; });
