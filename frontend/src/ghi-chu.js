// Một hàng đợi cho mỗi cặp khoá/bài. Chỉ gửi nối tiếp, giữ bản nháp ngay khi gõ.
export function taoHangDoi({ luu, storage, scope = 'session', tre = 650, baoLoi = () => {} }) {
  const entries = new Map()
  const keyOf = (k, b) => `sonneto-note:${scope}:${encodeURIComponent(k)}:${encodeURIComponent(b)}`
  const notify = e => e.listeners.forEach(f => f({ text: e.text, status: e.status, error: e.error, localError: e.localError }))
  function persist(e) {
    try { storage.setItem(e.key, e.text); e.localError = '' }
    catch { e.localError = 'Trình duyệt chưa giữ được bản nháp. Anh chị giữ trang này mở đến khi máy chủ xác nhận.' }
  }
  function open(khoa, bai, serverText = '') {
    const key = keyOf(khoa, bai)
    if (!entries.has(key)) {
      let draft = null
      try { draft = storage.getItem(key) } catch { /* Vẫn giữ chữ trong bộ nhớ. */ }
      entries.set(key, { key, khoa, bai, text: draft ?? serverText, saved: serverText, status: draft !== null && draft !== serverText ? 'cho' : 'goc', error: '', localError: '', listeners: new Set(), timer: null, running: null })
    }
    const e = entries.get(key)
    return {
      subscribe(f) { e.listeners.add(f); notify(e); return () => e.listeners.delete(f) },
      edit(text) { e.text = text; e.status = 'cho'; e.error = ''; persist(e); notify(e); clearTimeout(e.timer); e.timer = setTimeout(() => flush(e), tre) },
      flush: () => flush(e),
      pending: () => e.text !== e.saved,
    }
  }
  function flush(e) {
    clearTimeout(e.timer)
    if (e.running) return e.running
    if (e.text === e.saved) {
      try { storage.removeItem(e.key) } catch {}
      if (e.status !== 'xong') e.status = 'goc'
      notify(e); return Promise.resolve()
    }
    e.running = (async () => {
      while (e.text !== e.saved) {
        const snapshot = e.text
        e.status = 'dang'; notify(e)
        try {
          const receipt = await luu(e.khoa, e.bai, snapshot)
          if (!receipt?.luuLuc) throw new Error('Máy chủ chưa xác nhận thời điểm lưu. Anh chị thử lại giúp.')
          e.saved = snapshot
          if (e.text === snapshot) {
            try { storage.removeItem(e.key) } catch { /* Bản nháp vẫn còn nếu trình duyệt chặn. */ }
            e.status = 'xong'; e.error = ''; e.localError = ''
          }
        } catch (error) {
          e.status = 'loi'; e.error = error.message; persist(e); baoLoi(e); notify(e); return
        }
        notify(e)
      }
    })().finally(() => { e.running = null })
    return e.running
  }
  return { open, flushAll: () => Promise.all([...entries.values()].map(flush)), pending: () => [...entries.values()].some(e => e.text !== e.saved) }
}
