<template>
  <a class="skip-link" href="#main-content">Đến nội dung</a>
  <header><span v-if="route.path === '/'" class="home-label">Học làm bánh online</span><RouterLink v-else to="/">← Về tủ</RouterLink><RouterLink class="brand" to="/" aria-label="Trang chủ Sonneto"><img :src="logo" alt="Sonneto Pâtisserie Lab" width="142" height="61"></RouterLink><RouterLink to="/khoa-cua-toi">Tủ của tôi ↗</RouterLink></header>
  <aside v-if="preview" class="preview-controls"><span>Bản xem thử, không thu tiền</span><RouterLink v-if="['cho_thanh_toan', 'da_thanh_toan', 'da_huy'].includes(scenario)" to="/dat-mua/DON-MAU-1">Mở đơn mẫu</RouterLink><label>Trạng thái lớp <select v-model="scenario" @change="changeScenario"><option v-for="s in scenarios" :key="s" :value="s">{{ s }}</option></select></label><label><input v-model="fullMotion" type="checkbox" @change="motion"> Bật chuyển động đầy đủ</label></aside>
  <div id="main-content" tabindex="-1"><RouterView :key="route.fullPath + ':' + previewVersion" /></div>
</template>
<script setup>
import { ref, watch, nextTick, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
import { giayVao, motionSettings } from './chuyen-dong.js'
import logo from '@/assets/logo.png'
const route = useRoute(), preview = import.meta.env.MODE === 'preview'
watch(() => route.fullPath, async () => { await nextTick(); document.getElementById('main-content')?.focus({ preventScroll: true }) })
const scenario = ref('khach'), fullMotion = ref(false), previewVersion = ref(0)
const scenarios = ['khach', 'chua_mua', 'cho_thanh_toan', 'dang_hoc', 'khong_gioi_han', 'het_han', 'chua_mo_ban', 'da_thanh_toan', 'da_huy', 'rong', 'loi']
async function changeScenario() { if (preview) { (await import('@du-lieu-mau')).chonTinhHuong(scenario.value); previewVersion.value++ } }
function previewState(e) { scenario.value = e.detail }
onMounted(() => { if (preview) window.addEventListener('sonneto-preview-state', previewState) })
onBeforeUnmount(() => window.removeEventListener('sonneto-preview-state', previewState))
function motion() { motionSettings.full = fullMotion.value; giayVao() }
</script>
