import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // MapLibre loads its web worker from a file next to its module; pre-bundling breaks that path.
  optimizeDeps: { exclude: ['maplibre-gl'] },
})
