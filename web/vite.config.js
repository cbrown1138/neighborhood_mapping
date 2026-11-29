import { readdirSync, readFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// The map's data lives in one place, ../data/processed/ (written by the scripts in ../scripts/).
// This plugin serves it at data/ in dev and copies it into dist/data/ at build, so there is no
// second copy to keep in sync.
const DATA_DIR = resolve(import.meta.dirname, '../data/processed')
const DATA_FILE = /^[\w.-]+\.(geojson|json)$/

function processedData() {
  return {
    name: 'processed-data',
    configureServer(server) {
      server.middlewares.use(`${server.config.base}data/`, (req, res, next) => {
        const name = decodeURIComponent((req.url ?? '').split('?')[0].replace(/^\//, ''))
        if (!DATA_FILE.test(name)) return next()
        try {
          const body = readFileSync(join(DATA_DIR, name))
          res.setHeader('Content-Type', 'application/json')
          res.end(body)
        } catch {
          next()
        }
      })
    },
    generateBundle() {
      for (const name of readdirSync(DATA_DIR).filter((n) => DATA_FILE.test(n))) {
        this.emitFile({ type: 'asset', fileName: `data/${name}`, source: readFileSync(join(DATA_DIR, name)) })
      }
    },
  }
}

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), processedData()],
  // Relative asset paths, so the built site works from any folder (e.g. a GitHub Pages project site).
  base: './',
  // MapLibre loads its web worker from a file next to its module; pre-bundling breaks that path.
  optimizeDeps: { exclude: ['maplibre-gl'] },
})
