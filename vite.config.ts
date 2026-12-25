import { defineConfig } from 'vite';

// Relative base: the build works from any folder (GitHub Pages, Netlify, a subpath).
export default defineConfig({
  base: './',
  build: { target: 'es2022', chunkSizeWarningLimit: 900, assetsInlineLimit: 0 },
});
