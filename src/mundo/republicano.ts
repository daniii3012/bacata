// Centro republicano: convierte cada edificio del plano en una fachada con zócalo, cuerpo y remate. No dibuja nada.
import { dado, dentro, type Point, type Ring } from './lote.ts';
import { limpiar, type Manzana } from './colonial.ts';

export const esRepublicano = (tipologia: string) => tipologia === 'republicano';
/** Primer piso, pisos altos, arranque de la ventana sobre su piso y ancho de módulo que aguantan las piezas. */
export const PRIMERO = 4.2, ALTURA = 3.5, ARRANQUE = 0.485, MODULO: Point = [2.7, 3.4];
/** Lo que sube el muro por encima del último piso: detrás queda la cornisa. */
export const ANTETECHO = 0.85;

/** Hueco que deja cada pieza en el muro. */
export const HUECOS: Record<string, Point> = { rep_ventana_fronton: [1.2, 2.2], rep_ventana_recta: [1.2, 2.1], rep_ventana_arco: [1.2, 2.3], rep_puerta_balcon: [1.2, 2.7], rep_vitrina: [2.4, 2.8], rep_persiana: [2.4, 2.8], rep_portada: [2.2, 3.2], respaldo: [1.2, 1.5] };
export type Vano = { x: number; z: number; ancho: number; alto: number; pieza: string; piso: number; /** Cuánto se achata la pieza donde la calle sube. */ escala?: number };
export type Lado = { a: Point; b: Point; largo: number; clase: 'calle' | 'patio' | 'medianera'; ejes: number[]; paso: number; vanos: Vano[]; balcones: [number, number][]; /** Balcones corridos: dónde arrancan, cuántos módulos cubren y a qué altura van. */ corridos: { x: number; n: number; z: number }[]; avisos: { x: number; negocio: number; toldo?: string }[] };
/** `clasico` lleva frontones y balcones, `banco` pilastras de piedra y `moderno` aletas que suben derecho. */
export type Estilo = 'clasico' | 'banco' | 'moderno';
export type Muro = 'panete' | 'ladrillo' | 'piedra';
export type Edificio = { id: string; anillo: Ring; piso: number; pisos: number; alto: number; estilo: Estilo; muro: Muro; color: string; madera: string; zocalo: string; alta: string; remate: 'cornisa' | 'moldura'; corona?: 'balaustrada' | 'atico' | 'mansarda'; copas: boolean; /** Cupulín en la esquina que sigue a este lado. */ cupulin?: number; marquesina: boolean; reloj: boolean; lados: Lado[]; principal: number; semilla: number };

const PANETES = ['#e2d2ac', '#d9b98a', '#e8dcc0', '#cfa27e', '#c9c3b0', '#dcc7a6', '#b9b7a6', '#d6a98f', '#a9b39f', '#e4c98d'], LADRILLOS = ['#f4eadd', '#e6d9ca', '#fff3e2', '#dccdbb'], PIEDRAS = ['#efe2c8', '#e2dac8', '#f3dfb8', '#d5d0c4'], MADERAS = ['#5b3a26', '#2f4a40', '#6a2f24', '#2d3f56', '#ded3b8', '#3a3531', '#75603f'], TOLDOS = ['#9c3427', '#2b5f4c', '#c08a30', '#294f78', '#6d3a4c'];
const NEGOCIOS = 30;

/** Decide la fachada de los edificios de una manzana. `suelo` es el andén en coordenadas del mundo. */
export function edificiosDe(m: Manzana, edificios: { ring: Ring; height: number; tint: number }[], suelo: (x: number, y: number) => number): Edificio[] {
  const anillos = m.edificios.map((i) => limpiar(edificios[i].ring)), usados: string[] = [];
  return m.edificios.flatMap((i, n): Edificio[] => {
    const anillo = anillos[n], e = edificios[i]; if (anillo.length < 3) return []; const id = `r${m.id}-${n}`, azar = dado(`ficha ${m.barrio} ${id} ${e.tint}`), uno = <T,>(l: T[]) => l[Math.floor(azar() * l.length)];
    const pisos = Math.max(2, Math.round(e.height / ALTURA)), alto = PRIMERO + ALTURA * (pisos - 1), q = azar(), estilo: Estilo = pisos >= 8 ? (q < 0.25 ? 'banco' : 'moderno') : pisos >= 6 ? (q < 0.4 ? 'clasico' : q < 0.62 ? 'banco' : 'moderno') : q < 0.76 ? 'clasico' : q < 0.9 ? 'banco' : 'moderno';
    const w = azar(), muro: Muro = estilo === 'banco' ? 'piedra' : w < (estilo === 'moderno' ? 0.34 : 0.3) ? 'ladrillo' : 'panete'; let color = uno(muro === 'piedra' ? PIEDRAS : muro === 'ladrillo' ? LADRILLOS : PANETES); if (muro === 'panete' && usados.includes(color)) color = PANETES[(PANETES.indexOf(color) + 3) % PANETES.length]; usados.push(color); if (usados.length > 3) usados.shift();
    const otros = anillos.filter((_, k) => k !== n), semilla = azar();
    const lados: Lado[] = anillo.map((a, k) => {
      const b = anillo[(k + 1) % anillo.length], largo = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / largo, uy = (b[1] - a[1]) / largo, p = (d: number, o: number): Point => [a[0] + ux * d + uy * o, a[1] + uy * d - ux * o]; let pared = 0, calle = 0;
      for (let s = 0; s < 9; s++) { const d = ((s + 0.5) / 9) * largo; if (otros.some((r) => dentro(p(d, 0.6), r))) pared++; else if (!dentro(p(d, 3.4), m.ring)) calle++; }
      const clase = pared > 4 ? 'medianera' : calle > 4 ? 'calle' : 'patio', util = largo - 0.9; let c = Math.max(1, Math.round(util / 3.02)); if (util / c > MODULO[1]) c++; if (util / c < MODULO[0] && c > 1) c--; const paso = Math.min(MODULO[1], util / c);
      return { a, b, largo, clase, paso, ejes: largo < 2.9 ? [] : Array.from({ length: c }, (_, j) => largo / 2 + (j - (c - 1) / 2) * paso), vanos: [], balcones: [], corridos: [], avisos: [] };
    });
    const altura = (l: Lado, d: number) => { const ux = (l.b[0] - l.a[0]) / l.largo, uy = (l.b[1] - l.a[1]) / l.largo; return suelo(l.a[0] + ux * d + uy * 0.5, l.a[1] + uy * d - ux * 0.5); };
    const calles = lados.map((_, k) => k).filter((k) => lados[k].clase === 'calle' && lados[k].ejes.length), principal = (calles.length ? calles : lados.map((_, k) => k)).reduce((s, k) => (lados[k].largo > lados[s].largo ? k : s));
    // El piso se acomoda a la calle: ni enterrado en la parte alta ni volando en la baja.
    const cotas = (calles.length ? calles : [principal]).flatMap((k) => [0, 0.25, 0.5, 0.75, 1].map((t) => altura(lados[k], t * lados[k].largo))), piso = Math.max(Math.min(...cotas), Math.max(...cotas) - 1.2) + 0.02;
    const noble = estilo === 'clasico' ? uno(['rep_ventana_fronton', 'rep_ventana_fronton', 'rep_ventana_arco']) : 'rep_ventana_recta', alta = estilo === 'clasico' && azar() < 0.4 ? 'rep_ventana_arco' : 'rep_ventana_recta', ritmo = Math.floor(azar() * 3), comercio = azar() < 0.86, negocio = Math.floor(azar() * NEGOCIOS); let tienda = 0;
    // Unos llevan balcón de puerta en puerta y, donde no hay comercio, ventanas de arco en la calle.
    const corrido = estilo === 'clasico' ? ritmo === 0 || semilla < 0.2 : estilo === 'banco' && semilla < 0.35, arcoAbajo = estilo === 'clasico' && semilla > 0.45;
    lados.forEach((l, k) => {
      const poner = (pieza: string, x: number, z: number, piso: number, escala?: number) => l.vanos.push({ x, z, ancho: HUECOS[pieza][0], alto: HUECOS[pieza][1] * (escala ?? 1), pieza, piso, ...(escala ? { escala } : {}) });
      if (l.clase === 'medianera') return; const n = l.ejes.length, medio = (n - 1) / 2;
      if (l.clase === 'patio') { for (let j = 1; j < pisos; j++) for (const x of l.ejes) poner('respaldo', x, PRIMERO + ALTURA * (j - 1) + 0.95, j); return; }
      // Primer piso: portada en el módulo más plano del frente, vitrinas donde la calle deja y ventanas donde no.
      const sube = l.ejes.map((x) => altura(l, x) - piso), esFrente = k === principal, portada = esFrente ? l.ejes.map((_, j) => j).reduce((s, j) => (Math.abs(sube[j]) * 3 + Math.abs(j - medio) * 0.5 < Math.abs(sube[s]) * 3 + Math.abs(s - medio) * 0.5 ? j : s), 0) : -1;
      l.ejes.forEach((x, j) => {
        const z = Math.max(0, sube[j]); if (j === portada) { poner('rep_portada', x, Math.min(z, 0.5), 0); return; }
        if (!comercio || l.paso < 2.76 || sube[j] < -0.6 || z > 1.1) { const arco = arcoAbajo && j % 2 === portada % 2; poner(arco ? 'rep_ventana_arco' : 'rep_ventana_recta', x, arco ? 1.03 + Math.min(0.25, z * 0.3) : 1.34 + Math.min(0.16, z * 0.3), 0); return; }
        const escala = z < 0.12 ? undefined : (HUECOS.rep_vitrina[1] - z) / HUECOS.rep_vitrina[1]; poner(azar() < 0.2 ? 'rep_persiana' : 'rep_vitrina', x, z, 0, escala); if (j % 2 === (portada + 1) % 2 || n < 3) l.avisos.push({ x, negocio: (negocio + tienda++ * 7) % NEGOCIOS, toldo: azar() < 0.34 && !escala ? uno(TOLDOS) : undefined });
      });
      const largo = corrido && n > 2 ? l.ejes.map((_, c) => c).filter((c) => Math.abs(c - medio) < (n > 4 ? 1.6 : 1.1)) : []; if (largo.length) l.corridos.push({ x: l.ejes[largo[0]] - l.paso / 2, n: largo.length, z: PRIMERO + 0.07 });
      for (let j = 1; j < pisos; j++) l.ejes.forEach((x, c) => {
        const z = PRIMERO + ALTURA * (j - 1), centro = Math.abs(c - medio) < 0.6 + (n > 6 ? 1 : 0), aqui = j === 1 ? (ritmo === 0 ? centro : ritmo === 1 ? c % 2 === Math.round(medio) % 2 : centro || c === 0 || c === n - 1) : estilo === 'clasico' && pisos > 4 && j === pisos - 1 && ritmo !== 1 && centro;
        if (j === 1 && largo.length) { if (largo.includes(c)) poner('rep_puerta_balcon', x, z + 0.08, j); else poner(noble, x, z + ARRANQUE, j); return; }
        if (aqui && estilo !== 'moderno') { poner('rep_puerta_balcon', x, z + 0.08, j); l.balcones.push([x, z + 0.07]); return; }
        poner(j === 1 ? noble : j === pisos - 1 && pisos > 2 ? alta : 'rep_ventana_recta', x, z + ARRANQUE, j);
      });
    });
    // Remates altos: la mansarda va entre medianeras y el cupulín solo en una esquina recta.
    const alla = dado(`remate ${m.barrio} ${id} ${e.tint}`), aCalle = lados.flatMap((l, j) => (l.clase === 'calle' ? [j] : [])), recta = (j: number) => { const a = lados[j], b = lados[(j + 1) % lados.length], cruz = ((a.b[0] - a.a[0]) * (b.b[1] - b.a[1]) - (a.b[1] - a.a[1]) * (b.b[0] - b.a[0])) / (a.largo * b.largo), punto = ((a.b[0] - a.a[0]) * (b.b[0] - b.a[0]) + (a.b[1] - a.a[1]) * (b.b[1] - b.a[1])) / (a.largo * b.largo); return cruz > 0 && Math.abs(punto) < 0.07 && b.clase === 'calle' && a.largo > 7 && b.largo > 7; };
    const sorteo = azar(), segundo = sorteo < 0.42 ? 1 : azar(), copas = estilo === 'clasico' && azar() < 0.6, corrida = estilo === 'clasico' && pisos > 2 && aCalle.length === 1 && lados[aCalle[0]].largo > 8 && alla() < 0.55, esquina = estilo !== 'moderno' && pisos > 2 && alla() < 0.6 ? aCalle.find(recta) : undefined;
    const corona = estilo === 'moderno' ? undefined : corrida ? 'mansarda' as const : sorteo < 0.42 ? 'balaustrada' as const : segundo < 0.5 || (estilo === 'banco' && alla() < 0.6) ? 'atico' as const : undefined;
    return [{ id, anillo, piso, pisos, alto, estilo, muro, color, madera: uno(MADERAS), zocalo: uno(['#e8dec8', '#dcd4c4', '#ecdcba', '#cfc8ba']), alta, remate: estilo === 'moderno' ? 'moldura' : 'cornisa', corona, copas: copas && corona !== 'mansarda', cupulin: esquina, marquesina: estilo !== 'clasico' && alla() < 0.6, reloj: estilo === 'banco' && alla() < 0.4, lados, principal, semilla }];
  });
}
