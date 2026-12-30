<template>
  <main class="desk"><TrangThai :loading="loading" :error="error" @retry="reload" />
    <article v-if="don && !loading && !error" class="dossier payment"><div class="ear">Phiếu thanh toán</div><div class="spread">
      <section class="sheet cover"><KepGiay /><div class="label">{{ don.loai }} / {{ don.maDon }}</div><h1>{{ don.tenKhoa }}</h1><p>Số tiền cần chuyển</p><strong ref="amount" class="payment-amount">{{ tienViet(don.soTien) }}</strong><p class="nhan" role="status">{{ don.trangThai }}</p>
        <template v-if="cho"><div v-if="don.qr" class="qr" role="img" aria-label="Mã QR chuyển khoản của đơn" v-html="don.qr"></div><p v-else>Chưa có mã QR. Anh chị chuyển khoản theo thông tin trên phiếu.</p><p>Sonneto mở lớp sau khi nhận được tiền. Anh chị giữ lại chứng từ chuyển khoản để đối chiếu khi cần.</p></template>
        <RouterLink v-else-if="don.trangThai === 'Đã thanh toán'" class="action" to="/khoa-cua-toi">Mở tủ của tôi để vào học</RouterLink><RouterLink v-else class="action" :to="duongLop(don.khoa)">Về hồ sơ lớp</RouterLink>
      </section>
      <section class="sheet notes"><KepGiay binder /><div class="label">Thông tin chuyển khoản</div><h2>Giữ đúng nội dung.</h2>
        <dl class="bank"><dt>Ngân hàng</dt><dd>{{ don.nganHang?.ten }}</dd><dt>Chủ tài khoản</dt><dd>{{ don.nganHang?.chuTaiKhoan }}</dd><dt>Số tài khoản</dt><dd>{{ don.nganHang?.soTaiKhoan }}<button class="plain" @click="copy(don.nganHang?.soTaiKhoan)">Chép số tài khoản</button></dd><dt>Nội dung chuyển khoản</dt><dd>{{ don.noiDungCk }}<button class="plain" @click="copy(don.noiDungCk)">Chép nội dung</button></dd></dl>
        <p role="status">{{ message }}</p><p v-if="pollError" class="error" role="alert">{{ pollError.message }}</p><a v-if="pollError?.canDangNhap" class="action" :href="dangNhap(route.fullPath, preview)">Đăng nhập để tiếp tục</a>
        <button v-if="cho || pollError" class="action" :disabled="checking" @click="check">{{ checking ? 'Đang kiểm tra…' : 'Kiểm tra thanh toán' }}</button>
        <p v-if="don.hoTro">{{ don.hoTro }}</p><button v-if="cho && !confirmCancel" class="plain" @click="confirmCancel = true">Huỷ đơn</button>
        <div v-if="cho && confirmCancel"><p>Anh chị chỉ huỷ khi chưa chuyển tiền cho đơn này.</p><button class="action" :disabled="cancelling || checking" @click="cancel">{{ cancelling ? 'Đang huỷ…' : 'Xác nhận huỷ đơn' }}</button><button class="plain" @click="confirmCancel = false">Giữ đơn</button></div>
      </section>
    </div></article>
  </main>
</template>
<script setup>
const preview = import.meta.env.MODE === 'preview'
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
import { layDon, huyDon } from '@/api.js'
import { tienViet, duongLop, dangNhap } from '@/logic.js'
import { useTai } from '@/use-tai.js'
import KepGiay from '@/components/KepGiay.vue'
import TrangThai from '@/components/TrangThai.vue'
const route = useRoute(), ma = route.params.ma
const { data: don, loading, error, reload } = useTai(() => layDon(ma), 'Thanh toán')
const cho = computed(() => don.value?.trangThai === 'Chờ thanh toán')
const checking = ref(false), cancelling = ref(false), confirmCancel = ref(false), message = ref(''), pollError = ref(null)
let timer, alive = true
// Số tiền luôn nằm một dòng, kể cả khi điện thoại đang phóng to cỡ chữ.
const amount = ref(null)
function fitAmount() {
  const el = amount.value
  if (!el) return
  el.style.fontSize = ''
  for (let i = 0; i < 4 && el.scrollWidth > el.clientWidth; i++) el.style.fontSize = `${parseFloat(getComputedStyle(el).fontSize) * el.clientWidth / el.scrollWidth * .98}px`
}
const amountSize = new ResizeObserver(fitAmount)
watch(amount, el => { amountSize.disconnect(); if (el) { amountSize.observe(el.parentElement); fitAmount(); document.fonts?.ready.then(fitAmount) } }, { flush: 'post' })
watch(() => don.value?.soTien, fitAmount, { flush: 'post' })
async function check() {
  if (checking.value || cancelling.value || !alive) return
  checking.value = true; pollError.value = null
  try { const result = await layDon(ma); if (alive) don.value = result }
  catch (e) { if (alive) pollError.value = e }
  finally { checking.value = false }
}
function schedule() { clearInterval(timer); if (!document.hidden) timer = setInterval(() => { if (cho.value) check() }, 20000) }
async function cancel() {
  if (cancelling.value || checking.value) return
  cancelling.value = true; pollError.value = null
  try { await huyDon(ma); don.value = { ...don.value, trangThai: 'Đã huỷ' }; confirmCancel.value = false }
  catch (e) { pollError.value = e }
  finally { cancelling.value = false }
}
async function copy(value) {
  try { await navigator.clipboard.writeText(String(value || '')); message.value = 'Đã chép.' }
  catch { message.value = 'Trình duyệt chưa cho phép chép. Anh chị chọn và sao chép dòng thông tin trên phiếu.' }
}
onMounted(() => { schedule(); document.addEventListener('visibilitychange', schedule) })
onBeforeUnmount(() => { alive = false; amountSize.disconnect(); clearInterval(timer); document.removeEventListener('visibilitychange', schedule) })
</script>
