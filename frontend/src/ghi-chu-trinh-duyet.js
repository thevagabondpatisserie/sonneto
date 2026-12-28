import { taoHangDoi } from './ghi-chu.js'
import { luuGhiChu } from './api.js'
// Cookie user_id là định danh công khai của phiên Frappe, không phải mã xác thực.
let scope
try { scope = decodeURIComponent(document.cookie.split('; ').find(x => x.startsWith('user_id='))?.slice(8) || '') } catch {}
if (!scope || scope === 'Guest') {
  try {
    scope = sessionStorage.getItem('sonneto-draft-session') || crypto.randomUUID()
    sessionStorage.setItem('sonneto-draft-session', scope)
  } catch { scope = crypto.randomUUID() }
}
const storage = { getItem: key => localStorage.getItem(key), setItem: (key, value) => localStorage.setItem(key, value), removeItem: key => localStorage.removeItem(key) }
export const ghiChu = taoHangDoi({ luu: luuGhiChu, storage, scope })
let daDangXuat = false
export function veTrangChuSauDangXuat() {
  daDangXuat = true
  window.location.assign(import.meta.env.MODE === 'preview' ? './#/' : '/')
}
// Ghi chú được giữ ngay khi gõ, trước cả lúc gửi lên mạng.
window.addEventListener('beforeunload', e => {
  if (!daDangXuat && ghiChu.pending()) { ghiChu.flushAll(); e.preventDefault(); e.returnValue = '' }
})
window.addEventListener('pagehide', () => { if (!daDangXuat) ghiChu.flushAll() })
