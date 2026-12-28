# Bàn giao giao diện Sonneto B10

Ngày 28/12/2026. Nhánh có sẵn: `codex/web-b10-giao-dien`.
SHA nền: `6b11e90910a12185f535c257d95a69ff3fffaa8e`.
Chưa commit, chưa push, không gọi `gh`, không deploy. Không sửa Python.

## Phạm vi đã làm

- Tủ lớp, hồ sơ lớp, thanh toán theo mã đơn, tủ của tôi, bàn học, sổ tay và bài viết, cho quán và form chung, trang không tìm thấy.
- Bìa là RouterLink thật. Trang chủ giữ hai bìa Sổ tay và Cho quán khi không có khoá, thêm bìa Lớp mới đang chuẩn bị.
- API GET/POST đúng tên và tham số hợp đồng; mọi POST kèm CSRF. Câu lỗi nghiệp vụ Frappe được đọc từ `_server_messages`, hiển thị bằng chữ.
- Hồ sơ lớp chọn nhãn và hành động theo `trangThai`, `moBan`, `maDon`. Lớp đang học và đơn chờ vẫn truy cập được khi đóng mở bán. Nút mua/gia hạn tạo hoặc lấy đơn, sau đó vào `/dat-mua/<ma_don>`.
- Thanh toán có số tiền nổi bật, QR sạch từ máy chủ, chép tài khoản/nội dung, xác nhận huỷ đơn và hỏi trạng thái mỗi 20 giây khi tab hiện. Không đếm ngược, không hứa thời gian mở lớp.
- Bàn học dùng iframe `video.url`, hoặc ảnh cùng thông báo đang chuẩn bị. Bốn ngăn dùng `v-show`, không thay iframe khi đổi ngăn. Mốc phút hiện chữ, chưa nối API tua của nhà cung cấp video.
- Nguyên liệu từ 1 đến 6 mẻ, tích chọn, tải TXT đúng số mẻ; trước/sau, danh sách bài, đánh dấu đã học xong và gửi câu hỏi.
- Ghi chú có hàng đợi riêng theo khoá/bài, chỉ một yêu cầu đang gửi cho mỗi bài. Ghi bản nháp ngay khi gõ, lưu sau 650ms dừng gõ; chỉ báo Đã lưu khi trả `luuLuc`. Lỗi giữ chữ và có thử lại. Rời trang gửi phần đang chờ, bản nháp vẫn giữ; trước khi đóng tab có cảnh báo nếu còn chưa lưu. Khoá bản nháp có định danh `user_id` của Frappe; nếu cookie chưa có thì dùng phạm vi phiên tab.
- Jinja cho metadata, canonical, robots, OG, JSON-LD, CSRF và nội dung tĩnh trong `#app`. `json_ld` nhận được cả object lẫn chuỗi JSON đã serialize. Chuỗi JSON được escape `<`, `>`, `&` trước khi đặt trong script. `noi_dung_tinh` phải do máy chủ tạo an toàn.
- Bản preview có mọi hàm API mẫu, các trạng thái lớp và đơn, trạng thái rỗng/lỗi, đăng nhập mẫu, nút bật đầy đủ chuyển động. Alias Vite tách đồ thị dữ liệu mẫu khỏi bản thật.

## Giữ B10 và những điểm khác

CSS giấy lấy trực tiếp từ `dist/bep-ghi-chep/so-tay.css` và `dist/studio.css` anh chỉ định, đặt tại `src/styles/b10.css`. Logo, ba font dùng thực tế và ảnh lấy từ chính `dist/assets`. Kẹp giấy giữ hình gốc; ID gradient riêng để không trùng ID giữa nhiều kẹp. Nền #f4efe2, ô kẻ, màu bìa, lớp giấy, góc xoay và vị trí hai tờ theo mẫu.

Khác mẫu do yêu cầu nghiệp vụ:

- Chữ nhãn/chú thích trên điện thoại tăng lên tối thiểu 13px; thêm mô tả dưới tên bìa và bìa Cho quán.
- Thêm ngăn Hỏi giảng viên, hạn học, tiến độ, danh sách bài và trạng thái lưu thật.
- Thanh dưới hồ sơ cố định đáy và chừa khoảng cuối nội dung để luôn nhìn thấy việc mua/học/gia hạn.
- Thanh toán, liên hệ, rỗng/lỗi/hết hạn dùng lại giấy, nhãn và nút B10. Số tiền thanh toán lớn hơn tiêu đề để dễ đối chiếu.
- Nội dung và ảnh khoá trên bản thật lấy từ API. Ảnh mẫu trong dữ liệu preview không được dùng thay khoá thật. Ảnh lớp chung của B10 chỉ dùng cho bìa Sổ tay và video chưa có ảnh.

Anh Việt báo Claude đã chạy bản trước sửa: 12/12 nhóm đạt trong 23 giây và đã xem ảnh từng màn. Kết quả đó không áp dụng tự động cho bản sửa dưới đây; lượt này chưa có ảnh mới vì máy chủ kiểm trình duyệt bị hộp cát chặn.

## Kết quả kiểm

- 20/20 ca phép thuần đạt bằng `node --test kiem-thu/logic.test.mjs`, đúng lệnh mà script `npm test` gọi. Môi trường hiện tại không có executable `npm`, nên không báo đã chạy được chính lệnh `npm test`.
- Bao gồm nhãn đủ trạng thái lớp, ánh xạ màu, hạn học, TXT 1 đến 6 mẻ, không lặp chuyển động, URL/redirect, lỗi Frappe và API preview.
- Hàng đợi ghi chú: đổi bài giữa chừng; lỗi rồi thử lại; hai lần lưu chồng nhau; giữ bản mới nhất; khôi phục nháp; tách tài khoản; localStorage bị chặn; phản hồi thiếu xác nhận.
- Build thật và build preview thành công. Hai lần build thật từ cùng cây nguồn đang bàn giao có 9 tệp đầu ra trùng byte. `sonneto/www/sonneto.html` trùng bản HTML build. Đây là kiểm trên cây nguồn chưa commit, chưa phải đối chiếu lại một commit đã chốt.
- Không thấy chuỗi dữ liệu mẫu trong bundle thật; preview không còn dấu Jinja; các tài sản được tham chiếu trong HTML/CSS đều có trong đầu ra.
- `git diff --check` đạt. Chỉ thay đổi trong phạm vi cho phép.
- Playwright có 16 nhóm, chạy 4 worker mặc định, có kiểm 390 và 1440, đường mua qua login giả và trở lại, huỷ đơn, CSRF, mọi màn, lỗi/rỗng/hết hạn, bấm giữa từng bìa, đóng rồi mở bìa cuối, ghi chú lỗi và chuyển bài, iframe, TXT, bàn phím, hai chế độ chuyển động, polling khi ẩn/hiện và form lỗi/thử lại. Có xuất JPEG bằng `--anh`.
- Lượt sửa này chạy Playwright vẫn bị chặn ngay lúc `server.listen(127.0.0.1)` với `EPERM`, trước cả lúc gọi Chromium. Không có ca trình duyệt nào được tính đạt; chưa đo được tổng thời gian và chưa xuất ảnh mới.

## Sửa sau lượt Claude kiểm ngày 28/12/2026

Đã xử lý đủ 10 mục trong phạm vi frontend và đầu ra build, không commit:

1. `hetHan: null` là không giới hạn ở phép thuần, nhãn và đường vào học; dữ liệu ngày hỏng vẫn bị chặn.
2. Đăng xuất bằng nút, đợi hàng đợi ghi chú, hỏi lại nếu chưa lưu được. POST `/api/method/logout` kèm CSRF, báo lỗi tại trang; thành công tải tài liệu trang chủ mới. Không gửi lại ghi chú sau khi đã đăng xuất.
3. Ảnh có chữ phía sau được chừa margin dưới dương; kiểm giữa từng dòng chữ bằng `elementFromPoint` ở hồ sơ, bàn học và sổ tay.
4. Nhãn đầu giấy chừa lề phải cho kẹp; ca kiểm đo chữ và kẹp ở cả hai khổ màn hình.
5. Đơn chờ thanh toán nằm trước các bìa trong tủ cá nhân.
6. Nhãn các bước Cho quán bỏ padding trái thừa.
7. `can=khoa` có tiêu đề trang, tiêu đề giấy và nội dung về khoá học.
8. Bài hết hạn có tiêu đề riêng và Gia hạn lớp là hành động chính; bỏ Thử lại ở trạng thái này.
9. Dữ liệu đơn có QR SVG thật mã hoá chuỗi mẫu, có viewBox, một bản không width/height và một bản dùng mm. QR có vùng trắng bốn module, thêm padding trắng 16px; SVG có cạnh 220px trên điện thoại và 260px trên máy tính. Giấy chứa số tiền/QR nằm thẳng, chuyển động vào cũng không xoay giấy này.
10. Skip-link được cắt hoàn toàn khi không có `focus-visible`, vẫn hiện khi dùng bàn phím. Chưa tái hiện trực tiếp ảnh toàn trang của lỗi cũ trong lượt này.

Bổ sung kiểm tự động cho 1, 2, 3, 4, 9 và kiểm thêm thứ tự đơn chờ, nhãn bước, nội dung liên hệ, hết hạn, skip-link. Giữ 4 worker; bộ kiểm báo lỗi nếu tổng thời gian chạy nhóm đạt từ 60 giây trở lên. Chưa xác nhận thời gian thực tế vì `listen EPERM` trước khi chạy Chromium. Claude cần chạy lại lệnh trình duyệt bên dưới và xem ảnh mới trước khi kết luận.

## Claude chạy tiếp bên ngoài hộp cát

Tại thư mục `frontend`:

```sh
SONNETO_NODE="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
"$SONNETO_NODE" --test kiem-thu/logic.test.mjs
"$SONNETO_NODE" scripts/kiem-build.mjs
"$SONNETO_NODE" kiem-thu/trinh-duyet.mjs --anh /private/tmp/sonneto-b10-kiem-thu
"$SONNETO_NODE" node_modules/vite/bin/vite.js build --mode preview
```

Có thể đổi đường Playwright bằng `PLAYWRIGHT_MODULE` (thư mục package hoặc file entry), `PLAYWRIGHT_EXECUTABLE_PATH`; đổi số worker bằng `SONNETO_TEST_WORKERS`. Không cần cài thư viện mới.

Cần kiểm tiếp khi ghép Python: render Jinja với context thật; Guest/phiên hết hạn; CSRF trên site thật; QR sạch; iframe video thật và quyền truy cập; xác nhận tiền/gia hạn; ghi chú máy chủ; ảnh HTML của bài viết và bài học. Backend Python hiện tại trong checkout chưa có hợp đồng mới, nên chưa thể coi bản này là bản tích hợp chạy thật đã xác minh. Chỉ Claude commit sau khi rà, theo đề bài.

## Tệp đổi

- `index.html`, `vite.config.js`, `package.json`: metadata/Jinja, tách preview, lệnh kiểm.
- `src/main.js`, `App.vue`, `api.js`, `logic.js`, `use-tai.js`, `chuyen-dong.js`: router, khung chung, dữ liệu, trạng thái, chuyển động.
- `src/ghi-chu.js`, `ghi-chu-trinh-duyet.js`: hàng đợi và bản nháp.
- `src/pages/`: thay ba màn cũ, thêm `HoSoLop`, `ThanhToan`, `SoTay`, `ChoQuan`, `KhongTimThay`, `DangNhapMau`.
- `src/components/`: thêm `BiaHoSo`, `KepGiay`, `TrangThai`, `FormLienHe`; đổi `NhanHan` sang B10.
- `src/styles/b10.css`, `base.css`; `src/assets/`: CSS, logo, font và ảnh B10.
- `src/data/mau.js`, `fixtures.js`, `khong-mau.js`: dữ liệu preview và chặn dữ liệu mẫu vào build thật.
- `kiem-thu/logic.test.mjs`, `kiem-thu/trinh-duyet.mjs`, `scripts/kiem-build.mjs`, tài liệu này.
- Xoá `tokens.css`, `TuHoSo.vue`, `TheKhoaHoc.vue`, `NutBam.vue`, `cuon.js` và ảnh cũ trong `public/anh/`.
- Tạo lại toàn bộ `sonneto/public/frontend/` và `sonneto/www/sonneto.html`; bỏ bundle và ảnh cũ.
