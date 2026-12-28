"""Chạy tay: bench --site <site> execute sonneto.du_lieu_mau.tao.

Nguồn B10: build_catalog.py và dist/bep-ghi-chep/mousse-va-nhan.html.
Không gắn hook. Không tải ảnh ngoài, không ghi đè bản đã tồn tại.
"""
import json
import frappe

KHOA = [{'slug': 'fraisier-entremets', 'title': 'Fraisier & entremets', 'color': '#870854', 'photo': 'fraisier-class.jpg', 'alt': 'Học viên thực hành làm bánh tại Sonneto', 'desc': 'Dựng một chiếc bánh dâu nhiều lớp, từ cốt joconde đến lúc tháo khuôn và nhìn thấy mặt cắt đầu tiên.', 'steps': ['Bông lan joconde', 'Nhân dâu và gel', 'Đổ mousse và lắp nhân'], 'question': 'Nhìn từ trên xuống, đĩa nhân đang sát một bên khuôn. Em sẽ làm gì trước khi phủ mousse?', 'answers': ['Phủ thêm mousse bên đối diện', 'Chỉnh nhân để khoảng hở đều quanh khuôn'], 'correct': 1, 'reason': 'Khoảng hở đều giúp mousse bao quanh nhân. Khi cắt bánh, hai bên sẽ có lớp viền bằng nhau.'}, {'slug': 'buche-de-noel', 'title': 'Bûche de Noël', 'color': '#e4571e', 'photo': 'buche.jpg', 'alt': 'Buổi thực hành trang trí tại bếp Sonneto', 'desc': 'Cuộn cốt bông lan cacao, phết kem và dùng ganache tạo những đường vân trên chiếc bánh khúc cây.', 'steps': ['Bông lan cuộn không nứt', 'Kem bơ Ý', 'Tạo vân gỗ bằng ganache'], 'question': 'Để kem ở giữa cuộn bánh đều hơn, em sẽ phết kem theo cách nào?', 'answers': ['Dàn thành lớp đều trước khi cuộn', 'Dồn phần lớn kem vào một góc'], 'correct': 0, 'reason': 'Một lớp kem đều giúp cuộn bánh có mặt cắt đồng nhất. Chừa một mép nhỏ ở cuối để kem có chỗ dàn ra.'}, {'slug': 'gia-von-bep-banh', 'title': 'Tính giá vốn cho bếp bánh', 'color': '#007e70', 'photo': 'gia-von.jpg', 'alt': 'Ghi công thức trong buổi học tại bếp', 'desc': 'Mở một công thức, tính phần hao hụt rồi chia chi phí của cả mẻ cho số bánh thực sự có thể bán.', 'steps': ['Đọc công thức nhiều tầng', 'Hao hụt khi sơ chế', 'Giá vốn từng chiếc'], 'question': 'Một mẻ hết 240.000 đồng tiền nguyên liệu, làm ra 20 chiếc và bán được 16 chiếc đạt chuẩn. Chi phí nguyên liệu mỗi chiếc đạt chuẩn là bao nhiêu?', 'answers': ['12.000 đồng', '15.000 đồng'], 'correct': 1, 'reason': '240.000 chia cho 16 chiếc đạt chuẩn bằng 15.000 đồng mỗi chiếc, trước các chi phí khác.'}]
BAI_VIET = '<h2>Nhìn từ trên xuống.</h2><p>Trước khi phủ lớp mousse cuối, nhìn khoảng trống giữa nhân và thành khuôn ở bốn phía.</p><p>Nếu một bên nhân đã chạm thành, chỉnh đĩa nhân về giữa. Nếu khoảng hở vẫn quá nhỏ, kiểm tra lại đường kính đĩa nhân.</p><p class="pencil">Thử nhận ra tình huống này trong lớp Fraisier.</p>'


def tao():
    from sonneto.quyen import quan_ly
    if not quan_ly():
        frappe.throw("Chỉ người quản lý được tạo dữ liệu mẫu.", frappe.PermissionError)
    created = []
    for idx, row in enumerate(KHOA):
        # Tên theo slug ổn định để chạy lại không trùng, kể cả đã sửa tiêu đề.
        slug = row["slug"]
        if frappe.db.exists("LMS Course", slug):
            continue
        doc = frappe.get_doc({
            "doctype": "LMS Course", "title": row["title"], "short_introduction": row["desc"],
            "description": row["desc"], "published": 0, "course_price": 0, "paid_course": 0,
            "sonneto_hinh_thuc": "Online", "sonneto_anh_mo_ta": row["alt"],
            "sonneto_mau_bia": ("Pistachio", "Cacao", "Dâu")[idx],
            "sonneto_lam_duoc": "\n".join(row["steps"]),
            "sonneto_phieu_thu": json.dumps({"cauHoi": row["question"], "dapAn": row["answers"], "dung": row["correct"], "giaiThich": row["reason"]}, ensure_ascii=False),
            "instructors": [{"instructor": frappe.session.user}],
        })
        doc.insert(ignore_permissions=True, set_name=slug)
        created.append(doc.name)
    if not frappe.db.exists("Sonneto Bai Viet", {"slug": "mousse-va-nhan"}):
        doc = frappe.get_doc({"doctype": "Sonneto Bai Viet", "slug": "mousse-va-nhan", "ten": "Vì sao nhân bánh mousse bị lệch?",
                              "tom_tat": "Nhìn khoảng trống giữa nhân và thành khuôn trước khi phủ mousse.",
                              "chuyen_muc": "Kỹ thuật mousse", "noi_dung": BAI_VIET,
                              "khoa_lien_quan": "fraisier-entremets", "da_dang": 0})
        doc.insert(ignore_permissions=True)
        created.append(doc.name)
    return created
