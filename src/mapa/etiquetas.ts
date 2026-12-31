// Nombres sobre el mapa: aparecen por importancia y se apartan cuando chocan.
import * as THREE from 'three';

export type Label = { id: string; text: string; kind: 'distrito' | 'barrio' | 'lugar' | 'parada' | 'mirador'; level?: string; color?: string; at: THREE.Vector3; weight: number; near: number; far: number; node?: HTMLElement; width?: number; shown?: boolean; /** Si ya se conoce. Lo desconocido se calla, o se asoma como un signo de pregunta. */ sabe?: () => boolean; velado?: boolean };

export class Labels {
  layers = new Set(['distrito', 'barrio', 'lugar']);
  selected = '';
  private v = new THREE.Vector3();
  constructor(private root: HTMLElement, private list: Label[], private open: (label: Label) => void) { list.sort((a, b) => b.weight - a.weight); }
  /** `alto` aplana los nombres junto con la hoja del mapa. */
  update(camera: THREE.PerspectiveCamera, distance: number, width: number, height: number, panels: HTMLElement[] = [], alto = 1) {
    // Los paneles de la interfaz también ocupan sitio.
    const taken = panels.filter((p) => p.offsetParent !== null || getComputedStyle(p).display !== 'none').map((p): [number, number, number, number] => { const r = p.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }).filter((r) => r[2] > r[0]);
    let count = 0;
    for (const label of this.list) {
      const chosen = label.id === this.selected, velado = !(label.sabe?.() ?? true); if (velado !== !!label.velado) { label.velado = velado; label.width = undefined; if (label.node) this.rotular(label); }
      let show = (chosen || !velado || label.level === 'A' || label.kind === 'mirador') && (chosen || (this.layers.has(label.kind) && distance >= label.near && distance <= label.far && count < 90));
      if (show) {
        this.v.copy(label.at); this.v.y *= alto; this.v.project(camera);
        const x = (this.v.x * 0.5 + 0.5) * width, y = (-this.v.y * 0.5 + 0.5) * height;
        if (this.v.z > 1 || x < -60 || x > width + 60 || y < -20 || y > height + 20) show = false;
        else {
          const node = label.node ?? this.make(label);
          if (!label.width) { node.style.visibility = 'hidden'; node.hidden = false; label.width = node.offsetWidth; }
          const half = label.width / 2 + 5, tall = label.kind === 'distrito' ? 17 : 12;
          const dot = label.kind === 'lugar' || label.kind === 'parada' || label.kind === 'mirador', left = dot ? x - 10 : x - half, box: [number, number, number, number] = [left, y - tall, left + half * 2, y + tall];
          if (!chosen && taken.some((t) => t[0] < box[2] && t[2] > box[0] && t[1] < box[3] && t[3] > box[1])) show = false;
          else { taken.push(box); count++; node.style.transform = `translate(${Math.round(dot ? left : x)}px, ${Math.round(y)}px) translate(${dot ? 0 : -50}%, -50%)`; node.style.visibility = ''; }
        }
      }
      if (label.node && label.shown !== show) { label.node.hidden = !show; label.shown = show; }
    }
  }
  private make(label: Label) {
    const node = document.createElement(label.kind === 'lugar' || label.kind === 'mirador' ? 'button' : 'div');
    
    if (label.color) node.style.setProperty('--color', label.color);
    if (node instanceof HTMLButtonElement) { node.type = 'button'; node.tabIndex = -1; node.addEventListener('click', () => this.open(label)); }
    label.node = node; this.rotular(label); this.root.append(node); label.shown = true; return node;
  }
  private rotular(label: Label) { const node = label.node!; node.className = `etiqueta ${label.kind === 'parada' || label.kind === 'mirador' ? `lugar ${label.kind}` : label.kind} ${label.level ?? ''} ${label.velado ? 'velado' : ''}`; node.textContent = label.velado ? '' : label.text; node.title = label.velado ? 'Por descubrir' : ''; }
  remeasure() { for (const l of this.list) l.width = undefined; }
}
