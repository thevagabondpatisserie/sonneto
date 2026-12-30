// Chạy: node --test frontend/kiem-thu/logic.test.mjs
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { soNgayConLai, trangThaiHan, ngayViet, luongSauNhan } from '../src/logic.js'

test('số ngày còn lại', () => {
  assert.equal(soNgayConLai('2027-03-19', '2026-10-28'), 142)
  assert.equal(soNgayConLai('2026-10-28', '2026-10-28'), 0)
  assert.equal(soNgayConLai('2026-10-02', '2026-10-28'), -26)
})

test('trạng thái hạn học khớp ngưỡng 14 ngày bên máy chủ', () => {
  assert.equal(trangThaiHan(142), 'con')
  assert.equal(trangThaiHan(14), 'con')
  assert.equal(trangThaiHan(13), 'sap')
  assert.equal(trangThaiHan(0), 'sap')
  assert.equal(trangThaiHan(-1), 'het')
  assert.equal(trangThaiHan(null), 'khong-gioi-han')
})

test('ngày kiểu Việt Nam', () => {
  assert.equal(ngayViet('2026-10-02'), '02/10/2026')
})

test('nhân mẻ', () => {
  assert.equal(luongSauNhan({ gam: 250 }, 0.5), '125 g')
  assert.equal(luongSauNhan({ gam: 8 }, 0.5), '4 g')
  assert.equal(luongSauNhan({ gam: 1000 }, 2), '2.000 g')
  assert.equal(luongSauNhan({ soLuong: 1, donVi: 'trái' }, 0.5), '0,5 trái')
})

import { hanhDongKhoa, mauBia, congThucTxt, chonChuyenDong, urlAnToan, dangNhap, duongHoc, tienViet } from '../src/logic.js'
import { taoHangDoi } from '../src/ghi-chu.js'
const deferred = () => { let resolve, reject; const promise = new Promise((a, b) => { resolve = a; reject = b }); return { promise, resolve, reject } }
const storage = () => { const map = new Map(); return { getItem: k => map.get(k) ?? null, setItem: (k, v) => map.set(k, v), removeItem: k => map.delete(k), map } }

test('nhãn và việc làm của tất cả trạng thái, kể cả khi đóng bán', () => {
  for (const [trangThai, loai, nhan] of [['khach','login','Đăng nhập rồi mua lớp'], ['chua_mua','mua','Mua lớp'], ['cho_thanh_toan','don','Thanh toán tiếp'], ['dang_hoc','hoc','Vào học'], ['het_han','mua','Gia hạn lớp']]) {
    assert.deepEqual(hanhDongKhoa({ trangThai, moBan: true, maDon: 'D1' }), { loai, nhan })
    assert.equal(hanhDongKhoa({ trangThai, moBan: false, maDon: 'D1' }).loai, ['hoc','don'].includes(loai) ? loai : 'lien-he')
  }
})
test('màu Select cũ và mã B10 cùng một màu, xoay vòng khi rỗng', () => {
  for (const [old, code] of [['Pistachio','mint'],['Cacao','dao'],['Dâu','hong'],['Bơ','vang'],['Mâm xôi','xanh'],['Kem','kem']]) assert.equal(mauBia(old), mauBia(code))
  assert.equal(mauBia(null, 7), '#f2c29a')
})
test('phiếu TXT đủ đơn vị và số mẻ, từ 1 đến 6', () => {
  for (let me = 1; me <= 6; me++) {
    const txt = congThucTxt({ ten: 'Mousse', nguyenLieu: [{ ten: 'Sữa', gam: 250 }, { ten: 'Vani', soLuong: 1, donVi: 'trái' }] }, me)
    assert.ok(txt.includes(`${me} mẻ`)); assert.ok(txt.includes(`Vani: ${me} trái`)); assert.ok(txt.includes(luongSauNhan({gam:250}, me)))
  }
})
test('chuyển động không lặp và chỉ chọn bốn kiểu', () => {
  for (let i=0;i<4;i++) for (const r of [0,.3,.6,.99]) { const n = chonChuyenDong(i, () => r); assert.notEqual(n,i); assert.ok(n >= 0 && n < 4) }
})
test('đường dẫn và URL an toàn', () => {
  assert.equal(urlAnToan('javascript:alert(1)'), ''); assert.equal(urlAnToan('data:text/html,x'), '')
  assert.equal(urlAnToan('/files/anh.jpg'), '/files/anh.jpg'); assert.equal(dangNhap('/lop/a?b=1'), '/login?redirect-to=%2Flop%2Fa%3Fb%3D1')
  assert.equal(duongHoc('a/b','c d'), '/hoc/a%2Fb/c%20d'); assert.equal(tienViet(490000), '490.000\u00a0đ')
})
test('ghi chú: đổi bài giữa chừng không đổi khoá đích hay mất chữ', async () => {
  const pending = deferred(), calls = [], mem = storage()
  const q = taoHangDoi({ storage: mem, luu: (...args) => { calls.push(args); return args[1] === 'A' ? pending.promise : Promise.resolve({luuLuc:'ok'}) } })
  const a=q.open('k','A'), b=q.open('k','B'); a.edit('Chữ bài A'); const saving=a.flush()
  b.edit('Chữ bài B'); await b.flush(); assert.deepEqual(calls, [['k','A','Chữ bài A'],['k','B','Chữ bài B']]); assert.equal(mem.map.size,1)
  pending.resolve({luuLuc:'ok'}); await saving; assert.equal(mem.map.size,0); assert.equal(q.pending(),false)
})
test('ghi chú: lỗi giữ bản nháp, thử lại chỉ báo đã lưu sau xác nhận', async () => {
  const mem=storage(), gate=deferred(); let fail=true, state
  const q=taoHangDoi({storage:mem,luu:()=>fail?Promise.reject(new Error('Mất mạng')):gate.promise})
  const a=q.open('k','A'); a.subscribe(s=>state=s); a.edit('Không được mất'); await a.flush()
  assert.equal(state.status,'loi'); assert.equal(mem.map.size,1); assert.equal(state.text,'Không được mất')
  fail=false; const p=a.flush(); assert.equal(state.status,'dang'); gate.resolve({luuLuc:'ok'}); await p
  assert.equal(state.status,'xong'); assert.equal(mem.map.size,0)
})
test('ghi chú: hai lần lưu chồng nhau chỉ gửi nối tiếp, bỏ bản trung gian', async () => {
  const first=deferred(), last=deferred(), calls=[]; let state
  const q=taoHangDoi({storage:storage(),luu:(k,b,t)=>{calls.push(t);return calls.length===1?first.promise:last.promise}})
  const a=q.open('k','A'); a.subscribe(s=>state=s); a.edit('Một'); const p=a.flush(); a.edit('Hai'); a.flush(); a.edit('Ba'); a.flush()
  assert.deepEqual(calls,['Một']); first.resolve({luuLuc:'1'}); await new Promise(r=>setImmediate(r))
  assert.deepEqual(calls,['Một','Ba']); assert.equal(state.status,'dang'); last.resolve({luuLuc:'2'}); await p; assert.equal(state.status,'xong')
})
test('ghi chú: khôi phục bản nháp sau tải lại, không dùng nhầm tài khoản', async () => {
  const mem=storage(), q=taoHangDoi({storage:mem,scope:'Lan',luu:()=>Promise.reject(new Error('Mất mạng'))})
  const a=q.open('k','A'); a.edit('Nháp Lan'); await a.flush()
  let recovered, other
  const again=taoHangDoi({storage:mem,scope:'Lan',luu:async()=>({luuLuc:'ok'})}); const restored=again.open('k','A','Chữ máy chủ'); restored.subscribe(s=>recovered=s)
  assert.equal(recovered.text,'Nháp Lan'); assert.equal(recovered.status,'cho')
  taoHangDoi({storage:mem,scope:'Minh',luu:async()=>({})}).open('k','A','Minh').subscribe(s=>other=s)
  assert.equal(other.text,'Minh'); await restored.flush(); assert.equal(recovered.status,'xong')
})
test('ghi chú: trình duyệt chặn lưu bản nháp phải báo, vẫn giữ trong bộ nhớ', async () => {
  let state
  const q=taoHangDoi({storage:{getItem:()=>null,setItem:()=>{throw Error()},removeItem:()=>{}},luu:async()=>{throw Error('Mạng')}})
  const a=q.open('k','A'); a.subscribe(s=>state=s); a.edit('Giữ lại'); await a.flush(); assert.equal(state.text,'Giữ lại'); assert.match(state.localError,/chưa giữ được/)
})

test('null là không giới hạn, dữ liệu hỏng vẫn bị chặn', () => {
  assert.equal(soNgayConLai(null, '2026-12-28'), null)
  assert.equal(trangThaiHan(soNgayConLai(null, '2026-12-28')), 'khong-gioi-han')
  assert.equal(trangThaiHan(soNgayConLai(undefined, '2026-12-28')), 'het')
  assert.equal(trangThaiHan(soNgayConLai('hỏng', '2026-12-28')), 'het')
  assert.equal(trangThaiHan(NaN), 'het')
})
test('ghi chú: phản hồi thiếu xác nhận không được báo đã lưu', async () => {
  let state;const mem=storage()
  const a=taoHangDoi({storage:mem,luu:async()=>({})}).open('k','A')
  a.subscribe(s=>state=s);a.edit('Cần xác nhận');await a.flush()
  assert.equal(state.status,'loi');assert.match(state.error,/chưa xác nhận/);assert.equal(mem.map.size,1)
})

import { thongDiepLoi } from '../src/api.js'
import { taoApiMau, qrMau, qrMauMm } from '../src/data/fixtures.js'
test('giữ nguyên câu lỗi nghiệp vụ tiếng Việt của Frappe', () => {
  assert.equal(thongDiepLoi({_server_messages:JSON.stringify([JSON.stringify({message:'Anh chị cần đăng nhập để học lớp này.'})])},'Lỗi'), 'Anh chị cần đăng nhập để học lớp này.')
  assert.equal(thongDiepLoi({message:'Đơn này đã huỷ.'},'Lỗi'),'Đơn này đã huỷ.')
  assert.equal(thongDiepLoi({_server_messages:'hỏng'},'Lỗi'),'Lỗi')
})
test('API preview đủ mọi hàm trong hợp đồng và mọi trạng thái lớp', async () => {
  const api=taoApiMau()
  for (const state of ['khach','chua_mua','cho_thanh_toan','dang_hoc','het_han']) {
    api.setScenario(state); const k=await api.call('chi_tiet_khoa',{ma:'fraisier-entremets'});assert.equal(k.trangThai,state)
  }
  api.setScenario('chua_mua');const {maDon}=await api.call('tao_don',{khoa:'fraisier-entremets'});assert.equal((await api.call('tao_don',{khoa:'fraisier-entremets'})).maDon,maDon)
  assert.equal((await api.call('don_hang',{ma:maDon})).trangThai,'Chờ thanh toán');await api.call('huy_don',{ma:maDon});assert.equal((await api.call('don_hang',{ma:maDon})).trangThai,'Đã huỷ')
  assert.equal((await api.call('danh_sach_khoa')).length,3);assert.ok((await api.call('khoa_cua_toi')).hocVien)
  assert.equal((await api.call('danh_sach_bai_viet'))[0].slug,'mousse-va-nhan');assert.ok((await api.call('bai_viet',{slug:'mousse-va-nhan'})).noiDung)
  const p={khoa:'fraisier-entremets',bai:'do-mousse'};assert.ok((await api.call('bai_hoc',p)).congThuc)
  const saved=await api.call('luu_ghi_chu',{...p,noi_dung:'Nháp'});assert.ok(saved.luuLuc);assert.equal((await api.call('bai_hoc',p)).ghiChu.noiDung,'Nháp')
  assert.equal((await api.call('danh_dau_xong',p)).xong,true);assert.equal(await api.call('gui_cau_hoi',{...p,noi_dung:'Hỏi'}),'ok');assert.equal(await api.call('gui_yeu_cau',{can:'quan',ten:'Lan',sdt:'0901234567',loi_nhan:''}),'ok')
})
test('preview có đơn đã trả, đã huỷ và chặn màn riêng khi là khách', async () => {
  const api=taoApiMau()
  await assert.rejects(api.call('khoa_cua_toi'),/đăng nhập/)
  for(const [state,label] of [['da_thanh_toan','Đã thanh toán'],['da_huy','Đã huỷ']]) {api.setScenario(state);assert.equal((await api.call('don_hang',{ma:'DON-MAU-1'})).trangThai,label)}
  assert.equal(dangNhap('/lop/a',true),'#/_dang-nhap?redirect-to=%2Flop%2Fa')
})

test('mẫu ghi danh null và hai SVG QR thật để kiểm kích thước', async () => {
  const api=taoApiMau();api.setScenario('khong_gioi_han')
  const tu=await api.call('khoa_cua_toi')
  assert.ok(tu.ghiDanh.every(g=>g.hetHan===null))
  assert.equal((await api.call('bai_hoc',{khoa:'fraisier-entremets',bai:'do-mousse'})).hetHan,null)
  assert.equal((await api.call('chi_tiet_khoa',{ma:'fraisier-entremets'})).trangThai,'dang_hoc')
  assert.match(qrMau, /viewBox="0 0 \d+ \d+"/)
  assert.doesNotMatch(qrMau.match(/<svg[^>]*>/)[0], /(?:width|height)=/)
  assert.match(qrMauMm, /width="37mm" height="37mm"/)
  api.setScenario('chua_mua')
  const a=await api.call('tao_don',{khoa:'fraisier-entremets'}), b=await api.call('tao_don',{khoa:'buche-de-noel'})
  assert.equal((await api.call('don_hang',{ma:a.maDon})).qr,qrMau)
  assert.equal((await api.call('don_hang',{ma:b.maDon})).qr,qrMauMm)
})
