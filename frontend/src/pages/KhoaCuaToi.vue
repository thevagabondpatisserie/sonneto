<template>
  <main><div class="shelf-title"><h1>Tủ của {{ data?.hocVien?.ten || 'tôi' }}</h1><button v-if="data && !error" class="plain" :disabled="loggingOut" @click="logout">{{ loggingOut ? 'Đang đăng xuất…' : 'Đăng xuất' }}</button></div>
    <p v-if="logoutError" class="error logout-message" role="alert">{{ logoutError }}</p>
    <section v-if="confirmLogout" class="state sheet notes" aria-label="Xác nhận đăng xuất">
      <h2>Ghi chú chưa lưu được.</h2><p>Ghi chú chưa được lưu lên máy chủ. Đăng xuất lúc này có thể làm mất phần chưa lưu. Anh chị vẫn muốn đăng xuất?</p>
      <button class="action" :disabled="loggingOut" @click="finishLogout">Vẫn đăng xuất</button>
      <button class="plain" :disabled="loggingOut" @click="confirmLogout = false">Ở lại để lưu ghi chú</button>
    </section>
    <TrangThai :loading="loading" :error="error" @retry="reload" />
    <template v-if="data && !loading && !error"><div v-if="!the.length && !data.donCho?.length" class="state sheet cover"><KepGiay /><h2>Tủ đang chờ lớp đầu tiên.</h2><p>Anh chị chưa ghi danh khoá nào.</p><RouterLink class="action" to="/">Xem tủ lớp</RouterLink><button class="plain" @click="reload">Thử tải lại tủ của tôi</button></div>
      <section v-if="data.donCho?.length" class="desk pending"><h2>Đơn chờ thanh toán</h2><div v-for="d in data.donCho" :key="d.maDon" class="sheet notes"><KepGiay binder /><h3>{{ d.tenKhoa }}</h3><p>{{ tienViet(d.soTien) }}</p><RouterLink class="action" :to="`/dat-mua/${encodeURIComponent(d.maDon)}`">Thanh toán tiếp</RouterLink></div></section>
      <div v-if="the.length" class="cabinet personal-cabinet"><BiaHoSo v-for="(t, i) in the" :key="t.ma" :to="t.het || !t.baiTiep ? duongLop(t.ma) : duongHoc(t.ma, t.baiTiep)" :ten="t.ten" :mau="t.mau" :index="i" label="Lớp của anh chị" :nut="t.het ? 'Xem gia hạn ↗' : 'Vào học ↗'">
        <NhanHan :so-ngay="t.soNgay" :het-han="t.hetHan" /><div class="progress" role="progressbar" :aria-label="`Tiến độ ${t.ten}`" :aria-valuenow="t.phanTram" aria-valuemin="0" aria-valuemax="100"><span :style="{ width: t.phanTram + '%' }"></span></div><p class="small">Đã học {{ t.daHoc }} trên {{ t.soBai }} bài</p>
      </BiaHoSo></div>

    </template><RouterLink class="more" to="/">Xem tất cả lớp ↗</RouterLink>
  </main>
</template>
<script setup>
import { computed, ref } from 'vue'
import { layKhoaCuaToi, dangXuat } from '@/api.js'
import { ghiChu, veTrangChuSauDangXuat } from '@/ghi-chu-trinh-duyet.js'
import { soNgayConLai, trangThaiHan, tienViet, duongLop, duongHoc } from '@/logic.js'
import { useTai } from '@/use-tai.js'
import BiaHoSo from '@/components/BiaHoSo.vue'
import NhanHan from '@/components/NhanHan.vue'
import KepGiay from '@/components/KepGiay.vue'
import TrangThai from '@/components/TrangThai.vue'
const loggingOut = ref(false), logoutError = ref(''), confirmLogout = ref(false)
async function logout() {
  if (loggingOut.value) return
  loggingOut.value = true; logoutError.value = ''; confirmLogout.value = false
  await ghiChu.flushAll()
  if (ghiChu.pending()) {
    loggingOut.value = false; confirmLogout.value = true
    return
  }
  await finishLogout()
}
async function finishLogout() {
  loggingOut.value = true; logoutError.value = ''
  try { await dangXuat(); veTrangChuSauDangXuat() }
  catch (e) { logoutError.value = `Chưa đăng xuất được. ${e.message}` }
  finally { loggingOut.value = false }
}
const { data, error, loading, reload } = useTai(layKhoaCuaToi, 'Tủ của tôi')
const the = computed(() => (data.value?.ghiDanh || []).map(g => {
  const k = data.value.khoaHoc.find(x => x.ma === g.khoa) || {}
  const soNgay = soNgayConLai(g.hetHan, data.value.hocVien.homNay)
  return { ...k, ...g, ma: g.khoa, soNgay, het: trangThaiHan(soNgay) === 'het', phanTram: k.soBai ? Math.min(100, Math.max(0, Math.round(g.daHoc / k.soBai * 100))) : 0 }
}))
</script>
