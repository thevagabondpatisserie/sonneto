// Phép thuần, không chạm mạng hay Frappe, để kiểm thử được riêng.

/** Số ngày còn lại tới hạn học, tính theo ngày lịch (âm là đã hết hạn). */
export function soNgayConLai(hetHan, homNay) {
  if (hetHan === null) return null // Ghi danh cũ: không giới hạn ngày học.
  const a = Date.UTC(...ngay(homNay))
  const b = Date.UTC(...ngay(hetHan))
  return Math.round((b - a) / 86400000)
}

function ngay(chuoi) {
  const [y, m, d] = String(chuoi).slice(0, 10).split('-').map(Number)
  return [y, m - 1, d]
}

/** null là không giới hạn; hạn có ngày chia thành còn, sắp hết và đã hết. */
export function trangThaiHan(soNgay) {
  if (soNgay === null) return 'khong-gioi-han'
  if (!Number.isFinite(soNgay) || soNgay < 0) return 'het'
  if (soNgay < 14) return 'sap'
  return 'con'
}

/** dd/mm/yyyy từ yyyy-mm-dd. */
export function ngayViet(chuoi) {
  const [y, m, d] = String(chuoi).slice(0, 10).split('-')
  return `${d}/${m}/${y}`
}

/** Lượng nguyên liệu sau khi nhân mẻ, định dạng kiểu Việt Nam (dấu phẩy thập phân). */
export function luongSauNhan(nl, heSo) {
  const tron = (x) => Math.round(x * 10) / 10
  const so = (x) => tron(x).toLocaleString('vi-VN')
  if (nl.gam != null) return `${so(nl.gam * heSo)} g`
  return `${so(nl.soLuong * heSo)} ${nl.donVi}`
}

export const tienViet = n => `${Number(n || 0).toLocaleString('vi-VN')}\u00a0đ`
export const duongLop = ma => `/lop/${encodeURIComponent(ma)}`
export const duongHoc = (khoa, bai) => `/hoc/${encodeURIComponent(khoa)}/${encodeURIComponent(bai)}`
export const dangNhap = (path, preview = false) => `${preview ? '#/_dang-nhap' : '/login'}?redirect-to=${encodeURIComponent(path)}`
const bangMau = { mint: '#a6efc7', dao: '#f2c29a', hong: '#f6a4b3', vang: '#f1f088', xanh: '#a2c4eb', kem: '#fffaee' }
const nhanMau = { Pistachio: 'mint', Cacao: 'dao', 'Dâu': 'hong', 'Bơ': 'vang', 'Mâm xôi': 'xanh', Kem: 'kem' }
export function mauBia(mau, i = 0) { return bangMau[nhanMau[mau] || mau] || Object.values(bangMau)[i % 6] }
export function hanhDongKhoa(k) {
  if (k.trangThai === 'dang_hoc') return { loai: 'hoc', nhan: 'Vào học' }
  if (k.trangThai === 'cho_thanh_toan' && k.maDon) return { loai: 'don', nhan: 'Thanh toán tiếp' }
  if (!k.moBan) return { loai: 'lien-he', nhan: 'Để lại số, Sonneto báo khi mở lớp' }
  if (k.trangThai === 'khach') return { loai: 'login', nhan: 'Đăng nhập rồi mua lớp' }
  if (k.trangThai === 'het_han') return { loai: 'mua', nhan: 'Gia hạn lớp' }
  return { loai: 'mua', nhan: 'Mua lớp' }
}
export function congThucTxt(congThuc, me) {
  return `SONNETO · PHIẾU CÔNG THỨC\n${congThuc.ten || ''}\n${me} mẻ\n\n` +
    (congThuc.nguyenLieu || []).map(n => `${n.ten}: ${luongSauNhan(n, me)}`).join('\n') +
    (congThuc.choBaoNhieu?.[me] ? `\n\n${congThuc.choBaoNhieu[me]}` : '')
}
export function chonChuyenDong(truoc, random = Math.random) {
  const ds = [0, 1, 2, 3].filter(n => n !== truoc)
  return ds[Math.min(ds.length - 1, Math.floor(random() * ds.length))]
}
export function urlAnToan(url) {
  if (!url) return ''
  try { const u = new URL(url, 'https://sonneto.invalid'); return ['https:', 'http:'].includes(u.protocol) ? url : '' } catch { return '' }
}
