<template>
  <RouterLink class="folder" :to="to" :style="{ '--folder': mauBia(mau, index) }">
    <span class="folder-tab" aria-hidden="true"></span><div class="folder-content"><span class="label">{{ label }}</span><h2>{{ ten }}</h2><p v-if="moTa" class="folder-description">{{ moTa }}</p><slot /><span class="folder-open">{{ nut }}</span></div>
  </RouterLink>
</template>
<script setup>
import { mauBia } from '@/logic.js'
defineProps({ to: [String, Object], mau: String, index: { type: Number, default: 0 }, label: String, ten: String, moTa: String, nut: { type: String, default: 'Mở hồ sơ ↗' } })
</script>
