<template>
  <main class="cabinet"><h1 class="sr-only">Tủ lớp học Sonneto</h1>
    <TrangThai :loading="loading" :error="error" @retry="reload" />
    <template v-if="!loading && !error">
      <BiaHoSo v-for="(k, i) in data" :key="k.ma" :to="duongLop(k.ma)" :mau="k.mau" :index="i" :label="`${String(i + 1).padStart(2, '0')} / Lớp ${k.hinhThuc}`" :ten="k.ten" :mo-ta="k.moTa" />
      <BiaHoSo v-if="!data?.length" to="/cho-quan?can=khoa" mau="mint" label="Sắp mở lớp" ten="Lớp mới đang chuẩn bị" mo-ta="Để lại số để Sonneto báo khi mở lớp." />
    </template>
    <button v-if="!loading && !error && !data?.length" class="plain empty-retry" @click="reload">Thử tải lại danh sách lớp</button>
    <BiaHoSo to="/so-tay" mau="vang" label="Bài viết" ten="Sổ tay trong bếp" mo-ta="Những điều muốn nhớ từ một mẻ bánh." />
    <BiaHoSo to="/cho-quan" mau="xanh" label="Cùng Sonneto" ten="Làm bánh cho quán" mo-ta="Từ món quán cần đến công thức làm đều tay." />
  </main>
</template>
<script setup>
import { layKhoaHoc } from '@/api.js'
import { duongLop } from '@/logic.js'
import { useTai } from '@/use-tai.js'
import BiaHoSo from '@/components/BiaHoSo.vue'
import TrangThai from '@/components/TrangThai.vue'
const { data, error, loading, reload } = useTai(layKhoaHoc, 'Học làm bánh online')
</script>
