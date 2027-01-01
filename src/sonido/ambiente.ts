// Ambiente: todo lo que se oye se sintetiza aquí mismo, sin grabaciones. Agua, campanas, voces, tiple, el parlante de la cacharrería, copetones, grillos, pasos y motores.
export type Foco = { tipo: 'agua' | 'campana' | 'voces' | 'tiple' | 'parlante'; x: number; y: number; z: number; alcance: number; fuerza?: number };
export type Oyente = { x: number; y: number; z: number; rumbo: number; medio: string; velocidad: number; recorrido: number; piso: 'piedra' | 'pasto' | 'anden'; noche: number; gente: number; bajoTecho: boolean; activo: boolean; /** Una bandada acaba de alzar vuelo. */ aletea?: number; /** Qué tan encendida va la Ofrenda, para quien está adentro. */ ofrenda?: number };
type Puesto = { foco: Foco; nivel: GainNode; lado: StereoPannerNode; filtro: BiquadFilterNode; cerca: number };

/** `zumba`: motor eléctrico, sin cambios de marcha y mudo cuando está quieto. */
const MOTOR: Record<string, { base: number; sube: number; tono: number; nivel: number; zumba?: boolean }> = { moto: { base: 62, sube: 7, tono: 900, nivel: 0.075 }, carro: { base: 38, sube: 3.4, tono: 420, nivel: 0.06 }, taxi: { base: 41, sube: 3.6, tono: 460, nivel: 0.06 }, amigo: { base: 34, sube: 4.1, tono: 520, nivel: 0.075 }, sedan: { base: 37, sube: 3.2, tono: 400, nivel: 0.055 }, campero: { base: 33, sube: 3.2, tono: 380, nivel: 0.065 }, familiar: { base: 35, sube: 3.1, tono: 380, nivel: 0.055 }, ye: { base: 84, sube: 21, tono: 430, nivel: 0.03, zumba: true }, buseta: { base: 27, sube: 3.1, tono: 340, nivel: 0.1 }, zonal: { base: 26, sube: 2.9, tono: 320, nivel: 0.1 }, transmilenio: { base: 24, sube: 2.6, tono: 300, nivel: 0.1 }, metro: { base: 46, sube: 5, tono: 520, nivel: 0.05 }, tren: { base: 20, sube: 2, tono: 260, nivel: 0.1 }, funicular: { base: 33, sube: 4, tono: 300, nivel: 0.05 }, cable: { base: 52, sube: 2, tono: 260, nivel: 0.025 } };
/** Vocales del murmullo: dos resonancias por sílaba. */
const VOCAL = [[730, 1090], [530, 1840], [300, 2300], [570, 860], [320, 880]];
/** Bambuco inventado para el tiple: grados por compás de 6/8, en re mayor. */
/** Acordes del parlante: menor, cuarta, quinta y otra vez a casa, en semitonos desde el la grave. */
const ACORDES = [[0, 3, 7], [0, 3, 7], [5, 8, 12], [0, 3, 7], [7, 11, 14], [7, 11, 14], [0, 3, 7], [0, 3, 7]];
const frase = (s: string) => s.split(' ').map((v) => (v === '.' ? undefined : Number(v)));
const TONADA = [frase('. . 12 . 15 . 12 . 10 . 12 . 7 . . . . . 12 . 15 . 17 . 15 . 12 . 15 . . .'), frase('17 . 17 . 15 . 12 . 15 . 12 . 10 . . . 12 . 10 . 8 . 7 . 3 . 7 . . . . .'), frase('14 . 14 . 12 . 11 . 7 . 11 . 14 . . . 17 . 14 . 12 . 11 . 14 . . . 12 . . .'), frase('. . 12 . 12 . 15 . 12 . 10 . 7 . . . 3 . 5 . 7 . 10 . 12 . . . . . . .')];
const TIPLE = [[0, 7, 12, 16, 12, 7], [5, 9, 12, 17, 12, 9], [7, 11, 14, 17, 14, 11], [0, 7, 12, 19, 16, 12], [9, 12, 16, 21, 16, 12], [5, 9, 14, 17, 14, 9], [7, 11, 14, 19, 17, 14], [0, 4, 7, 12, 7, 4]];

export class Ambiente {
  private c?: AudioContext; private fin!: GainNode; private eco!: ConvolverNode; private blanco!: AudioBuffer; private puestos: Puesto[] = []; private cuerdas = new Map<number, AudioBuffer>();
  private viento!: GainNode; private rumor!: GainNode; private grillos!: GainNode; private motor!: { a: OscillatorNode; b: OscillatorNode; f: BiquadFilterNode; g: GainNode }; private rueda!: GainNode;
  private bocas: { foco: Puesto; sale: GainNode; f: [BiquadFilterNode, BiquadFilterNode]; o: OscillatorNode; tono: number; sigue: number; queda: number }[] = []; private pajaro = 4; private campana = 9; private compas = 0; private nota = 0; private golpes = 0; private pulso = 0; private paso = 0;
  encendido = true;
  constructor(private focos: Foco[]) {}

  /** Los navegadores solo dejan sonar después de un clic o una tecla. */
  arrancar() {
    if (this.c) { if (this.c.state === 'suspended' && this.encendido) void this.c.resume(); return; }
    if (!this.encendido) return; const c = (this.c = new AudioContext()), azar = Math.random, freno = c.createDynamicsCompressor(); freno.threshold.value = -16; freno.ratio.value = 5; this.fin = c.createGain(); this.fin.gain.value = 0; this.fin.connect(freno).connect(c.destination); this.fin.gain.linearRampToValueAtTime(0.85, c.currentTime + 2.5);
    this.blanco = c.createBuffer(1, c.sampleRate * 4, c.sampleRate); const d = this.blanco.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = azar() * 2 - 1;
    // Eco corto de calle angosta.
    const ir = c.createBuffer(2, c.sampleRate * 1.6, c.sampleRate); for (let k = 0; k < 2; k++) { const e = ir.getChannelData(k); for (let i = 0; i < e.length; i++) e[i] = (azar() * 2 - 1) * Math.exp(-i / (c.sampleRate * 0.32)) * (i < c.sampleRate * 0.012 ? 0 : 1); } this.eco = c.createConvolver(); this.eco.buffer = ir; const mojado = c.createGain(); mojado.gain.value = 0.32; this.eco.connect(mojado).connect(this.fin);
    this.viento = this.ruido('lowpass', 320, 0.6, 0.05); this.rumor = this.ruido('lowpass', 130, 0.4, 0.16); this.rueda = this.ruido('bandpass', 700, 0.5, 0);
    // Grillos: un tono alto que tirita.
    this.grillos = c.createGain(); this.grillos.gain.value = 0; this.grillos.connect(this.fin); for (const [f, r, p] of [[4300, 23, -0.6], [4720, 19, 0.5]] as const) { const o = c.createOscillator(), g = c.createGain(), l = c.createOscillator(), h = c.createGain(), s = c.createStereoPanner(); o.frequency.value = f; l.type = 'square'; l.frequency.value = r; h.gain.value = 0.5; g.gain.value = 0.5; l.connect(h).connect(g.gain); s.pan.value = p; o.connect(g).connect(s).connect(this.grillos); o.start(); l.start(); }
    { const a = c.createOscillator(), b = c.createOscillator(), f = c.createBiquadFilter(), g = c.createGain(); a.type = 'sawtooth'; b.type = 'square'; f.type = 'lowpass'; f.Q.value = 2; g.gain.value = 0; a.connect(f); b.connect(f); f.connect(g).connect(this.fin); a.start(); b.start(); this.motor = { a, b, f, g }; }
    for (const foco of this.focos) {
      const nivel = c.createGain(), lado = c.createStereoPanner(), filtro = c.createBiquadFilter(); nivel.gain.value = 0; filtro.type = 'lowpass'; filtro.frequency.value = 9000; filtro.connect(nivel).connect(lado).connect(this.fin); if (foco.tipo !== 'agua') lado.connect(this.eco); const p: Puesto = { foco, nivel, lado, filtro, cerca: 0 }; this.puestos.push(p);
      if (foco.tipo === 'agua') for (const [t, q, g, r] of [[620, 0.7, 0.5, 1], [2300, 0.9, 0.3, 1.31], [5200, 0.6, 0.12, 0.77]] as const) { const s = c.createBufferSource(), f = c.createBiquadFilter(), v = c.createGain(), l = c.createOscillator(), h = c.createGain(); s.buffer = this.blanco; s.loop = true; s.playbackRate.value = r; f.type = 'bandpass'; f.frequency.value = t; f.Q.value = q; v.gain.value = g; l.frequency.value = 0.7 * r + 0.3; h.gain.value = g * 0.35; l.connect(h).connect(v.gain); s.connect(f).connect(v).connect(filtro); s.start(0, r); l.start(); }
      if (foco.tipo === 'voces') for (let i = 0; i < 5; i++) { const o = c.createOscillator(), f1 = c.createBiquadFilter(), f2 = c.createBiquadFilter(), sale = c.createGain(), tono = i % 2 ? 185 + azar() * 50 : 98 + azar() * 38; o.type = 'sawtooth'; o.frequency.value = tono; for (const [f, q] of [[f1, 7], [f2, 10]] as const) { f.type = 'bandpass'; f.Q.value = q; o.connect(f).connect(sale); } sale.gain.value = 0; sale.connect(filtro); o.start(); this.bocas.push({ foco: p, sale, f: [f1, f2], o, tono, sigue: c.currentTime + azar() * 3, queda: 0 }); }
    }
  }
  private ruido(tipo: BiquadFilterType, tono: number, q: number, nivel: number) { const c = this.c!, s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(); s.buffer = this.blanco; s.loop = true; f.type = tipo; f.frequency.value = tono; f.Q.value = q; g.gain.value = nivel; s.connect(f).connect(g).connect(this.fin); s.start(0, Math.random() * 3); return g; }
  poner(encendido: boolean) { this.encendido = encendido; if (!this.c) { if (encendido) this.arrancar(); return; } const g = this.fin.gain, t = this.c.currentTime; g.cancelScheduledValues(t); g.setValueAtTime(g.value, t); g.linearRampToValueAtTime(encendido ? 0.85 : 0, t + 0.25); if (encendido) void this.c.resume(); else setTimeout(() => { if (!this.encendido) void this.c?.suspend(); }, 320); }

  /** Golpe corto de ruido o de tono. */
  private golpe(destino: AudioNode, t: number, tono: number, q: number, nivel: number, dura: number) { const c = this.c!, s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(); s.buffer = this.blanco; f.type = 'bandpass'; f.frequency.value = tono; f.Q.value = q; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(nivel, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, t + dura); s.connect(f).connect(g).connect(destino); s.start(t, Math.random() * 3.5, dura + 0.05); }
  private silbo(destino: AudioNode, t: number, notas: [number, number, number, number][]) { const c = this.c!; for (const [cuando, de, a, dura] of notas) { const o = c.createOscillator(), g = c.createGain(); o.frequency.setValueAtTime(de, t + cuando); o.frequency.exponentialRampToValueAtTime(a, t + cuando + dura); g.gain.setValueAtTime(0, t + cuando); g.gain.linearRampToValueAtTime(1, t + cuando + dura * 0.2); g.gain.linearRampToValueAtTime(0, t + cuando + dura); o.connect(g).connect(destino); o.start(t + cuando); o.stop(t + cuando + dura + 0.02); } }
  /** Cumbia de parlante barato, inventada aquí: guacharaca, tambora, bajo en blanca y dos negras, teclado a contratiempo y una tonada que va cambiando. */
  private cumbia(p: Puesto, t: number) {
    const c = this.c!; if (p.cerca <= 0) { this.pulso = t + 0.2; return; } if (this.pulso < t - 0.5) this.pulso = t + 0.1;
    while (this.pulso < t + 0.3) {
      const i = this.golpes % 16, vuelta = Math.floor(this.golpes / 16), g = ACORDES[vuelta % ACORDES.length], s = this.pulso, toca = (tono: number, tipo: OscillatorType, nivel: number, dura: number, corte: number) => { const o = c.createOscillator(), f = c.createBiquadFilter(), v = c.createGain(); o.type = tipo; o.frequency.value = 110 * 2 ** (tono / 12); f.type = 'lowpass'; f.frequency.value = corte; v.gain.setValueAtTime(0, s); v.gain.linearRampToValueAtTime(nivel, s + 0.012); v.gain.setValueAtTime(nivel, s + dura * 0.6); v.gain.exponentialRampToValueAtTime(0.0001, s + dura); o.connect(f).connect(v).connect(p.filtro); o.start(s); o.stop(s + dura + 0.02); };
      if (i % 4 !== 1) this.golpe(p.filtro, s, 5200, 1.1, i % 4 === 0 ? 0.16 : 0.09, i % 4 === 0 ? 0.13 : 0.05);
      if (i % 8 === 4) this.golpe(p.filtro, s, 190, 3, 0.5, 0.16); if (i === 14 || (i === 10 && vuelta % 4 === 3)) this.golpe(p.filtro, s, 420, 4, 0.3, 0.09);
      if (i === 0) toca(g[0], 'triangle', 0.34, 0.62, 500); else if (i === 8 || i === 12) toca(g[i === 8 ? 1 : 2], 'triangle', 0.3, 0.3, 500);
      if (i % 4 === 2) for (const n of g) toca(n + 24, 'square', 0.035, 0.1, 1900);
      // La tonada: dos compases que preguntan y dos que responden; cada ocho se calla para que respire.
      const frase = TONADA[(vuelta >> 1) % TONADA.length], n = frase[this.golpes % 32]; if (n !== undefined && vuelta % 16 < 12) toca(n + 24, 'sawtooth', 0.075, 0.24, 2300);
      this.golpes++; this.pulso += 0.163;
    }
  }
  /** Cuerda pulsada: un golpe de ruido que da vueltas y se apaga. */
  private cuerda(semitono: number) {
    let b = this.cuerdas.get(semitono); if (b) return b; const c = this.c!, f = 146.83 * 2 ** (semitono / 12), n = Math.round(c.sampleRate / f), largo = Math.round(c.sampleRate * 1.5); b = c.createBuffer(1, largo, c.sampleRate); const d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; for (let i = n; i < largo; i++) d[i] = (d[i - n] + (d[i - n + 1] ?? 0)) * 0.4975; for (let i = 0; i < largo; i++) d[i] *= Math.min(1, (largo - i) / (c.sampleRate * 0.1)); this.cuerdas.set(semitono, b); return b;
  }

  private alas = 0; private canto?: { g: GainNode; f: BiquadFilterNode }; private golpeo = 0; private vez = 0;
  /** La Ofrenda: un canto grave que crece con la luz, agua, semillas y un tambor lento. */
  private ofrendar(t: number, nivel?: number) {
    const c = this.c!; if (nivel === undefined) { this.canto?.g.gain.setTargetAtTime(0, t, 0.9); this.golpeo = t + 1.2; this.vez = 0; return; }
    if (!this.canto) { const g = c.createGain(), f = c.createBiquadFilter(); g.gain.value = 0; f.type = 'lowpass'; f.Q.value = 3; f.connect(g); g.connect(this.fin); g.connect(this.eco); for (const [h, n, d] of [[73.4, 0.5, -4], [110, 0.42, 3], [146.8, 0.3, -2], [147.4, 0.24, 5], [220.4, 0.13, 2], [293, 0.07, -5]]) { const o = c.createOscillator(), v = c.createGain(), l = c.createOscillator(), m = c.createGain(); o.type = 'sawtooth'; o.frequency.value = h; o.detune.value = d; l.frequency.value = 0.09 + h * 0.0007; m.gain.value = n * 0.4; v.gain.value = n * 0.6; l.connect(m).connect(v.gain); o.connect(v).connect(f); o.start(); l.start(); } this.canto = { g, f }; }
    this.canto.g.gain.setTargetAtTime(0.012 + 0.07 * nivel, t, 0.8); this.canto.f.frequency.setTargetAtTime(210 + 620 * nivel, t, 0.6);
    while (this.golpeo < t + 0.25) { const s = Math.max(this.golpeo, t), i = this.vez++; if (i % 8 === 0) { this.golpe(this.fin, s, 82, 3, 0.5 * (0.3 + nivel), 0.7); this.golpe(this.eco, s, 82, 3, 0.4, 0.5); } if (nivel > 0.12) this.golpe(this.eco, s, 5200 + 1500 * Math.random(), 1.2, 0.02 + 0.05 * nivel * (i % 4 === 0 ? 1 : 0.5), 0.09); if (i % 3 === 0 && Math.random() < 0.5) { const n = c.createGain(); n.gain.value = 0.02 + 0.02 * nivel; n.connect(this.eco); const h = 900 + Math.random() * 1300; this.silbo(n, s, [[0, h, h * 1.7, 0.07]]); } this.golpeo = s + 0.27; }
  }
  update(dt: number, o: Oyente) {
    const c = this.c; if (!c || c.state !== 'running' || !this.encendido) return; const t = c.currentTime, suave = (p: AudioParam, v: number, k = 0.15) => p.setTargetAtTime(v, t, k), vivo = o.activo ? 1 : 0;
    for (const p of this.puestos) { const dx = p.foco.x - o.x, dy = p.foco.y - o.y, d = Math.hypot(dx, dy, (p.foco.z - o.z) * 0.6), k = Math.max(0, 1 - d / p.foco.alcance), lado = Math.sin(Math.atan2(dx, dy) - o.rumbo); p.cerca = k; suave(p.nivel.gain, vivo * (p.foco.fuerza ?? 1) * k * k * (3 / (3 + d * 0.35))); suave(p.lado.pan, lado * Math.min(0.85, d / 9)); suave(p.filtro.frequency, 900 + 8500 * k); }
    suave(this.viento.gain, vivo * ((o.bajoTecho ? 0.01 : 0.035 + 0.02 * Math.sin(t * 0.21) + Math.max(0, o.z - 90) * 0.0004) + Math.min(0.1, Math.abs(o.velocidad) * 0.004)), 0.5); suave(this.rumor.gain, o.activo ? (o.bajoTecho ? 0.06 : 0.13) : 0.05, 0.6); suave(this.grillos.gain, vivo * (o.bajoTecho ? 0 : o.noche * 0.0035), 0.8);
    const m = MOTOR[o.medio], v = Math.abs(o.velocidad), marcha = m && (m.zumba ? m.base + v * m.sube : m.base + ((v * m.sube) % 46) + v * m.sube * 0.25); suave(this.motor.g.gain, m && o.activo ? m.nivel * (m.zumba ? Math.min(1, v / 3) * (0.5 + Math.min(1, v / 20)) : 0.45 + Math.min(1, v / 12)) : 0, 0.12); if (m && marcha) { suave(this.motor.a.frequency, marcha, 0.09); suave(this.motor.b.frequency, marcha * 0.502, 0.09); suave(this.motor.f.frequency, m.tono * (0.7 + Math.min(1.4, v / 14)), 0.1); } suave(this.rueda.gain, o.activo && o.medio !== 'pie' ? Math.min(0.06, v * 0.004) : 0);
    this.ofrendar(t, o.activo ? o.ofrenda : undefined); if (!o.activo) return;
    // Pasos.
    if (o.medio === 'pie' && o.velocidad > 0.4) { const n = Math.floor(o.recorrido / (0.62 + o.velocidad * 0.09)); if (n !== this.paso) { this.paso = n; const [tono, q, nivel] = o.piso === 'pasto' ? [900, 0.6, 0.05] : o.piso === 'piedra' ? [1500, 1.3, 0.075] : [1100, 1.1, 0.06], w = n % 2 ? 1.08 : 0.94; this.golpe(this.fin, t, tono * w, q, nivel, 0.07); this.golpe(this.fin, t, 170 * w, 1.6, nivel * 1.8, 0.09); if (o.bajoTecho) this.golpe(this.eco, t, tono, q, nivel, 0.06); } }
    // Voces: cada boca encadena sílabas y descansa.
    for (const b of this.bocas) if (b.foco.cerca > 0) while (b.sigue < t + 0.25) {
      if (b.queda <= 0) { b.queda = 3 + Math.floor(Math.random() * 9); b.sigue = Math.max(b.sigue, t) + 0.3 + Math.random() * 2.4; continue; }
      const s = Math.max(b.sigue, t), dura = 0.09 + Math.random() * 0.13, [f1, f2] = VOCAL[Math.floor(Math.random() * 5)], k = b.tono > 160 ? 1.16 : 1; b.f[0].frequency.setTargetAtTime(f1 * k, s, 0.02); b.f[1].frequency.setTargetAtTime(f2 * k, s, 0.02); b.o.frequency.setTargetAtTime(b.tono * (0.9 + Math.random() * 0.25) * (b.queda === 1 ? 0.84 : 1), s, 0.04); b.sale.gain.setTargetAtTime(0.16 + Math.random() * 0.14, s, 0.018); b.sale.gain.setTargetAtTime(0, s + dura * 0.72, 0.022); b.sigue = s + dura + (Math.random() < 0.2 ? 0.09 : 0.02); b.queda--;
    } else b.sigue = t + Math.random();
    // El copetón canta todo el día: dos o tres silbos y un trino.
    this.pajaro -= dt; if (this.pajaro < 0 && o.noche < 0.5 && !o.bajoTecho) { this.pajaro = 3.5 + Math.random() * 9; const g = c.createGain(), l = c.createStereoPanner(), n = 0.93 + Math.random() * 0.14; g.gain.value = 0.006 + Math.random() * 0.016; l.pan.value = Math.random() * 1.8 - 0.9; g.connect(l); l.connect(this.fin); l.connect(this.eco); const canto: [number, number, number, number][] = [[0, 4100 * n, 4350 * n, 0.2], [0.27, 5200 * n, 3900 * n, 0.34], [0.68, 3700 * n, 4600 * n, 0.22]]; for (let i = 0; i < 7; i++) canto.push([0.96 + i * 0.052, 5400 * n, 4200 * n, 0.04]); this.silbo(g, t, canto); }
    // Bandada que se asusta: un tableteo de alas que se aleja.
    if (o.aletea && t > this.alas) { this.alas = t + 1.5; for (let i = 0; i < 26; i++) { const k = i / 26, s = t + i * 0.036 + Math.random() * 0.012; this.golpe(this.fin, s, 620 + 500 * k + Math.random() * 260, 0.8, 0.075 * (1 - k) ** 1.4 * Math.min(1, 0.4 + i / 5), 0.045); } }
    // Campanas de la ermita: parciales de bronce, cada tanto y en grupos de tres.
    this.campana -= dt; const torre = this.puestos.find((p) => p.foco.tipo === 'campana'); if (this.campana < 0) { this.campana = 55 + Math.random() * 60; if (torre && torre.cerca > 0) for (let k = 0; k < 3; k++) for (const [r, a, d] of [[0.5, 0.5, 5], [1, 0.8, 3.6], [1.19, 0.5, 2.8], [1.5, 0.3, 2.1], [2, 0.45, 1.8], [2.74, 0.25, 1.1], [4.07, 0.14, 0.6]]) { const s = t + 0.05 + k * 1.75, q = c.createOscillator(), g = c.createGain(); q.frequency.value = 523 * r * (k % 2 ? 1.122 : 1); g.gain.setValueAtTime(0, s); g.gain.linearRampToValueAtTime(a * 0.12, s + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, s + d); q.connect(g).connect(torre.filtro); q.start(s); q.stop(s + d + 0.1); } }
    // Tiple de la chichería.
    for (const p of this.puestos) if (p.foco.tipo === 'parlante') this.cumbia(p, t);
    for (const p of this.puestos) if (p.foco.tipo === 'tiple') { if (p.cerca <= 0) { this.nota = t + 0.2; continue; } if (this.nota < t - 0.5) this.nota = t + 0.1; while (this.nota < t + 0.3) { const g = TIPLE[Math.floor(this.compas / 6) % TIPLE.length], i = this.compas % 6; if (i !== 1 || Math.random() < 0.6) { const suena = (semi: number, nivel: number, cuando: number) => { const s = c.createBufferSource(), v = c.createGain(); s.buffer = this.cuerda(semi); v.gain.value = nivel; s.connect(v).connect(p.filtro); s.start(cuando); }; suena(g[i], i === 0 || i === 3 ? 0.3 : 0.19, this.nota); if (i === 2 || i === 4) for (const [n, e] of [[g[2], 0], [g[3], 0.012], [g[1] + 12, 0.024]]) suena(n, 0.09, this.nota + e); } this.compas++; this.nota += 0.205 + (i % 2 ? 0.012 : 0); } }
  }
}
