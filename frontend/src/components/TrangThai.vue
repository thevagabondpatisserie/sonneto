<template>
  <section v-if="loading || error" class="state sheet cover" :aria-busy="loading">
    <KepGiay /><p v-if="loading" role="status">Đang mở hồ sơ…</p>
    <template v-else><h1>{{ title }}</h1><p role="alert">{{ error.message }}</p><a v-if="error.canDangNhap" class="action" :href="dangNhap(route.fullPath, preview)">Đăng nhập để tiếp tục</a><button v-if="retry" class="action" @click="$emit('retry')">Thử lại</button><slot /></template>
  </section>
</template>
<script setup>
const preview = import.meta.env.MODE === 'preview'
import { useRoute } from 'vue-router'
import { dangNhap } from '@/logic.js'
import KepGiay from './KepGiay.vue'
defineProps({ loading: Boolean, error: Object, title: { type: String, default: 'Chưa mở được trang' }, retry: { type: Boolean, default: true } }); defineEmits(['retry'])
const route = useRoute()
</script>
