<template>
  <main class="desk course-page"><TrangThai :loading="loading" :error="error" @retry="reload" />
    <article v-if="k && !loading && !error" class="dossier"><div class="ear">Hồ sơ lớp</div><div class="spread">
      <section class="sheet cover"><KepGiay /><div class="label">Hồ sơ lớp / {{ k.hinhThuc }}</div><h1>{{ k.ten }}</h1><p>{{ k.moTa }}</p>
        <figure v-if="urlAnToan(k.anh)"><img :src="urlAnToan(k.anh)" :alt="k.anhMoTa || k.ten" width="1000" height="550"><figcaption>{{ k.anhMoTa || 'Thực hành tại bếp Sonneto' }}</figcaption></figure>
        <div class="course-intro rich" v-if="k.gioiThieu" v-html="k.gioiThieu"></div>
        <p v-if="k.lamDuoc">{{ k.lamDuoc }}</p><p class="small">{{ k.thoiLuong }}<span v-if="k.soNgayHoc"> · Học trong {{ k.soNgayHoc }} ngày kể từ khi mở lớp</span></p>
        <ul v-if="k.giangVien?.length" class="teachers"><li v-for="g in k.giangVien" :key="g.ten"><img v-if="urlAnToan(g.anh)" :src="urlAnToan(g.anh)" alt="" width="56" height="56">Giảng viên {{ g.ten }}</li></ul>
      </section>
      <div class="inserts"><section class="sheet notes"><KepGiay binder /><div class="label">Trong hồ sơ này</div><h2>Từ bàn bếp<br>đến mẻ bánh.</h2>
        <div v-for="c in k.chuong" :key="c.ten"><h3>{{ c.ten }}</h3><ol class="syllabus"><li v-for="(b, i) in c.bai" :key="i"><span>{{ String(i + 1).padStart(2, '0') }}</span><div>{{ b.ten }}<small v-if="b.thoiLuong"> · {{ b.thoiLuong }}</small></div></li></ol></div>
        <p v-if="!k.chuong?.length">Danh sách bài đang được chuẩn bị.</p><p class="pencil">Học bằng đôi tay.<br>Ghi lại điều vừa hiểu.</p>
      </section>
      <section v-if="k.phieuThu" class="sheet notes quiz"><KepGiay binder /><div class="label">Phiếu thử tay</div><h2>{{ k.phieuThu.cauHoi }}</h2><div class="answers"><button v-for="(a, i) in k.phieuThu.dapAn" :key="i" class="option" :aria-pressed="answer === i" @click="answer = i">{{ a }}</button></div><p v-if="answer !== null" role="status">{{ answer === k.phieuThu.dung ? 'Đúng rồi.' : 'Anh chị thử lại nhé.' }} {{ k.phieuThu.giaiThich }}</p></section>
      </div>
    </div></article>
  </main>
  <footer v-if="k && !loading && !error" class="order"><div><span>Học phí</span><strong>{{ k.hocPhi ? tienViet(k.hocPhi) : 'Sắp mở lớp' }}</strong><p v-if="actionError" class="error" role="alert">{{ actionError.message }}</p><a v-if="actionError?.canDangNhap" :href="dangNhap(route.fullPath, preview)">Đăng nhập để tiếp tục</a></div>
    <a v-if="action.loai === 'login'" class="action" :href="dangNhap(route.fullPath, preview)">{{ action.nhan }}</a>
    <RouterLink v-else-if="action.loai === 'hoc'" class="action" :to="k.baiTiep ? duongHoc(k.ma, k.baiTiep) : '/khoa-cua-toi'">{{ action.nhan }}</RouterLink>
    <RouterLink v-else-if="action.loai === 'don'" class="action" :to="`/dat-mua/${encodeURIComponent(k.maDon)}`">{{ action.nhan }}</RouterLink>
    <RouterLink v-else-if="action.loai === 'lien-he'" class="action" :to="{ path: '/cho-quan', query: { can: 'khoa', khoa: k.ma } }">{{ action.nhan }}</RouterLink>
    <button v-else class="action" :disabled="busy" @click="mua">{{ busy ? 'Đang lập đơn…' : actionError ? 'Thử lại: ' + action.nhan : action.nhan }}</button>
  </footer>
</template>
<script setup>
const preview = import.meta.env.MODE === 'preview'
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { layChiTiet, taoDon } from '@/api.js'
import { tienViet, hanhDongKhoa, dangNhap, duongHoc, urlAnToan } from '@/logic.js'
import { useTai } from '@/use-tai.js'
import KepGiay from '@/components/KepGiay.vue'
import TrangThai from '@/components/TrangThai.vue'
const route = useRoute(), router = useRouter()
const { data: k, error, loading, reload } = useTai(() => layChiTiet(route.params.ma), x => x.ten)
const answer = ref(null), busy = ref(false), actionError = ref(null)
const action = computed(() => k.value ? hanhDongKhoa(k.value) : {})
async function mua() {
  if (busy.value) return
  busy.value = true; actionError.value = null
  try { const d = await taoDon(k.value.ma); await router.push(`/dat-mua/${encodeURIComponent(d.maDon)}`) }
  catch (e) { actionError.value = e }
  finally { busy.value = false }
}
</script>
