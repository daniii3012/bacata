import { defineConfig } from 'vite';

// Rutas relativas: el mismo build sirve en un dominio propio o en una subcarpeta.
export default defineConfig({ base: './', build: { target: 'es2022', rolldownOptions: { input: { mapa: 'index.html', estilos: 'estilos.html' } } } });
