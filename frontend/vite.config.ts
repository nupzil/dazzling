import path from 'path'
import { defineConfig } from 'vite'
import tailwindcss from '@tailwindcss/vite'
import reactSWC from '@vitejs/plugin-react-swc';

// https://vite.dev/config/
export default defineConfig({
  base: "/web",
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src'),
    },
  },
  plugins: [
    reactSWC(),
    tailwindcss(),
  ],
})
