import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// 本地开发时，把 /api 请求转发给本机的 FastAPI，避免跨域
export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://127.0.0.1:8000'
    }
  }
})
