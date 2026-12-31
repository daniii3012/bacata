import { existsSync, readdirSync, rmSync } from 'node:fs';
import { defineConfig, type Plugin } from 'vite';

// Los .glb son el archivo de trabajo del taller: si ya tienen su .pza, no viajan con el juego.
const livianas = (): Plugin => ({ name: 'livianas', apply: 'build', closeBundle() { const d = 'dist/arte/piezas/'; for (const f of readdirSync(d)) if (f.endsWith('.glb') && existsSync(d + f.replace('.glb', '.pza'))) rmSync(d + f); } });

// Rutas relativas: el mismo build sirve en un dominio propio o en una subcarpeta.
export default defineConfig({ base: './', plugins: [livianas()], build: { target: 'es2022' } });
