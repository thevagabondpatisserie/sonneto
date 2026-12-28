# Bài học sự cố trên repo Sonneto

Mỗi mục là một bẫy đã gặp thật. Gặp bẫy mới thì thêm một mục ngắn ngay trong PR
đang làm.

## 04/11/2026: máy anh Việt bật giảm chuyển động, trang xem thử mất hết hiệu ứng

Chrome trên máy anh báo `prefers-reduced-motion: reduce`. Bản xem thử đặt thời
lượng 0 trong trường hợp đó nên anh thấy "motion cứng" dù code có chuyển động.
Cách phòng: trang xem thử luôn có nút bật chuyển động đầy đủ, và khi kiểm phải
chạy cả hai chế độ (Playwright `reducedMotion: 'reduce'` và `'no-preference'`).

## 03/11/2026: ở 390px bấm vào thân ngăn lại mở ngăn kế tiếp

Vùng bấm của ngăn chồng lên ngăn dưới. Kiểm bằng cách bấm giữa thân từng ngăn ở
390 và 320, đếm số lần mở sai (bản cũ 7/8, bản sửa 0/8).

## 04/11/2026: đóng hồ sơ xong, ngăn vừa mở vẫn hé vì focus trả về

Sau khi đóng, focus quay lại ngăn và kích hoạt trạng thái hover, ngăn nhô lên
100px, cú chạm tiếp theo ở cuối trang bị trượt. Khi tích hợp, không gắn hiệu ứng
mở vào `:focus`, chỉ vào `:focus-visible` hoặc trạng thái riêng.

## 04/11/2026: trang www của Frappe cần `<base>` hoặc đường dẫn tuyệt đối

Bản build Vite với `base: './'` chạy được khi mở trực tiếp nhưng đặt vào
`sonneto/www/` thì tài sản tìm sai chỗ. Chèn `<base href="/assets/sonneto/<ten>/">`
hoặc build với `--base=/assets/sonneto/<ten>/`.

## 04/11/2026: repo public, Frappe Cloud không tự thấy commit mới

Phải bấm Fetch Latest Updates trước khi Update Available hiện đúng SHA. Kiểm cột
"To" trong hộp Update Bench đúng SHA vừa merge rồi mới bấm Next.

## 05/11/2026: comment `@codex` trên repo này không đánh thức Codex

Chưa thấy tài khoản `chatgpt-codex-connector[bot]` trả lời trên repo sonneto
dù đã gọi `@codex review` (06/11, chờ hơn 30 phút), trong khi bên vagabond bot
trả lời trong vài phút. Mọi comment "của Codex" tới nay là
Codex local đăng bằng tài khoản anh Việt. Giao việc xong phải báo anh Việt dán
cho Codex chạy. Kiểm trực tiếp 06/11 cho thấy repo đã có trong danh sách và review tự động bật, nhưng chưa thấy phản hồi bot. Merge quy trình không tự kích hoạt một task.

## 28/12/2026: canonical bị Frappe ghi đè sau get_context

Đọc nguồn Frappe 15 và 16 thấy `BaseTemplatePage.set_missing_values()` gán lại
`context.canonical` bằng đường nội bộ của renderer. Với nhiều URL cùng về
`sonneto`, chỉ đặt canonical trong `www/sonneto.py` chưa đủ. Renderer hẹp
`sonneto.trang.TrangSonneto` giữ giá trị đã tính theo URL sau bước này. Có ca
kiểm tích hợp; chưa chạy trên bench trong hộp cát. Khi tích hợp phải kiểm thẻ
canonical của từng trang thật, không chỉ kiểm kết quả hàm context.

## MariaDB 11 báo lỗi 1020 khi hai yêu cầu ghi cùng dòng

- Hiện tượng: chạy đồng thời hai lần xác nhận đơn hoặc lưu ghi chú, một yêu cầu lỗi "Record has changed since last read". Dữ liệu không sai nhưng người dùng thấy lỗi.
- Nguyên nhân: `innodb_snapshot_isolation` bật mặc định, khoá dòng `for_update` không đủ khi giao dịch đã đọc trước đó.
- Cách làm: hàm ghi dùng `thu_lai_khi_tranh_chap` trong `sonneto/don_hang.py`, rollback rồi chạy lại tối đa 3 lần. Chỉ dùng cho hàm không gửi thư hay gọi dịch vụ ngoài.
