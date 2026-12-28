# Sonneto 0.3.0

App Frappe cho web khoá học làm bánh Sonneto, cài cùng Frappe Learning trên site riêng. Giao diện ở `frontend/`; bản build phải đi kèm nguồn vì Frappe Cloud không chạy npm cho app này. Phần máy chủ không nối dữ liệu mẫu vào site tự động.

## Cấu trúc

| Tệp, thư mục | Nội dung |
| --- | --- |
| `frontend/`, `sonneto/public/frontend/`, `sonneto/www/sonneto.html` | Giao diện Vue, bản build và template Jinja, do luồng giao diện phụ trách. |
| `sonneto/api.py` | Hợp đồng dữ liệu khoá, sổ tay, bàn học, ghi chú, câu hỏi, tiến độ và liên hệ. |
| `sonneto/don_hang.py` | Đơn chuyển khoản, khoá dòng, xác nhận tiền và cấp quyền trong cùng giao dịch. |
| `sonneto/quyen.py`, `bao_ve_lms.py`, `tuong_thich.py` | Quyền tài liệu, danh sách, tệp riêng và adapter RPC/controller LMS. |
| `sonneto/han_hoc.py`, `noi_dung.py`, `vietqr.py` | Phép thuần: hạn học, học phí, màu bìa, video, phiếu thử, JSON-LD, TLV/CRC VietQR. |
| `sonneto/cai_dat.py`, `kiem_du_lieu.py`, `su_kien.py` | Trường thêm, quyền trường, chỉ mục duy nhất, kiểm dữ liệu lúc lưu, email nhắc hạn. |
| `sonneto/seo.py`, `sonneto/www/sonneto.py`, `sonneto/www/sitemap.*` | Metadata theo URL, HTML tĩnh, CSRF và sitemap. |
| `sonneto/sonneto/doctype/` | Cài đặt, đơn hàng, ghi chú, câu hỏi, bài viết, yêu cầu liên hệ. |
| `sonneto/du_lieu_mau.py` | Lệnh chạy tay tạo ba khoá B10 và một bài sổ tay chưa đăng. |
| `sonneto/kiem_thu/`, `sonneto/tests/` | Unittest thuần và kiểm tích hợp bằng Frappe, HTTP, giao dịch đồng thời. |

## Cấu hình và học phí

Trong Desk, mở **Sonneto Cai Dat**: tên ngân hàng, BIN, tài khoản, chủ tài khoản, tiền tố chuyển khoản (mặc định `SNT`), số Zalo, tên miền https chính và công tắc lập chỉ mục. Tài khoản ngân hàng mặc định để trống, lập chỉ mục mặc định tắt. Không tự đưa site lên Google.

Nguồn học phí duy nhất là **LMS Course.course_price**, số nguyên VND. Không thêm trường giá Sonneto. Đây cũng là trường LMS dùng trong màn thanh toán. Lưu khoá có giá dương sẽ bật `paid_course`, `disable_self_learning`, đặt VND nếu tiền tệ đang trống; từ chối tiền tệ khác VND. Migrate cũng đồng bộ cờ cho khoá có giá, dừng nếu đang có giá bằng tiền tệ khác. Không tự đổi giá ngoại tệ sang VND. API `moBan` chỉ bật khi giá dương và đủ thông tin tài khoản nhận tiền.

Sonneto giữ controller LMS và ghi đè hai kiểm tra hẹp: khoá dùng chuyển khoản nên không bắt cài cổng thanh toán của LMS 2.4x; quản lý được ghi danh tay/xác nhận đơn mà không phải tạo chứng từ thanh toán LMS giả. LMS mới tự yêu cầu app Payments như dependency, CI cài dependency đó. Học viên bị chặn ghi danh khoá có giá ngay trước kiểm tra gốc của LMS và ở hook `LMS Enrollment.before_insert`; tự sửa hạn, học viên hoặc khoá của bản ghi cũng bị chặn khi lưu.

## API

Tất cả hàm giao diện gọi qua `/api/method/sonneto.api.<tên>`. GET để đọc; POST để ghi với header `X-Frappe-CSRF-Token: window.csrf_token`. Không nhận học phí, người xác nhận hay học viên từ trình duyệt. Hàm cần đăng nhập cho Guest đi vào cửa kiểm riêng để trả **HTTP 403**, thông báo tiếng Việt có chữ **đăng nhập**; `allow_guest=True` trên decorator không cấp quyền đọc/ghi dữ liệu.

| Hàm | Phương thức | Quyền và phạm vi |
| --- | --- | --- |
| `danh_sach_khoa()` | GET | Khách; khoá đã đăng. Không có `hoSo`, công thức hay phiếu cân. |
| `chi_tiet_khoa(ma)` | GET | Khách; khoá đã đăng, mục lục chỉ tiêu đề và thời lượng, phiếu thử công khai, trạng thái của phiên hiện tại. |
| `danh_sach_bai_viet()` | GET | Khách; chỉ bài đã đăng. |
| `bai_viet(slug)` | GET | Khách; chỉ bài đã đăng, HTML đã làm sạch, khoá liên quan phải đã đăng. |
| `gui_yeu_cau(can, ten, sdt, loi_nhan, khoa=None)` | POST | Khách; `can=khoa` hoặc `quan`; tối đa 5 yêu cầu/giờ/IP. |
| `tao_don(khoa)` | POST | Đăng nhập; đơn của chính mình, trả lại đơn chờ cùng khoá, từ chối khi còn hạn. |
| `don_hang(ma)` | GET | Chỉ chủ đơn; tiền đã chốt, ngân hàng, nội dung CK, SVG QR khi còn chờ. |
| `huy_don(ma)` | POST | Chỉ chủ đơn, chỉ trạng thái Chờ thanh toán. |
| `khoa_cua_toi()` | GET | Đăng nhập; khoá, hạn, tiến độ và `donCho` của chính mình. |
| `bai_hoc(khoa, bai)` | GET | Có quyền học còn hạn hoặc người soạn đúng khoá/quản lý; kèm công thức, bước, video, ghi chú riêng, bài trước/sau, HTML đã làm sạch. |
| `luu_ghi_chu(khoa, bai, noi_dung)` | POST | Có quyền học; ghi chú của chính mình, tối đa 20.000 ký tự; UNIQUE `(hoc_vien,bai)` ở DB. |
| `danh_dau_xong(khoa, bai)` | POST | Có quyền học; ghi tiến độ của mình, gọi lặp không thêm dòng. |
| `gui_cau_hoi(khoa, bai, noi_dung)` | POST | Có quyền học; câu hỏi của mình, tối đa 20.000 ký tự, 20 yêu cầu/giờ/IP. |
| `xac_nhan_don(ma)` | POST | Chỉ System Manager hoặc Moderator, dùng nút Desk, kiểm quyền write trên đơn. |

Các hàm trong `don_hang.py` được xuất lại ở `api.py`, giữ cùng cửa kiểm quyền. RPC adapter có whitelist trong `bao_ve_lms.py`: `get_lesson` cần quyền học; `get_lesson_creation_details` cần quyền soạn đúng khoá; `get_course_outline` chỉ trả metadata cho khách/học viên và giữ dữ liệu gốc cho người soạn; `serve_resource` kiểm quyền và hạn trước khi gọi bộ phục vụ tệp của LMS. Tên RPC cũ/mới được khai rõ trong `hooks.py`. Adapter nhận cả GET/POST vì giao diện LMS cũ có thể dùng POST cho thao tác đọc; API giao diện Sonneto vẫn giữ GET/POST theo bảng.

System Manager và Moderator quản lý các DocType Sonneto trên Desk. Học viên không được cấp quyền trực tiếp cho đơn, ghi chú, câu hỏi hay cài đặt; API lấy danh tính từ phiên hiện tại.

## Xác nhận chuyển khoản

1. Khách tạo đơn từ hồ sơ lớp. Máy chủ khoá dòng khoá học, kiểm ghi danh và đơn chờ, chốt `course_price`, tạo nội dung chuyển khoản duy nhất bằng tiền tố và mã ngẫu nhiên. QR dựng bằng TLV EMVCo, CRC16/CCITT-FALSE và **PyQRCode có sẵn trong Frappe**, không gửi dữ liệu sang dịch vụ ngoài.
2. Người quản lý kiểm tiền thực nhận, mở **Sonneto Don Hang**, bấm **Đã nhận đủ tiền**. Hộp xác nhận ghi học viên, khoá và số tiền.
3. Máy chủ khoá khoá học, đơn, rồi ghi danh. Đơn đã thanh toán trả `ok`; đơn huỷ bị từ chối. Chưa ghi danh thì tạo LMS Enrollment; đã ghi danh tay hoặc hết hạn thì dùng `han_moi_khi_gia_han`. Hạn còn lại được cộng nối tiếp, tiến độ giữ nguyên.
4. Ghi trạng thái, người và lúc xác nhận trong cùng giao dịch. Frappe chỉ commit khi POST thành công. API không tự commit. Không thể đổi trạng thái thanh toán bằng sửa trực tiếp tài liệu hay cờ `flags` từ trình duyệt.

**Chưa có webhook ngân hàng, tự đối soát, hoàn tiền hay DRM.** Nút xác nhận là thao tác thủ công của người có quyền. Dữ liệu tài khoản QR đọc từ cài đặt hiện tại; trước khi đổi tài khoản nhận tiền phải kiểm các đơn đang chờ.

## Quyền học và tệp

Công thức, các bước, `sonneto_video`, `body`, `content`, `youtube`, ghi chú/nội dung người soạn của Course Lesson đặt `permlevel=1`. Chỉ vai trò soạn/quản lý có quyền cấp 1, vẫn phải qua quyền tài liệu. API `bai_hoc` trả dữ liệu học sau khi kiểm khoá, bài, người học và ngày hết hạn. Guest/chưa ghi danh/hết hạn không đọc bài qua RPC LMS, `frappe.client.get`, `get_value`, `get_list`, REST hay tệp riêng.

Frappe 15 xét hook `has_permission` theo thứ tự đảo và dừng ở kết quả khác `None`. Frappe 16 xét các hook và từ chối khi có kết quả false. Sonneto đặt veto ở hook toàn cục cuối, trả `None` cho trường hợp không veto trên 15 và `True` trên 16. `permission_query_conditions` được nối bằng AND; `override_whitelisted_methods` dùng khai báo cuối. Migrate kiểm thứ tự và báo lỗi nếu cửa kiểm Sonneto bị ghi đè. Xem căn cứ nguồn ở [bàn giao máy chủ](docs/ban-giao-may-chu-0.3.0.md).

Frappe File có đường tải gọi `is_downloadable()` rồi kiểm owner/share trực tiếp. Sonneto giữ lớp File gốc, thêm kiểm hạn trước các nhánh đó; kiểm cả File đính trực tiếp và URL nằm trong nội dung LMS, gồm trường dành cho người soạn. Một URL được dùng ở nhiều bài phải thoả tất cả các quyền liên quan. Tệp mới đính vào bài bắt buộc riêng tư. **Tệp công khai cũ ở `/files` phải rà và chuyển riêng tư trước phát hành**, vì web server có thể phục vụ trực tiếp, không qua Python.

Người soạn là owner hoặc Course Instructor của đúng khoá, cùng System Manager/Moderator. Vai trò Course Creator ở một khoá khác không được tự mở nội dung khoá này.

## Trường thêm và nội dung

- LMS Course: số ngày học (180 mặc định), hình thức, thời lượng, mô tả ảnh, màu bìa, học xong làm được gì, `sonneto_phieu_thu`.
- LMS Enrollment: `sonneto_het_han`, tự điền khi ghi danh. Ghi danh cũ chưa có hạn tiếp tục dùng quy ước hiện tại: còn quyền học.
- Course Lesson: thời lượng, ảnh video, công thức JSON, bước JSON, `sonneto_video`.
- Yêu cầu liên hệ: thêm Link khoá quan tâm.

Màu giữ nhãn Desk: Pistachio=mint, Cacao=dao, Dâu=hong, Bơ=vang, Mâm xôi=xanh, Kem=kem. Không có nhãn thì API trả null.

Video chỉ nhận https từ `youtube-nocookie.com` (cả www), `player.vimeo.com`, `iframe.mediadelivery.net`, `player.vdocipher.com`; URL YouTube thường chuyển thành nhúng nocookie. Từ chối sai host, http, userinfo, cổng lạ, ký tự điều khiển. Trường này dành cho nhúng. Video tệp từ khối upload EditorJS trả `loai=tep` khi URL nằm trong `/private/files/`, có bản ghi File riêng tư và người học có quyền.

Phiếu thử tay:

```json
{"cauHoi":"Nhân đang lệch thì làm gì?","dapAn":["Chỉnh về giữa","Phủ mousse ngay"],"dung":0,"giaiThich":"Khoảng hở đều giúp viền mousse đều."}
```

Công thức và các bước giữ cấu trúc cũ. Nội dung đọc hỗ trợ HTML, Markdown cũ và các khối văn bản EditorJS (đoạn, tiêu đề, danh sách); khối tương tác/media khác không tự nhúng.

## URL, SEO và sitemap

`/`, `/lop/<slug>`, `/so-tay`, `/so-tay/<slug>`, `/cho-quan`, `/dat-mua/<ma_don>`, `/khoa-cua-toi`, `/hoc/<khoa>/<bai>` cùng trỏ template `sonneto`. Không bắt đường chung, không đè `/login`, `/lms`, `/app`.

Controller cung cấp đúng `tieu_de, mo_ta, canonical, robots, og_anh, json_ld, noi_dung_tinh, csrf_token`. Giao diện chèn metadata có escape, `json_ld` trong thẻ JSON-LD, `noi_dung_tinh` đã làm sạch và `window.csrf_token`. Nội dung tĩnh có h1, mô tả, mục lục tên bài, liên kết. Không dùng đánh giá/giá giả. JSON-LD escape `<`, `>`, `&`, dấu xuống dòng Unicode để không thể đóng thẻ script; tiêu đề/mô tả/thuộc tính được escape tại controller. Khoá/bài viết không tồn tại hoặc chưa đăng trả 404, không dựng trang giả 200.

Lập chỉ mục mặc định tắt: mọi response có `X-Robots-Tag: noindex, nofollow`. Bật công tắc thì chỉ các trang Sonneto công khai được index; trang riêng tư luôn noindex. Sitemap dùng cơ chế trang `www/sitemap.xml` của Frappe, ưu tiên app cài sau, chỉ liệt kê trang công khai khi bật công tắc. Không thêm route mẫu, LMS hay trang người học vào sitemap. Hai nhóm `/xem-thu`, `/xem-thu-motion` đã gỡ.

## Dữ liệu mẫu và kiểm thử

```sh
bench --site <site> execute sonneto.du_lieu_mau.tao
python3.12 -m unittest discover -s sonneto/kiem_thu -v
cd frontend && npm test
bench --site <site-test> run-tests --app sonneto
```

Dữ liệu mẫu lấy nội dung B10 trong nguồn được giao, cả ba khoá và bài sổ tay đều chưa đăng, giá 0, không tự đưa ảnh chưa có vào site. Chạy lại không đè nội dung cùng slug. Không có hook gọi `tao()`.

CI có hai job chạy song song: unittest thuần + npm test; bench Frappe `version-16`, Python 3.14, Node 24, MariaDB 11.8, LMS `v2.61.0`, Payments `version-16`, Sonneto từ checkout, migrate rồi run-tests. Cache npm, pip/uv và Yarn. LMS v2.61.0 là tag gần nhất trong danh sách đã kiểm có khai báo hỗ trợ Frappe 16; bản nguồn develop được giao yêu cầu Frappe 17. Đây là lựa chọn từ metadata, **chưa phải kết quả CI xanh**.

## Trước phát hành

Claude cần chạy CI/bench thật và kiểm site đúng phiên bản, rà tài khoản nhận tiền, tệp công khai cũ, video cũ chưa chuyển sang `sonneto_video`, tương tác Desk xác nhận đơn, tích hợp template/giao diện và build tái lập. Chưa chạy trình duyệt Frappe, quét QR bằng app ngân hàng, chưa xác minh SEO sau render, chưa deploy. Chi tiết bằng chứng và phạm vi ở [bàn giao máy chủ](docs/ban-giao-may-chu-0.3.0.md).
