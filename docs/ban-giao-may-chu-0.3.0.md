# Bàn giao phần máy chủ Sonneto 0.3.0

> Cập nhật khi mở PR: phần dưới là bản bàn giao lúc viết xong mã, trước khi ghép. Từ đó đã ghép giao diện B10 vào cùng nhánh và chạy bộ kiểm Frappe trên GitHub Actions (Frappe 16, LMS 2.61.0); kết quả mới nhất xem ở phần kiểm của PR. Ba thay đổi sau rà: mã chuyển khoản còn 11 ký tự mặc định, khoá chưa điền học phí không tự ghi danh được, hàm ghi tự chạy lại khi hai yêu cầu tranh cùng dòng. Mục 3 đến 7 của phần "Việc chưa được chứng minh" vẫn còn nguyên.

Ngày 28/12/2026. Làm trên nhánh có sẵn `codex/web-b10-hoan-chinh`, SHA nền `6b11e90910a12185f535c257d95a69ff3fffaa8e`. Chưa commit, chưa push, không gọi `gh`, chưa merge hay deploy. Claude rà phần thay đổi trong working tree rồi mới commit.

## Phạm vi

- Viết lại `sonneto/api.py` theo hợp đồng; thêm `don_hang.py`, `noi_dung.py`, `vietqr.py`, `quyen.py`, `bao_ve_lms.py`, `tuong_thich.py`, `kiem_du_lieu.py`.
- Thêm 5 DocType: Sonneto Cai Dat, Sonneto Don Hang, Sonneto Ghi Chu, Sonneto Cau Hoi, Sonneto Bai Viet. Đơn có JS nút xác nhận trên Desk. Yêu cầu liên hệ thêm khoá và quyền Moderator.
- Sửa `cai_dat.py`, `hooks.py`, `www/sonneto.py`; thêm `seo.py`, `trang.py`, `www/sitemap.py`, `www/sitemap.xml`.
- Thêm `du_lieu_mau.py`, hai tệp kiểm thuần, bộ kiểm Frappe `tests/test_may_chu.py`, workflow `.github/workflows/kiem-thu.yml`. Cập nhật README, phiên bản 0.3.0.
- Gỡ toàn bộ `www/xem-thu*` và `public/xem-thu`, `public/xem-thu-motion` theo CLAUDE.md.
- Không sửa `frontend/`, `sonneto/public/frontend/`, `sonneto/www/sonneto.html`. Chưa kiểm bản build tái lập vì phần build thuộc luồng giao diện đang làm song song.

## Quyết định và căn cứ nguồn

Nguồn Frappe 15 đã đọc tại SHA `bbf0eab21ae92782fca79434a4aea45627759115`; Frappe 16 tại `1e59ebb8121933131de8bea83d58e8e6c80ac43b`; LMS nguồn được giao tại `c079e1efa4b6cd4fe57ed662c4a35707960f06ce`. Các bản tham chiếu chỉ đọc, không sửa. Do checkout LMS không có tag và đang yêu cầu Frappe 17, đã đọc bổ sung tag v2.44.0 và v2.61.0 qua GitHub connector, lưu tạm ngoài repo.

| Quyết định | Nguồn chứng minh |
| --- | --- |
| Học phí lấy `course_price`; bật paid_course và disable_self_learning khi có giá. | [Schema LMS 2.44](https://github.com/frappe/lms/blob/v2.44.0/lms/lms/doctype/lms_course/lms_course.json), các field `course_price`, `paid_course`, `disable_self_learning`; [utils.py](https://github.com/frappe/lms/blob/v2.44.0/lms/lms/utils.py), `get_paid_course_details` lấy `course_price as amount`. |
| Không dựa riêng vào cờ giao diện để ngăn tự ghi danh. | [LMS Enrollment 2.44](https://github.com/frappe/lms/blob/v2.44.0/lms/lms/doctype/lms_enrollment/lms_enrollment.py), `validate_course_enrollment_eligibility`, dòng 16 đến 51; nhánh batch trả sớm. [Bản 2.61](https://github.com/frappe/lms/blob/v2.61.0/lms/lms/doctype/lms_enrollment/lms_enrollment.py), cùng phương thức, có kiểm batch nhưng chưa có hạn Sonneto. |
| Giữ lớp LMS, chỉ bỏ kiểm cổng thanh toán cho quản lý; không tạo chứng từ LMS giả. | Controller 2.44 tra `LMS Payment.reference_doctype/reference_docname`, trong khi [schema cùng tag](https://github.com/frappe/lms/blob/v2.44.0/lms/lms/doctype/lms_payment/lms_payment.json) dùng `payment_for_document_type/payment_for_document`, còn đòi Address. Bản 2.61 cho quản lý bỏ kiểm thanh toán. Sonneto thống nhất cách quản lý ghi danh trên cả hai, thêm chặn học viên trước kiểm gốc. |
| Khoá Sonneto dùng chuyển khoản thủ công không cần cổng Payments ở LMS 2.4x. | [LMSCourse 2.61](https://github.com/frappe/lms/blob/v2.61.0/lms/lms/doctype/lms_course/lms_course.py), `validate_payments_app`; lớp Sonneto chỉ ghi đè phương thức này, giữ kiểm tiền tệ/số tiền và toàn bộ validate còn lại. LMS mới vẫn cài dependency Payments theo hooks của nó. |
| Khoá dòng đơn, khoá và ghi danh trong cùng giao dịch; không commit giữa chừng. | Frappe 15/16 `frappe/database/database.py`, `get_value(...for_update=True, wait=True)`; `frappe/model/document.py`, `get_doc(...for_update=True)`; request POST commit/rollback ở `frappe/app.py`. Đọc lại bằng locking read để tránh snapshot cũ sau khi chờ. |
| Hook quyền phải tính khác biệt 15/16. | [Frappe 15 permissions.py](https://github.com/frappe/frappe/blob/bbf0eab21ae92782fca79434a4aea45627759115/frappe/permissions.py#L467), `has_controller_permissions`: reversed, kết quả khác None đầu tiên thắng. [Frappe 16](https://github.com/frappe/frappe/blob/1e59ebb8121933131de8bea83d58e8e6c80ac43b/frappe/permissions.py#L496): duyệt và veto false. Sonneto dùng global hook cuối cho bản 15, không cấp quyền mới bằng hook. |
| Query condition của nhiều app được gộp AND; RPC override dùng cái cuối. | Frappe 15 `model/db_query.py:get_permission_query_conditions`, dòng 1519; Frappe 16 dòng 1180; `frappe/__init__.py:override_whitelisted_method`, 16 dòng 1603. Migrate kiểm mapping đang hiệu lực. |
| Chặn cả outline và màn soạn bài, không chỉ get_lesson. | [LMS utils 2.44](https://github.com/frappe/lms/blob/v2.44.0/lms/lms/utils.py#L920): `get_course_outline` gọi `get_lesson_details` trả body/content; `get_lesson_creation_details` dòng 1638 đọc trực tiếp. LMS mới chuyển sang `lms/lms/lessons/page.py`, `Course Chapter.get_course_outline`. Tất cả đường đã đọc được đều có adapter trong hooks. |
| File cần kiểm trước nhánh owner/share, không chỉ hook quyền. | Frappe 15/16 `core/doctype/file/file.py:is_downloadable` gọi hàm `has_permission` cùng module; nhánh owner/share có thể trả sớm. `utils/file_manager.py` hoặc `core/doctype/file/utils.py:find_file_by_url` lấy tài liệu rồi gọi `is_downloadable`. Lớp File của Sonneto kiểm hạn trước, áp dụng cả URL nằm trong content. |
| Thư viện QR không cần dependency mới. | [Frappe 15 pyproject](https://github.com/frappe/frappe/blob/bbf0eab21ae92782fca79434a4aea45627759115/pyproject.toml#L27) và [16](https://github.com/frappe/frappe/blob/1e59ebb8121933131de8bea83d58e8e6c80ac43b/pyproject.toml#L30) đều có PyQRCode. CRC16/CCITT-FALSE dùng vector `123456789 -> 29B1`; kiểm độc lập cấu trúc TLV tài khoản, số tiền, NAPAS, nội dung. |
| Sitemap dùng www cùng cơ chế Frappe, template Sonneto giữ canonical sau hậu xử lý. | Frappe 15/16 `www/sitemap.py`, `website/page_renderers/template_page.py:set_template_path` duyệt app đảo thứ tự; `website/path_resolver.py:get_custom_page_renderers` hỗ trợ hook `page_renderer`. `base_template_page.py:set_missing_values` ghi đè canonical thành đường nội bộ, vì vậy thêm renderer hẹp chỉ nhận `sonneto`. |
| CI dùng LMS v2.61.0, không dùng checkout develop yêu cầu Frappe 17. | [LMS v2.61.0 pyproject](https://github.com/frappe/lms/blob/v2.61.0/pyproject.toml): Frappe `>=14.0.0,<=17.0.0-dev`, Payments `<1.0.0`. [Payments version-16](https://github.com/frappe/payments/blob/version-16/pyproject.toml): Frappe `>=16.0.0,<17.0.0`, Python >=3.14. Nguồn Frappe 16 được giao yêu cầu Python 3.14, Node >=24. Chọn theo tag/metadata đã đọc, chưa xác nhận tổ hợp bằng CI chạy thật. |

## Bằng chứng tự kiểm trong hộp cát

- Python 3.12: **21/21 ca thuần đạt**. Gồm hạn học, phiếu cân thuần cũ, màu, học phí, video, phiếu thử tay, chống đóng thẻ JSON-LD, vector CRC, cấu trúc TLV, dữ liệu QR sai.
- Chạy trực tiếp đúng lệnh Node mà `npm test` gọi: **4/4 ca frontend đạt**. `npm` không có trong PATH, dùng Node có sẵn trong ChatGPT.app. Không sửa tệp frontend.
- Đã biên dịch mọi tệp `.py` trong repo bằng Python 3.12 vào thư mục tạm, đọc mọi JSON DocType, kiểm cú pháp YAML bằng Ruby Psych, `git diff --check` sạch. Đã kiểm cú pháp JS nút Desk bằng Node.
- Bộ Frappe có **25 ca**: Guest 403, không lộ công thức/outline, cách ly đơn/ghi chú, chưa ghi danh/hết hạn trên API/REST/tệp, quyền người soạn/quản lý, permlevel, QR SVG, tạo đơn lặp, xác nhận lặp, ghi danh tay rồi gia hạn nối tiếp, rollback, không sửa trực tiếp trạng thái/hạn, ghi chú unique/20.000 ký tự, tiến độ lặp, chặn tự ghi danh trả phí, 404/noindex/sitemap/canonical, video tệp, kiểm dữ liệu khi lưu, hai request đồng thời tạo/xác nhận/ghi chú. **Chưa chạy** vì không có Frappe/DB/bench trong hộp cát.
- Fixture tích hợp dùng site `allow_tests`, ID ngẫu nhiên. Các ca HTTP và đồng thời có commit fixture để kết nối khác thấy, dọn đúng ID trong tearDownClass. Chỉ chạy trên site test.

## Việc chưa được chứng minh và rủi ro cần Claude rà

1. Chưa biết phiên bản site thật. Chưa chạy migrate/bench/CI, chưa có bằng chứng transaction hoặc quyền HTTP chạy đạt trên Frappe. Cần chạy workflow và bộ test trước khi đánh giá sẵn sàng phát hành.
2. Chưa tích hợp template Vue do Codex khác làm. Metadata, HTML tĩnh và token đã có trong context, cần kiểm HTML nhận được, canonical, JSON-LD, 404, sitemap và CSRF sau tích hợp. Không đổi hợp đồng API.
3. Chưa kiểm nút Desk trực tiếp, chưa quét QR bằng ứng dụng ngân hàng, chưa kiểm email nhắc hạn. Chưa deploy.
4. Tệp công khai cũ có thể được web server phục vụ ngoài Frappe. Cần rà/chuyển riêng tư trước phát hành. Mã mới từ chối File công khai đính vào bài, bảo vệ tệp riêng đính hoặc nhúng trong nội dung. Một URL dùng ở nhiều bài bị kiểm theo tất cả các quyền liên quan.
5. Video nhúng mới phải đi qua `sonneto_video`; tệp video upload chỉ trả URL riêng tư. Nội dung EditorJS mới chỉ dựng khối đoạn/tiêu đề/danh sách; chưa dựng quiz/SCORM/media tương tác khác. Không làm DRM, webhook, tự đối soát hay hoàn tiền.
6. Quyền permlevel 1 làm các API tài liệu chung không trả dữ liệu học cho học viên. Người soạn/quản lý có role cấp 1, giữ các đường soạn bài của LMS. Cần kiểm lại editor trên đúng bản LMS của site và kiểm thứ tự các app khác nếu có.
7. Không điền tài khoản nhận tiền mặc định; chỉ mẫu trong fixture test. Chưa bật lập chỉ mục. Khoá mẫu chưa đăng, học phí 0. Không có hook chạy dữ liệu mẫu.

Bản này là thay đổi working tree để Claude rà, không phải bản đã phát hành hoặc đã kiểm chứng trên site thật.
