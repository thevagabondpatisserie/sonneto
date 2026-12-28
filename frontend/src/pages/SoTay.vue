<template>
  <main class="desk"><TrangThai :loading="loading" :error="error" @retry="reload" /><article v-if="!loading && !error" class="dossier"><div class="ear">{{ slug ? 'Trang bài viết' : 'Sổ tay' }}</div><div class="spread">
    <section class="sheet cover"><KepGiay /><div class="label"><RouterLink to="/so-tay">Sổ tay</RouterLink> / {{ slug ? data.chuyenMuc : 'Bài viết từ bàn thực hành' }}</div><h1>{{ slug ? data.ten : 'Sổ tay trong bếp.' }}</h1><p>{{ slug ? data.tomTat : 'Những điều muốn nhớ, những câu hỏi từ một mẻ bánh.' }}</p><figure v-if="cover"><img :src="cover" :alt="slug ? data.anhMoTa || data.ten : 'Học viên thực hành tại Sonneto'" width="1000" height="550"><figcaption>{{ slug ? data.anhMoTa : 'Thực hành tại bếp Sonneto' }}</figcaption></figure></section>
    <section v-if="slug" class="sheet notes"><KepGiay binder /><div class="label">Ghi chép kỹ thuật</div><div v-if="data.noiDung" class="rich" v-html="data.noiDung"></div><p v-else>Nội dung bài viết đang được chuẩn bị.</p><template v-if="data.khoaLienQuan"><p class="pencil">Thực hành trong lớp {{ data.khoaLienQuan.ten }}.</p><RouterLink class="action" :to="duongLop(data.khoaLienQuan.ma)">Mở hồ sơ lớp liên quan →</RouterLink></template></section>
    <div v-else class="inserts"><section v-for="b in data" :key="b.slug" class="sheet notes"><KepGiay binder /><div class="label">{{ b.chuyenMuc }}</div><h2>{{ b.ten }}</h2><p>{{ b.tomTat }}</p><RouterLink class="action" :to="`/so-tay/${encodeURIComponent(b.slug)}`">Đọc bài viết</RouterLink></section><section v-if="!data.length" class="sheet notes"><h2>Trang mới đang được viết.</h2><p>Anh chị ghé lại sổ tay sau nhé.</p><button class="action" @click="reload">Thử tải lại</button></section></div>
  </div></article></main>
</template>
<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { layBaiViet, layBai } from '@/api.js'
import { duongLop, urlAnToan } from '@/logic.js'
import { useTai } from '@/use-tai.js'
import KepGiay from '@/components/KepGiay.vue'
import TrangThai from '@/components/TrangThai.vue'
import anhLop from '@/assets/fraisier-class.jpg'
const slug = useRoute().params.slug
const { data, error, loading, reload } = useTai(() => slug ? layBai(slug) : layBaiViet(), x => slug ? x.ten : 'Sổ tay trong bếp')
const cover = computed(() => slug ? urlAnToan(data.value?.anh) : anhLop)
</script>
