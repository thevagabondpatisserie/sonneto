// Một cửa mạng duy nhất. Ghi dữ liệu luôn kèm mã CSRF của Frappe.
export function thongDiepLoi(data, fallback) {
  try {
    const messages = typeof data?._server_messages === 'string' ? JSON.parse(data._server_messages) : data?._server_messages
    if (messages?.length) {
      const entry = typeof messages[0] === 'string' ? JSON.parse(messages[0]) : messages[0]
      if (entry.message) return entry.message
    }
  } catch { /* Phản hồi không chuẩn: giữ câu báo lỗi dự phòng. */ }
  return typeof data?.message === 'string' ? data.message : fallback
}
export async function api(ham, thamSo = {}, ghi = false) {
  if (import.meta.env.MODE === 'preview') {
    try { return await (await import('@du-lieu-mau')).goiMau(ham, thamSo) }
    catch (e) { e.canDangNhap = /đăng nhập/i.test(e.message); throw e }
  }
  return goiFrappe(`sonneto.api.${ham}`, thamSo, ghi)
}
async function goiFrappe(ham, thamSo = {}, ghi = false) {
  const qs = ghi ? '' : new URLSearchParams(thamSo).toString()
  let res
  try {
    res = await fetch(`/api/method/${ham}${qs ? '?' + qs : ''}`, {
      method: ghi ? 'POST' : 'GET', credentials: 'same-origin',
      headers: { Accept: 'application/json', ...(ghi ? { 'Content-Type': 'application/json', 'X-Frappe-CSRF-Token': window.csrf_token || '' } : {}) },
      ...(ghi ? { body: JSON.stringify(thamSo), keepalive: true } : {}),
      signal: AbortSignal.timeout(15000),
    })
  } catch { throw new Error('Chưa kết nối được với Sonneto. Anh chị thử lại giúp.') }
  const data = await res.json().catch(() => ({}))
  if (!res.ok || data.exc) {
    const e = new Error(thongDiepLoi(data, res.status === 403 || res.status === 401 ? 'Anh chị cần đăng nhập để tiếp tục.' : 'Chưa thực hiện được. Anh chị thử lại giúp.'))
    e.canDangNhap = /đăng nhập/i.test(e.message)
    throw e
  }
  return data.message
}
export async function dangXuat() {
  if (import.meta.env.MODE === 'preview') {
    (await import('@du-lieu-mau')).chonTinhHuong('khach')
    return
  }
  return goiFrappe('logout', {}, true)
}
export const layKhoaHoc = () => api('danh_sach_khoa')
export const layChiTiet = ma => api('chi_tiet_khoa', { ma })
export const layKhoaCuaToi = () => api('khoa_cua_toi')
export const layBaiHoc = (khoa, bai) => api('bai_hoc', { khoa, bai })
export const taoDon = khoa => api('tao_don', { khoa }, true)
export const layDon = ma => api('don_hang', { ma })
export const huyDon = ma => api('huy_don', { ma }, true)
export const layBaiViet = () => api('danh_sach_bai_viet')
export const layBai = slug => api('bai_viet', { slug })
export const guiYeuCau = data => api('gui_yeu_cau', data, true)
export const luuGhiChu = (khoa, bai, noi_dung) => api('luu_ghi_chu', { khoa, bai, noi_dung }, true)
export const danhDauXong = (khoa, bai) => api('danh_dau_xong', { khoa, bai }, true)
export const guiCauHoi = (khoa, bai, noi_dung) => api('gui_cau_hoi', { khoa, bai, noi_dung }, true)
