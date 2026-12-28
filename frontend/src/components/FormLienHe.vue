<template>
  <form class="contact" @submit.prevent="gui">
    <fieldset><legend>Anh chị quan tâm</legend><label><input v-model="form.can" type="radio" value="khoa"> Khoá học</label><label><input v-model="form.can" type="radio" value="quan"> Làm bánh cho quán</label></fieldset>
    <label>Tên anh chị<input v-model.trim="form.ten" required autocomplete="name" maxlength="140"></label>
    <label>Điện thoại hoặc Zalo<input ref="phone" v-model.trim="form.sdt" required type="tel" autocomplete="tel" maxlength="24" :aria-invalid="invalid" aria-describedby="contact-status"></label>
    <label>Vài dòng về việc anh chị cần<textarea v-model="form.loi_nhan" rows="3" maxlength="5000"></textarea></label>
    <button class="action" :disabled="busy">{{ busy ? 'Đang gửi…' : failed ? 'Thử gửi lại' : 'Gửi yêu cầu' }}</button>
    <p id="contact-status" role="status">{{ message }}</p>
  </form>
</template>
<script setup>
import { reactive, ref } from 'vue'
import { guiYeuCau } from '@/api.js'
const props = defineProps({ can: { type: String, default: 'quan' }, khoa: String })
const form = reactive({ can: props.can, ten: '', sdt: '', loi_nhan: '' })
const busy = ref(false), message = ref(''), invalid = ref(false), failed = ref(false), phone = ref(null)
async function gui() {
  invalid.value = !/^\+?[0-9]{9,15}$/.test(form.sdt.replace(/[\s().-]/g, ''))
  if (invalid.value) { message.value = 'Anh chị kiểm tra lại số điện thoại giúp Sonneto.'; phone.value.focus(); return }
  busy.value = true; failed.value = false; message.value = ''
  try { await guiYeuCau({ ...form, sdt: form.sdt.replace(/[\s().-]/g, ''), ...(props.khoa ? { khoa: props.khoa } : {}) }); message.value = 'Đã nhận yêu cầu. Sonneto sẽ liên hệ với anh chị.' }
  catch (e) { message.value = e.message; failed.value = true }
  finally { busy.value = false }
}
</script>
