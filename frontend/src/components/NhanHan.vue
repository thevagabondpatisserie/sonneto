<template><span :class="['nhan', `nhan--${trangThai}`]">{{ chu }}</span></template>
<script setup>
import { computed } from 'vue'
import { trangThaiHan, ngayViet } from '@/logic.js'
const props = defineProps({ soNgay: Number, hetHan: String })
const trangThai = computed(() => trangThaiHan(props.soNgay))
const chu = computed(() => props.hetHan === null ? 'Không giới hạn ngày học' : !props.hetHan ? 'Chưa có hạn học' : trangThai.value === 'het' ? `Hết hạn ngày ${ngayViet(props.hetHan)}` : `Còn ${props.soNgay} ngày · Đến ${ngayViet(props.hetHan)}`)
</script>
