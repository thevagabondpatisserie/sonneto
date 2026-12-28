import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { giayVao } from './chuyen-dong.js'
export function useTai(fn, title) {
  const data = ref(null), error = ref(null), loading = ref(true)
  let version = 0
  async function reload() {
    const n = ++version
    loading.value = true; error.value = null
    try {
      const result = await fn()
      if (result == null) throw new Error('Không tìm thấy nội dung này. Anh chị thử lại hoặc trở về tủ lớp.')
      if (n !== version) return
      data.value = result
      if (title) document.title = `${typeof title === 'function' ? title(result) : title} · Sonneto`
    } catch (e) { if (n === version) error.value = e }
    finally { if (n === version) { loading.value = false; await nextTick(); giayVao() } }
  }
  onMounted(reload)
  onBeforeUnmount(() => { version++ })
  return { data, error, loading, reload }
}
