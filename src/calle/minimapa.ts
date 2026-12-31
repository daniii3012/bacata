// Minimapa: el plano pintado una sola vez y girado según hacia dónde se avanza.
import { CARTA } from '../mapa/carta.ts';
import { ACCESOS, alMundo, ANILLO, OJOS, PASEOS, PICO, PLAZAS, recintoDe } from '../mundo/campus.ts';
import type { Plan, Ring } from '../mundo/plano.ts';

const SCALE = 0.42, C = CARTA.dia;
export class Minimap {
  private map = document.createElement('canvas');
  constructor(private plan: Plan, private target: HTMLCanvasElement) {
    const [x0, y0, x1, y1] = plan.limits; this.map.width = (x1 - x0) * SCALE; this.map.height = (y1 - y0) * SCALE;
    const g = this.map.getContext('2d')!; g.setTransform(SCALE, 0, 0, -SCALE, -x0 * SCALE, y1 * SCALE);
    const shape = (rings: Ring[], color: string) => { g.fillStyle = color; g.beginPath(); for (const r of rings) { r.forEach((p, i) => (i ? g.lineTo(...p) : g.moveTo(...p))); g.closePath(); } g.fill('evenodd'); };
    const stroke = (line: Ring, width: number, color: string) => { g.strokeStyle = color; g.lineWidth = width; g.lineJoin = g.lineCap = 'round'; g.beginPath(); line.forEach((p, i) => (i ? g.lineTo(...p) : g.moveTo(...p))); g.stroke(); };
    g.fillStyle = C.campo; g.fillRect(x0, y0, x1 - x0, y1 - y0);
    for (const p of plan.perimeters) shape([p], C.calle);
    for (const b of plan.blocks) shape(b.rings, C.manzana);
    for (const v of plan.greens) if (v.tipo !== 'lago') shape([v.ring], v.tipo === 'plaza' ? C.plaza : v.tipo === 'asfalto' ? C.pista : ['ladera', 'campus'].includes(v.tipo) ? C.monte : C.verde);
    if (recintoDe(plan.greens)) { const w = (r: Ring) => r.map(alMundo), eje = w([...ANILLO, ANILLO[0]]); shape([w(ANILLO)], C.prado); for (const o of OJOS) { shape([w(o.pista)], C.ojo); shape([w(o.prado)], C.verde); shape([w(o.pupila)], C.hondo); } for (const p of PASEOS) stroke(w(p.linea), Math.max(4.4, p.ancho), C.peatonal); shape([w(PLAZAS[0])], C.plaza); shape([w(PICO)], C.pico); for (const a of ACCESOS) stroke(w(a.linea), 8, C.via); stroke(eje, 13, C.orilla); stroke(eje, 9, C.via); }
    for (const c of plan.orla.caminos) stroke(c.line, 7, C.tierra); for (const l of plan.orla.lotes) shape([l.ring], l.tipo === 'huerta' ? C.huerta : l.tipo === 'pasto' ? C.huerta : C.tierra);
    for (const r of plan.rivers) stroke(r.line, r.ancho, C.agua);
    for (const v of plan.greens) if (v.tipo === 'lago') shape([v.ring], C.agua);
    for (const a of plan.avenues) if (a.tipo !== 'sendero') stroke(a.line, Math.max(12, a.ancho * 0.72) + 4, C.orilla);
    for (const a of plan.avenues) stroke(a.line, Math.max(9, a.ancho * 0.72), a.tipo === 'troncal' ? C.troncal : a.tipo === 'arteria' ? C.arteria : a.tipo === 'peatonal' ? C.peatonal : a.tipo === 'sendero' ? C.tierra : C.via);
    for (const p of plan.places) if (p.planta) { g.save(); g.translate(...p.pos); g.rotate((-p.giro * Math.PI) / 180); g.fillStyle = p.nivel === 'A' ? '#a9472c' : '#c98a5e'; g.fillRect(-p.planta[0] / 2, -p.planta[1] / 2, ...p.planta); g.restore(); }
  }
  draw(x: number, y: number, heading: number, speed: number, found: Set<string>) {
    const g = this.target.getContext('2d')!, size = this.target.width, [x0, , , y1] = this.plan.limits, zoom = 1.75 - Math.min(0.75, Math.abs(speed) / 34);
    g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = C.campo; g.fillRect(0, 0, size, size);
    g.translate(size / 2, size * 0.62); g.rotate(-heading); g.scale(zoom, zoom); g.drawImage(this.map, -(x - x0) * SCALE, -(y1 - y) * SCALE);
    for (const p of this.plan.places) { const dx = (p.pos[0] - x) * SCALE, dy = -(p.pos[1] - y) * SCALE; if (Math.abs(dx) > size || Math.abs(dy) > size) continue; g.beginPath(); g.arc(dx, dy, (p.nivel === 'A' ? 6.5 : 4.6) / zoom, 0, 7); g.fillStyle = found.has(p.id) ? '#3f7d6e' : '#a9472c'; g.fill(); g.lineWidth = 2 / zoom; g.strokeStyle = '#fffaf0'; g.stroke(); }
    g.setTransform(1, 0, 0, 1, size / 2, size * 0.62); g.beginPath(); g.moveTo(0, -15); g.lineTo(11, 12); g.lineTo(0, 6); g.lineTo(-11, 12); g.closePath(); g.fillStyle = '#27302f'; g.fill(); g.lineWidth = 3; g.strokeStyle = '#fffaf0'; g.stroke();
  }
}
