<template><main class="desk"><article class="dossier"><div class="ear">{{ khoa ? 'Phiếu quan tâm lớp' : 'Làm bánh cho quán' }}</div><div class="spread">
  <section class="sheet cover"><KepGiay /><div class="label">Cùng Sonneto</div><h1>{{ khoa ? 'Hẹn anh chị ở lớp làm bánh.' : 'Làm bánh cho quán.' }}</h1><p v-if="khoa">Anh chị quan tâm khoá học làm bánh? Để lại số, Sonneto sẽ liên hệ về lớp anh chị đã chọn và báo khi mở lớp.</p><template v-else><p>Cho quán cà phê, nhà hàng, khách sạn và chuỗi muốn có món bánh riêng.</p><ol class="business-steps"><li v-for="(b, i) in steps" :key="b.ten"><div class="label">Bước {{ i + 1 }}</div><h2>{{ b.ten }}</h2><p>{{ b.moTa }}</p></li></ol><p>Ký thoả thuận bảo mật trước khi bắt đầu. Công thức giao xong thuộc về quán. Giá tính theo gói trọn, hoặc phí phát triển kèm đơn sản xuất, nói rõ từ buổi đầu.</p></template></section>
  <section class="sheet notes"><KepGiay binder /><div class="label">Phiếu liên hệ</div><h2>Để lại số,<br>Sonneto liên hệ.</h2><FormLienHe :can="khoa ? 'khoa' : 'quan'" :khoa="route.query.khoa" /></section>
</div></article></main></template>
<script setup>
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import KepGiay from '@/components/KepGiay.vue'
import FormLienHe from '@/components/FormLienHe.vue'
import { giayVao } from '@/chuyen-dong.js'
const route = useRoute(), khoa = computed(() => route.query.can === 'khoa')
const steps = [
  { ten: 'Nghe quán cần gì', moTa: 'Món muốn bán, giá muốn bán, bếp đang có máy gì, mỗi ngày bán bao nhiêu.' },
  { ten: 'Làm mẫu, nếm cùng nhau', moTa: 'Vài phương án, sửa tới khi chủ quán gật đầu.' },
  { ten: 'Giao công thức, dạy bếp làm', moTa: 'Định lượng theo gram, giá vốn, hạn dùng. Theo bếp của quán tới khi ra đều tay.' },
]
onMounted(() => giayVao())
</script>
