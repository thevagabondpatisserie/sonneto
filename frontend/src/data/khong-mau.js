// Chặn đồ thị import dữ liệu mẫu ngay ở bước resolve của bản thật.
export function goiMau() { throw new Error('Dữ liệu xem thử không dùng trên bản thật.') }
export function chonTinhHuong() {}
