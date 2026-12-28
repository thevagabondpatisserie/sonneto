<template><main class="desk"><section class="sheet cover state"><h1>Đăng nhập xem thử.</h1><p>Chế độ này dùng tài khoản mẫu để anh chị xem luồng mua và học. Không cần nhập thông tin tài khoản thật.</p><button class="action" @click="login">Tiếp tục với tài khoản mẫu</button></section></main></template>
<script setup>
import { useRoute, useRouter } from 'vue-router'
const route = useRoute(), router = useRouter()
async function login() {
  if (import.meta.env.MODE !== 'preview') return
  const { chonTinhHuong } = await import('@du-lieu-mau')
  chonTinhHuong('chua_mua')
  const path = String(route.query['redirect-to'] || '/')
  await router.replace(path.startsWith('/') && !path.startsWith('//') ? path : '/')
}
</script>
