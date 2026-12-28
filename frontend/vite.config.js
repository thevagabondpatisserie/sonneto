import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'node:path'
export default defineConfig(({ mode, command }) => {
  const preview = mode === 'preview'
  return {
    plugins: [vue(), {
      name: 'sonneto-context',
      transformIndexHtml: { order: 'pre', handler(html) {
        if (!preview && command !== 'serve') return html
        const values = { tieu_de: 'Sonneto', mo_ta: 'Học làm bánh cùng Sonneto', canonical: '', robots: 'noindex,nofollow', og_anh: '', json_ld: '{}', csrf_token: '""', noi_dung_tinh: '' }
        return html.replace(/\{% if json_ld is string %\}[\s\S]*?\{% endif %\}/g, '{}').replace(/\{\{\s*(\w+)\s*\|\s*\w+\s*\}\}/g, (_, name) => values[name] ?? '')
      } },
    }],
    base: preview ? './' : '/assets/sonneto/frontend/',
    resolve: { alias: { '@': path.resolve(__dirname, 'src'), '@du-lieu-mau': path.resolve(__dirname, preview ? 'src/data/mau.js' : 'src/data/khong-mau.js') } },
    build: { outDir: preview ? 'dist-preview' : '../sonneto/public/frontend', emptyOutDir: true },
  }
})
