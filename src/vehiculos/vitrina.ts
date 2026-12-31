// Vitrina: todos los vehículos sobre un piso de asfalto, para mirarlos de cerca con la luz de cada hora. Se abre con `#vitrina`.
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { air, dress, grain, skyDome } from '../arte/aire.ts';
import { Lens } from '../arte/lente.ts';
import { THEMES, type Theme } from '../mundo/tema.ts';
import { pintura } from '../piezas/pintura.ts';
import { BARRIO, CATALOGO, RUTAS, type Entrada } from './catalogo.ts';
import { Flota, type Traje } from './flota.ts';
import { avisos, materia } from './materia.ts';
import { postura } from './pose.ts';

export async function vitrina(canvas: HTMLCanvasElement) {
  air.uGrain.value = grain(); document.body.dataset.modo = 'vitrina';
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' }), lens = new Lens(renderer); renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5)); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(38, 1, 0.1, 20000), pinta = await pintura(renderer, { color: 256, relieve: 256 }), flota = await new Flota(materia(pinta, avisos(RUTAS, BARRIO))).cargar(...CATALOGO.map((c) => c.modelo));
  const piso = new THREE.Mesh(new THREE.CircleGeometry(400, 64).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#5d5a57', roughness: 0.92 })); piso.receiveShadow = true; dress(piso.material); scene.add(skyDome(), piso, flota.grupo);
  const sun = new THREE.DirectionalLight(), ambient = new THREE.HemisphereLight(); sun.castShadow = true; sun.shadow.mapSize.setScalar(4096); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.02; scene.add(sun, sun.target, ambient);
  const query = new URLSearchParams(location.hash.slice(1)), controls = new OrbitControls(camera, canvas); Object.assign(controls, { enableDamping: true, maxPolarAngle: 1.55, minDistance: 0.45, maxDistance: 160 });
  const luz = (t: Theme) => { const k = THEMES[t]; document.body.dataset.hora = t; air.uSky.value.set(k.sky); air.uHaze.value.set(k.haze); air.uGlow.value.set(k.glow); air.uSunTone.value.set(k.sun); air.uNight.value = k.night; air.uWet.value = k.wet; air.uClouds.value = 0; air.uSun.value.set(...k.sunAt).normalize(); sun.color.set(k.sun); sun.intensity = k.sunPower; ambient.color.set(k.ambient); ambient.groundColor.set(k.ground); ambient.intensity = k.ambientPower; Object.assign(lens.look, { exposure: k.exposure, bloom: k.bloom, split: k.split, saturation: k.saturation }); lens.look.shade.set(k.shade); lens.look.light.set(k.light); pinta.cielo(); for (const b of horas.children) b.setAttribute('aria-pressed', String((b as HTMLElement).dataset.hora === t)); };

  const lista = document.createElement('nav'), ficha = document.createElement('aside'), horas = document.createElement('div'); lista.id = 'vitrina-lista'; ficha.id = 'vitrina-ficha'; horas.id = 'vitrina-horas'; horas.className = 'grupo'; lista.ariaLabel = 'Vehículos'; if (!query.has('limpio')) document.body.append(lista, ficha, horas);
  for (const [id, k] of Object.entries(THEMES)) { const b = document.createElement('button'); b.type = 'button'; b.dataset.hora = id; b.textContent = k.nombre; b.onclick = () => luz(id as Theme); horas.append(b); }
  let cual = 0, giro = true; const base = new THREE.Matrix4(), traje: Traje = { color: new THREE.Color(), mugre: 0.35, suerte: 0.31 };
  const mostrar = (n: number) => {
    cual = (n + CATALOGO.length) % CATALOGO.length; const c = CATALOGO[cual], m = flota.modelos.get(c.modelo)!.ficha; traje.color.set(c.colores[0] ?? '#8a8d90'); traje.mugre = c.mugre ?? 0.35; ficha.replaceChildren(); const h = document.createElement('h2'), p = document.createElement('p'), d = document.createElement('small'); h.textContent = c.nombre; p.textContent = c.frase; d.textContent = `${m.largo.toFixed(1).replace('.', ',')} m de largo`; ficha.append(h, p, d);
    if (c.colores.length > 1) { const g = document.createElement('div'); g.className = 'colores'; for (const t of c.colores) { const b = document.createElement('button'); b.type = 'button'; b.style.background = t; b.ariaLabel = 'Cambiar el color'; b.onclick = () => traje.color.set(t); g.append(b); } ficha.append(g); }
    lista.childNodes.forEach((b, i) => (b as HTMLElement).setAttribute('aria-pressed', String(i === cual))); const l = Math.min(m.largo, 46); controls.target.set(0, m.alto * 0.42, 0); camera.position.set(-l * 0.62 - 1.6, m.alto * 0.75 + l * 0.07, -l * 0.62 - 2.4); giro = !query.has('quieto');
  };
  CATALOGO.forEach((c, i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = c.nombre; b.onclick = () => mostrar(i); lista.append(b); });
  const volver = document.createElement('button'); volver.type = 'button'; volver.className = 'principal'; volver.textContent = 'Ir a la ciudad'; volver.onclick = () => { location.hash = ''; location.reload(); }; lista.append(volver);
  controls.addEventListener('start', () => (giro = false)); addEventListener('keydown', (e) => { if (e.key === 'ArrowDown' || e.key === 'ArrowRight') mostrar(cual + 1); if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') mostrar(cual - 1); });
  const resize = () => { renderer.setSize(innerWidth, innerHeight, false); lens.size(innerWidth, innerHeight); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); }; addEventListener('resize', resize); resize();
  luz((query.get('hora') as Theme) ?? 'dia'); mostrar(Math.max(0, CATALOGO.findIndex((c) => c.id === query.get('vitrina'))));
  const vec3 = (k: string) => { const s = query.get(k)?.split(',').map(Number); return s?.length === 3 && s.every(Number.isFinite) ? (s as [number, number, number]) : undefined; };
  const camIni = vec3('cam'), miraIni = vec3('mira'); if (miraIni) controls.target.set(...miraIni); if (camIni) { camera.position.set(...camIni); giro = false; } if (camIni || miraIni) controls.update();

  /** Coloca el vehículo entero derecho, con sus tramos en fila. */
  const poner = (c: Entrada, x: number, y: number, puesto: Traje) => {
    const m = flota.modelos.get(c.modelo)!, tren = c.modelo === 'metro', orden = tren ? [0, 1, 1, 1, 1, 2] : m.ficha.tramos.map((_, i) => i); let z = tren ? -14 : -m.ficha.largo / 2;
    orden.forEach((i, k) => { postura(base, x, y - z, 0, 0); flota.tramo(c.modelo, i, base, puesto, { freno: Number(query.get('freno') ?? 0), direccional: (Math.sign(Number(query.get('dir') ?? 0)) as -1 | 0 | 1), luces: query.has('luces') ? Number(query.get('luces')) : air.uNight.value > 0.2 ? 1 : 0.35, rodado: 0, timon: Number(query.get('timon') ?? 0) }); if (k) flota.fuelle(c.modelo, base, 0, 0, puesto.suerte); z += m.ficha.tramos[i].largo; });
  };
  // `fila=a,b,c` los pone lado a lado para compararlos.
  const fila = (query.get('fila') ?? '').split(',').flatMap((id) => CATALOGO.filter((c) => c.id === id)), trajes = fila.map((c, i): Traje => ({ color: new THREE.Color(c.colores[i % Math.max(1, c.colores.length)] ?? '#8a8d90'), mugre: c.mugre ?? 0.35, suerte: (i * 0.37 + 0.1) % 1 }));
  let last = performance.now(); const frame = (now: number) => {
    const dt = Math.min(0.05, (now - last) / 1000); last = now; air.uTime.value += dt; controls.autoRotate = giro; controls.autoRotateSpeed = 0.7; controls.update(dt); air.uBase.value = 0; sun.position.copy(air.uSun.value).multiplyScalar(90); const r = Math.min(30, 5 + camera.position.length() * 0.6); if (sun.shadow.camera.right !== r) { Object.assign(sun.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: 10, far: 200 }); sun.shadow.camera.updateProjectionMatrix(); }
    flota.abrir(camera); if (fila.length) fila.forEach((c, i) => poner(c, (i % 10 - (Math.min(10, fila.length) - 1) / 2) * 2.7, -Math.floor(i / 10) * 7, trajes[i])); else poner(CATALOGO[cual], 0, 0, traje); flota.cerrar(); lens.render(scene, camera); requestAnimationFrame(frame);
  }; requestAnimationFrame(frame); document.getElementById('carga')?.remove();
  if (import.meta.env.DEV) Object.assign(window, { vitrina: { flota, camera, controls, renderer, scene, mostrar, luz, traje, lens, parar: () => (giro = false) } });
}
