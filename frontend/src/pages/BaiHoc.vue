<template>
  <main class="desk"><TrangThai :loading="loading" :error="error" :title="hetHan ? 'Lớp đã hết hạn' : 'Chưa mở được trang'" :retry="!hetHan" @retry="reload"><RouterLink class="action" :to="duongLop(khoa)">{{ hetHan ? 'Gia hạn lớp' : 'Xem hồ sơ lớp và gia hạn' }}</RouterLink></TrangThai>
    <article v-if="bai && !loading && !error" class="dossier"><div class="ear">Bàn học</div><div class="spread">
      <section class="sheet cover"><KepGiay /><div class="label">{{ bai.tenKhoa }} / Bài {{ bai.thuTu }} trên {{ bai.tongBai }}</div><h1>{{ bai.ten }}</h1>
        <figure class="video-paper"><video v-if="videoUrl && bai.video.loai === 'tep'" :src="videoUrl" :title="`Video: ${bai.ten}`" controls playsinline preload="metadata" controlslist="nodownload"></video><iframe v-else-if="videoUrl" :src="videoUrl" :title="`Video: ${bai.ten}`" width="960" height="540" allow="fullscreen; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe><template v-else><img :src="urlAnToan(bai.anhVideo) || anhLop" :alt="bai.ten" width="1000" height="550"><figcaption>Video bài này đang được chuẩn bị</figcaption></template></figure>
        <NhanHan :so-ngay="soNgay" :het-han="bai.hetHan" />
        <div v-if="bai.noiDung" class="rich lesson-reading" v-html="bai.noiDung"></div>
        <details class="lesson-list" open><summary>Danh sách bài học</summary><div v-for="p in bai.danhSach" :key="p.phan"><h3>{{ p.phan }}</h3><ul><li v-for="x in p.bai" :key="x.ma"><RouterLink :to="duongHoc(khoa, x.ma)" :aria-current="x.ma === maBai ? 'page' : undefined"><span aria-hidden="true">{{ x.xong || (x.ma === maBai && bai.xong) ? '✓' : '○' }}</span> {{ x.ten }}<span v-if="x.xong || (x.ma === maBai && bai.xong)" class="sr-only">, đã học</span><small>{{ x.thoiLuong }}</small></RouterLink></li></ul></div><p v-if="!bai.danhSach?.length">Danh sách bài đang được chuẩn bị.</p></details>
        <button class="action" :disabled="marking || bai.xong" @click="mark">{{ bai.xong ? 'Đã học xong bài này' : marking ? 'Đang ghi nhận…' : 'Đánh dấu đã học xong' }}</button><p v-if="markError" role="alert">{{ markError }}</p>
        <nav class="lesson-nav" aria-label="Chuyển bài"><RouterLink v-if="bai.baiTruoc" :to="duongHoc(khoa, bai.baiTruoc)">← Bài trước</RouterLink><RouterLink v-if="bai.baiSau" :to="duongHoc(khoa, bai.baiSau)">Bài sau →</RouterLink></nav>
      </section>
      <section class="sheet notes" id="resources"><KepGiay binder />
        <div class="resource-tabs" role="tablist" aria-label="Tài liệu bài học"><button v-for="(t, i) in tabs" :key="t.id" :id="`tab-${t.id}`" role="tab" :aria-controls="`panel-${t.id}`" :aria-selected="tab === t.id" :tabindex="tab === t.id ? 0 : -1" @click="tab = t.id" @keydown="tabKey($event, i)">{{ t.ten }}</button></div>
        <section v-show="tab === 'nguyen-lieu'" id="panel-nguyen-lieu" role="tabpanel" aria-labelledby="tab-nguyen-lieu" tabindex="0"><div class="label">Phiếu chuẩn bị</div><h2>Trước khi bắt đầu.</h2>
          <template v-if="bai.congThuc?.nguyenLieu?.length"><p>{{ bai.congThuc.ten }}</p><div class="portions"><button :disabled="me === 1" aria-label="Giảm số mẻ" @click="me--">−</button><output aria-live="polite">{{ me }} mẻ</output><button :disabled="me === 6" aria-label="Tăng số mẻ" @click="me++">+</button></div><ul class="ingredients"><li v-for="(n, i) in bai.congThuc.nguyenLieu" :key="i"><label><input v-model="checked" type="checkbox" :value="i"><span>{{ n.ten }}</span><b>{{ luongSauNhan(n, me) }}</b></label></li></ul><p class="small">{{ bai.congThuc.choBaoNhieu?.[me] }}</p><button class="action" @click="download">Tải phiếu công thức TXT</button></template><div v-else><p>Phiếu nguyên liệu bài này đang được chuẩn bị.</p><button class="plain" @click="reload">Thử tải lại</button></div>
        </section>
        <section v-show="tab === 'cac-buoc'" id="panel-cac-buoc" role="tabpanel" aria-labelledby="tab-cac-buoc" tabindex="0"><div class="label">Trình tự thực hành</div><h2>Đi từng bước.</h2><ol v-if="bai.cacBuoc?.length" class="lesson-steps"><li v-for="(b, i) in bai.cacBuoc" :key="i"><span v-if="b.phut" class="step-time">{{ b.phut }} · </span>{{ b.viec }}</li></ol><div v-else><p>Các bước của bài này đang được chuẩn bị.</p><button class="plain" @click="reload">Thử tải lại</button></div></section>
        <section v-show="tab === 'ghi-chu'" id="panel-ghi-chu" role="tabpanel" aria-labelledby="tab-ghi-chu" tabindex="0"><div class="label">Ghi chú của tôi</div><h2>Giữ lại cho mẻ sau.</h2><label class="note-label" for="note">Điều muốn nhớ ở bài này</label><textarea id="note" :value="note.text" maxlength="20000" @input="edit($event.target.value)" aria-describedby="note-status"></textarea><p id="note-status" role="status">{{ noteStatus }}</p><a v-if="/đăng nhập/i.test(note.error)" class="action" :href="dangNhap(route.fullPath, preview)">Đăng nhập để tiếp tục</a><p v-if="note.localError" role="alert">{{ note.localError }}</p><button v-if="note.status === 'loi' || note.status === 'cho'" class="action" @click="noteSession?.flush()">{{ note.status === 'loi' ? 'Thử lưu lại' : 'Lưu ngay' }}</button></section>
        <section v-show="tab === 'hoi'" id="panel-hoi" role="tabpanel" aria-labelledby="tab-hoi" tabindex="0"><div class="label">Hỏi giảng viên</div><h2>Hỏi từ mẻ bánh.</h2><form @submit.prevent="ask"><label class="note-label" for="question">Câu hỏi của anh chị</label><textarea id="question" v-model="question" required maxlength="20000"></textarea><button class="action" :disabled="asking">{{ asking ? 'Đang gửi…' : questionError ? 'Thử gửi lại' : 'Gửi câu hỏi' }}</button><p role="status">{{ questionStatus }}</p></form></section>
      </section>
    </div></article>
  </main>
</template>
<script setup>
import { ref, computed, watch, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
import { layBaiHoc, danhDauXong, guiCauHoi } from '@/api.js'
import { ghiChu } from '@/ghi-chu-trinh-duyet.js'
import { useTai } from '@/use-tai.js'
import { luongSauNhan, soNgayConLai, duongHoc, duongLop, congThucTxt, urlAnToan, dangNhap } from '@/logic.js'
import KepGiay from '@/components/KepGiay.vue'
import NhanHan from '@/components/NhanHan.vue'
import TrangThai from '@/components/TrangThai.vue'
import anhLop from '@/assets/fraisier-class.jpg'
const preview = import.meta.env.MODE === 'preview'
const route = useRoute(), khoa = route.params.khoa, maBai = route.params.bai
const { data: bai, error, loading, reload } = useTai(() => layBaiHoc(khoa, maBai), x => x.ten)
const hetHan = computed(() => /hết hạn/i.test(error.value?.message || ''))
const videoUrl = computed(() => urlAnToan(bai.value?.video?.url))
const soNgay = computed(() => bai.value ? soNgayConLai(bai.value.hetHan, bai.value.homNay) : null)
const tab = ref('nguyen-lieu'), me = ref(1), checked = ref([])
const tabs = [{ id: 'nguyen-lieu', ten: 'Nguyên liệu' }, { id: 'cac-buoc', ten: 'Các bước' }, { id: 'ghi-chu', ten: 'Ghi chú' }, { id: 'hoi', ten: 'Hỏi giảng viên' }]
function tabKey(e, i) {
  const indices = { ArrowRight: (i + 1) % tabs.length, ArrowLeft: (i + tabs.length - 1) % tabs.length, Home: 0, End: tabs.length - 1 }
  if (!(e.key in indices)) return
  e.preventDefault(); tab.value = tabs[indices[e.key]].id; document.getElementById(`tab-${tab.value}`).focus()
}
let noteSession, unsubscribe
const note = ref({ text: '', status: 'goc', error: '', localError: '' })
const noteStatus = computed(() => ({ goc: 'Ghi chú tự lưu khi anh chị ngừng gõ.', cho: 'Chưa lưu lên máy chủ. Đang chờ lưu…', dang: 'Đang lưu lên máy chủ…', xong: 'Đã lưu', loi: `Chưa lưu lên máy chủ. ${note.value.error} Bản nháp vẫn được giữ lại.` })[note.value.status])
watch(bai, value => {
  if (!value || noteSession) return
  noteSession = ghiChu.open(khoa, maBai, value.ghiChu?.noiDung || '')
  unsubscribe = noteSession.subscribe(s => { note.value = s })
  if (noteSession.pending()) noteSession.flush()
})
function edit(text) { noteSession?.edit(text) }
onBeforeUnmount(() => { unsubscribe?.(); noteSession?.flush() })
function download() {
  const url = URL.createObjectURL(new Blob([congThucTxt(bai.value.congThuc, me.value)], { type: 'text/plain;charset=utf-8' }))
  const a = document.createElement('a'); a.href = url; a.download = `Sonneto-${khoa}-${maBai}-${me.value}-me.txt`; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000)
}
const marking = ref(false), markError = ref(''), question = ref(''), asking = ref(false), questionStatus = ref(''), questionError = ref(false)
async function mark() {
  marking.value = true; markError.value = ''
  try { const r = await danhDauXong(khoa, maBai); bai.value.xong = r.xong; bai.value.danhSach?.forEach(p => p.bai.forEach(x => { if (x.ma === maBai) x.xong = true })) }
  catch (e) { markError.value = e.message }
  finally { marking.value = false }
}
async function ask() {
  if (!question.value.trim()) return
  asking.value = true; questionStatus.value = ''; questionError.value = false
  try { await guiCauHoi(khoa, maBai, question.value); questionStatus.value = 'Đã gửi câu hỏi đến giảng viên.'; question.value = '' }
  catch (e) { questionStatus.value = e.message; questionError.value = true }
  finally { asking.value = false }
}
</script>
