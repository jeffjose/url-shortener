import { defineConfig } from 'vite'
import { svelte } from '@sveltejs/vite-plugin-svelte'
import path from 'path'

export default defineConfig({
  plugins: [svelte()],
  resolve: {
    alias: {
      $lib: path.resolve('./src/lib')
    }
  },
  server: {
    proxy: {
      '/shorten': 'http://localhost:8000',
      '/api': 'http://localhost:8000',
      '^/[a-zA-Z0-9]{6}$': 'http://localhost:8000'
    }
  }
})
